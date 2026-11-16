"""Independent game profiles; no copyrighted scripts or third-party code."""
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from crps.settings import AppSettings
from crps.game_profiles import GameProfileStore

class ProfileTests(unittest.TestCase):
    def test_roundtrip_game_roi_and_backends(self):
        with tempfile.TemporaryDirectory() as td:
            store=GameProfileStore(Path(td))
            cfg=AppSettings(game='Fictional Adventure',region_top=500,region_width=860,
                            backend='hybrid',capture_window_title='PS Remote Play')
            store.save(cfg)
            self.assertEqual(store.load('fictional adventure'),cfg)
            self.assertEqual(store.names(),['Fictional Adventure'])
            self.assertIsNone(store.load('unseen game'))

    def test_profile_name_cannot_escape_local_folder(self):
        with tempfile.TemporaryDirectory() as td:
            store=GameProfileStore(Path(td))
            cfg=AppSettings(game='../../outside')
            target=store.save(cfg)
            self.assertEqual(target.parent,Path(td))
            self.assertEqual(len(list(Path(td).glob('*.json'))),1)
            self.assertIsNone(store.load('different'))

    def test_invalid_settings_rejected_and_old_profile_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            store=GameProfileStore(Path(td))
            cfg=AppSettings(game='g',region_width=500)
            store.save(cfg)
            with self.assertRaises(ValueError):store.save(replace(cfg,region_width=0))
            self.assertEqual(store.load('g').region_width,500)

    def test_corrupted_or_forged_data_does_not_load(self):
        with tempfile.TemporaryDirectory() as td:
            store=GameProfileStore(Path(td))
            cfg=AppSettings(game='g')
            target=store.save(cfg)
            data=json.loads(target.read_text())
            data['settings']['game']='another'
            target.write_text(json.dumps(data))
            with self.assertRaises(ValueError):store.load('g')
            self.assertEqual(store.names(),[])

    def test_list_delete(self):
        with tempfile.TemporaryDirectory() as td:
            store=GameProfileStore(Path(td))
            store.save(AppSettings(game='Alpha'))
            store.save(AppSettings(game='Zeta'))
            self.assertEqual(store.names(),['Alpha','Zeta'])
            store.delete('Zeta')
            self.assertEqual(store.names(),['Alpha'])

if __name__=='__main__':unittest.main()
