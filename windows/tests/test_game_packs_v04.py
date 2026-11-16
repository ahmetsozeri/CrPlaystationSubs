"""Real SQLite and local user-provided files; no bundled copyrighted text."""
import json
import time
from urllib.request import Request, urlopen
from crps.engine import CaptionEngine
from crps.lan import EventBus, LanServer
from pathlib import Path
import tempfile
import unittest

from crps.memory import TranslationMemory
from crps.packs import read_entries
from crps.translation import PrioritizedTranslator
from pack_tool import compile_pack


class TestGamePacks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.mem = TranslationMemory(self.root / 'memory.sqlite3')
    def tearDown(self):
        self.temp.cleanup()

    def test_imported_game_translations_are_instant_and_corrections_win(self):
        file = self.root / 'pair.csv'
        file.write_text('english,turkish\n"We must go!","Gitmeliyiz!"\n"Wait for me!","Beni bekle!"\n', encoding='utf-8-sig')
        stats = compile_pack(file, 'fictional-game', self.mem)
        self.assertEqual(stats['imported'], 2)
        self.assertEqual(self.mem.pack_count('fictional-game'), 2)
        self.assertEqual(self.mem.find('we must go!', 'fictional-game'), 'Gitmeliyiz!')
        self.assertIsNone(self.mem.find('we must go!', 'other-game'))
        self.mem.add('We must go!', 'Haydi çıkalım!', 'fictional-game')
        self.assertEqual(self.mem.find('WE MUST GO!', 'fictional-game'), 'Haydi çıkalım!')
        self.assertEqual(PrioritizedTranslator(self.mem, None).find_cached('Wait for me!', 'fictional-game'), 'Beni bekle!')

    def test_srt_vtt_require_real_model_for_pretranslation(self):
        srt = self.root / 'scene.srt'
        srt.write_text('1\n00:00:00,500 --> 00:00:01,500\n<i>We must go!</i>\n\n2\n00:00:02,000 --> 00:00:03,000\nWait for me!\n', encoding='utf-8')
        self.assertEqual([x.english for x in read_entries(srt)], ['We must go!', 'Wait for me!'])
        vtt = self.root / 'scene.vtt'
        vtt.write_text('WEBVTT\n\n00:00.000 --> 00:01.000\nLook behind you!\n', encoding='utf-8')
        self.assertEqual([x.english for x in read_entries(vtt)], ['Look behind you!'])
        stats = compile_pack(srt, 'fictional-game', self.mem)
        self.assertEqual(stats['untranslated'], 2)
        self.assertEqual(self.mem.pack_count('fictional-game'), 0)

    def test_unreviewed_model_outputs_not_saved_as_authoritative_pack(self):
        file = self.root / 'scene.txt'
        file.write_text('Get down!\nWait for me!\n', encoding='utf-8')
        class Model:
            cache_id = 'test-fake-model'
            def translate(self, en, game='default'):
                return {'Get down!':'Eğil!', 'Wait for me!':'Beni bekle!'}[en]
        s = compile_pack(file, 'g', self.mem, Model())
        self.assertEqual(s['translated_by_model'], 2)
        self.assertEqual(self.mem.pack_count('g'), 0)
        self.assertEqual(self.mem.find_machine('Get down!', 'g', 'test-fake-model'), 'Eğil!')
        self.assertIsNone(self.mem.find('Get down!', 'g'))

    def test_json_and_tsv(self):
        json_file = self.root / 'text.json'
        json_file.write_text(json.dumps({'Hold on!':'Dayan!'}, ensure_ascii=False), encoding='utf-8')
        self.assertEqual(compile_pack(json_file,'g',self.mem)['imported'], 1)
        tsv = self.root / 'x.tsv'
        tsv.write_text('source\ttranslation\nStay here!\tBurada kal!\n', encoding='utf-8')
        self.assertEqual(compile_pack(tsv,'g',self.mem)['imported'], 1)

    def test_malformed_pack_rollback_preserves_previous(self):
        self.mem.import_pack([('Wait!','Bekle!')],'g','good.csv')
        bad = self.root / 'bad.json'
        bad.write_text('[{"english":"Run!","turkish":"Koş!"}, false]', encoding='utf-8')
        with self.assertRaises(ValueError): compile_pack(bad,'g',self.mem)
        self.assertEqual(self.mem.pack_count('g'), 1)
        self.assertEqual(self.mem.find('Wait!', 'g'), 'Bekle!')

    def test_no_source_file_size_abuse(self):
        bad = self.root / 'huge.txt'
        with bad.open('wb') as f:
            f.truncate(30 * 1024 * 1024 + 1)
        with self.assertRaisesRegex(ValueError, 'large'):
            list(read_entries(bad))

    def test_imported_pack_to_real_authenticated_http_tv_channel(self):
        file = self.root / 'authorized.csv'
        file.write_text('en,tr\n"Look behind you!","Arkana bak!"\n', encoding='utf-8')
        self.assertEqual(compile_pack(file, 'g', self.mem)['imported'], 1)
        bus = EventBus()
        server = LanServer(bus, host='127.0.0.1', port=0)
        server.start()
        engine = CaptionEngine(PrioritizedTranslator(self.mem, None), self.mem,
                               bus.send, game='g')
        try:
            base = f'http://127.0.0.1:{server.address[1]}'
            pin = server.gate.open()
            req = Request(base + '/api/v1/pair', data=json.dumps({'pin': pin}).encode(),
                          headers={'Content-Type':'application/json'})
            with urlopen(req, timeout=3) as response:
                token = json.loads(response.read())['token']
            engine.on_text('LOOK BEHIND YOU!')
            req = Request(base + '/api/v1/events?after=0',
                          headers={'X-CRPS-Token':token})
            with urlopen(req, timeout=3) as response:
                event = json.loads(response.read())['event']
            self.assertEqual(event['kind'], 'show')
            self.assertEqual(event['text'], 'Arkana bak!')
        finally:
            engine.close()
            server.stop()

    def test_personal_override_cannot_be_overwritten_by_import(self):
        self.mem.add('Watch out!', 'Sakın!', 'g')
        self.mem.import_pack([('Watch out!', 'Dikkat et!')], 'g', 'file.csv')
        self.assertEqual(self.mem.find('Watch out!', 'g'), 'Sakın!')


if __name__ == '__main__': unittest.main()
