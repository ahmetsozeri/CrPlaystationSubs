"""The release CLI must not permit claimed APK signing without tool execution."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
import subprocess
from verify_release import main, verify_apk_signature

class SignatureGateTests(unittest.TestCase):
    def test_unsigned_flag_is_rejected_without_proof(self):
        with tempfile.TemporaryDirectory() as td:
            # The old free-text '--apk-signed' switch is unsupported.
            with self.assertRaises(SystemExit) as err:
                main(['--release',td,'--write','--apk-signed'])
            self.assertEqual(err.exception.code,2)

    def test_real_verifier_runs_expected_command(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td); apk=base/'sample.apk';apk.write_bytes(b'fake-apk')
            signer=base/'apksigner.bat';signer.write_text('fake SDK binary path')
            with patch('verify_release.subprocess.run',return_value=Mock(returncode=0)) as runner:
                verify_apk_signature(apk,signer)
                args=runner.call_args.args[0]
                self.assertEqual(args[:4],[str(signer),'verify','--verbose','--print-certs'])
                self.assertEqual(args[-1],str(apk))
                self.assertFalse(runner.call_args.kwargs.get('shell',False))
                self.assertEqual(runner.call_args.kwargs['timeout'],45)

    def test_verifier_nonzero_rejects_apk(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);apk=base/'sample.apk';apk.write_bytes(b'fake')
            tool=base/'apksigner.bat';tool.write_text('fake')
            with patch('verify_release.subprocess.run',return_value=Mock(returncode=2)):
                with self.assertRaisesRegex(ValueError,'rejected'):
                    verify_apk_signature(apk,tool)

    def test_absent_android_sdk_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td);apk=base/'sample.apk';apk.write_bytes(b'fake')
            with self.assertRaisesRegex(ValueError,'required'):
                verify_apk_signature(apk,base/'missing-apksigner.bat')

if __name__=='__main__':unittest.main()
