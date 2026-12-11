# Evidence for singing timing and delivery

This reference condenses the supplied research. Interpret the numbers by the kind of evidence and by the recording, singer, language and task that produced them.

## Direct observations and their scope

| Evidence | Observation | How to use it |
| --- | --- | --- |
| Professional singers with piano accompaniment | The vowel onset usually coincided with the piano onset. Expressive timing remained possible, particularly in slower material. | Use the regular vowel onset as a practical proxy for the musical anchor. The perceived center may differ from a phoneme boundary. [Sundberg and Bauer-Huppmann](https://doi.org/10.1016/j.jvoice.2006.01.003) |
| One J-pop recording and follow-up listening experiments | Most analyzed onsets were within about ±50 ms. Some phrase openings in the reported Namie Amuro example were 70–90 ms late. A roughly 70 ms delay was received more favorably in selected synthetic word-singing stimuli, with different results for the instrument and scat stimuli. | Test a selected entry against the backing and an on-beat version. The observation is specific to the material and the type of lyric-bearing stimulus. [Sakabe, Takase and Yamada, ICA 2010](https://www.acoustics.asn.au/conference_proceedings/ICA2010/cdrom-ICA2010/papers/p908.pdf) |
| Two listener experiments, 52 and 89 participants | On-beat placement favored a composite judgment of rightness in the second experiment, reported as `p < .01`. Early and late displaced syllables affected expressive interpretation. The paper used eighth- or quarter-note changes in its stimuli. | Keep stable anchors and distinguish structural displacement from sub-beat edits. At 120 BPM, moving by a full eighth note takes 250 ms. [Schotanus](https://doi.org/10.1037/pmu0000278) |
| Japanese children's songs with a sokuon | The vowel before a sokuon and the closure were approximately 7:3 in the material studied. | This is a Japanese special case. Preserve the engine's `cl` allocation in the renderer. Test the ratio separately if a song needs it. [Sakai](https://doi.org/10.24467/onseikenkyu.2.1_63) |
| Tohoku Kiritan singing corpus | 50 songs, about 57 minutes, with manual phoneme labels and aligned scores. | A candidate for future empirical calibration. The supplied report did not establish a universal consonant lead value. [Tohoku Kiritan singing database](https://doi.org/10.1250/ast.42.140) |

The supplied report also described a mean 52 ms onset difference (SD 12 ms) between two singers on the same Renaissance-ensemble part. That compares singers with each other. The English, Hindi and Farsi vowel-duration multipliers between speech and song were approximately 3.0, 2.7 and 2.8. Use them as qualitative support for putting sustain in vowels. In the cited Italian opera comparison, the +14.6 dB sung-vowel level and +6.6 dB plosive-burst level were relative to speech and do not specify rhythmic accents.

## Engine units and implementation

Read frame rate from the manifest and style capabilities from `/singers`. A leading silent note and one kana mora per pitched note are required by the repository's score compiler. Compare `note_id` and phoneme identity before and after edits. Keep F0 and volume arrays aligned to the sum of phoneme frames. [VOICEVOX singing API](https://github.com/VOICEVOX/voicevox_engine#http-リクエストで歌声合成するサンプルコード)

```text
quarter_ms = 60000 / BPM
frame_ms = 1000 / engine_frame_rate
grid_frame(beat) = leading_rest_frames + round(beat * 60 / BPM * engine_frame_rate)
note_frames = grid_frame(end_beat) - grid_frame(start_beat)
shift_frames = round((offset_ms + offset_beats * quarter_ms) / frame_ms)
linear_gain = 10 ** (gain_dB / 20)
```

At the measured 93.75 Hz, one frame is 10.667 ms. Two and four frames are 21.33 and 42.67 ms. Seven and eight frames are 74.67 and 85.33 ms. The grid rounds cumulative beat boundaries to avoid drift. The engine test found ordinary CV vowel anchors on the intended beat even when consonants started several frames earlier.

## Experiment starting points

These are project hypotheses and safety limits. Try fewer edits first.

| Control | Example trial values | Applicability |
| --- | --- | --- |
| Local microtiming | 0 and about ±16 or ±32 ms | Try a few musically important notes |
| Phrase entry | 0, 32, 53, 75 or 85 ms late | Prior from the limited J-pop case, with on-beat as a comparator |
| Consonant adjustment | Engine estimate, then ±1 or ±2 frames | Ordinary CV only when adjacent phonemes have enough time |
| Vowel release | 0.65, 0.80, 0.92 or 1.0 of the vowel window | Judge articulation against the actual pulse |
| Local dynamic emphasis | +1.5, +3 or +4.5 dB. Pullbacks of −1.5 to −3 dB. | Measure local contrast and compare at matched program loudness |

There is insufficient evidence here for genre-wide offset, release or gain values. Use note length, metrical position, lyric function, phrase intent and accompaniment cues to decide. Test the new timing layer before adding authored pitch transitions or vibrato. The repository's earlier tuning report describes its separate goals and limits. [Earlier study (Korean)](../../docs/RESEARCH.ko.md)
