"""Machine-readable technical QC for the baseline MP4 exports."""
import argparse
import json
import math
from studio import FORMATS, existing, probe, duration

def inspect(video, narration, fmt, require_subtitles=False):
    meta=probe(existing(video))
    streams=meta.get("streams",[])
    v=next((s for s in streams if s.get("codec_type")=="video"),{})
    a=next((s for s in streams if s.get("codec_type")=="audio"),{})
    subs=[s.get("codec_name") for s in streams if s.get("codec_type")=="subtitle"]
    d=float(meta.get("format",{}).get("duration",0))
    expected=duration(existing(narration))
    errors=[]
    if (v.get("width"),v.get("height"))!=FORMATS[fmt]: errors.append("dimensions")
    if v.get("codec_name")!="h264" or v.get("pix_fmt")!="yuv420p": errors.append("video_codec_or_pixel_format")
    if a.get("codec_name")!="aac": errors.append("audio_codec")
    if not math.isfinite(d) or abs(d-expected)>0.15: errors.append("duration")
    if require_subtitles and "mov_text" not in subs: errors.append("subtitle_track")
    if "mp4" not in meta.get("format",{}).get("format_name","").split(","): errors.append("container")
    return {"pass":not errors,"errors":errors,"format":fmt,"dimensions":[v.get("width"),v.get("height")],
            "video_codec":v.get("codec_name"),"audio_codec":a.get("codec_name"),
            "duration_seconds":d,"narration_seconds":expected,"subtitle_codecs":subs,"human_review_required":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video",required=True); p.add_argument("--narration",required=True)
    p.add_argument("--format",choices=FORMATS,required=True)
    p.add_argument("--require-subtitles",action="store_true")
    a=p.parse_args()
    r=inspect(a.video,a.narration,a.format,a.require_subtitles)
    print(json.dumps(r,indent=2))
    return 0 if r["pass"] else 1

if __name__=="__main__": raise SystemExit(main())
