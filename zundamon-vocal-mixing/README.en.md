# Getting started with vocal mixing

[한국어](README.md) · [Project home](../README.md) · [Mixing demos](../mixing-demos/README.en.md) · [Codex skill](SKILL.md)

Analyze the vocal and instrumental together, then decide where to make room for the lead and where to change its color, density, distance or width. Existing doubles and harmonies can be routed independently. [Listen to the legacy and planned mixes](../mixing-demos/research/README.en.md)

## Analyze and render a mix plan

Install Python 3.11 or later and FFmpeg. Run these commands from the repository root.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-mixing/scripts/mix_vocal.py producer-study/renders/shared/studio.wav --score samples/shared/score.json --analyze-only --out mix-inspection
python zundamon-vocal-mixing/scripts/mix_vocal.py producer-study/renders/shared/studio.wav --score samples/shared/score.json --plan zundamon-vocal-mixing/references/example-mix.json --out planned-mix --compare
```

Pass an aligned instrumental as `--backing instrumental.wav` and an existing vocal layer as `--stem double_l=double-l.wav`. Use the lead as a sidechain key to clear selected backing frequencies. Automate level, tone, density, and spatial sends to serve the actual timing of the song. [Plan and parameters](references/mix-plan.md) · [Decisions](references/mix-decisions.md) · [Research](references/research.md)

## Make a quick mix with the existing profiles

Install Python 3.11 or later and FFmpeg, then run the example from the repository root. To include backing audio, pass an already aligned file with `--backing instrumental.wav`.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-mixing/scripts/mix_vocal.py producer-study/renders/shared/studio.wav --score samples/shared/score.json --mode auto --out my-mix --compare
```

| Sound | Mode |
| --- | --- |
| Select the room and delay from the score or waveform | `auto` |
| Clear, forward lead | `clean` |
| Soft, close vocal | `intimate` |
| Short ambience for fast syllables and pop hooks | `tight` |
| Wide reverb that opens behind sustained notes | `bloom` |

[Mix modes and input options](references/mix-decisions.md) · [Dry → Clean → Bloom MP3](../mixing-demos/dry-clean-bloom.mp3)

## Check the output

- Use `compare.mp3` to hear the dry and mixed vocal at matched loudness.
- The planned `vocal-bus.wav`, `reverb.wav` and `delay.wav` sum to `vocal-mixed.wav`. Profile renders use `lead-clean.wav` as the direct stem.
- The finished vocal is `vocal-mixed.wav`. With `--backing`, the render also includes `song-mix.wav`.

[Outputs and checks](references/mix-decisions.md#outputs-and-checks) · [Mixing research and verification](references/research.md)
