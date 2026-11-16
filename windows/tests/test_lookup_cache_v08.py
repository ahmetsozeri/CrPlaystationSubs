"""Hot-path SQLite lookup cache; real database and no network/models."""
from pathlib import Path
from unittest.mock import patch
import tempfile
import unittest
from crps.memory import TranslationMemory

class LookupCacheTests(unittest.TestCase):
    def test_negative_lookup_is_cached_without_reopening_sqlite(self):
        with tempfile.TemporaryDirectory() as td:
            m=TranslationMemory(Path(td)/'m.db')
            with patch.object(m, '_connect', wraps=m._connect) as connect:
                for i in range(300):
                    self.assertIsNone(m.find('Missing dialogue', 'game'))
                self.assertEqual(connect.call_count,1)

    def test_manual_edit_invalidates_negative_cache(self):
        with tempfile.TemporaryDirectory() as td:
            m=TranslationMemory(Path(td)/'m.db')
            self.assertIsNone(m.find('Get down!', 'game'))
            m.add('Get down!', 'Eğil!', 'game')
            self.assertEqual(m.find('Get down!', 'game'),'Eğil!')
            m.add('Get down!', 'Yere yat!', 'game')
            self.assertEqual(m.find('Get down!', 'game'),'Yere yat!')

    def test_pack_import_invalidates_negative_cache(self):
        with tempfile.TemporaryDirectory() as td:
            m=TranslationMemory(Path(td)/'m.db')
            self.assertIsNone(m.find('Reload', 'test-game'))
            m.import_pack([('Reload','Şarjör değiştir!')], 'test-game', 'rights-cleared.csv')
            self.assertEqual(m.find('Reload', 'test-game'),'Şarjör değiştir!')

    def test_machine_cache_write_invalidates_negative_lookup(self):
        with tempfile.TemporaryDirectory() as td:
            m=TranslationMemory(Path(td)/'m.db')
            self.assertIsNone(m.find_machine('Wait','game','model-A'))
            m.add_machine('Wait','Bekle','game','model-A')
            self.assertEqual(m.find_machine('Wait','game','model-A'),'Bekle')
            self.assertIsNone(m.find_machine('Wait','game','model-B'))

    def test_bounded_lookup_memory(self):
        with tempfile.TemporaryDirectory() as td:
            m=TranslationMemory(Path(td)/'m.db')
            for i in range(4300):
                m.find(f'unseen {i}', 'game')
            self.assertLessEqual(m._find_lru.cache_info().currsize,4096)

if __name__=='__main__': unittest.main()
