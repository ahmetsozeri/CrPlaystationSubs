import unittest
from crps.diagnostics import prove_offline_translation
from crps.settings import AppSettings


class RealTranslationProofTests(unittest.TestCase):
    def test_memory_does_not_claim_neural(self):
        result=prove_offline_translation(AppSettings(backend='memory'))
        self.assertEqual(result.status,'not_applicable')

    def test_blocked_model_is_honest(self):
        class Bad:
            def __init__(self,folder): raise RuntimeError('model.bin absent')
        result=prove_offline_translation(AppSettings(backend='ctranslate2'), fast_factory=Bad)
        self.assertEqual(result.status,'blocked')
        self.assertIn('model.bin absent',result.detail)

    def test_production_fast_factory_contract(self):
        class Fake:
            def __init__(self, folder): self.folder=folder
            def translate(self, source, game): return 'Kapı nerede?'
        result=prove_offline_translation(AppSettings(backend='ctranslate2', model_dir='fake'),fast_factory=Fake)
        self.assertEqual(result.status,'inference_confirmed')
        self.assertEqual(result.result,'Kapı nerede?')

    def test_identical_english_rejected(self):
        class Fake:
            def __init__(self,folder):pass
            def translate(self,source,game):return source
        result=prove_offline_translation(AppSettings(backend='hybrid'),fast_factory=Fake)
        self.assertEqual(result.status,'blocked')

    def test_unknown_backend_blocked(self):
        self.assertEqual(prove_offline_translation(AppSettings(backend='remote-paid')).status,'blocked')

if __name__=='__main__': unittest.main()
