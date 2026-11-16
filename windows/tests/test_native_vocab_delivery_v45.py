"""Regression: portable CTranslate2 must retain its target language vocabulary."""
import json
import tempfile
import unittest
from pathlib import Path

from crps.model_bundle import bundle_model, verify_model_manifest


class PortableCT2VocabularyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / 'source'
        self.dest = self.root / 'output' / 'marian-ct2'
        self.source.mkdir()
        (self.source/'model.bin').write_bytes(b'TEST-NOT-NEURAL' + b'0' * 1_000_040)
        (self.source/'config.json').write_text('{}')
        (self.source/'source_config.json').write_text('{"model_type":"marian"}')
        for filename in ('tokenizer_config.json','vocab.json','source.spm','target.spm'):
            (self.source/filename).write_bytes(b'FIXTURE')
        (self.source/'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
            'license':'CC-BY-4.0','attribution':'Helsinki-NLP / OPUS-MT',
            'source_contract':'pinned-official-sha256-verified',
            'official_weights_sha256_verified':True,
            'default_download_revision':'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6',
            'default_download_weights_sha256':'1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'}))

    def test_target_source_vocabulary_copied_and_hashed(self):
        for filename in ('source_vocabulary.json','target_vocabulary.json'):
            (self.source/filename).write_text('["a","b"]')
        bundle_model(self.source,self.dest)
        recorded=json.loads((self.dest/'MODEL_SHA256.json').read_text())['files']
        for filename in ('source_vocabulary.json','target_vocabulary.json'):
            self.assertEqual((self.dest/filename).read_bytes(),(self.source/filename).read_bytes())
            self.assertIn(filename,recorded)
        self.assertTrue(verify_model_manifest(self.dest))

    def test_shared_vocabulary_copied_and_hashed(self):
        (self.source/'shared_vocabulary.json').write_text('["a","b"]')
        bundle_model(self.source,self.dest)
        self.assertTrue((self.dest/'shared_vocabulary.json').is_file())
        self.assertTrue(verify_model_manifest(self.dest))

    def test_vocabulary_corruption_is_blocked(self):
        (self.source/'target_vocabulary.json').write_text('["a"]')
        bundle_model(self.source,self.dest)
        (self.dest/'target_vocabulary.json').write_text('["modified"]')
        with self.assertRaisesRegex(ValueError,'Modified packaged model'):
            verify_model_manifest(self.dest)

    def test_vocabulary_symlink_is_blocked(self):
        outside=self.root/'external.json'
        outside.write_text('["a"]')
        try:
            (self.source/'target_vocabulary.json').symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('No symlink permissions on this test host')
        with self.assertRaisesRegex(ValueError,'unsafe symlink'):
            bundle_model(self.source,self.dest)

if __name__=='__main__':
    unittest.main()
