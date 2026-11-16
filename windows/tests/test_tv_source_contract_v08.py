"""Static Android UI/source wiring (not an Android SDK compile)."""
import unittest
from pathlib import Path

DIR=Path(__file__).resolve().parents[2]/'android-tv/app/src/main/java/com/crplaystationsubs/tv'

class TvSourceTests(unittest.TestCase):
    def test_pairing_port_persisted_across_tv_session(self):
        ui=(DIR/'MainActivity.java').read_text(encoding='utf-8')
        service=(DIR/'OverlayService.java').read_text(encoding='utf-8')
        self.assertIn('putInt("port", connectionPort)',ui)
        self.assertIn('getInt("port", 8787)',service)
        self.assertIn('new ApiClient(host, port, token)',service)
        self.assertIn('new ApiClient(host, connectionPort, "")',ui)

    def test_remote_control_style_is_bounded_and_persisted(self):
        ui=(DIR/'MainActivity.java').read_text(encoding='utf-8')
        service=(DIR/'OverlayService.java').read_text(encoding='utf-8')
        self.assertIn('caption_bottom_dp',ui)
        self.assertIn('caption_shaded',ui)
        self.assertIn('style.bottomDp',service)
        self.assertIn('style.shaded',service)
        self.assertIn('new ScrollView(this)',ui)

    def test_android_api_never_redirects_or_uses_dns_hostnames(self):
        source=(DIR/'ApiClient.java').read_text(encoding='utf-8')
        self.assertIn('connection.setInstanceFollowRedirects(false)',source)
        self.assertIn('host.matches(',source)
        self.assertIn('Only numeric IPv4 LAN hosts',source)
        self.assertIn('if (code != 200)',source)

    def test_history_json_reader_is_bounded(self):
        source=(DIR/'ApiClient.java').read_text(encoding='utf-8')
        self.assertIn('json.length() > maxCharacters',source)
        self.assertIn('char[] buffer = new char[4096]',source)
        self.assertIn('getContentLengthLong()',source)

if __name__=='__main__':unittest.main()
