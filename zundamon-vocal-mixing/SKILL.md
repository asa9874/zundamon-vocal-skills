---
name: zundamon-vocal-mixing
description: Mix VOICEVOX Zundamon singing against its arrangement. Diagnose masking, shape tone and density, balance existing vocal layers, automate space across phrases and sections, and export mix-ready stems and loudness-matched comparisons.
---

# Zundamon vocal mixing

[Setup and example commands](README.md)

Start from the approved vocal take. Ask for or use an aligned backing, existing double and harmony stems, the score, and section cues when available. Derive the treatment from the arrangement and the user's intent. Leave the melody, timing, and lyric delivery to vocal-performance and creation of additional voices to singing-effects. Print the lead, vocal bus and spatial returns separately.

1. Run `python scripts/mix_vocal.py vocal.wav --score score.json --backing instrumental.wav --analyze-only --out inspection`. Examine the time of phrase breaks, register, sibilance, and band balance. Listen in context where possible. Band-energy overlap alone cannot identify which sounds mask lyrics.
2. Mark actual section or phrase times and choose what should change there. Identify where to keep the lead close, where to hear the room, and which words need space around them. Use [Decision guide](references/mix-decisions.md) to pick the first treatment and [Research](references/research.md) to check the scope of production examples.
3. Write an ordered mix plan with a reason for each operation. Choose tonal corrections, density, stereo treatment for existing layers, and send moves only where they serve the intention. Use an aligned clean backing for a frequency-selective sidechain. Size the delay throw to the gap before the next lyric. See [Plan and controls](references/mix-plan.md).
4. Render `python scripts/mix_vocal.py vocal.wav --score score.json --backing instrumental.wav --plan decisions.json --out mix --compare`. Add `--stem NAME=PATH` per aligned layer. Omit score or backing when unavailable and supply `--bpm` for musical delays if there is no score. Use `--mode auto` without a plan for the existing quick treatment.
5. Review the matched comparison in the mix, at a lower playback level, and in mono. Check the sibilants, fast Japanese morae, sustained vowels, section transitions, and the next consonant after each echo. Compare a small number of audible alternatives. Report measured results and state which listening checks were performed.

Deliver the authored plan, `analysis.json`, the requested mix or stems, and the voice credit `VOICEVOX:ずんだもん`.
