"""Real FFmpeg + Tesseract + memory + HTTP integration using an original synthetic video.

This test deliberately does NOT claim actual Remote Play or a neural model.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request

from crps.capture import CaptureRegion
from crps.engine import CaptionEngine
from crps.history import BufferedHistory
from crps.lan import EventBus, LanServer, PairingGate
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator
from crps.video_replay import VideoReplayMonitor


class RealRecordedVideoPipelineTest(unittest.TestCase):
    def test_fast_ocr_to_network_events(self):
        if not shutil.which('ffmpeg') or not shutil.which('tesseract'):
            self.skipTest('FFmpeg and Tesseract required for real video integration')
        from PIL import Image, ImageFont, ImageDraw
        text = [("Keep moving now!", "Hemen ilerle!"),
                ("Follow the signal!", "Sinyali takip et!"),
                ("We have to leave!", "Gitmemiz gerekiyor!")]
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            frame_dir=root/'frames';frame_dir.mkdir()
            font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
            if not Path(font_path).is_file(): self.skipTest('Host test font not installed')
            font=ImageFont.truetype(font_path,30)
            for line, (en, _) in enumerate(text):
                image=Image.new('RGB',(960,540),(25,30,45))
                ImageDraw.Draw(image).text((185,455),en,font=font,fill='white',
                                           stroke_width=2,stroke_fill='black')
                for index in range(7):
                    image.save(frame_dir/f'{line*7+index:04d}.png')
            video=root/'scene.mp4'
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','6',
                            '-i',str(frame_dir/'%04d.png'),'-c:v','mpeg4','-q:v','2',
                            str(video)],capture_output=True,check=True,timeout=25)
            memory=TranslationMemory(root/'history.sqlite')
            for en,tr in text: memory.add(en,tr)
            bus=EventBus()
            events=[]
            bus.subscribe(events.append)
            gate=PairingGate()
            server=LanServer(bus,host='127.0.0.1',port=0,gate=gate)
            writer=BufferedHistory(memory)
            engine=CaptionEngine(MemoryTranslator(memory),memory,bus.send,history=writer)
            bus.reset_session(engine.session)
            server.start()
            try:
                pin=gate.open()
                post=json.dumps({'pin':pin}).encode()
                req=urllib.request.Request(f'http://127.0.0.1:{server.address[1]}/api/v1/pair',
                                           data=post,headers={'Content-Type':'application/json'})
                with urllib.request.urlopen(req,timeout=3) as response:
                    token=json.load(response)['token']
                monitor=VideoReplayMonitor(video,CaptureRegion(90,426,780,100),engine.on_text,
                                            engine.on_blank,fps=6)
                monitor.start()
                monitor._thread.join(timeout=11)
                self.assertFalse(monitor._thread.is_alive(),'Video replay failed to finish')
                self.assertTrue(monitor.stats.completed)
                shows=[e for e in events if e.kind=='show']
                # Actual Tesseract on real FFmpeg-decoded frames, no OCR stubs.
                self.assertGreaterEqual(len(shows),2)
                self.assertEqual([event.source_seq for event in shows],
                                 sorted(event.source_seq for event in shows))
                self.assertGreaterEqual(monitor.stats.reused_frames,3)
                self.assertGreaterEqual(monitor.stats.accepted_lines,2)
                req=urllib.request.Request(
                    f'http://127.0.0.1:{server.address[1]}/api/v1/events?after=0',
                    headers={'X-CRPS-Token':token})
                with urllib.request.urlopen(req,timeout=3) as response:
                    packet=json.load(response)
                self.assertEqual(packet['type'],'event')
                self.assertEqual(packet['event']['kind'],'clear')
                self.assertTrue(writer.flush(3))
            finally:
                engine.close()
                server.stop()

if __name__=='__main__': unittest.main()
