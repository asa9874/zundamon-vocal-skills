# Research and verification

[FX guide and catalog](../README.md) · [Effect selection and controls](effects.md)

## Sources and implementation

| Source | What it informed |
| --- | --- |
| [Ableton Live Audio Effect Reference](https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/) | Separate amplitude and sample-rate reduction for bitcrush and carrier/modulator filter-bank vocoding for the robot voice. |
| [FFmpeg filter manual](https://ffmpeg.org/ffmpeg-filters.html#rubberband) and [Rubber Band Audio Time Stretcher](https://breakfastquay.com/rubberband/) | Pitch shifting at constant tempo and the shifted/preserved formant choices. The local stream is padded before shifting to retain the final analysis window. |
| [iZotope, The Fundamentals of Vocal Pitch Correction](https://www.izotope.com/en/learn/the-fundamentals-of-vocal-pitch-correction) | Pitch and spectral envelope affect the low interview and high helium voices. |
| [Sound On Sound, Creating & Using Custom Delay Effects](https://www.soundonsound.com/techniques/creating-using-custom-delay-effects) | Narrowband voice coloration and separately colored stereo delay taps. The ping-pong repeats darken as they decay. |
| [日本語 VOCALOID 편집 사례](https://musekinote.com/vo_mix/) | Vocal synth effects can be chosen for the arrangement's desired color. The deliverables include strong isolated tests and adjustable mixes for adapted use. |
| [iZotope, Mixing Audio for Video](https://izotope.com/community/blog/mixing-audio-for-video-part-4-mixing-techniques) and [Sound On Sound, Sound Design for Visual Media](https://www.soundonsound.com/techniques/sound-design-visual-media-radio) | Use equalization, distortion and delays to place a voice in a device or behind a barrier. The walkie presets add original synthetic transmission noise and squelch sounds. PA, door, helmet and underwater each have a distinct filter and reflection pattern. |
| [Kilohearts, Tape Stop](https://kilohearts.com/products/tape_stop) | Playback-rate deceleration lowers pitch and slows the voice together. The renderer integrates a declining playback rate for the stop. |
| [Adobe Audition, Generate Tones](https://helpx.adobe.com/audition/desktop/effects-reference/generate-tones-effect.html) | Use a synthesized tone or silence to replace a selected interval. The replacement tapers nearby boundaries and removes the input waveform inside the selected span at full mix. |

## Render checks

The synthetic vowel check measured approximately 180 Hz at the input, 113 Hz at −8 semitones and 286 Hz at +8.

The shared-vocal gallery uses one VOICEVOX singing performance to compare dialogue effects on a common input. The tailored dialogue comparisons use 18 spoken takes, with the same performance in each original/effect pair. Both sets match loudness by static gain and record duration, level, true peak and waveform change. [Dialogue measurements](../../vocal-fx-demos/scenes/verification.json) · [Musical effects research](../../zundamon-singing-effects/references/research.md)

The shared-dialogue preview uses a spoken VOICEVOX 0.26.2 Zundamon Normal take of 「こちら、ずんだもん。聞こえるのだ？」. The walkie tone, transmission noise, censor tone and other sounds come from local oscillators and filters. Helmet reflections model a small cavity through short colored taps.

## Runtime and licensing

The code calls separately installed FFmpeg including Rubber Band, and uses the mixer skill's installed Python dependencies. The recipes and IR generator do not bundle third-party recordings or effect binaries. Rubber Band is available under the GPL with a commercial license option. [Rubber Band licensing](https://breakfastquay.com/rubberband/) · [FFmpeg licensing](https://ffmpeg.org/legal.html) · [Zundamon voice terms](https://www.zunko.jp/con_ongen_kiyaku.html)
