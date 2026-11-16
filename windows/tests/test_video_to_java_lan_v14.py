"""Original synthetic MP4 -> real FFmpeg/Tesseract -> SQLite -> Python LAN -> real Java HTTP.

This never exercises PS5 video, actual neural EN-TR inference or Android's
WindowManager. Java uses a small org.json *test substitute* only.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
import unittest

from PIL import Image, ImageDraw, ImageFont
from crps.capture import CaptureRegion
from crps.engine import CaptionEngine
from crps.lan import EventBus, LanServer
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator
from crps.video_replay import VideoReplayMonitor

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv'
TESTS = ROOT/'android-tv/tests/jvm'


class RealVideoToJavaWireTests(unittest.TestCase):
    @unittest.skipUnless(all(shutil.which(x) for x in ('ffmpeg', 'tesseract', 'javac', 'java')),
                         'FFmpeg/Tesseract/JDK are required')
    def test_video_ocr_sqlite_http_java_receipt_is_ordered(self):
        lines = ['Follow me now!', 'Where is the key?', 'Watch your back!',
                 'We have to leave!', 'Run to the shelter!', 'Stay together!']
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            frames=base/'frames'; frames.mkdir()
            face=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
            if not face.exists(): self.skipTest('Synthetic-video font fixture is unavailable')
            font=ImageFont.truetype(str(face),30)
            for i,line in enumerate(lines):
                image=Image.new('RGB',(960,540),(20,27,36))
                ImageDraw.Draw(image).text((105,454),line,font=font,fill='white',
                                           stroke_width=2,stroke_fill='black')
                for j in range(6): image.save(frames/f'{i*6+j:04d}.png')
            video=base/'synthetic.mp4'
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','8',
                            '-i',str(frames/'%04d.png'),'-c:v','mpeg4','-q:v','2',str(video)],
                           check=True,timeout=20)
            memory=TranslationMemory(base/'db.sqlite')
            for i,line in enumerate(lines): memory.add(line,f'Türkçe cümle {i}')
            bus=EventBus()
            engine=CaptionEngine(MemoryTranslator(memory),memory,bus.send,max_age_ms=1800)
            bus.reset_session(engine.session)
            server=LanServer(bus,host='127.0.0.1',port=0)
            server.start()
            monitor=VideoReplayMonitor(video,CaptureRegion(40,426,880,110),
                                       engine.on_text,engine.on_blank,fps=8)
            events=[]
            bus.subscribe(events.append)
            try:
                with tempfile.TemporaryDirectory() as classes:
                    subprocess.run(['javac','-encoding','UTF-8','-d',classes,
                                    str(JAVA/'ApiClient.java'),
                                    str(TESTS/'stubs/org/json/JSONObject.java'),
                                    str(TESTS/'VideoToTvWireProbe.java')],
                                   check=True,timeout=20,capture_output=True)
                    proc=subprocess.Popen(['java','-cp',classes,
                        'com.crplaystationsubs.tv.VideoToTvWireProbe',
                        str(server.address[1]),server.gate.open(),'4'],
                        stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
                    try:
                        ready=[]
                        thread=threading.Thread(target=lambda:ready.append(proc.stdout.readline()),daemon=True)
                        thread.start();thread.join(6)
                        self.assertFalse(thread.is_alive(),'Java pairing/ready timed out')
                        self.assertIn('TV_WIRE_READY',ready[0])
                        monitor.start()
                        monitor._thread.join(15)
                        self.assertFalse(monitor._thread.is_alive(),'Real OCR replay timed out')
                        stdout,stderr=proc.communicate(timeout=20)
                        self.assertEqual(proc.returncode,0,stderr+'\n'+stdout)
                        self.assertIn('VIDEO_OCR_TO_TV_JAVA: shown=',stdout)
                        self.assertGreaterEqual(bus.delivery_stats().acknowledged,4)
                        captions=[e.text for e in events if e.kind=='show']
                        self.assertEqual(captions,[f'Türkçe cümle {i}' for i in range(len(lines))])
                    finally:
                        if proc.poll() is None:
                            proc.kill();proc.communicate(timeout=5)
            finally:
                monitor.stop();engine.close();server.stop()

if __name__ == '__main__':unittest.main()
