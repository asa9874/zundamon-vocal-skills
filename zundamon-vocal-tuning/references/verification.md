# Verification and interpretation

`original.query.json` preserves the installed teacher's original pitch, volume and timing for the source score. The tuned queries apply pitch and gain in selected vowel interiors. Compare `phonemes` and synthesis settings first. Edited pitch is supplied to the engine's volume predictor when available, and its effect is bounded and blended in eligible vowel frames.

`analysis.json` records waveform duration, near-clips, level matching, estimated central pitch and short-window variation, along with note IDs and the largest control changes. The autocorrelation estimator uses the corresponding note to resolve octave ties among periodic candidates. It may miss quiet or nonperiodic intervals. A low cent error can coexist with a stiff performance. A change in note energy can clarify or obscure emphasis. Use the same phrase for comparisons.

In Human renders, compare `human-engine-score.json` with `engine-score.json` for the performed timing. `human-guide.query.json` contains the engine prediction on that timing before the new pitch and dynamics were applied. The Human variant's pitch-control RMS is measured from that guide, and the standard take's pitch-control RMS is measured from the original guide. These numbers measure the control edits. Use the recordings to judge how they sound.

Listen to exposed consonants, held vowels and phrase joins beside the Original when playback is available. Check for smearing, unintended slides, conspicuous fades, discontinuities and speaker identity. Try a smaller strength or mark selected notes for preservation if a gesture masks details. Report what came from waveform measurements and what came from listening.

For a voice missing from `/singers`, verify that the installed library supports Zundamon Humming. If the engine starts without the editor, check `engine.log`, API version, loopback access and port. For a rejected score, read the engine's note error and fix the original reading or length. The renderer can reuse complete queries and PCM files from the sibling `.voicevox-cache` directory.
