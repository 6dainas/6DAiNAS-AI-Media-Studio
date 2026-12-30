# M01 media evaluation — 2026-12-30

Use a locally stored, owner-approved narration WAV and product visual. Run studio.py render --visual product.png --audio narration.wav --output promo-vertical.mp4 --format 9:16 --subtitles captions.srt. Repeat with --format 16:9 and distinct output. Validate via media_qc.py --video promo-vertical.mp4 --narration narration.wav --format 9:16 --require-subtitles --subtitles captions.srt.

With --subtitles, QC decodes the embedded track and fails with caption_mismatch unless every cue has the same text and timing as the reviewed SRT. Technical QC also verifies codec, dimensions, duration, container and presence of the selectable subtitle track. It cannot verify words, voice similarity, caption timing accuracy, decoded playback or brand suitability. Review the whole video in a media player. Check Tamil glyph rendering and caption timing manually. Automatic ASR and burned-in captions are not implemented.

No social posting, third-party upload or public deployment. All private media stays outside Git. M01 requires actual narration and owner review; synthetic tests are technical smoke evidence only.
