---
name: zundamon-vocal-tuning
description: Tune VOICEVOX Zundamon Japanese singing from a monophonic melody, kana-aligned lyrics and a requested mood. Use for Zundamon singing synthesis, dry tuned vocals, and same-score original-versus-tuned comparisons.
---

# Zundamon vocal tuning

[Setup and example commands](README.md)

Use the installed VOICEVOX Engine on loopback. Zundamon is the output voice. The engine may use another singer's guide model to predict frame data.

1. Read [Score and Japanese reading](references/score.md) to align the original notes and kana. Keep the original score and lyric alongside the aligned input.
2. Match the requested feel and musical context using [Performance profiles](references/profiles.md). Preserve selected notes with `preserve: true` or reduce `--strength`. For contrasting sections, render each requested phrase with its own profile and retain its original timeline when assembling the track.
3. Run the renderer with the selected profile. It discovers the installed engine's frame rate and Zundamon style. The Original and Tuned variants share a score, guide model and output decoder.

   ```powershell
   python scripts/render.py --out output --profile "Anime Pop" --mp3 render my-score.json
   ```

   If the editor is closed, pass the installed engine path as `--engine-exe` and supply a free loopback port with `--engine`. The renderer stops the process it starts.

   For a request for stronger, singer-like phrasing, add `--humanize`. It renders a third take with more connected vowel entries, one focal note per phrase, late vibrato, and small shifts of internal note boundaries. The source score, lyrics, total duration and rest positions remain available in the original timeline. Use a separate output folder for comparisons.

4. Inspect `analysis.json` and compare the audio at matched level. Read [Verification and interpretation](references/verification.md) when deciding whether an edit helped or checking an outlying note. Deliver the chosen dry WAV, requested format, source score and recorded changes. Credit `VOICEVOX:ずんだもん` when sharing rendered vocals.
