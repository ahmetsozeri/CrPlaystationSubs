"""Local AI prompt privacy: no implicit proxy and no redirects."""
import http.server
import json
import threading
from unittest.mock import patch
import unittest
from crps.translation import LocalOllamaTranslator, TranslationUnavailable

class Probe(http.server.BaseHTTPRequestHandler):
    path_seen=[]
    redirect=False
    def do_POST(self):
        type(self).path_seen.append(self.path)
        if type(self).redirect:
            self.send_response(302)
            self.send_header('Location','http://example.org/remote-subtitle-upload')
            self.end_headers()
            return
        body=json.dumps({'response':'Türkçe altyazı'}).encode()
        self.send_response(200)
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*args):pass

class OfflinePrivacyTests(unittest.TestCase):
    def setUp(self):
        Probe.redirect=False
        Probe.path_seen=[]
        self.server=http.server.HTTPServer(('127.0.0.1',0),Probe)
        self.worker=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.worker.start()
        self.engine=LocalOllamaTranslator(
            endpoint=f'http://127.0.0.1:{self.server.server_port}/api/generate',timeout_s=1)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join(2)

    def test_local_model_request_works_without_proxy(self):
        with patch.dict('os.environ',{'HTTP_PROXY':'http://127.0.0.1:1',
                                      'HTTPS_PROXY':'http://127.0.0.1:1',
                                      'NO_PROXY':''}):
            self.assertEqual(self.engine.translate('Wait!'),'Türkçe altyazı')
        self.assertEqual(Probe.path_seen,['/api/generate'])

    def test_local_http_redirect_is_not_followed(self):
        Probe.redirect=True
        with self.assertRaisesRegex(TranslationUnavailable,'redirect'):
            self.engine.translate('Private game subtitle')
        self.assertEqual(Probe.path_seen,['/api/generate'])

    def test_external_initial_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalOllamaTranslator(endpoint='https://example.org/api/generate')

if __name__=='__main__':unittest.main()
