"""Real FFmpeg odd-size crop and bounded freshness of Windows video frames.

Original synthetic FFmpeg frames only, no PS5 capture or hardware claims.
"""
import subprocess
import shutil
import sys
import time
import unittest

from crps.capture import CaptureRegion
from crps.video_devices import FFmpegDirectShowSource, RawRgbStream


class DirectShowFrameFreshnessTests(unittest.TestCase):
    def test_directshow_command_preserves_odd_roi_coordinates(self):
        source = FFmpegDirectShowSource('Local-owned virtual camera', fps=12, platform='nt')
        args = source.command(CaptureRegion(9, 11, 101, 55))
        self.assertIn('crop=101:55:9:11:exact=1,fps=12', args)
        self.assertIn('video=Local-owned virtual camera', args)

    def test_true_yuv420_ffmpeg_odd_crop_reads_exact_rgb_frame(self):
        if not shutil.which('ffmpeg'):
            self.skipTest('FFmpeg is missing')
        command = ['ffmpeg','-hide_banner','-loglevel','error','-nostdin',
                   '-f','lavfi','-i','testsrc=size=320x180:rate=8:duration=0.75',
                   '-vf','format=yuv420p,crop=101:55:9:11:exact=1,fps=8',
                   '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
        stream = RawRgbStream(command, 101, 55, frame_timeout_s=3)
        try:
            image = stream.read()
            self.assertEqual(image.size,(101,55))
        finally:
            stream.close()

    def test_old_complete_frame_is_rejected_after_capture_stall(self):
        command = [sys.executable, '-u','-c',
                   'import sys,time; sys.stdout.buffer.write(bytes([1,2,3])*16); '
                   'sys.stdout.buffer.flush(); time.sleep(10)']
        stream = RawRgbStream(command, 4,4, frame_timeout_s=.28, max_frame_age_s=.12)
        try:
            # Under concurrent test workloads Windows/Python subprocess startup
            # can take >1s before the FIRST complete frame arrives. The
            # actual assertion concerns rejecting that frame once it is old,
            # not imposing an arbitrary 1s process-launch timing guarantee.
            deadline=time.monotonic()+3
            while stream._frames.qsize()!=1 and time.monotonic()<deadline:
                time.sleep(.005)
            self.assertEqual(stream._frames.qsize(),1)
            time.sleep(.15)
            started=time.monotonic()
            with self.assertRaisesRegex(RuntimeError,'timeout'):
                stream.read()
            self.assertLess(time.monotonic()-started,.8)
        finally:
            stream.close()

    def test_recent_complete_frame_is_delivered(self):
        command=[sys.executable,'-u','-c',
                 'import sys; sys.stdout.buffer.write(bytes([8,9,10])*16); '
                 'sys.stdout.buffer.flush()']
        stream=RawRgbStream(command,4,4,frame_timeout_s=2,max_frame_age_s=.5)
        try:
            self.assertEqual(stream.read().getpixel((0,0)),(8,9,10))
        finally:
            stream.close()

    def test_invalid_freshness_is_rejected(self):
        with self.assertRaises(ValueError):
            RawRgbStream(['ffmpeg'],4,4,max_frame_age_s=0)

if __name__=='__main__': unittest.main()
