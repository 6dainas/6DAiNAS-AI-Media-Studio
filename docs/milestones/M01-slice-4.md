# M01 slice 4 — real browser check and caption match QC

tests/browser.e2e.cjs opens web/index.html in real Chromium with 9:16 and 16:9 MP4s rendered by studio.py. It checks H.264 decoding and playback, Tamil and English cues becoming active at the right time, byte-identical SRT export, and that every input change withdraws the review tick. Run: npm ci && npx playwright install chromium && node tests/browser.e2e.cjs.

Fixed in this slice:

- A rejected SRT (over 1 MiB) left the earlier captions approved for export.
- An SRT that was not UTF-8 loaded with damaged characters and could be exported as reviewed. It is now refused.
- Opening the same SRT or video again after an edit did nothing.

media_qc.py --subtitles REVIEWED.srt now decodes the embedded track and fails with caption_mismatch when text or timing differs from the reviewed SRT. Markup such as `<b>` fails this check because FFmpeg turns it into styling.

Synthetic media only. Not covered: Firefox, Safari, phones, desktop media players, real narration, caption wording and owner approval. Issue #2 stays open for those.
