---
name: zundamon-vocal-mixing
description: Mix dry VOICEVOX Zundamon singing into a clear lead, close vocal, tight pop vocal, or spacious resonant vocal. Use after vocal tuning when asked to mix a Zundamon WAV, adapt vocal effects to its melody or instrumental, or export mix-ready lead and ambience stems.
---

# Zundamon vocal mixing

[Setup and example commands](README.md)

Start with the isolated dry vocal. Use the tuning score JSON and a time-aligned instrumental if available. Read [Mix decisions](references/mix-decisions.md) to select a sound from the brief. Use `auto` when the user wants the music to determine the style. Close variations may share a starting profile, but should use the actual melody and instrumental.

Run the renderer from this skill folder or use its absolute path:

```powershell
python scripts/mix_vocal.py vocal.wav --score vocal-score.json --mode auto --out mix --compare
```

Use `--backing instrumental.wav` for an aligned song mix. The dry lead stays centered, and reverb and delay are printed on independent stereo sends. Reuse the file's starting silence so all stems align at time zero. For the arrangement, place a more spacious chorus or tail on its intended section timeline and check the next entry before raising the effect level.

Read `analysis.json` and compare the WAVs or `compare.mp3` at their matched solo loudness. Check sibilants, quiet words, held vowels, the tail into the next phrase, and mono playback when listening is available. Use `lead-clean.wav` when the engineer wants their own sends and `vocal-mixed.wav` for the vocal with effects. Pitch, lyric delivery and note timing come from the input performance. Credit `VOICEVOX:ずんだもん` with the delivered vocals.

Read [Implementation and evidence](references/research.md) when changing the signal path, explaining the workflow, or confirming which claims the measurements support.
