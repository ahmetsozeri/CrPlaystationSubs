import unittest
import os
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch
from crps.capture import CaptureRegion, OcrMonitor
from crps.video_devices import RawRgbStream, FFmpegDirectShowSource, list_directshow_video_devices


class WindowsVideoSourceTests(unittest.TestCase):
    def test_source_requires_windows(self):
        src=FFmpegDirectShowSource('Virtual Cam',platform='posix')
        with self.assertRaises(RuntimeError): src.grab(CaptureRegion(0,0,120,70))
        src.close()

    def test_ffmpeg_arguments_do_not_use_shell(self):
        source=FFmpegDirectShowSource('Local Virtual Camera',fps=6,platform='nt')
        command=source.command(CaptureRegion(20,400,960,125))
        self.assertEqual(command[command.index('-i')+1],'video=Local Virtual Camera')
        self.assertEqual(command[command.index('-vf')+1], 'crop=960:125:20:400:exact=1,fps=6')
        self.assertNotIn('shell',command)

    def test_reject_invalid_device_name(self):
        with self.assertRaises(ValueError): FFmpegDirectShowSource('')
        with self.assertRaises(ValueError): FFmpegDirectShowSource('x\0bad')

    def test_local_ffmpeg_stream_reads_real_pixels(self):
        if not shutil.which('ffmpeg'): self.skipTest('FFmpeg unavailable')
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi',
             '-i','color=red:size=160x90:rate=5','-pix_fmt','rgb24',
             '-f','rawvideo','pipe:1']
        reader=RawRgbStream(cmd,160,90)
        try:
            image=reader.read()
            self.assertEqual(image.size,(160,90))
            red, green, blue=image.getpixel((20,20))
            self.assertGreater(red,230)
            self.assertLess(green,20)
            self.assertLess(blue,20)
        finally:
            reader.close()

    def test_closed_video_pipe_rejected(self):
        if not shutil.which('ffmpeg'): self.skipTest('FFmpeg unavailable')
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi',
             '-i','color=blue:size=32x32:rate=5','-pix_fmt','rgb24',
             '-f','rawvideo','pipe:1']
        r=RawRgbStream(cmd,32,32)
        r.close()
        with self.assertRaises(RuntimeError):r.read()

    def test_windows_device_list_parser(self):
        result=subprocess.CompletedProcess([],1,'',
            '[dshow @ ab] DirectShow video devices (some may be both video and audio devices)\n'
            '[dshow @ ab]  "Playstation Virtual Camera"\n'
            '[dshow @ ab]  "@device_pnp_123" (Alternative name)\n'
            '[dshow @ ab] DirectShow audio devices\n'
            '[dshow @ ab]  "Microphone"\n')
        with patch('crps.video_devices.subprocess.run', return_value=result):
            self.assertEqual(list_directshow_video_devices(platform='nt'),
                             ['Playstation Virtual Camera'])

    def test_monitor_stops_persistent_source(self):
        class FakeSource:
            closed=False
            def close(self):self.closed=True
        fake=FakeSource()
        monitor=OcrMonitor(CaptureRegion(0,0,200,70),lambda *a:None,lambda:None,
                           source=fake,ocr=object())
        monitor.stop()
        self.assertTrue(fake.closed)

if __name__=='__main__':unittest.main()
