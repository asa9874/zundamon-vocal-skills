"""Apply an explicit score-aware performance plan to a VOICEVOX frame query."""

import math
from collections import defaultdict

import numpy as np

VOWELS = frozenset("aiueo")
PROTECTED = frozenset({"cl", "N", "A", "I", "U", "E", "O"})
NOTE_FIELDS = {
    "offset_ms": (-90, 90), "offset_beats": (-.25, .25),
    "consonant_delta_frames": (-2, 2), "release_ratio": (.60, 1),
    "gap_ms": (0, 180), "accent_db": (-5, 5),
}
PHRASE_FIELDS = {"offset_ms": (-90, 90), "offset_beats": (-.25, .25), "breath_ms": (0, 750)}


def checked(value, limits, label):
    if type(value) not in {int, float} or not math.isfinite(value) or not limits[0] <= value <= limits[1]:
        raise ValueError(f"{label} must be in {limits}")
    return value


def grid(document, compiled):
    meter = document.get("meter", [4, 4])
    if (len(meter) != 2 or type(meter[0]) is not int or not 1 <= meter[0] <= 32
            or meter[1] not in {2, 4, 8, 16}):
        raise ValueError("meter must be [numerator, denominator]")
    bar_size = meter[0] * 4 / meter[1]
    unit = 4 / meter[1]
    rows = []
    beat = 0.
    frame = compiled["notes"][0]["frame_length"]
    for i, (note, row) in enumerate(zip(document["notes"], compiled["notes"][1:-1], strict=True)):
        length = row["frame_length"]
        bar = int((beat + 1e-8) // bar_size)
        within = beat - bar * bar_size
        position = within / unit
        if math.isclose(position, 0, abs_tol=1e-7):
            role = "downbeat"
        elif meter[1] == 8 and meter[0] % 3 == 0 and meter[0] > 3:
            role = "pulse" if math.isclose(position % 3, 0, abs_tol=1e-7) else "subdivision"
        else:
            role = "pulse" if math.isclose(position, round(position), abs_tol=1e-7) else "subdivision"
        rows.append({"id": str(i), "beat": round(beat, 7), "bar": bar + 1,
                     "beat_in_bar": round(within, 7), "role": role, "frame": frame,
                     "frames": length, "kana": row["lyric"], "midi": row["key"]})
        beat += note["beats"]
        frame += length
    return rows


def spans(query):
    phonemes = query["phonemes"]
    ends = [0]
    groups = defaultdict(list)
    for index, phoneme in enumerate(phonemes):
        size = phoneme["frame_length"]
        if type(size) is not int or size < 0:
            raise ValueError("Invalid engine phoneme length")
        ends.append(ends[-1] + size)
        groups[phoneme["note_id"]].append(index)
    if not len(query["f0"]) == len(query["volume"]) == ends[-1]:
        raise ValueError("Engine phonemes, F0 and volume are not frame aligned")
    for indexes in groups.values():
        if indexes != list(range(indexes[0], indexes[-1] + 1)):
            raise ValueError("Engine reused a note ID across disjoint phoneme groups")
    return ends, groups


def authored_controls(plan, rows):
    if not isinstance(plan, dict) or set(plan) - {"pcenter", "notes", "phrases", "rationale"}:
        raise ValueError("Plan supports pcenter, notes, phrases and rationale")
    pcenter = plan.get("pcenter", "engine")
    if pcenter not in {"engine", "vowel_on_grid"}:
        raise ValueError("pcenter must be engine or vowel_on_grid")
    active = [row["id"] for row in rows if row["midi"] is not None]
    notes = plan.get("notes", {})
    for id_, values in notes.items():
        if id_ not in active or set(values) - NOTE_FIELDS.keys() - {"reason"}:
            raise ValueError(f"Unknown pitched note or control in {id_}")
        for field in set(values) & NOTE_FIELDS.keys():
            checked(values[field], NOTE_FIELDS[field], f"{id_}.{field}")
        if "consonant_delta_frames" in values and type(values["consonant_delta_frames"]) is not int:
            raise ValueError("consonant_delta_frames must be an integer")
    phrases = {}
    used = set()
    for phrase in plan.get("phrases", []):
        if set(phrase) - PHRASE_FIELDS.keys() - {"first", "last", "entry_notes", "gain_curve", "reason"}:
            raise ValueError("Unknown phrase control")
        left, right = active.index(str(phrase["first"])), active.index(str(phrase["last"]))
        ids = active[left:right + 1]
        if not ids or used.intersection(ids):
            raise ValueError("Phrases must be ordered internally and cannot overlap")
        used.update(ids)
        for field in set(phrase) & PHRASE_FIELDS.keys():
            checked(phrase[field], PHRASE_FIELDS[field], field)
        count = phrase.get("entry_notes", 1)
        if type(count) is not int or not 1 <= count <= len(ids):
            raise ValueError("entry_notes must be within the phrase")
        curve = phrase.get("gain_curve", [])
        positions = []
        for position, gain in curve:
            positions.append(checked(position, (0, 1), "gain curve position"))
            checked(gain, (-5, 5), "gain curve dB")
        if any(a >= b for a, b in zip(positions, positions[1:])):
            raise ValueError("Phrase gain positions must increase")
        for i, id_ in enumerate(ids):
            phrases[id_] = (phrase, i, len(ids), count)
    return pcenter, notes, phrases


def shift_ms(values, bpm):
    return values.get("offset_ms", 0) + values.get("offset_beats", 0) * 60_000 / bpm


def retime(base, bounds, new_bounds):
    output = []
    for start, stop, left, right in zip(bounds[:-1], bounds[1:], new_bounds[:-1], new_bounds[1:], strict=True):
        original = base[start:stop]
        size = right - left
        if size == len(original):
            output.extend(original)
        elif not len(original):
            output.extend([0.] * size)
        else:
            x = (np.arange(size) + .5) * len(original) / size - .5
            output.extend(np.interp(x, np.arange(len(original)), original))
    return np.asarray(output, dtype=float)


def voice_groups(rows, phonemes, groups):
    for row in rows:
        if row["midi"] is None:
            continue
        id_ = row["id"]
        indexes = groups.get(id_, [])
        labels = [phonemes[i]["phoneme"] for i in indexes]
        if not indexes or "pau" in labels:
            raise ValueError(f"Missing sung note or unexpected pause for score note {id_}")
        vowel = indexes[-1] if labels[-1] in VOWELS and PROTECTED.isdisjoint(labels) else None
        yield row, indexes, vowel


def apply_plan(query, document, compiled, rate, plan):
    rows = grid(document, compiled)
    mode, controls, phrases = authored_controls(plan, rows)
    bounds, groups = spans(query)
    phonemes = query["phonemes"]
    voices = list(voice_groups(rows, phonemes, groups))
    target_bounds = bounds.copy()
    notes = {}
    skipped = []
    ms = 1000 / rate
    for row, indexes, vowel in voices:
        id_ = row["id"]
        settings = controls.get(id_, {})
        phrase, index, _, count = phrases.get(id_, ({}, 0, 1, 1))
        desired = shift_ms(settings, document["tempo"])
        desired += shift_ms(phrase, document["tempo"]) * max(0, 1 - index / count)
        if abs(desired) > 95:
            raise ValueError(f"Combined timing adjustment over 95 ms at note {id_}")
        if vowel is None:
            if desired or set(settings) - {"reason"} or (phrase.get("breath_ms") and index == phrases[id_][2] - 1):
                skipped.append({"note": id_, "reason": "protected mora"})
            continue
        first = indexes[0]
        unshifted = row["frame"] if mode == "vowel_on_grid" else bounds[vowel]
        aim = unshifted + round(desired / ms)
        notes[id_] = aim
        displacement = aim - bounds[vowel]
        if abs(displacement) > round(95 / ms):
            skipped.append({"note": id_, "reason": "grid correction outside timing bounds"})
            continue
        c_edit = settings.get("consonant_delta_frames", 0)
        if c_edit and vowel == first:
            skipped.append({"note": id_, "reason": "no initial consonant"})
        # Extra consonant frames use the preceding vowel or rest and preserve the vowel anchor.
        updates = {i: bounds[i] + displacement - (c_edit if i < vowel else 0)
                   for i in range(first, vowel + 1)}
        candidate = target_bounds.copy()
        for i, value in updates.items():
            candidate[i] = value
        valid = True
        for i in range(max(0, first - 1), vowel + 1):
            length = candidate[i + 1] - candidate[i]
            old = bounds[i + 1] - bounds[i]
            label = phonemes[i]["phoneme"]
            minimum = old if label in PROTECTED else min(old, 6 if label in VOWELS else 1)
            if length < minimum or (label in PROTECTED and length != old):
                valid = False
                break
        if not valid:
            skipped.append({"note": id_, "reason": "would squeeze or extend an adjacent phoneme"})
            continue
        target_bounds = candidate

    f0 = retime(query["f0"], bounds, target_bounds)
    volume = retime(query["volume"], bounds, target_bounds)
    releases = {}
    for i, (row, indexes, vowel) in enumerate(voices):
        id_ = row["id"]
        if vowel is None:
            continue
        settings = controls.get(id_, {})
        phrase, index, total, _ = phrases.get(id_, ({}, 0, 1, 1))
        start, end = target_bounds[vowel:vowel + 2]
        length = end - start
        if length == 0:
            continue
        next_start = target_bounds[voices[i + 1][1][0]] if i + 1 < len(voices) else target_bounds[-1]
        requested = settings.get("gap_ms", 0)
        if index == total - 1:
            requested = max(requested, phrase.get("breath_ms", 0))
        extra = max(0, round(requested / ms) - (next_start - end))
        ratio = settings.get("release_ratio", 1.)
        requested_release = min(round(length * ratio), length - extra)
        live = max(min(length, max(6, math.ceil(.60 * length))), requested_release)
        release = min(length, live)
        if release > requested_release:
            skipped.append({"note": id_, "reason": "release limited to preserve vowel duration"})
        releases[id_] = start + release

        clock = np.arange(length)
        weight = np.clip(np.minimum(clock / 3, (release - clock) / 3), 0., 1.)
        curve = phrase.get("gain_curve", [])
        gain = np.zeros(length)
        if curve:
            phrase_first, phrase_last = groups[str(phrase["first"])], groups[str(phrase["last"])]
            left, right = target_bounds[phrase_first[0]], target_bounds[phrase_last[-1] + 1]
            positions, levels = zip(*curve, strict=True)
            gain += np.interp((start + clock - left) / max(1, right - left), positions, levels)
        gain += settings.get("accent_db", 0)
        volume[start:end] *= 10 ** (np.clip(gain, -6, 6) * weight / 20)
        if release < length:
            volume[start:end] *= np.clip((release - clock) / 4, 0., 1.) ** 2

    shaped = {**query, "f0": f0.tolist(), "volume": volume.tolist(),
              "phonemes": [{**p, "frame_length": target_bounds[i + 1] - target_bounds[i]}
                           for i, p in enumerate(phonemes)]}
    spans(shaped)
    return shaped, {"grid": rows, "requested_vowel_frames": notes, "release_frames": releases, "limited": skipped}


def inspect_notes(document, compiled, query, rate, details=None):
    frames, groups = spans(query)
    ms = 1000 / rate
    voices = list(voice_groups(grid(document, compiled), query["phonemes"], groups))
    observed = []
    for i, (row, indexes, vowel) in enumerate(voices):
        note_id = row["id"]
        start = frames[indexes[0]]
        end = frames[indexes[-1] + 1]
        release = (details or {}).get("release_frames", {}).get(note_id, end)
        next_start = frames[voices[i + 1][1][0]] if i + 1 < len(voices) else frames[-1]
        onset = None if vowel is None else frames[vowel]
        observed.append({
            **row, "phonemes": [query["phonemes"][j]["phoneme"] for j in indexes],
            "consonant_frame": start, "vowel_frame": onset, "phoneme_end_frame": end,
            "release_frame": release,
            "vowel_minus_grid_ms": None if onset is None else round((onset - row["frame"]) * ms, 3),
            "consonant_lead_ms": None if onset is None else round((onset - start) * ms, 3),
            "vowel_window_ms": None if onset is None else round((release - onset) * ms, 3),
            "gap_to_next_sound_ms": round((next_start - release) * ms, 3),
            "target_vowel_frame": (details or {}).get("requested_vowel_frames", {}).get(note_id, row["frame"]),
        })
    return observed
