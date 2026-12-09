---
name: zundamon-dialogue-effects
description: Transform spoken VOICEVOX Zundamon dialogue for scenes such as anonymous interviews, helium or robot voices, scratchy school announcements, and interrupted phone calls. Use for dialogue WAVs, timed voice FX, censor beeps, and dry-versus-processed comparisons.
---

# Zundamon dialogue effects

Start with a dry, time-aligned dialogue WAV. If the input is a script, synthesize the Japanese dialogue with VOICEVOX first so the original and processed takes use the same read. Use the [dialogue catalog](../zundamon-vocal-effects/README.md#일반-대화) to choose a character transformation or special effect. The [shared controls](../zundamon-vocal-effects/references/effects.md) describe chaining and output alignment.

| Scene | Preset | Direction |
| --- | --- | --- |
| 익명 인터뷰 음성 모자이크 | `anonymous-voice` | Lower the voice for a dramatized broadcast interview or tip-off. Start at `semitones=-8,mix=1` and check word clarity. |
| 헬륨 목소리 | `helium` | Use for a balloon-gag reaction or a character surprised by their own high, thin voice. Pitch and resonance rise together, with the original speaking duration. |
| 학교 방송 스피커 | `school-speaker` | Use for a classroom or corridor announcement heard through a cheap, slightly overloaded speaker. Start at `drive=17`. Use `pa-speaker` when distant reflections are the main cue. |
| 로봇 목소리 | `robot-voice` | Use for robot dialogue or a machine response. A fixed-pitch synthetic carrier follows the words. Set `root` or reduce `mix` if consonants are lost. |
| 전화 통화 끊김 | `phone-dropouts` | Apply to the affected caller's lines when reception breaks up. Keep `mix=1` for brief audible gaps and tune `hz` and `dropout_ms`. For a steady telephone tone, use `radio`. |

For character transformations, preserve intelligible consonants and adjust `mix` against the dry take. For scene effects, set the region by words or shot timing. Apply `censor` at `mix=1` over the whole target and check playback across both boundaries. Keep stereo effects aligned to the original start and allow room for any tail.

Run from the repository root with the shared FX engine and mixing scripts in their existing sibling folders:

```powershell
python zundamon-vocal-effects/scripts/vocal_fx.py dialogue.wav --fx "walkie:static=.45" --out dialogue-fx --compare
```

Compare `dry-reference.wav` and `effect.wav` at their matched loudness. Keep `analysis.json` with the edit so a video editor can see the region and timing. Credit Zundamon audio as `VOICEVOX:ずんだもん`.
