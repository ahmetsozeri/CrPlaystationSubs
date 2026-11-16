"""Real FFmpeg/Tesseract replay (synthetic clip) and end-to-end transport."""
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

from crps.capture import CaptureRegion
from crps.video_replay import VideoReplayMonitor
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.lan import EventBus
from crps.translation import PrioritizedTranslator


class TestReplay(unittest.TestCase):
    def test_real_video_replay_subtitles_reach_engine(self):
        try:
            from PIL import Image, ImageDraw, ImageFont
            import pytesseract
        except ImportError as exc:
            self.skipTest(str(exc))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = root / 'frames'
            raw.mkdir()
            phrases = ['We must go!', 'Wait for me!', 'Look behind you!']
            font_path = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
            if not Path(font_path).is_file(): self.skipTest('Test font unavailable')
            font = ImageFont.truetype(font_path, 46)
            # 3 captions, 1.25 seconds each, six frames per second.
            for i in range(24):
                frame = Image.new('RGB', (850, 120), 'white')
                ImageDraw.Draw(frame).text((24, 23), phrases[min(i//8, 2)], font=font, fill='black')
                frame.save(raw / f'{i:03d}.png')
            video = root / 'demo.mp4'
            try:
                subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',
                                '-framerate','6','-i',str(raw/'%03d.png'),
                                '-c:v','mpeg4','-pix_fmt','yuv420p',str(video)],
                               check=True, timeout=15)
            except (FileNotFoundError, subprocess.CalledProcessError) as exc:
                self.skipTest(str(exc))
            mem = TranslationMemory(root / 'memory.db')
            mem.import_pack(zip(phrases, ['Gitmeliyiz!', 'Beni bekle!', 'Arkana bak!']),
                            'demo', 'generated.csv')
            bus = EventBus()
            engine = CaptionEngine(PrioritizedTranslator(mem, None), mem, bus.send,
                                   max_age_ms=1800, game='demo')
            events = []
            bus.subscribe(lambda event: events.append(event))
            runner = VideoReplayMonitor(video, CaptureRegion(0,0,850,120),
                                       engine.on_text, engine.on_blank, fps=6)
            try:
                runner.start()
                runner._thread.join(timeout=15)
                self.assertFalse(runner._thread.is_alive(), 'Video replay did not finish')
                self.assertTrue(runner.stats.completed)
                self.assertEqual(runner.stats.accepted_lines, 3)
                rendered = [e.text for e in events if e.kind=='show']
                self.assertTrue(rendered, 'No Turkish caption reached EventBus')
                self.assertTrue(any('!' in x for x in rendered))
                self.assertEqual(engine.stats().unavailable, 0)
            finally:
                runner.stop()
                engine.close()

    def test_early_stop_and_stale_replay_frames(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'video.mp4'
            file.write_bytes(b'synthetic placeholder - decoder injected')
            class Ocr:
                def read(self, frame): return ('Wait for me!', .99)
            def decoder(file, region, fps):
                for index in range(20):
                    yield index
            seen=[]
            runner=VideoReplayMonitor(file, CaptureRegion(0,0,100,50),
                                      lambda txt, stamp: seen.append(txt),
                                      lambda: None, fps=15, ocr=Ocr(), decoder=decoder)
            runner.start()
            time.sleep(.15)
            runner.stop()
            self.assertFalse(runner._thread.is_alive())
            self.assertFalse(runner.stats.completed)
            self.assertLess(runner.stats.observed_frames, 20)

if __name__ == '__main__': unittest.main()
