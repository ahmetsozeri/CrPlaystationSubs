"""Cross-language local UDP wire test: production Python server, TV Java client.

This is actual UDP and JVM execution; it is not Android APK/ONVO validation.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path
from unittest import TestCase, skipUnless

from crps.tv_discovery import TvDiscoveryResponder

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'android-tv/app/src/main/java/com/crplaystationsubs/tv'
TESTS = ROOT / 'android-tv/tests/jvm'


@skipUnless(shutil.which('javac') and shutil.which('java'), 'Java host tools unavailable')
class PythonJavaDiscoveryWireTest(TestCase):
    def test_real_python_responder_and_java_tv_discovery_client(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['javac', '-d',tmp,str(SRC/'LanDiscovery.java'),
                            str(TESTS/'PythonDiscoveryWireProbe.java')],
                           capture_output=True,text=True,check=True,timeout=20)
            windows=TvDiscoveryResponder(api_port=8787,listen_port=0,host='127.0.0.1')
            self.assertTrue(windows.start())
            try:
                output=subprocess.run(['java','-cp',tmp,
                                       'com.crplaystationsubs.tv.PythonDiscoveryWireProbe',
                                       str(windows.address[1]),'8787'],
                                      capture_output=True,text=True,timeout=8)
                self.assertEqual(output.returncode,0,output.stderr)
                self.assertIn('PYTHON_TO_JAVA_DISCOVERY_OK 127.0.0.1:8787',output.stdout)
            finally:
                windows.stop()
