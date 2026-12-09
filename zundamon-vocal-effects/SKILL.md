---
name: zundamon-vocal-effects
description: Design creative FX for VOICEVOX Zundamon singing or dialogue. Use for character voice transformations, video scene effects such as walkie-talkie or behind-door sound, playful glitch and freeze edits, vocal inserts and ambience, or level-matched effect demos.
---

# Zundamon vocal effects

Start with an isolated vocal or a time-aligned dialogue WAV. Use the [effect catalog](README.md) to choose a desired character, environment or comic timing. Read [Effect controls and timeline](references/effects.md) for the command and chain behavior.

```powershell
python scripts/vocal_fx.py vocal.wav --fx "radio" --fx "ping-pong:mix=.55" --region 2.4:5.8 --score score.json --out vocal-fx --compare
```

Use the BPM from the score or pass `--bpm` for timed effects. Put voice transformation and coloration before time effects unless the requested sound calls for distorting the echoes. Use `--region START:END` for a word, phrase or transition. Use the dry reference in the same output folder to judge the change at matched loudness. If a chain loses intelligibility, lower the earliest destructive stage's `mix` and compare at the same level.

The renderer uses audio I/O and DSP helpers from the sibling `zundamon-vocal-mixing` skill. Keep both skills next to each other when moving them. Run `--list` for the 29 effect names and defaults. Credit `VOICEVOX:ずんだもん` with Zundamon outputs.

Read [Research and verification](references/research.md) when explaining the algorithms, evaluating a comparison, or adapting a preset.
