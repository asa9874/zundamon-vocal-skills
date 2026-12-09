# Verification and interpretation

[Tuning guide](../README.md) · [Score format](score.md)

## Which file to open

| Question | File or field |
| --- | --- |
| What did the installed engine predict? | `original.query.json` contains the teacher's F0, volume and timing. |
| Did an edit change the planned sounds? | Compare `phonemes` and synthesis settings. Tuned queries edit pitch and gain inside selected vowels and blend in bounded volume predictions where supported. |
| How do the renders measure? | `analysis.json` contains duration, near-clips, loudness matching, estimated central pitch, short-window variation, note IDs and peak control edits. |
| What moved with Humanize? | Compare `human-engine-score.json` with `engine-score.json`. `human-guide.query.json` is the engine prediction at the Human timing before pitch and dynamics edits. |

## What to listen for

Compare the same phrase at matched loudness. Listen to exposed consonants, held vowels and phrase joins for smearing, unintended slides, conspicuous fades and discontinuities. Try a smaller strength or protect individual notes if their delivery gets less clear.

The pitch estimator uses the score to resolve octave ties and may miss quiet or nonperiodic intervals. Pitch-control RMS measures Human edits against its own retimed guide and standard edits against the original guide. Keep those measurements alongside observations from listening.

## Troubleshooting

- **Voice missing.** Check that the installed library supports Zundamon Humming in `/singers`.
- **Engine unavailable.** Check `engine.log`, API version, loopback access and port.
- **Score rejected.** Use the engine's note error to correct the original reading or length.

The renderer can reuse complete queries and PCM files from the sibling `.voicevox-cache` directory.
