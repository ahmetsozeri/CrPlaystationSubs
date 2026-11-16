"""Actual Python LAN server ↔ actual Java ApiClient with real localhost TCP.

Neither PS5 streaming nor HDMI display is exercised. JSON test stub is used in
place of Android's org.json; other Java client source is production unchanged.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path
from shutil import which

from crps.contracts import TvEvent
from crps.lan import EventBus, LanServer

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / 'android-tv' / 'app' / 'src' / 'main' / 'java' / 'com' / 'crplaystationsubs' / 'tv'
JVM = ROOT / 'android-tv' / 'tests' / 'jvm'


class CrossLanguageWireTests(unittest.TestCase):
    @unittest.skipUnless(which('javac') and which('java'), 'JDK 17+ unavailable')
    def test_python_real_lan_to_java_real_http(self):
        bus = EventBus()
        server = LanServer(bus, host='127.0.0.1', port=0)
        server.start()
        try:
            pin = server.gate.open()
            bus.send(TvEvent(1, 'python-engine-session', 'show', 'Acele et!', source_seq=1))
            with tempfile.TemporaryDirectory() as directory:
                cmd = ['javac', '-encoding', 'UTF-8', '-d', directory,
                       str(JAVA / 'ApiClient.java'),
                       str(JVM / 'stubs/org/json/JSONObject.java'),
                       str(JVM / 'PythonServerWireProbe.java')]
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, timeout=20)
                completed = subprocess.run(['java', '-cp', directory,
                        'com.crplaystationsubs.tv.PythonServerWireProbe',
                        str(server.address[1]), pin],
                        check=True, capture_output=True, text=True, timeout=12)
            self.assertIn('WINDOWS_JAVA_WIRE_PASS', completed.stdout)
            self.assertEqual(bus.delivery_stats().acknowledged, 1)
        finally:
            server.stop()


if __name__ == '__main__':
    unittest.main()
