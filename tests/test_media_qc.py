import tempfile, subprocess, unittest
from pathlib import Path
from studio import render
from media_qc import inspect

class MediaQC(unittest.TestCase):
    def test_valid_and_invalid_expectations(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            wav,clip,out=p/"a.wav",p/"v.mp4",p/"out.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=duration=0.4",str(wav)],check=True)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=320x240:d=0.4","-c:v","libx264",str(clip)],check=True)
            render(clip,wav,out,"9:16")
            self.assertTrue(inspect(out,wav,"9:16")["pass"])
            self.assertIn("dimensions",inspect(out,wav,"1:1")["errors"])
            self.assertIn("subtitle_track",inspect(out,wav,"9:16",True)["errors"])
