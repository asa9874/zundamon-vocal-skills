"""Compile the authored comparison scores and render their shared backing."""

import numpy as np
from scipy.signal import butter, sosfilt

from render_performance import RATE


def document_for(song):
    notes, phrases = [], []
    for phrase in song["phrases"]:
        cursor = 0.
        ids = []
        for kana, (at, beats, midi) in zip(phrase["kana"], phrase["events"], strict=True):
            gap = round(at - cursor, 6)
            if gap < 0:
                raise ValueError(f"Overlapping notes in {phrase['text']}")
            if gap:
                notes.append({"midi": None, "kana": "", "beats": gap})
            ids.append(str(len(notes)))
            notes.append({"midi": midi, "kana": kana, "beats": beats})
            cursor = at + beats
        gap = round(phrase["beats"] - cursor, 6)
        if gap < 0:
            raise ValueError(f"Phrase exceeds bar grid in {phrase['text']}")
        if gap:
            notes.append({"midi": None, "kana": "", "beats": gap})
        phrases.append({"text": phrase["text"], "first": ids[0], "last": ids[-1], "notes": ids})
    return {"title": song["title"], "genre": song["genre"], "tempo": song["tempo"], "meter": [4, 4],
            "leading_seconds": .24, "trailing_seconds": .18, "notes": notes,
            "lyrics": [phrase["text"] for phrase in phrases], "phrases": phrases}


DRUMS = {
    "pop": ({0, 1.5, 2.5}, {1, 3}, 0.5),
    "anime": ({0, .5, 2, 3.5}, {1, 3}, 0.5),
    "denpa": ({0, 1, 2, 3}, {1, 3}, 0.5),
    "ballad": ({0}, {2}, 1.),
    "rock": ({0, .5, 2, 2.5}, {1, 3}, 0.5),
    "jazz": ({0, 2}, {1, 3}, 2 / 3),
    "rnb": ({0, 1.75, 2.75}, {1, 3}, 0.5),
}
KEYS = {
    "pop": ((0, 1.35), (1.5, 1.1), (3, .8)),
    "anime": ((0, 1.4), (1.5, .75), (2.5, 1.2)),
    "denpa": ((.5, .30), (1.5, .30), (2.5, .30), (3.5, .30)),
    "ballad": ((0, 1.5), (.5, 1.5), (1, 1.5), (1.5, 1.7), (2.5, 1.3)),
    "rock": ((0, .43), (.5, .36), (1, .44), (1.5, .32), (2, .42), (2.5, .36), (3, .85)),
    "jazz": ((.667, .52), (1.667, .76), (3, .62)),
    "rnb": ((.25, 1.12), (1.5, .65), (2.75, .97)),
}


def pitched(note, length, color):
    t = np.arange(length) / RATE
    phase = 2 * np.pi * 440 * 2 ** ((note - 69) / 12) * t
    if color == "rock":
        signal = np.tanh(1.65 * (np.sin(phase) + .51 * np.sin(2 * phase) + .32 * np.sin(3 * phase)))
    elif color in {"rnb", "jazz", "ballad"}:
        signal = np.sin(phase + .72 * np.exp(-t * 10) * np.sin(phase * 2.005))
        signal += .19 * np.exp(-t * 7) * np.sin(phase * 3)
    else:
        signal = np.sin(phase) + .31 * np.sin(2 * phase) + .14 * np.sin(4 * phase + .24)
    return signal * np.exp(-t * (2.7 if color == "bass" else 3.6))


def percussion(rng):
    t = np.arange(round(.23 * RATE)) / RATE
    noise = rng.standard_normal(len(t))
    high = sosfilt(butter(2, 6200, "highpass", fs=RATE, output="sos"), noise)
    mid = sosfilt(butter(2, (1100, 4400), "bandpass", fs=RATE, output="sos"), noise)
    return {
        "kick": np.sin(2 * np.pi * (49 * t + 3.4 * (1 - np.exp(-t * 24)))) * np.exp(-t * 22),
        "snare": (.66 * mid + .27 * np.sin(2 * np.pi * 182 * t)) * np.exp(-t * 33),
        "hat": high * np.exp(-t * 63),
        "ride": (.22 * high + .20 * np.sin(2 * np.pi * 5137 * t)) * np.exp(-t * 17),
    }


def backing_for(song, document, seconds):
    """Arrangement choices live in the comparison fixtures, outside the vocal controller."""
    palette = song["palette"]
    q = 60 / document["tempo"]
    out = np.zeros((round(seconds * RATE), 2))
    drums = percussion(np.random.default_rng(173))

    def place(signal, beat, gain, pan=0.):
        start = round((document["leading_seconds"] + beat * q) * RATE)
        signal = signal[:max(0, len(out) - start)]
        edge = min(round(.012 * RATE), len(signal) // 2)
        if edge < 2:
            return
        signal = signal.copy()
        signal[:edge] *= np.linspace(0, 1, edge)
        signal[-edge:] *= np.linspace(1, 0, edge)
        out[start:start + len(signal)] += signal[:, None] * gain * np.sqrt([1 - pan, 1 + pan])

    kicks, snares, subdivision = DRUMS[palette]
    for bar, (root, chord) in enumerate(song["harmony"]):
        offset = 4 * bar
        intensity = .9 + .17 * bar / len(song["harmony"])
        for beat in range(4):
            if palette != "jazz" or beat in (0, 2):
                if beat in kicks:
                    place(drums["kick"], offset + beat, .22 * intensity)
            if beat in snares:
                place(drums["snare"], offset + beat + (.02 if palette == "rnb" else 0), .20 * intensity, .08)
            name = "ride" if palette == "jazz" else "hat"
            place(drums[name], offset + beat, .06, .4)
            if palette != "ballad":
                place(drums[name], offset + beat + subdivision, .046, .33)
        for beat in sorted(kicks):
            if beat % 1:
                place(drums["kick"], offset + beat, .16 * intensity)
        bass = [(0, 2.6, root)] if palette == "ballad" else [(0, .84, root), (2, .72, root + 7)]
        if palette == "jazz":
            bass = [(i, .78, key) for i, key in enumerate((root, root + 4, root + 7, root + 10))]
        elif palette in {"rock", "denpa", "anime"}:
            bass = [(i / 2, .39, root + (12 if i in {3, 7} else 0)) for i in range(8)]
        elif palette == "rnb":
            bass = [(0, 1.25, root), (1.75, .62, root + 12), (2.75, .87, root + 7)]
        for beat, dur, key in bass:
            place(pitched(key, round(dur * q * RATE), "bass"), offset + beat, .16 * intensity)
        for k, (beat, dur) in enumerate(KEYS[palette]):
            voicing = [chord[k % len(chord)]] if palette == "ballad" else chord
            for i, key in enumerate(voicing):
                place(pitched(key, round(dur * q * RATE), palette), offset + beat + i * .012,
                      .106 * intensity / np.sqrt(len(voicing)), (i - (len(voicing) - 1) / 2) * .26)
    end = min(len(out), round(.18 * RATE))
    out[-end:] *= np.linspace(1, 0, end)[:, None]
    return out
