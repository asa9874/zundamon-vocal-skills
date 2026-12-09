# Getting started with vocal mixing

[한국어](README.md) · [Project home](../README.md) · [Mixing demos](../mixing-demos/README.en.md) · [Codex skill](SKILL.md)

The mixer levels a dry vocal, controls sibilance and adds reverb and delay that suit the melody. An optional score tells the mixer how long and dense the notes are. You can also render a comparison with the vocal and backing on the same timeline.

## Make your first mix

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
- Align `lead-clean.wav`, `reverb.wav` and `delay.wav` at the same start point to adjust them separately in a DAW.
- The finished vocal is `vocal-mixed.wav`. With `--backing`, the render also includes `song-mix.wav`.

[Outputs and checks](references/mix-decisions.md#outputs-and-checks) · [Mixing research and verification](references/research.md)
