"""Release gate differs from user backend preferences; frozen proof cannot be faked.

All model files are synthetic; no real pretrained model/PS5/EXE is claimed.
"""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import sys

from crps.binary_selftest import run_neural_selftest
from crps.translation import CTranslate2Translator, TranslationUnavailable
from crps.model_bundle import MODEL_SUBDIR, bundle_model


class ReleaseModelValidationTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        source=self.root/'original'
        source.mkdir()
        (source/'model.bin').write_bytes(b'TEST-ONLY'+b'0'*1_000_050)
        (source/'config.json').write_text('{"num_layers":6}')
        (source/'source_config.json').write_text('{"model_type":"marian"}')
        (source/'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
            'license':'CC-BY-4.0','attribution':'Helsinki-NLP / OPUS-MT', 'source_contract':'pinned-official-sha256-verified', 'official_weights_sha256_verified':True, 'default_download_revision':'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6', 'default_download_weights_sha256':'1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'}))
        for name in ('tokenizer_config.json','vocab.json','source.spm','target.spm'):
            (source/name).write_text('test-only')
        self.model=self.root/'app'/MODEL_SUBDIR
        bundle_model(source,self.model)

    def settings(self, backend='memory', device='cuda'):
        return SimpleNamespace(backend=backend, model_dir='C:/Old/Nonexistent/Model',
                               translation_device=device)

    def fake_engine(self):
        class Fixture:
            seen=[]
            def __init__(self,folder,device):
                self.__class__.seen.append((folder,device))
            def translate(self,line):
                return 'Nereye gidiyorsun?' if 'going' in line else 'Teşekkür ederim.'
        return Fixture

    def test_bundled_release_check_ignores_unrelated_memory_setting(self):
        fake=self.fake_engine()
        report=run_neural_selftest(settings=self.settings('memory'),frozen=True,
                   require_bundled=True,packaged_locator=lambda:self.model,model_factory=fake)
        self.assertEqual(report['status'],'host_fixture_only')
        self.assertFalse(report['model_smoke_confirmed'])
        self.assertEqual(report['model_origin'],'verified_bundled_model')
        self.assertEqual(fake.seen,[(str(self.model),'cpu')])

    def test_builders_cuda_setting_cannot_block_cpu_baseline(self):
        fake=self.fake_engine()
        report=run_neural_selftest(settings=self.settings('ctranslate2','cuda'),frozen=True,
                   require_bundled=True,packaged_locator=lambda:self.model,model_factory=fake)
        self.assertEqual(report['tested_device'],'cpu')
        self.assertEqual(fake.seen[0][1],'cpu')

    def test_normal_selfcheck_still_respects_memory_selection(self):
        report=run_neural_selftest(settings=self.settings('memory'),frozen=False)
        self.assertEqual(report['status'],'blocked')
        self.assertNotIn('tested_device',report)

    def test_tampered_packaged_weights_are_rejected_before_model_creation(self):
        with (self.model/'model.bin').open('ab') as f: f.write(b'corruption')
        fake=self.fake_engine()
        report=run_neural_selftest(settings=self.settings('memory'),frozen=True,
                   require_bundled=True,packaged_locator=lambda:self.model,model_factory=fake)
        self.assertEqual(report['status'],'blocked')
        self.assertFalse(report['packaged_model_verified'])
        self.assertFalse(fake.seen)

    def test_runtime_rejects_tampered_packaged_model_before_initializing_ct2(self):
        # Test the actual runtime adapter's frozen-path checks, using fake
        # external modules only to make sure it refuses to reach them.
        with (self.model/'vocab.json').open('a') as f: f.write('bad')
        from types import SimpleNamespace as NS
        with patch('crps.model_bundle.packaged_dir',return_value=self.model), \
             patch.dict(sys.modules,{'ctranslate2':NS(Translator=lambda *a,**kw:1),
                    'transformers':NS(MarianTokenizer=NS(from_pretrained=lambda *a,**kw:1))}):
            with self.assertRaisesRegex(TranslationUnavailable,'integrity check failed'):
                CTranslate2Translator(self.model)

    def test_local_unbundled_custom_model_does_not_require_portable_manifest(self):
        # An explicitly installed model is still covered by the real CT2
        # initialization/semantic acceptance, not the release SHA manifest.
        from types import SimpleNamespace as NS
        with patch('crps.model_bundle.packaged_dir',return_value=None), \
             patch.dict(sys.modules,{'ctranslate2':NS(Translator=lambda *a,**kw:1),
                    'transformers':NS(MarianTokenizer=NS(from_pretrained=lambda *a,**kw:1))}):
            self.assertEqual(CTranslate2Translator(self.model).engine,1)

if __name__=='__main__': unittest.main()
