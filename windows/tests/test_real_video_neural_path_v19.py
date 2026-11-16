"""Real FFmpeg/Tesseract synthetic clip + test translator path, NOT neural proof."""
import json
import re
import threading
from urllib.request import Request, urlopen
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from crps.capture import CaptureRegion
from crps.real_video_acceptance import rehearse
from crps.engine import CaptionEngine, DEFAULT_MAX_AGE_MS
from crps.settings import AppSettings


class _TestOnlyTranslator:
    def translate(self, english, game="default"):
        return "Çevrilen test cümlesi!"


class _FailingTranslator:
    def translate(self, english, game="default"):
        raise RuntimeError("model unavailable")


class RealVideoPathTests(unittest.TestCase):
    def make_original_video(self, root: Path) -> Path:
        from PIL import Image, ImageDraw, ImageFont
        folder = root / 'frames'
        folder.mkdir()
        fontpath = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        if not fontpath.exists(): self.skipTest('No font to draw original demo lines')
        font = ImageFont.truetype(str(fontpath), 40)
        for i in range(14):
            image = Image.new('RGB', (850, 125), 'white')
            text = 'We must leave now!' if i < 7 else 'Follow me, quickly!'
            ImageDraw.Draw(image).text((20, 30), text, fill='black', font=font)
            image.save(folder/f'{i:03d}.png')
        video = root/'original-test.mp4'
        subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',
                        '-framerate','6','-i',str(folder/'%03d.png'),'-c:v','mpeg4',
                        '-pix_fmt','yuv420p',str(video)],timeout=15,check=True)
        return video

    def test_video_replay_uses_same_1600ms_deadline_as_live_playback(self):
        # A slow model could pass a looser rehearsal while real PS5 dialogue
        # expires sooner. Keep the actual production engine budget identical.
        self.assertEqual(DEFAULT_MAX_AGE_MS, 1600)
        chosen=[]
        def intercept_engine(*args, **kwargs):
            chosen.append(kwargs['max_age_ms'])
            return CaptionEngine(*args, **kwargs)
        with tempfile.TemporaryDirectory() as td:
            source = self.make_original_video(Path(td))
            with patch('crps.real_video_acceptance.CaptionEngine', side_effect=intercept_engine):
                proof = rehearse(source, CaptureRegion(0,0,850,125), AppSettings(),
                                 fps=6, max_seconds=12, translator=_TestOnlyTranslator())
        self.assertEqual(chosen, [DEFAULT_MAX_AGE_MS])
        self.assertEqual(proof.live_caption_deadline_ms, DEFAULT_MAX_AGE_MS)
        self.assertEqual(proof.status, 'test_adapter_only')

    def test_real_ffmpeg_and_tesseract_are_not_misreported_as_neural(self):
        with tempfile.TemporaryDirectory() as td:
            source = self.make_original_video(Path(td))
            proof = rehearse(source, CaptureRegion(0,0,850,125), AppSettings(),
                             fps=6, max_seconds=12, translator=_TestOnlyTranslator())
            self.assertEqual(proof.status, 'test_adapter_only')
            self.assertFalse(proof.actual_model_adapter)
            self.assertTrue(proof.replay_completed)
            self.assertGreater(proof.capture_frames, 0)
            self.assertGreater(proof.replay_accepted_lines, 0)
            self.assertGreater(proof.translated_show_events, 0)
            self.assertFalse(proof.tv_acks)
            self.assertNotIn('We must leave',json.dumps(proof.as_dict()))
            self.assertNotIn('Çevrilen test',json.dumps(proof.as_dict()))

    def test_local_video_can_reach_paired_tv_over_real_http(self):
        with tempfile.TemporaryDirectory() as td:
            source = self.make_original_video(Path(td))
            settings = AppSettings(port=0)
            announced = threading.Event()
            connection = {}
            completed = {}
            def progress(line):
                match = re.search(r"PIN: ([0-9]{6}), yerel bağlantı portu ([0-9]+)", line)
                if match:
                    connection['pin'],connection['port'] = match.group(1),int(match.group(2))
                    announced.set()
            def player():
                completed['report'] = rehearse(source, CaptureRegion(0,0,850,125), settings,
                                              fps=6, max_seconds=12, serve_tv=True,
                                              translator=_TestOnlyTranslator(), progress=progress)
            thread=threading.Thread(target=player,daemon=True)
            thread.start()
            self.assertTrue(announced.wait(3),'LAN pairing never started')
            url=f"http://127.0.0.1:{connection['port']}"
            def request(path, token='', payload=None):
                data=json.dumps(payload).encode('utf8') if payload is not None else None
                req=Request(url+path,data=data,headers={'X-CRPS-Token':token,
                              'Content-Type':'application/json'})
                with urlopen(req,timeout=3) as result: return json.loads(result.read())
            token=request('/api/v1/pair',payload={'pin':connection['pin']})['token']
            event=None
            end=time.monotonic()+6
            while time.monotonic()<end:
                doc=request('/api/v1/events?after=0',token)
                item=doc.get('event',{})
                if item.get('kind')=='show':
                    event=item
                    break
                time.sleep(.025)
            self.assertIsNotNone(event,'Real network did not deliver caption')
            self.assertEqual(event['text'],'Çevrilen test cümlesi!')
            ack=request('/api/v1/ack',token,{'session':event['session'],'seq':event['seq']})
            self.assertTrue(ack['accepted'])
            thread.join(12)
            self.assertFalse(thread.is_alive())
            report=completed['report']
            self.assertEqual(report.status,'test_adapter_only')
            self.assertTrue(report.tv_acks >= 1)
            self.assertFalse(report.actual_model_adapter)

    def test_unavailable_translator_never_returns_success(self):
        with tempfile.TemporaryDirectory() as td:
            source = self.make_original_video(Path(td))
            proof = rehearse(source, CaptureRegion(0,0,850,125), AppSettings(),
                             fps=6, max_seconds=12, translator=_FailingTranslator())
            self.assertEqual(proof.status, 'test_adapter_only')
            self.assertEqual(proof.translated_show_events, 0)
            self.assertGreater(proof.history_statuses.get('unavailable',0),0)

    def test_real_entrypoint_blocks_memory_only_before_video_open(self):
        with tempfile.TemporaryDirectory() as td:
            video = Path(td)/'video.mp4'
            video.write_bytes(b'bad video: must not be opened')
            with self.assertRaisesRegex(RuntimeError, 'memory mode is not neural'):
                rehearse(video,CaptureRegion(0,0,850,125),AppSettings(backend='memory'))

    def test_real_entrypoint_blocks_missing_model_instead_of_fake_fallback(self):
        with tempfile.TemporaryDirectory() as td:
            video = Path(td)/'video.mp4'
            video.write_bytes(b'bad video: must not be opened')
            with self.assertRaises(Exception):
                rehearse(video,CaptureRegion(0,0,850,125),
                         AppSettings(backend='ctranslate2',model_dir=str(Path(td)/'missing')))

    def test_cli_blocks_without_saving_false_json(self):
        with tempfile.TemporaryDirectory() as td:
            video = Path(td)/'not-a-video.mp4'
            video.write_bytes(b'bad video')
            out = Path(td)/'result.json'
            script = Path(__file__).resolve().parents[1]/'real_video_acceptance.py'
            run = subprocess.run([sys.executable,str(script),str(video),'--left','0',
                   '--top','0','--width','500','--height','100','--report',str(out)],
                   capture_output=True,text=True,timeout=10)
            self.assertEqual(run.returncode,2)
            self.assertIn('BLOCKED',run.stderr)
            self.assertFalse(out.exists())

if __name__=='__main__': unittest.main()
