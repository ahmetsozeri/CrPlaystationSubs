"""Live TV LAN probe remains separate from translation memory and models."""
from pathlib import Path
import tempfile
import time
import unittest
from urllib.request import Request, urlopen
import json

from crps.engine import CaptionEngine
from crps.lan import EventBus, LanServer
from crps.memory import TranslationMemory


class OfflineTranslator:
    def translate(self, english, game='default'):
        raise AssertionError('Transport probe must not request neural inference')


class ProbeTests(unittest.TestCase):
    def test_end_to_end_http_probe_without_model_or_sqlite_pollution(self):
        with tempfile.TemporaryDirectory() as root:
            memory = TranslationMemory(Path(root)/'db.sqlite')
            bus = EventBus()
            engine = CaptionEngine(OfflineTranslator(), memory, bus.send)
            bus.reset_session(engine.session)
            server = LanServer(bus, '127.0.0.1', 0)
            server.start()
            token = None
            url = 'http://127.0.0.1:%d' % server.address[1]
            try:
                payload = json.dumps({'pin':server.gate.open()}).encode()
                with urlopen(Request(url+'/api/v1/pair', data=payload,
                                     headers={'Content-Type':'application/json'}),timeout=3) as r:
                    token = json.load(r)['token']
                seq = engine.send_local_test('TV BAĞLANTI TESTİ ğ ü ş ı ö ç',hold_ms=800)
                with urlopen(Request(url+'/api/v1/events?after=0',
                                     headers={'X-CRPS-Token': token}), timeout=3) as r:
                    event = json.load(r)['event']
                self.assertEqual(event['kind'],'show')
                self.assertIn('ş ı ö ç',event['text'])
                self.assertEqual(event['hold_ms'],800)
                self.assertEqual(event['source_seq'], seq)
                self.assertEqual(engine.stats().source_count,0)
                self.assertEqual(memory.recent(),[])
                ack=json.dumps({'session':event['session'],'seq':event['seq']}).encode()
                with urlopen(Request(url+'/api/v1/ack',data=ack,
                        headers={'Content-Type':'application/json','X-CRPS-Token':token}), timeout=3) as r:
                    self.assertTrue(json.load(r)['accepted'])
                self.assertEqual(bus.delivery_stats().acknowledged,1)
            finally:
                engine.close();server.stop()

    def test_probe_retires_pending_and_does_not_allow_old_translation_to_show(self):
        import threading
        class Slow:
            def __init__(self): self.entered=threading.Event();self.release=threading.Event()
            def translate(self, text, game='default'):
                self.entered.set();self.release.wait(1.5);return 'Eski çeviri'
        with tempfile.TemporaryDirectory() as root:
            mem=TranslationMemory(Path(root)/'db')
            trans=Slow();bus=EventBus()
            engine=CaptionEngine(trans,mem,bus.send)
            bus.reset_session(engine.session)
            try:
                engine.on_text('Old text')
                self.assertTrue(trans.entered.wait(.5))
                seq=engine.send_local_test('TV TESTI',hold_ms=2500)
                trans.release.set();time.sleep(.07)
                self.assertEqual(bus._latest.text,'TV TESTI')
                self.assertEqual(bus._latest.source_seq,seq)
            finally:
                trans.release.set();engine.close()

    def test_invalid_probe_rejected_and_close_prevents_new_messages(self):
        with tempfile.TemporaryDirectory() as root:
            mem=TranslationMemory(Path(root)/'db')
            engine=CaptionEngine(OfflineTranslator(),mem,lambda _: None)
            try:
                for text,ttl in [('',600),("bad",0),("bad",12000),("x"*241,500)]:
                    with self.assertRaises(ValueError):
                        engine.send_local_test(text,hold_ms=ttl)
            finally:engine.close()
            self.assertIsNone(engine.send_local_test('TV test'))

if __name__=='__main__':unittest.main()
