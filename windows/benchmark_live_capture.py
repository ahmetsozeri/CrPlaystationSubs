"""Real FFmpeg->live capture scheduler->Tesseract->memory translation timing.

Builds *original* English clips from scratch. This probes the actual two-thread
OcrMonitor (unlike a synchronous video replay) under a 250 ms changing scene.
Translations come only from a pre-seeded SQLite fixture: NOT neural inference.
No PS5, Windows graphics, Android hardware, or other application's media used.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time
from PIL import Image, ImageDraw

from crps.capture import CaptureRegion, OcrMonitor
from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator
from crps.video_benchmark import decode_frames
from rapid_scene_benchmark import ORIGINAL_ENGLISH, _font, is_ordered_subsequence


class TimedVideoFrames:
    """Samples currently visible video picture, like a desktop capture source."""
    def __init__(self, frames, fps=8, clock=time.monotonic):
        if not frames: raise ValueError('No decoded video frames')
        self.frames = frames
        self.fps = fps
        self.clock = clock
        self.started = None
    def grab(self, region):
        if self.started is None:
            self.started = self.clock()
        index = min(len(self.frames)-1, max(0, int((self.clock()-self.started) * self.fps)))
        return self.frames[index].copy()


def audit(*, dialogue_ms=250, capture_fps=20, font=None):
    if dialogue_ms not in (250, 500) or not 6 <= capture_fps <= 20:
        raise ValueError('Supported 250/500ms cadence and 6..20 capture FPS')
    clip_fps = 8
    repeats = dialogue_ms * clip_fps // 1000
    with tempfile.TemporaryDirectory(prefix='crps-live-capture-') as td:
        root=Path(td)
        folder=root/'frames';folder.mkdir()
        font = font or _font()
        for number,line in enumerate(ORIGINAL_ENGLISH):
            image=Image.new('RGB',(960,540),(25,30,45))
            ImageDraw.Draw(image).text((100,454),line,font=font,
                                       fill='white',stroke_width=2,stroke_fill='black')
            for copy in range(repeats):
                image.save(folder/f'{number*repeats+copy:04d}.png')
        movie=root/'test.mp4'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',
                        '-framerate',str(clip_fps),'-i',str(folder/'%04d.png'),
                        '-c:v','mpeg4','-q:v','2',str(movie)],
                       check=True,timeout=20)
        region=CaptureRegion(40,426,880,110)
        frames=list(decode_frames(movie,region,clip_fps))
        assert len(frames)==len(ORIGINAL_ENGLISH)*repeats
        memory=TranslationMemory(root/'local.sqlite3')
        for number,line in enumerate(ORIGINAL_ENGLISH):
            memory.add(line,f'Türkçe cümle {number}')
        bus=EventBus(); events=[];bus.subscribe(events.append)
        engine=CaptionEngine(MemoryTranslator(memory),memory,bus.send,max_age_ms=1600)
        bus.reset_session(engine.session)
        source=TimedVideoFrames(frames,fps=clip_fps)
        monitor=OcrMonitor(region,engine.on_text,engine.on_blank,
                           fps=capture_fps,source=source,max_frame_age_s=.7)
        try:
            monitor.start()
            time.sleep(dialogue_ms*len(ORIGINAL_ENGLISH)/1000.0+.65)
        finally:
            monitor.stop()
            engine.close()
        shown=[int(e.text.split()[-1]) for e in events if e.kind=='show'
               and e.text.startswith('Türkçe cümle ')]
        report={'scenario':'original_ffmpeg_video_timed_capture_real_tesseract_sqlite_memory',
                'dialogue_ms':dialogue_ms,'capture_fps':capture_fps,
                'expected':len(ORIGINAL_ENGLISH),'recognized':len(shown),
                'coverage':round(len(shown)/len(ORIGINAL_ENGLISH),3),
                'correct_order':is_ordered_subsequence(shown,list(range(len(ORIGINAL_ENGLISH)))),
                'shown_indices':shown,
                'ocr_stats':monitor.stats().__dict__,
                'neural_translation':False,'real_ps5':False,'real_tv':False}
        return report


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dialogue-ms',type=int,default=250,choices=[250,500])
    p.add_argument('--capture-fps',type=int,default=20,choices=[6,10,12,15,20])
    args=p.parse_args(argv)
    try: result=audit(dialogue_ms=args.dialogue_ms,capture_fps=args.capture_fps)
    except Exception as exc:
        print(json.dumps({'status':'benchmark_blocked','error':str(exc)[:160]},ensure_ascii=False))
        return 2
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0 if result['coverage']==1 and result['correct_order'] else 1
if __name__=='__main__':raise SystemExit(main())
