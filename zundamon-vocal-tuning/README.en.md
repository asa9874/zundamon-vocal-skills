# Reproducing the earlier singing experiments

[한국어](README.md) · [Project home](../README.md) · [Singing experiment samples](../samples/README.en.md#earlier-singing-experiments)

The engine client and score parser from these experiments also support the singing effects and the Normal and Tsun Tsun demos.

## First render

Open VOICEVOX Editor and run the following commands from the repository root. The default engine address is `http://127.0.0.1:50021`. Install the Python dependencies to write WAVs. MP3 output also requires FFmpeg with `libmp3lame`.

```powershell
python -m pip install -r requirements.txt
python zundamon-vocal-tuning/scripts/render.py --out demo-vocal --profile "Anime Pop" --mp3 render samples/shared/score.json
```

Use `--engine` to select a different address. If the editor is closed, add `--engine-exe "C:\path\to\VOICEVOX\vv-engine\run.exe" --engine http://127.0.0.1:50132`. The script shuts down the engine it starts and reuses saved queries and audio from `.voicevox-cache`.

## Use your own score

| Task | Reference |
| --- | --- |
| Convert a melody or MIDI and lyrics to the input JSON | [Score format and Japanese morae](references/score.md) |
| Choose from 15 tuning styles | [Profiles and intensity](references/profiles.md) |
| Inspect the changes in the WAV and query | [Verification and troubleshooting](references/verification.md) |

Add `--humanize` to render a third take that changes sustained vowels and timing within phrases. Mark a note with `"preserve": true` to keep it as written. For backing audio or a music video, hand off the dry WAV with its leading silence, MIDI, lyrics and synthesis query.

## Rebuild and verify

```powershell
python zundamon-vocal-tuning/scripts/render.py --out samples batch
python zundamon-vocal-tuning/scripts/verify.py samples
python -m unittest discover -s tests -v
```

All 46 default and tuned WAVs from VOICEVOX Engine 0.26.2 were 6.997 seconds long with no PCM clipping. Active-section RMS matched to 0.001 dB. Across the 15 styles, the median absolute pitch error at note centers was 8.09 cents before tuning and 9.23 cents after. It fell in six styles. Naturalness and intelligibility require a listening assessment. [Research and verification report (Korean)](../docs/RESEARCH.ko.md)

[Expressive tuning comparisons](../humanized/README.en.md) · [Production case study](../producer-study/README.en.md)
