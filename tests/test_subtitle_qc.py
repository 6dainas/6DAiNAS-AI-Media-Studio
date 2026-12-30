import unittest
from subtitle_qc import validate_srt

class SubtitleQC(unittest.TestCase):
    def test_tamil_and_windows_line_endings(self):
        result=validate_srt("1\r\n00:00:00,000 --> 00:00:00,900\r\nவணக்கம்\r\n\r\n2\r\n00:00:01,000 --> 00:00:01,500\r\nWelcome\r\n",2)
        self.assertEqual(result["cue_count"],2)
        self.assertTrue(result["editorial_review_required"])
    def test_invalid(self):
        for text in ("","1\n00:00:00,000 --> 00:00:03,000\nOut of range",
                     "1\n00:00:01,000 --> 00:00:00,500\nReverse",
                     "1\n00:00:00,000 --> 00:00:01,000\nFirst\n\n2\n00:00:00,500 --> 00:00:01,200\nOverlap",
                     "2\n00:00:00,000 --> 00:00:00,500\nWrong index"):
            with self.subTest(text=text),self.assertRaises(ValueError): validate_srt(text,2)
