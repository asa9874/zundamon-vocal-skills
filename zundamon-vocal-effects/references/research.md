# Research and verification

[FX guide and catalog](../README.md) · [Effect selection and controls](effects.md)

## Sources and implementation

| Source | What it informed |
| --- | --- |
| [Ableton Live Audio Effect Reference](https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/) | Separate amplitude and sample-rate reduction, ring modulation and carrier/modulator filter-bank vocoding. These effects are implemented in local Python and SciPy. |
| [FFmpeg filter manual](https://ffmpeg.org/ffmpeg-filters.html#rubberband) and [Rubber Band Audio Time Stretcher](https://breakfastquay.com/rubberband/) | Pitch shifting at constant tempo and the shifted/preserved formant choices. A compensating second pass returns approximate fundamental pitch for the formant-only effect. The local stream is padded before shifting so the final analysis window isn't lost. |
| [iZotope, The Fundamentals of Vocal Pitch Correction](https://www.izotope.com/en/learn/the-fundamentals-of-vocal-pitch-correction) | Pitch and spectral envelope affect character in different ways. The presets expose pitch shifting and a formant-only option separately. |
| [iZotope, Understanding Chorus, Flangers, and Phasers](https://izotope.com/community/blog/understanding-chorus-flangers-and-phasers-in-audio-production) | A modulated short delay creates moving doubles. The two channels use different modulation phases and speeds. |
| [Sound On Sound, Creating & Using Custom Delay Effects](https://www.soundonsound.com/techniques/creating-using-custom-delay-effects) | Narrowband voice coloration and separately colored stereo delay taps. The ping-pong repeats darken as they decay. |
| [Sound On Sound, Expanding Your Effects Horizons](https://www.soundonsound.com/techniques/expanding-your-effects-horizons-part-1) | Beat-related chopping and repeated material can shape a phrase rhythmically. The stutter applies repeated slices and short fades. |
| [iZotope Nectar vocal effects](https://izotope.com/products/nectar) | Creative effects can enter on a specific lyric. A short region can be fed to the reverse reverb so the swell leads into that word. |
| [日本語 VOCALOID 편집 사례](https://musekinote.com/vo_mix/) | Vocal synth effects can be chosen for the arrangement's desired color. The deliverables include strong isolated tests and adjustable mixes for adapted use. |
| [iZotope, Mixing Audio for Video](https://izotope.com/community/blog/mixing-audio-for-video-part-4-mixing-techniques) and [Sound On Sound, Sound Design for Visual Media](https://www.soundonsound.com/techniques/sound-design-visual-media-radio) | Use equalization, distortion and delays to place a voice in a device or behind a barrier. The walkie presets add original synthetic transmission noise and squelch sounds. PA, door, helmet and underwater each have a distinct filter and reflection pattern. |
| [Kilohearts, Tape Stop](https://kilohearts.com/products/tape_stop) and [Ableton spectral freeze](https://www.ableton.com/en/blog/freeze-delay-and-deconstruct-sound-design-with-spectral-time/) | Playback-rate deceleration and freezing a captured sound create different time effects. The local renderer integrates a declining playback rate for the stop. It freezes the voice by looping a captured fragment with a pitch-period-aligned overlap when a stable periodicity is available. |
| [Adobe Audition, Generate Tones](https://helpx.adobe.com/audition/desktop/effects-reference/generate-tones-effect.html) | Use a synthesized tone or silence to replace a selected interval. The replacement tapers nearby boundaries and removes the input waveform inside the selected span at full mix. |

## Render checks

The synthetic vowel check measured approximately 180 Hz at the input, 113 Hz at −8 semitones and 286 Hz at +8. The −5 formant preset kept the measured fundamental near 180 Hz and moved the power-spectrum centroid from about 988 Hz to 875 Hz. Listen to a musical phrase to judge how the measured change sounds in context.

The Zundamon gallery uses one actual VOICEVOX vocal performance for all versions and matches loudness by static gain. The effect ranges are larger than typical finishing-mix moves. The results report decoded duration, level, true peak and waveform change. The center, stereo movement, consonant clarity and intelligibility should also be compared by listening.

The video preview uses a new spoken VOICEVOX 0.26.2 Zundamon Normal take of 「こちら、ずんだもん。聞こえるのだ？」. The walkie tone, transmission noise, censor tone and other sounds come from local oscillators and filters. Behind-door and underwater are editorial simulations. Helmet reflections model a small cavity through short colored taps.

## Runtime and licensing

The code calls separately installed FFmpeg including Rubber Band, and uses the mixer skill's installed Python dependencies. The recipes and IR generator do not bundle third-party recordings or effect binaries. Rubber Band is available under the GPL with a commercial license option. [Rubber Band licensing](https://breakfastquay.com/rubberband/) · [FFmpeg licensing](https://ffmpeg.org/legal.html) · [Zundamon voice terms](https://www.zunko.jp/con_ongen_kiyaku.html)
