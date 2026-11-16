"""Checksum-correct split/rejoin is required before a native ZIP is shared."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/split_verified_native.py'
spec = importlib.util.spec_from_file_location('native_chunks', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SafeNativeChunkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'release.zip'
        self.parts = self.root / 'parts'
        self.output = self.root / 'full.zip'
        with zipfile.ZipFile(self.source, 'w', zipfile.ZIP_STORED) as zip:
            zip.writestr('CrPlaystationSubs_release/CrPlaystationSubs/CrPlaystationSubs.exe',
                         b'FAKE TEST EXE' + b'0' * 2300000)
            zip.writestr('CrPlaystationSubs_release/CrPlaystationSubs_TV_debug.apk',
                         b'FAKE TEST APK')
            zip.writestr('CrPlaystationSubs_release/DELIVERY_BUNDLE.json',
                         json.dumps({'status': 'build_artifacts_verified',
                                     'product_ready': False,
                                     'real_ps5_session_confirmed': False,
                                     'onvo_hdmi_overlay_confirmed': False}))

    def split(self):
        return module.split_release(self.source, self.parts,
                                    module.sha256_file(self.source), part_mib=1)

    def test_roundtrip_verifies_sha_and_crc(self):
        report = self.split()
        self.assertEqual(len(report['parts']), 3)
        restored = module.reassemble(self.parts, self.output)
        self.assertEqual(self.source.read_bytes(), self.output.read_bytes())
        self.assertEqual(restored['sha256'], module.sha256_file(self.source))
        self.assertFalse(restored['physical_hdmi_acceptance'])

    def test_wrong_original_sha_rejected(self):
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            module.split_release(self.source, self.parts, 'a'*64)

    def test_missing_part_rejected_without_partial_output(self):
        self.split()
        (self.parts / 'part-01').unlink()
        with self.assertRaisesRegex(ValueError, 'Missing or truncated'):
            module.reassemble(self.parts, self.output)
        self.assertFalse(self.output.exists())

    def test_corrupted_part_rejected(self):
        self.split()
        chunk = self.parts / 'part-01'
        with chunk.open('r+b') as file:
            file.seek(1)
            file.write(b'BAD')
        with self.assertRaisesRegex(ValueError, 'Corrupted native chunk'):
            module.reassemble(self.parts, self.output)

    def test_false_hardware_claim_is_required(self):
        self.split()
        doc = self.parts / 'PARTS.json'
        value = json.loads(doc.read_text())
        value['product_ready'] = True
        doc.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'Misleading'):
            module.reassemble(self.parts, self.output)

    def test_existing_target_is_never_overwritten(self):
        self.split()
        self.output.write_text('KEEP')
        with self.assertRaisesRegex(ValueError, 'already exists'):
            module.reassemble(self.parts, self.output)
        self.assertEqual(self.output.read_text(), 'KEEP')


if __name__ == '__main__':
    unittest.main()
