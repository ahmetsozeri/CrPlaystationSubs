"""Offline localhost API payload contract. No Qwen weights used."""
import io
import json
import unittest
from unittest.mock import patch
from crps.translation import LocalOllamaTranslator


class LocalLlmRequest(unittest.TestCase):
    def test_thinking_disabled_to_protect_real_time_subtitle_budget(self):
        seen = {}
        def fake_urlopen(request, timeout):
            seen['request'] = request
            seen['timeout'] = timeout
            return io.BytesIO(json.dumps({'response': 'Hemen gel!'}).encode('utf-8'))
        model = LocalOllamaTranslator('qwen3:1.7b')
        with patch.object(model._opener, 'open', side_effect=fake_urlopen):
            self.assertEqual(model.translate('Come here, now!'), 'Hemen gel!')
        self.assertEqual(seen['request'].full_url, 'http://127.0.0.1:11434/api/generate')
        payload = json.loads(seen['request'].data.decode('utf-8'))
        self.assertFalse(payload['think'])
        self.assertFalse(payload['stream'])
        self.assertEqual(payload['options']['temperature'], 0)
        self.assertLessEqual(payload['options']['num_ctx'], 2048)


if __name__ == '__main__': unittest.main()
