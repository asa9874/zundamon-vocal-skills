# Performance profiles

Choose by delivery and articulation. A slow track can need decisive accents, and a fast track can use an even voiced line. In dense or high-register passages, compare the same note against Original and decrease `--strength` if a consonant, vowel or contour gets less clear.

| Profile | Gesture and placement |
| --- | --- |
| Natural | Restrained vowel entry and phrase release. Correct noticeable body drift only. |
| Kawaii | Springy early-vowel flick and pulse on selected strong syllables. |
| Lazy | Late downward scoop, muted body and loose descending release. |
| Cozy | Rounded vowel growth, small connected transitions and gentle release. |
| Happy | Rising approach and strong middle-vowel emphasis on contour peaks. |
| Energetic | Compact attack accents and less energy at note ends. |
| Emotional | Small initiating scoop, late swell and delayed vibrato on held peaks. |
| Sad | Downward turns on falling notes and a soft phrase tail. |
| Ballad | Longer connected transitions into vowels and delayed cadence vibrato. |
| Dreamy | Slowly changing vowel contour and smooth swell with sparse vibrato. |
| Dramatic | Emphasis on the phrase peak and a late, weighty swell. |
| Playful | Alternating vowel flick and dip with alternating accented energy. |
| Anime Pop | Early scoop into rising hook notes and a late held tail. |
| Denpa | Short meter-linked punch on repeated cells and a bright final flick. |
| Vocaloid | Tighter center on sustained vowels and intentional late modulation. |

The renderer uses the note's phrase position, local interval, beat alignment, relative peak, duration and linked vowel. `--strength 0` bypasses the edit. Try `0.65` for a restrained delivery. The source score keeps its timing at the engine's frame resolution.

With `--humanize`, the renderer chooses a focal note and draws a stronger dynamic arc around it. It adds a pitch connection from the previous note, advances or delays eligible interior note boundaries by up to about 44 ms, and adds gradual late vibrato to eligible vowels on the focus and cadence notes. Short notes limit the available timing shift. Score keys, kana and rest positions are kept. If any note requests preservation, the existing timing is used for the whole score, and the chosen note also keeps its original vowel contours. Compare the Human take with the level-matched standard take before choosing it for a production.
