---
name: zundamon-singing-effects
description: Arrange and render musical effects on VOICEVOX Zundamon singing. Use for chord-aware two- or three-part harmony, call and response, phrase-end delay throws, and ducked vocal plate reverb.
---

# Zundamon singing effects

Use the [singing guide](README.md) to choose a mode. Use `harmony` for a supporting voice, `three-part` for a section that needs two additional voices, and `response` when a separate sung answer fits in the rests. For time effects, use `delay-throw` for selected phrase endings and `plate` for sustained space.

Harmony needs actual chord changes and an aligned kana score. Keep the lead melody and constrain backing voices to its chord context. For response, write distinct kana and notes in the lead rests. For delay, select syllables with space for the repeats and check that the effect clears the next phrase.

Run from the repository root. The renderer uses the shared score and engine helpers to synthesize the lead and backing voices with local VOICEVOX. Use `--dry` for an existing aligned lead. Plate can use a WAV alone. Delay can use a WAV and `--bpm`.

```powershell
python zundamon-singing-effects/scripts/render_fx.py zundamon-singing-effects/assets/three-part.json --mode three-part --out singing-fx
```

Compare `original.mp3` and `effect.mp3` at matched loudness. Audition solo and with the arrangement. Use `analysis.json` and the stems to inspect voicings and adjust the balance. Credit Zundamon audio as `VOICEVOX:ずんだもん`. [Design and render checks](references/research.md)
