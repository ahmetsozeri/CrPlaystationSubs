"""Real localhost HTTP contract test; the response engine is a deliberate stub."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import json
import unittest

from crps.translation import LocalOllamaTranslator


class LocalOllamaHttp(unittest.TestCase):
    def test_local_http_translate_and_refine(self):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args): pass
            def do_POST(self):
                body = self.rfile.read(int(self.headers['Content-Length']))
                obj = json.loads(body)
                received.append(obj)
                data = json.dumps({'response': 'Hemen buraya gel!' if '"draft_turkish"' in obj['prompt']
                                   else 'Buraya gel!'}).encode()
                self.send_response(200)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        server = ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            client = LocalOllamaTranslator(endpoint=f'http://127.0.0.1:{server.server_port}/api/generate')
            self.assertEqual(client.translate('Come here!'), 'Buraya gel!')
            self.assertEqual(client.refine('Come here!', 'Buraya gel!'), 'Hemen buraya gel!')
            self.assertEqual(len(received), 2)
            self.assertTrue(all(request['think'] is False and request['stream'] is False for request in received))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(1)

    def test_cloud_endpoint_rejected_even_if_user_supplies_it(self):
        for url in ('https://example.com/api/generate', 'http://192.168.1.5:11434/api/generate',
                    'http://127.0.0.1:11434/other', 'http://localhost:11434/api/generate'):
            with self.assertRaises(ValueError): LocalOllamaTranslator(endpoint=url)


if __name__ == '__main__': unittest.main()
