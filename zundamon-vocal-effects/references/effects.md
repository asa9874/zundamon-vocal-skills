# Effect selection and controls

[FX guide and catalog](../README.md) · [Research and verification](research.md)

## Choose the sound

Use the [29-effect catalog](../README.md) for feel, suggested uses and parameter names. The starting values are intentionally conspicuous. Every stage accepts `mix=0..1`. Each stage's dry path is its own input. Use a smaller ratio for a more restrained effect in a song.

- Time parameter names ending in `_ms` are milliseconds. `hold` and `decay` are seconds. A `beats` value of .75 is a dotted eighth, and .25 is one sixteenth. Tempo-based entries should line up with the intended grid.
- `semitones` controls the target pitch or envelope displacement. `giant` and `chipmunk` can use `formant=preserved` to retain more source resonance. `vocoder:root` is a fixed MIDI note.
- For dialogue masking, select the whole syllable plus any breath or transition that should be hidden. Use `censor:kind=beep,mix=1` or `censor:kind=mute,mix=1`. Full mix replaces the selected speech waveform and fades the audio just outside its boundary. Replay the finished clip with any other audio tracks when verifying a production edit.
- When editing to picture, keep the source start offset from `analysis.json` with the WAV. A reverse pre-tail can extend before the selected input and a freeze or other tail can extend after it.

## Run the renderer

Run from the skill folder. Use a local Python 3.11+ environment with the sibling mixer's NumPy and SciPy dependencies and FFmpeg on PATH. Pitch, formant and octave processing require the `rubberband` filter. MP3 export requires `libmp3lame`.

```powershell
python scripts/vocal_fx.py --list
python scripts/vocal_fx.py vocal.wav --fx "giant:semitones=-7,formant=preserved" --out character --compare
python scripts/vocal_fx.py vocal.wav --fx "vocoder:root=48,mix=.94" --fx "hall:mix=.26" --out robot --compare
python scripts/vocal_fx.py vocal.wav --bpm 124 --region 3.4:4.1 --fx "reverse:mix=.78" --out transition --compare
python scripts/vocal_fx.py voice.wav --region 2.3:3.1 --fx "censor:kind=beep" --out bleep
```

## Timeline and outputs

- Effects run left to right in the order requested. A score supplies tempo unless `--bpm` takes precedence. With neither, timed effects use 120 BPM and the report records that fallback.
- A region applies the chain to that feed only. Delay can extend past the region and reverse reverb can precede it. Outside those tails and the short boundary fades of a full replacement, the original waveform is preserved before overall gain.
- `effect.wav` and `dry-reference.wav` use a shared timeline at 48 kHz, 24-bit stereo. `analysis.json` records any lead-in, extended tail, effect settings, LUFS and true peak. To retain original project alignment when a reverse swell precedes time zero, use the reported source start offset when placing the WAV.
- `compare.mp3` plays dry and then processed. It uses constant gain and shared peak headroom so the effect doesn't win by loudness alone.
- For full-length demos from the same vocal, use `scripts/render_demo.py` with `--out` and an optional `--score` or `--bpm`. Pass a short spoken file with `--dialogue` to use it in the video preview. The gallery contains individual WAV and MP3 takes and chaptered short and full montages.
