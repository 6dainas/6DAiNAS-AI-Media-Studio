"""Trusted-local media proof of concept; no model inference in this module."""
import argparse
import json
import math
from pathlib import Path
import subprocess

def existing(value):
    p = Path(value).expanduser().resolve(strict=True)
    if not p.is_file():
        raise ValueError(f"Not a file: {p}")
    return str(p)

def destination(value, suffix):
    p = Path(value).expanduser().resolve()
    if p.suffix.lower() != suffix:
        raise ValueError(f"Output must end in {suffix}")
    if p.exists():
        raise FileExistsError(f"Refusing to overwrite {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return str(p)

def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path
    ], text=True))

def duration(path):
    meta = probe(path)
    if not any(s.get("codec_type") == "audio" for s in meta.get("streams", [])):
        raise ValueError("Narration requires an audio stream")
    d = float(meta["format"]["duration"])
    if not math.isfinite(d) or d <= 0:
        raise ValueError("Invalid audio duration")
    return d

def execute(args, output):
    import tempfile
    import os
    fd, tmp = tempfile.mkstemp(prefix=".studio-", suffix=Path(output).suffix, dir=Path(output).parent)
    os.close(fd)
    try:
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, tmp], check=True)
        os.link(tmp, output)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return output

FORMATS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
STILL = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

def render(visual, audio, output, fmt="9:16", subtitles=None):
    visual, audio = existing(visual), existing(audio)
    output = destination(output, ".mp4")
    d = duration(audio)
    w, h = FORMATS[fmt]
    cmd = (["-loop", "1", "-framerate", "30"] if Path(visual).suffix.lower() in STILL else ["-stream_loop", "-1"])
    cmd += ["-i", visual, "-i", audio]
    if subtitles:
        cmd += ["-i", existing(subtitles)]
    cmd += ["-map", "0:v:0", "-map", "1:a:0"]
    if subtitles:
        cmd += ["-map", "2:s:0", "-c:s", "mov_text"]
    cmd += ["-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30", "-t", f"{d:.6f}", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    return execute(cmd, output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("render")
    for arg in ("visual", "audio", "output"):
        r.add_argument("--" + arg, required=True)
    r.add_argument("--format", choices=FORMATS, default="9:16")
    r.add_argument("--subtitles")
    a = parser.parse_args()
    try:
        print(render(a.visual, a.audio, a.output, a.format, a.subtitles))
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
