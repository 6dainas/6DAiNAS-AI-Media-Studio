import tempfile, subprocess, unittest
from pathlib import Path
from studio import render, probe

class MediaTest(unittest.TestCase):
    def test_render_formats_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            wav, clip, srt=p/'audio.wav', p/'clip.mp4', p/'captions.srt'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','sine=frequency=440:duration=0.6',str(wav)],check=True)
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=blue:s=320x240:d=0.3','-c:v','libx264','-pix_fmt','yuv420p',str(clip)],check=True)
            srt.write_text('1\n00:00:00,000 --> 00:00:00,500\nTest caption\n',encoding='utf-8')
            for fmt,wh in [('9:16',(1080,1920)),('16:9',(1920,1080)),('1:1',(1080,1080))]:
                out=p/(fmt.replace(':','x')+'.mp4')
                render(clip,wav,out,fmt,srt)
                m=probe(str(out)); v=next(s for s in m['streams'] if s['codec_type']=='video')
                self.assertEqual((v['width'],v['height']),wh)
                self.assertTrue(any(s['codec_type']=='audio' for s in m['streams']))
                self.assertTrue(any(s['codec_type']=='subtitle' for s in m['streams']))
                self.assertAlmostEqual(float(m['format']['duration']),0.6,delta=0.1)
                with self.assertRaises(FileExistsError): render(clip,wav,out,fmt)
