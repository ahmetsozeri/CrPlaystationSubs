"""True FFmpeg YUV420p odd-coordinate regression; no external game footage."""
import subprocess
from pathlib import Path
import tempfile
import unittest
from crps.capture import CaptureRegion
from crps.video_benchmark import decode_frames


class ExactCropTests(unittest.TestCase):
    def test_odd_origin_and_odd_size_return_exact_rgb_frame(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'original.mp4'
            # yuv420p is the usual PS5 recording subsampling format.
            subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',
                            '-f','lavfi','-i','testsrc=size=320x180:rate=8:duration=0.5',
                            '-pix_fmt','yuv420p','-c:v','mpeg4','-y',str(path)],
                           capture_output=True,timeout=20,check=True)
            region=CaptureRegion(9,11,101,55)
            frames=list(decode_frames(path,region,fps=8))
            self.assertEqual(len(frames),4)
            self.assertEqual([f.size for f in frames],[(101,55)]*4)

    def test_even_size_still_works(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'original.mp4'
            subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',
                            '-f','lavfi','-i','testsrc=size=320x180:rate=5:duration=0.4',
                            '-pix_fmt','yuv420p','-c:v','mpeg4','-y',str(path)],
                           capture_output=True,timeout=20,check=True)
            frames=list(decode_frames(path,CaptureRegion(8,10,100,60),fps=5))
            self.assertEqual(len(frames),2)
            self.assertEqual([f.size for f in frames],[(100,60)]*2)

if __name__=='__main__': unittest.main()
