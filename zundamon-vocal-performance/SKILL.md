---
name: zundamon-vocal-performance
description: Direct expressive Japanese Zundamon singing in VOICEVOX from a mora-aligned score. Use to improve timing against the beat, diction, articulation, phrase space, accents or vocal groove, or to compare a directed take with the engine default.
---

# Zundamon vocal performance

1. Start with the score, Japanese lyrics, pulse and the arrangement. Map the phrases, words that need emphasis, pickups and rests. Listen to the default take against the backing when playback is available. Run the script in `inspect` mode to see the notated beat, consonant, vowel and release times. Keep timings that already serve the phrase.
2. Direct each phrase by intent. Decide where it leans into the pulse, where it waits, and where it leaves space. Keep selected anchors stable and vary the delivery where the text or the backing gives a reason. Preserve Japanese word and mora boundaries. Use less processing on short, devoiced and protected morae.
3. Write an explicit plan with note and phrase IDs. Use one or more of consonant timing, release length, phrase gaps, local gain and selected onset displacement. Choose quantities for this score from the engine measurements and musical context. Keep the score and synthesis style fixed for comparisons.
4. Render A and B at matched loudness. Compare both with the same backing if available. Check note-center pitch, onset placement, vowel windows, and limited edits before describing the result. Pronunciation and musical preference require listening.

Choose references for the decisions at hand.

| Reference | Use |
| --- | --- |
| [Evidence and limits](references/evidence.md) | Research numbers, units and what transfers to VOICEVOX |
| [Timing and delivery](references/direction.md) | Beat grid, text anchors, phrase entries and exits, and groove |
| [Controls and CLI](references/parameters.md) | JSON schema, validation, commands, and output files |

The scripts reuse the repository's VOICEVOX client, score parser, and audio helpers. Run from the repository with the sibling skills' modules available.
