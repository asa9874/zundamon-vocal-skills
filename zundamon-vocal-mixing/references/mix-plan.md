# Mix plan and controls

[Working example](example-mix.json) · [JSON Schema](mix-plan.schema.json) · [Decisions](mix-decisions.md) · [Research](research.md)

## Timeline, routing and automation

A plan contains `version: 1`, an optional `description`, and an ordered `operations` list. Each operation has `type`, `target`, optional `params`, optional `automation`, and an optional `reason`. Use the reason to record the problem or musical cue. An empty operations list renders a level-matched reference. Run `python scripts/mix_plan.py` after changing the parameter definitions to regenerate the schema.

| Target | Behavior |
| --- | --- |
| `lead` | Centered isolated vocal. All sources start at the beginning of their supplied files. |
| `backing` | Optional stereo instrumental. Use `--backing` with a time-aligned file. |
| A supplied stem name | Existing aligned track such as `double_l` or `harmony`. Repeat `--stem NAME=PATH`. Mono support files become stereo on import and can be panned with the plan. |
| `vocal_bus` | Sum of the processed lead and existing supporting tracks as of the first bus operation. Place inserts on these inputs before the first bus operation. |
| `reverb_return`, `delay_return` | Created by the corresponding sends. A send taps the current vocal signal and adds to its return. To process all contributions to a return, place the return insert after its last send. |

Automation maps a parameter name to increasing `{"time_s": 3.4, "value": 0.19, "curve": "smooth"}` points. Seconds are measured from the file start, including leading silence. The destination point chooses linear or smooth interpolation. Before the first point and after the last point, the outer point value holds. The plan's static setting is used if the parameter has no lane. Include points before and after a cue, with ramps suited to the attack or phrase. For a delay throw, collapse the **send** after the phrase. The already-started repeats then decay naturally. For two delay subdivisions, use two sends with different send lanes.

| Operation | Controls and representative starting choices | What to listen for |
| --- | --- | --- |
| `gain` | `db` automates. Try ±0.5–2 dB across an entry or ending. | Preserve relative dynamics within a phrase. |
| `ride` | `strength` scales an active level correction. `range_db` caps it. Try strength 0.2–0.45 over 1.5–3 dB. | Quiet words should come forward without lifting empty gaps or flattening phrasing. |
| `eq` | `shape` is bell, low/high shelf or low/high-pass. Set `hz`, `db`, `q` (bell only). Automate `mix` from bypass to the chosen response. Start around 65–105 Hz for high-pass if rumble exists, ±1–3 dB when making room or lifting presence, or +1–3 dB around 8–12 kHz for air. | Check for a thinner low vowel or a bump in bright consonants. Test a shelf with the de-esser bypassed and engaged. |
| `dynamic_eq` | Select `low_hz`, `high_hz`, band RMS `threshold_dbfs`, `attack_ms`, `release_ms`, and automatable `max_cut_db`. With `source: "self"`, this is resonance control or a split-band de-esser. Find the problematic region, often within 5–10 kHz, and start with a 1–4 dB cap. With `source: "lead"` on backing, use the raw centered lead as the detection key. Start with a 1–3 dB cap in the overlapping region. | Listen to サ, シ and ツ for loss of definition. Solo the backing to hear pumping or disappearing chord tones. Use the report only to select candidates. |
| `compress` | `threshold_dbfs`, `ratio`, `attack_ms`, `release_ms`, `knee_db`, `max_gr_db`, `makeup_db` and `mix`. Threshold, makeup and mix automate. Start with a 1.8–3:1 ratio, 12–30 ms attack and 70–180 ms release, aiming for a few dB at the loudest points. A second operation with a stronger ratio and 0.15–0.40 mix can add parallel density. | Compare at matched gain. If the first syllable gets dull or the sustain swells, revisit the timing before raising makeup. Reported detector reduction is measured on the wet branch. |
| `saturate` | `drive_db`, `low_hz`, `high_hz`, automatable `mix` and `trim_db`. The selected band drives 2× oversampled soft clipping. Start with 8–18 dB drive and a 0.15–0.35 blend on a thin midrange. | Compare a vowel at matched level. Strong drive can flatten the band or make it grainy, and generated harmonics can extend above it. |
| `reverb` | `color` room, plate or hall, `decay_s`, `predelay_ms`, `early`, `damping_hz`, `low_hz`, `high_hz`, `duck_db`, automatable `send`. Try 0.35–0.8 s in close passages. A sustained phrase with room can take 1.2–2.5 s with 25–60 ms pre-delay and a shallow send. Use a smaller send or more ducking as word density rises. | The algorithmic stereo impulse defines an RT60 design envelope. Check next-phrase clarity and how much of the tail remains around the downbeat. |
| `delay` | Specify `beats` (0.5 eighth, 0.75 dotted eighth, 1 quarter) or `ms`. Also `feedback`, integer `taps`, `style` mono/pingpong/stereo, `low_hz`, `high_hz`, `duck_db`, and automatable `send`. Milliseconds = beats × 60000 / BPM. Try 70–120 ms for a slap, or 0.25–0.40 feedback for an audible filtered throw into a gap. | Time the repeats around the next lyric. Tempo assumes a single BPM and mono mode centers the wet signal. Send filter corner values apply before the time effect. |
| `pan`, `width` | `pan` automates from −1 (left) to +1 (right). `width` automates side gain above `above_hz`. Start around 1.1–1.4 on an existing stereo layer. | Width leaves the mid sum intact. A mono track has no side energy to amplify. Check headphone balance and summed mono. |

All ranges above are starting points for auditions. Hard bounds and defaults are in the schema. Check both parameters together for band order. Tempo delays require a score or `--bpm`. Plan gain, sends and backing balance are written into the ordered operations. The legacy `--mode`, `--space` and `--lead-db` controls apply to the profile workflow.

## Read the render

- `analysis.json` lists the plan, resolved DSP settings and signal metrics. Input and processed masking tables report 25 ms stereo-energy frames at 10 ms steps, restricted to lead-active frames. The median lead-minus-backing band RMS and percentage of frames with greater backing energy help locate conflicts. They do not measure whether a listener recognized a word.
- `lead-clean.wav` prints the post-insert lead. `supporting-vocals.wav` prints the pre-bus support submix when present. `vocal-bus.wav` prints the combined direct vocal after bus inserts. The vocal bus, `reverb.wav` and `delay.wav` sum to `vocal-mixed.wav`. Add `backing-mixed.wav` to reproduce `song-mix.wav`.
- The planned render aligns stems to file start and pads them to a common duration including tails. The comparison is level-matched with constant gain, by solo vocal without backing and by whole-program loudness with backing. The same per-condition gain applies to all its stems. `compare.mp3` plays the reference and then the mix.
- `--analyze-only` emits the source context, band balance, crest factor, loudness and peak data, with masking diagnostics when a backing exists. Score-free pitch and phrase boundaries are waveform estimates. Use the score and listen around transitions before committing to automation times.
