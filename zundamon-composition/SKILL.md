---
name: zundamon-composition
description: Compose or revise original songs for Japanese Zundamon singing. Use for melody, hooks, harmony, rhythm, form, instrumental arrangement or MIDI, including writing to fixed lyrics.
---

# Zundamon composition

Choose a musical premise from the brief and agree on what can move. In melody-first work, preserve the strongest contour and give the writer phrase slots and anchors. In lyrics-first work, protect the words essential to the scene and author space around them. In joint writing, test a short joined hook before expanding the entire piece.

1. Write competing musical ideas where a creative decision is still open. Change the rhythmic identity, contour, harmonic meaning or arrangement response. Hum or render the alternatives against the same pulse. Keep the strongest identity and revise its weak moments specifically.
2. Give each section an audible function. Contrast entry, tension and release with register, silence, texture, bass movement or note length. Shape the second occurrence and ending. A chorus may open through subtraction, delayed register expansion or one distinctive rhythmic event.
3. Write the actual note, chord and instrumental events in the [Song Project](references/song-project.md). Give the lyric writer the held notes, phrase endings and changing meters. Send a completed alignment to vocal-performance, followed by any singing-effects and vocal-mixing.
4. Use `python zundamon-composition/scripts/song_project.py analyze song.json` to inspect register, durations, pulse placement, chord interaction, motif recurrences and section contrast. Use `export` for arrangement MIDI and `voicevox` for the existing score interface. Audition with the lead and backing. Structural analysis supports decisions about the music.

For sampled or VST3 accompaniment, choose each track's `instrument` from the [catalog](../virtual-instruments/catalog.json), then follow the [rendering guide](../virtual-instruments/README.en.md) to export aligned stems and pass the backing to the VOICEVOX song renderer.

Read [Hooks and groove](references/hooks-and-groove.md) for options when the topline stalls, [Harmony and form](references/harmony-and-form.md) for sectional/arrangement decisions, and [Evidence](references/evidence.md) for what the studies measured.
