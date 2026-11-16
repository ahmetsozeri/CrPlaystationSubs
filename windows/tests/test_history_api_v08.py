"""Authenticated, read-only history API, separate from live caption delivery."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import unittest
from crps.lan import EventBus, LanServer
from crps.contracts import TvEvent

class HistoryApiTests(unittest.TestCase):
    def setUp(self):
        self.bus=EventBus()
        self.rows=[{'english':'Line one','turkish':'Birinci satır','status':'shown','at':'12:00'},
                   {'english':'Old line','turkish':None,'status':'superseded','at':'12:01'}]
        self.server=LanServer(self.bus, host='127.0.0.1', port=0,
                              history_provider=lambda limit:self.rows[:limit])
        self.server.start()
        self.url=f'http://127.0.0.1:{self.server.address[1]}'
    def tearDown(self):self.server.stop()
    def req(self,path,token='',post=None):
        data=None if post is None else json.dumps(post).encode()
        r=Request(self.url+path,data=data,headers={'X-CRPS-Token':token,
                  'Content-Type':'application/json'})
        with urlopen(r,timeout=4) as response:return json.loads(response.read())
    def auth(self):
        return self.req('/api/v1/pair',post={'pin':self.server.gate.open()})['token']
    def test_unauthorized_request_cannot_read_history(self):
        with self.assertRaises(HTTPError) as context:self.req('/api/v1/history')
        self.assertEqual(context.exception.code,401)
    def test_history_contains_shown_and_superseded_separately(self):
        token=self.auth()
        doc=self.req('/api/v1/history?limit=30',token)
        self.assertEqual(doc['v'],1)
        self.assertEqual(doc['entries'][0]['turkish'],'Birinci satır')
        self.assertEqual(doc['entries'][1]['status'],'superseded')
        self.assertEqual(doc['entries'][1]['turkish'],'')
        self.assertNotIn('token',doc)
    def test_history_limit_and_errors(self):
        token=self.auth()
        self.assertEqual(len(self.req('/api/v1/history?limit=1',token)['entries']),1)
        for bad in ('0','500','xx'):
            with self.assertRaises(HTTPError) as context:
                self.req('/api/v1/history?limit='+bad,token)
            self.assertEqual(context.exception.code,400)
    def test_local_history_provider_failure_returns_503_without_leak(self):
        def broken(_):
            raise RuntimeError("PRIVATE_DB_PATH/invalid.sqlite")
        self.server.history_provider = broken
        # The handler captures the parent, so a replacement provider affects
        # the live running HTTP server without restarting it.
        token=self.auth()
        with self.assertRaises(HTTPError) as err:
            self.req('/api/v1/history',token)
        self.assertEqual(err.exception.code,503)
        self.assertNotIn('PRIVATE_DB_PATH',err.exception.read().decode())
        self.assertEqual(self.req('/api/v1/health')['v'],1)

    def test_live_subtitle_transport_unaffected(self):
        token=self.auth()
        self.bus.send(TvEvent(1,'s','show','Güncel!',source_seq=1))
        self.req('/api/v1/history',token)
        self.assertEqual(self.req('/api/v1/events?after=0',token)['event']['text'],'Güncel!')

if __name__=='__main__':unittest.main()
