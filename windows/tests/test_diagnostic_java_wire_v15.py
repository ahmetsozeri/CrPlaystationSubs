"""End-to-end diagnostic uses genuine Python + Java network code; no game/model."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from shutil import which

from crps.engine import CaptionEngine
from crps.lan import EventBus, LanServer
from crps.memory import TranslationMemory

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv'
JVM = ROOT/'android-tv/tests/jvm'


class CrossLanguageDiagnosticTests(unittest.TestCase):
    @unittest.skipUnless(which('java') and which('javac'), 'A JDK is required')
    def test_python_engine_diagnostic_is_received_by_production_java_client(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mem = TranslationMemory(root/'db.sqlite')
            class MustNotTranslate:
                def translate(self, *args):
                    raise AssertionError('No model should run for LAN diagnostics')
            bus=EventBus()
            engine=CaptionEngine(MustNotTranslate(),mem,bus.send)
            bus.reset_session(engine.session)
            server=LanServer(bus,host='127.0.0.1',port=0)
            server.start()
            try:
                pin=server.gate.open()
                sequence=engine.send_local_test(
                    'CrPlaystationSubs • TV bağlantı testi — Türkçe: ğ ü ş ı ö ç',hold_ms=4500)
                with tempfile.TemporaryDirectory() as classes:
                    subprocess.run(['javac','-encoding','UTF-8','-d',classes,
                                    str(JAVA/'ApiClient.java'),
                                    str(JVM/'stubs/org/json/JSONObject.java'),
                                    str(JVM/'DiagnosticTvWireProbe.java')],
                                   check=True,capture_output=True,text=True,timeout=25)
                    java=subprocess.run(['java','-cp',classes,'com.crplaystationsubs.tv.DiagnosticTvWireProbe',
                                        str(server.address[1]),pin],
                                        capture_output=True,text=True,timeout=12)
                self.assertEqual(java.returncode,0,java.stderr+'\n'+java.stdout)
                self.assertIn('CRPS_DIAGNOSTIC_JAVA_RECEIVED_UTF8_ACKED',java.stdout)
                self.assertTrue(bus.source_acknowledged(bus.session,sequence))
                self.assertEqual(mem.recent(),[])
                self.assertEqual(engine.stats().source_count,0)
            finally:
                engine.close();server.stop()

if __name__=='__main__':unittest.main()
