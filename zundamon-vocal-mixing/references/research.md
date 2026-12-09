# Implementation and evidence

## Production methods applied

| Source | Applied technique |
| --- | --- |
| [Yamaha, How to Mix Vocals](https://yamahacreators.com/resources/how-to-mix-vocals) | Prepare levels, shape tone, control dynamics and manage sibilance. The renderer applies slow vocal gain riding, mild low-mid and presence attenuation only when those bands become excessive, and a separate high-band de-esser. |
| [Sound On Sound, Vocal Production](https://www.soundonsound.com/techniques/vocal-production) | High-pass settings depend on the actual vocal. The renderer derives a conservative cutoff from the melody's register or the estimated acoustic pitch. Gain riding handles slow variations before the compressor. |
| [Studio Nol, 보컬 체인 완전 가이드](https://studionol.co.kr/ko/stories/vocal-chain1) | Treat EQ and effect placement as source-dependent. Here dynamic tone control precedes compression, and split-band de-essing follows it and feeds a cleaner ambience send. |
| [VOCALOID official effects guide](https://www.vocaloid.com/en/creator/tryvocaloid_006/) and [ボカロビギナーズ！ extend](https://www.gcmstyle.com/beginners/pdf/vocalo_beginners_extend_web.pdf#page=25) | Apply separate effect processing to synthetic vocals as production practice. The Japanese guide discusses EQ, compression, time effects and de-essing on synth vocals. |
| [iZotope, Essential Tips for Using Reverb on Vocals](https://izotope.com/community/blog/essential-tips-for-using-reverb-on-vocals) | Use an independent reverb return, pre-delay and band-limited wet audio. The skill uses a locally generated stereo impulse response with early reflections and a damped diffused tail. Its decay parameter sets the design envelope. |
| [Sound On Sound, Keeping Ambience Effects Under Control](https://www.soundonsound.com/techniques/cubase-14-keeping-ambience-effects-under-control) | Duck the effect return from the dry vocal so the lead emerges in front. The renderer uses a short look-ahead on the return so the first consonant can arrive over a quieter tail. |
| [Sound On Sound, Creative Mix Automation](https://www.soundonsound.com/techniques/creative-mix-automation-your-daw) | Send selected phrase endings to tempo-synced delay. The renderer gates sends around measured phrase tails and uses filtered stereo repeats. |
| [EBU, loudness](https://tech.ebu.ch/loudness/) and [FFmpeg loudnorm](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) | Measure integrated LUFS and oversampled true peak with FFmpeg. Match solo A/B levels using constant gain and a joint headroom bound. The processed vocal retains its dynamics after that gain match. |

## What the renderer measures

The spectral dynamics stages respond to the incoming vocal's band-energy ratios. A profile sets maximum processing and the kind of space. Timing, density, detected gaps and backing overlap inform the arrangement-dependent decisions. Input from an aligned note score improves the duration and density cues. Acoustic pitch, sibilance and note-density estimates can be wrong near weak attacks or dense consonants. The dry input can be replayed at the same loudness to assess the effect of those choices.

Dry and effect stems are separated. A wet waveform with stereo side energy and a longer decay establishes a different signal and amount of space. LUFS, true peak and a difference in decay do not establish a more human vocal delivery. Listen for smooth consonants, consonant masking on the next entry, an audible residual tail and a stable mono center.

No third-party audio or plugin is bundled. The runner uses separately installed FFmpeg, NumPy and SciPy. The sound in the demonstrations was synthesized locally by VOICEVOX and carries the Zundamon credit. [FFmpeg licensing](https://ffmpeg.org/legal.html) · [NumPy license](https://numpy.org/doc/stable/license.html) · [SciPy license](https://github.com/scipy/scipy/blob/v1.16.3/LICENSE.txt) · [Zundamon voice terms](https://www.zunko.jp/con_ongen_kiyaku.html)
