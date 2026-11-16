"""Windows external-viewer capture readiness is separate from native PS5 streaming."""
import unittest
from crps.diagnostics import evaluate
from crps.settings import AppSettings

class ViewerReadinessTests(unittest.TestCase):
    def _run(self,titles):
        return {p.item:p for p in evaluate(AppSettings(), platform='win32',
                window_titles=titles, module_available=lambda _:True,
                executable_available=lambda _:True)}
    def test_visible_window_is_only_ocr_source_ready_not_native_ps5(self):
        checks=self._run(['CrPlaystationSubs','PS Remote Play'])
        self.assertEqual(checks['Görünür Remote Play penceresi'].status,'ready')
        self.assertEqual(checks['PS5 Remote Play video'].status,'blocked')
    def test_absent_visible_window_is_blocked(self):
        checks=self._run(['File Explorer'])
        self.assertEqual(checks['Görünür Remote Play penceresi'].status,'blocked')
        self.assertIn('bulunamadı',checks['Görünür Remote Play penceresi'].detail)

if __name__=='__main__':unittest.main()
