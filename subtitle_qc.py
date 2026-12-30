"""Strict baseline SRT timing checks; editorial and glyph review remain mandatory."""
import argparse
import json
import math
from pathlib import Path
import re
from studio import duration, existing

TIMING=re.compile(r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})[ \t]+-->[ \t]+(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})")
def millis(values):
    h,m,s,ms=map(int,values)
    return ((h*60+m)*60+s)*1000+ms

def parse_srt(text,seconds):
    """Return (start_ms, end_ms, text) cues, or raise ValueError on the first invalid cue."""
    if not math.isfinite(seconds) or seconds<=0: raise ValueError("Invalid audio duration")
    normalized=text.lstrip("\ufeff").replace("\r\n","\n").replace("\r","\n").strip()
    if not normalized: raise ValueError("No captions")
    previous_end=0; count=0; cues=[]
    for block in re.split(r"\n[ \t]*\n",normalized):
        rows=block.split("\n"); count+=1
        if len(rows)<3 or rows[0].strip()!=str(count): raise ValueError(f"Invalid cue index {count}")
        match=TIMING.fullmatch(rows[1].strip())
        if not match: raise ValueError(f"Invalid timing in cue {count}")
        s,e=millis(match.groups()[:4]),millis(match.groups()[4:])
        if s<previous_end or e<=s or e>round(seconds*1000)+50:
            raise ValueError(f"Invalid, overlapping or out-of-range cue {count}")
        if not any(row.strip() for row in rows[2:]): raise ValueError(f"Empty cue {count}")
        previous_end=e
        cues.append((s,e,"\n".join(row.strip() for row in rows[2:])))
    return cues

def validate_srt(text,seconds):
    cues=parse_srt(text,seconds)
    return {"technical_pass":True,"cue_count":len(cues),"editorial_review_required":True,"last_end_ms":cues[-1][1]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--subtitles",required=True); p.add_argument("--audio",required=True)
    a=p.parse_args()
    r=validate_srt(Path(existing(a.subtitles)).read_text(encoding="utf-8"),duration(existing(a.audio)))
    print(json.dumps(r,indent=2))
if __name__=="__main__": main()
