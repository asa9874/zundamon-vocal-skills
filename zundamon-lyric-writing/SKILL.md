---
name: zundamon-lyric-writing
description: Write or revise original Japanese lyrics for Zundamon. Use for lyrical scenes, point of view, refrains, natural Japanese, kana readings, mora alignment, singability checks or Korean translations.
---

# Zundamon lyric writing

1. Establish who speaks, to whom, when and what changes. Draft a few distinct hook lines for the intended meaning and register. Choose a memorably specific viewpoint or repeated utterance. Give the song a change that can be heard in the words.
2. Edit the Japanese for idiom and viewpoint. Test concrete action, a visual object, understatement and direct address as different approaches. Read the lines aloud and mark their sense boundaries. Record display text and kana reading as separate fields. Include a Korean translation when requested, preserving point of view and the lyric's register.
3. Fit the language to actual pitch and timing. Preserve important words at useful entrances, peaks and held notes. Offer alternative readings or wording and ask whether a note or a word boundary can move. In lyric-first work, give the composer the immovable sound and meaning anchors. Accent alignment is a clue for audition.
4. Run `python zundamon-lyric-writing/scripts/japanese.py reading '表記'` for an optional VOICEVOX TTS reading suggestion and `moras` for a manual kana reading. Use `align song.json` to prepare one-to-one alignments in a project with no alignments yet, and `prosody song.json` to inspect assignments. Correct diction by listening to the singing take and checking actual engine compatibility. Keep semantic, spelling and speech-alignment decisions traceable.

Read [Japanese lyric craft](references/lyric-craft.md), [Text setting and engine limits](references/text-setting.md), and the [Song Project format](../zundamon-composition/references/song-project.md).
