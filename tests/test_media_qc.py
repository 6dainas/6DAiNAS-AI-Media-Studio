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

    def test_embedded_captions_match_reviewed_srt(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            wav,img=p/"a.wav",p/"v.png"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=duration=2",str(wav)],check=True)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=320x240","-frames:v","1",str(img)],check=True)
            def srt(name,first,second="Welcome\nto the studio",end="00:00:01,900"):
                f=p/name
                f.write_text(f"1\n00:00:00,000 --> 00:00:00,900\n{first}\n\n2\n00:00:01,000 --> {end}\n{second}\n",encoding="utf-8")
                return f
            good=srt("good.srt","வணக்கம், ஸ்ரீ")
            for fmt in ("9:16","16:9"):
                out=p/(fmt.replace(":","x")+".mp4")
                render(img,wav,out,fmt,good)
                r=inspect(out,wav,fmt,subtitles=good)
                self.assertTrue(r["pass"],r); self.assertTrue(r["captions_match_reviewed"])
            for other in (srt("text.srt","வணக்கம்"),srt("time.srt","வணக்கம், ஸ்ரீ",end="00:00:01,500")):
                self.assertEqual(inspect(out,wav,"16:9",subtitles=other)["errors"],["caption_mismatch"])
            # FFmpeg reads "<b>" as styling, so players would not show it as typed.
            markup=srt("markup.srt","Press <b> now"); out=p/"markup.mp4"
            render(img,wav,out,"9:16",markup)
            self.assertEqual(inspect(out,wav,"9:16",subtitles=markup)["errors"],["caption_mismatch"])
