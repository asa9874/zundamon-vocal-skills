# Zundamon vocal mix comparisons

[한국어](README.md) · [Vocal mixing samples](../samples/README.en.md#vocal-mixing) · [Vocal mixing guide](../zundamon-vocal-mixing/README.en.md)

For legacy A/B comparisons and isolated effects from the newer plan-based mixer, see the [mixing study](research/README.en.md).

## Listen to the comparisons

The comparison plays the dry take, the clear `clean` mix and the more spacious `bloom` mix in order. All three are matched at about −20 LUFS.

| Material | Listen | Mix decisions |
| --- | --- | --- |
| Shared melody 「窓に咲いた　朝の色」 | [Three-way comparison](dry-clean-bloom.mp3) | Clean uses about 0.81 s of reverb decay and Bloom uses about 2.16 s. Bloom's effects RMS relative to the dry vocal is about 8.45 dB higher than Clean's. |
| Ballad 「月の舟が　岸を離れる」 | [Dry → mixed](ballad-auto/compare.mp3) | With a median note length of 0.44 s, the mixer selected Bloom and sent two phrase endings to the delay. |
| Denpa 「ぴかぴか針が　くるくる回るよ」 | [Dry → mixed](denpa-auto/compare.mp3) | With a median note length of 0.27 s, the mixer selected Tight with a short reverb decay of about 0.61 s. |

## WAV stems and measurements

The lead, reverb and delay stems share the same start and duration. Each `analysis.json` records the settings and measurements. [Output file reference](../zundamon-vocal-mixing/references/mix-decisions.md#outputs-and-checks)

| Mix | Files | Report |
| --- | --- | --- |
| Shared melody · Clean | [WAV stems](shared-clean/) | [JSON](shared-clean/analysis.json) |
| Shared melody · Bloom | [WAV stems](shared-bloom/) | [JSON](shared-bloom/analysis.json) |
| Ballad · automatic | [WAV stems](ballad-auto/) | [JSON](ballad-auto/analysis.json) |
| Denpa · automatic | [WAV stems](denpa-auto/) | [JSON](denpa-auto/analysis.json) |

## Verification

The dry and mixed levels differed by at most 0.01 LU in each of the four mixes. Summing the lead, reverb and delay WAVs reproduced the final mix within 24-bit quantization error. The comparisons use unaccompanied singing. A separate test signal verified mixing with backing audio.

**Voice credit · VOICEVOX:ずんだもん**
