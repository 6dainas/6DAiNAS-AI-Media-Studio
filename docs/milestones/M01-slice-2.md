# M01 slice 2 — SRT validation

subtitle_qc.py validates strictly numbered UTF-8 SRT cues, timestamp syntax, nonoverlap, positive durations and bounds against narration. It accepts Tamil text and Windows line endings. Run python subtitle_qc.py --subtitles REVIEWED.srt --audio NARRATION.wav.

This does not validate words, font rendering, exact alignment, accessibility or approval. Voice Studio supplies draft SRT/VTT; correct and approve SRT privately before passing to the parent pipeline. Baseline render uses selectable subtitles, not burned-in social captions. No automatic publishing.
