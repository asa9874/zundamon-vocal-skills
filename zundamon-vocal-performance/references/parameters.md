# Performance plan and commands

The input score uses the repository's [mora-aligned format](../../zundamon-vocal-tuning/references/score.md), with optional `meter: [numerator, denominator]`. Note IDs are the zero-based positions in `notes`, including rests. Phrase endpoints refer to pitched note IDs and are inclusive. A plan is independent of the source score.

```json
{
  "pcenter": "vowel_on_grid",
  "notes": {
    "0": {"consonant_delta_frames": 1, "accent_db": 2, "reason": "Clear the pickup"},
    "4": {"release_ratio": 0.72, "reason": "Leave room after the short answer"}
  },
  "phrases": [
    {"first": "0", "last": "7", "offset_ms": 28, "entry_notes": 3,
     "gain_curve": [[0, -1], [0.65, 2], [1, -2]], "breath_ms": 120,
     "reason": "Enter gently, build to the answer, then clear the next pickup"}
  ]
}
```

| Controls | Interpretation |
| --- | --- |
| `pcenter` | `engine` keeps each existing vowel anchor. `vowel_on_grid` starts from the cumulative score anchor. |
| `offset_ms`, `offset_beats` | Signed note or phrase shifts. Positive is late. Sum both terms and quantize to engine frames. Phrase `entry_notes` defaults to 1 and reduces the entry shift across that many pitched notes. |
| `consonant_delta_frames` | Integer −2 through +2. Lengthens or shortens the first consonant with the vowel anchor held. |
| `release_ratio`, `gap_ms` | Fraction of the final vowel window at 0.60–1.00 and desired quiet space of 0–180 ms before the next sound. Both controls can shorten a release. |
| `breath_ms` | Desired phrase-end quiet space of 0–750 ms, with existing rests credited. The renderer shortens a vowel only within its release limits. |
| `accent_db`, `gain_curve` | Note emphasis and phrase-wide piecewise linear gain in dB. Curve positions run from 0 to 1 in increasing order. Individual gain values are limited to ±5 dB and combined edits to ±6 dB. |
| `reason`, `rationale` | Text describing the musical decision. These fields are retained with the plan. |

Milliseconds are limited to ±90 per control and beat offsets to ±0.25 quarter notes. The combined note and phrase displacement may be at most 95 ms. The editor keeps the engine's minimum usable lengths and leaves vulnerable morae intact when a change conflicts. Its report lists limited edits. The release is a volume taper followed by a zero-volume region inside the existing vowel. The query preserves phoneme IDs, sequence and total frame count.

```powershell
python -m pip install -r requirements.txt
python zundamon-vocal-performance/scripts/render_performance.py inspect score.json --out inspection
python zundamon-vocal-performance/scripts/render_performance.py render score.json --plan plan.json --out performance
```

Start VOICEVOX Editor first or pass the repository's standard `--engine` and `--engine-exe` options. FFmpeg with `libmp3lame` is required for MP3 output. The scripts write the engine and per-note measurements, baseline and processed MP3s and, when given `--backing`, two matched mixes. Align a backing file to the score's first notated beat at the score's `leading_seconds` timestamp.
