"""Real SQLite + write-behind cache: later user content must win instantly."""
import tempfile
import unittest
from pathlib import Path
from crps.translation import PrioritizedTranslator
from crps.memory import TranslationMemory


class OldModel:
    cache_id = 'old-neural-v13'
    def translate(self, text, game='default'):
        return 'Eski yapay zekâ çevirisi'


class AuthoritativeHotTests(unittest.TestCase):
    def test_global_manual_edit_cannot_flash_old_ai_result(self):
        with tempfile.TemporaryDirectory() as root:
            memory = TranslationMemory(Path(root) / 'memory.sqlite')
            model = PrioritizedTranslator(memory, OldModel())
            try:
                self.assertEqual(model.translate('Run!', 'game'), 'Eski yapay zekâ çevirisi')
                self.assertEqual(model.find_hot('Run!', 'game'), 'Eski yapay zekâ çevirisi')
                memory.add('Run!', 'Koş!', 'default')
                # Do NOT fetch the old buffered neural result during OCR.
                self.assertIsNone(model.find_hot('Run!', 'game'))
                # Worker-backed lookup resolves the new human correction.
                self.assertEqual(model.find_cached('Run!', 'game'), 'Koş!')
                self.assertEqual(model.find_hot('Run!', 'game'), 'Koş!')
            finally:
                model.close()

    def test_large_pack_import_disables_outdated_neural_hot_value(self):
        with tempfile.TemporaryDirectory() as root:
            memory = TranslationMemory(Path(root) / 'memory.sqlite')
            model = PrioritizedTranslator(memory, OldModel())
            try:
                self.assertEqual(model.translate('Move!', 'game'), 'Eski yapay zekâ çevirisi')
                entries = [(f'Phrase {i}', f'Satır {i}') for i in range(150)]
                entries.append(('Move!', 'İlerle!'))
                self.assertEqual(memory.import_pack(entries, 'game', 'authorized-data.csv'), 151)
                self.assertIsNone(model.find_hot('Move!', 'game'))
                self.assertEqual(model.find_cached('Move!', 'game'), 'İlerle!')
                self.assertEqual(model.find_hot('Move!', 'game'), 'İlerle!')
            finally:
                model.close()

    def test_manual_overrides_game_pack_and_machine(self):
        with tempfile.TemporaryDirectory() as root:
            memory = TranslationMemory(Path(root) / 'memory.sqlite')
            model = PrioritizedTranslator(memory, OldModel())
            try:
                model.translate('Wait!', 'game')
                memory.import_pack([('Wait!', 'Bekle!')], 'game', 'authorized.csv')
                memory.add('Wait!', 'Bir dakika!', 'game')
                self.assertEqual(model.find_hot('Wait!', 'game'), 'Bir dakika!')
            finally:
                model.close()

if __name__ == '__main__':
    unittest.main()
