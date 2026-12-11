"""Render feature ablations and the fixed seven-song A/B corpus with local VOICEVOX."""

from collections import OrderedDict
from pathlib import Path

from corpus import backing_for, document_for
from performance import apply_plan
from render_performance import (
    RATE, SKILL, Render, command_parser, compile_score, engine_session,
    measurements, midi_bytes, native_query, raw_hash, read_json, synthesize, write, write_json, write_pair,
)


def legacy_take(run, source, compiled, guide, decision):
    label = decision.get("profile", "default")
    if label == "default":
        return guide
    working_score, working_query, timing = compiled, guide, None
    if decision.get("humanize", False):
        working_score, working_query, timing = run.prepare_human(compiled, source, guide, decision["strength"])
    _, outcome = run.performance("existing", working_score, source, working_query, label,
                                 decision["strength"], timing=timing)
    return outcome[1]


def query_comparison(guide, shaped):
    first = [(p["note_id"], p["phoneme"]) for p in guide["phonemes"]]
    second = [(p["note_id"], p["phoneme"]) for p in shaped["phonemes"]]
    if first != second or len(guide["f0"]) != len(shaped["f0"]):
        raise ValueError("Score-preserving treatment changed phoneme identity or total frames")
    return {
        "equal_phoneme_sequence": True,
        "duration_changes": sum(a["frame_length"] != b["frame_length"]
                                for a, b in zip(guide["phonemes"], shaped["phonemes"], strict=True)),
        "frame_count": len(guide["f0"]),
    }


def render_genres(run, songs, a, b, result):
    for slug, entry in songs.items():
        folder = result / "genres" / slug
        doc = document_for(entry)
        score = compile_score(doc, run.rate)
        guide = native_query(run, score)
        a_query = legacy_take(run, doc, score, guide, a[slug])
        b_query, details = apply_plan(guide, doc, score, run.rate, b[slug])
        tracks = {"a": synthesize(run, a_query), "b": synthesize(run, b_query)}
        accompaniment = backing_for(entry, doc, len(tracks["a"]) / RATE)
        report = {
            "engine": run.info,
            "controls": {"a": a[slug], "b": b[slug], "same_synthetic_backing": True,
                         "mix": "shared 48 kHz bus, static loudness matching, no creative vocal FX"},
            "engine_baseline_frames": len(guide["f0"]),
            "a": {**measurements(tracks["a"], doc, score, a_query, run.rate),
                  "query": query_comparison(guide, a_query), "pcm_sha256": raw_hash(tracks["a"])},
            "b": {**measurements(tracks["b"], doc, score, b_query, run.rate, details),
                  "query": query_comparison(guide, b_query), "pcm_sha256": raw_hash(tracks["b"])},
            "audio": write_pair(tracks, folder, accompaniment),
        }
        write_json(folder / "analysis.json", report)
        write_json(folder / "score.json", doc)
        write(folder / "melody.mid", midi_bytes(doc))
        print(f"{slug}: {report['a']['seconds']:.2f}s, 4 MP3s", flush=True)


def merged_plan(*parts):
    result = {}
    notes = {}
    phrases = {}
    for part in parts:
        if "pcenter" in part:
            result["pcenter"] = part["pcenter"]
        for note, controls in part.get("notes", {}).items():
            notes.setdefault(note, {}).update(controls)
        for phrase in part.get("phrases", []):
            key = (phrase["first"], phrase["last"])
            phrases.setdefault(key, {}).update(phrase)
    return {**result, "notes": notes, "phrases": list(phrases.values())}


def ablation_parts(doc):
    first, second, third, fourth = doc["phrases"]
    p = {"pcenter": "vowel_on_grid", "notes": {
        second["notes"][0]: {"consonant_delta_frames": 2, "reason": "Give the opening /k/ a clearer attack"},
        third["notes"][0]: {"consonant_delta_frames": 1, "reason": "Preserve the vowel anchor on the hook pickup"},
        fourth["notes"][3]: {"consonant_delta_frames": 1, "reason": "Define the onset of ほどける"},
    }}
    a = {"notes": {
        first["notes"][1]: {"release_ratio": .67, "reason": "Separate the repeated G and mark the pickup"},
        first["notes"][4]: {"release_ratio": .64, "reason": "Lighten the center of the phrase"},
        second["notes"][3]: {"release_ratio": .66, "reason": "Give the leap room before the answer"},
        third["notes"][4]: {"release_ratio": .72, "reason": "Release the short high response"},
    }}
    f = {"phrases": [
        {"first": first["first"], "last": first["last"], "breath_ms": 445,
         "reason": "Leave space after the first thought"},
        {"first": third["first"], "last": third["last"], "breath_ms": 395,
         "reason": "Clear the end of the hook before the final line"},
    ]}
    d = {"phrases": [
        {"first": second["first"], "last": second["last"], "gain_curve": [[0, -2], [.43, 2.8], [1, -2.5]],
         "reason": "Build through the climb, then settle into the next pickup"},
        {"first": fourth["first"], "last": fourth["last"], "gain_curve": [[0, -2], [.60, 3.9], [1, -3.6]],
         "reason": "Crest in the last phrase and taper the held ending"},
    ], "notes": {
        first["notes"][1]: {"accent_db": 3.2, "reason": "Accent the first stable arrival"},
        first["notes"][5]: {"accent_db": -2.4, "reason": "Keep the penultimate mora light"},
        third["notes"][3]: {"accent_db": 3.8, "reason": "Let the melodic peak carry the word"},
    }}
    m = {"phrases": [
        {"first": third["first"], "last": third["last"], "offset_ms": 75, "entry_notes": 3,
         "reason": "Lay back at the hook entry, then recover the written pulse"},
        {"first": fourth["first"], "last": fourth["last"], "offset_ms": -34, "entry_notes": 2,
         "reason": "Let the final line lead into the resolution"},
    ], "notes": {
        second["notes"][3]: {"offset_ms": -27, "reason": "Anticipate the upper answer over the backbeat"},
    }}
    return OrderedDict((
        ("base", {}), ("phonemes", p), ("articulation", a), ("phrasing", f),
        ("dynamics", d), ("microtiming", m), ("timing-and-phrasing", merged_plan(p, a, f)),
        ("with-dynamics", merged_plan(p, a, f, d)), ("all", merged_plan(p, a, f, d, m)),
    ))


def render_ablations(run, song, result):
    folder = result / "ablation"
    doc = document_for(song)
    score = compile_score(doc, run.rate)
    guide = native_query(run, score)
    tracks, results = {}, {}
    plans = ablation_parts(doc)
    for name, plan in plans.items():
        active, diagnostics = (guide, None) if name == "base" else apply_plan(guide, doc, score, run.rate, plan)
        audio = synthesize(run, active)
        tracks[name] = audio
        results[name] = {**measurements(audio, doc, score, active, run.rate, diagnostics),
                         "query": query_comparison(guide, active), "pcm_sha256": raw_hash(audio)}
        print(f"ablation {name}: {results[name]['seconds']}s", flush=True)
    full = backing_for(song, doc, len(tracks["base"]) / RATE)
    write_json(folder / "analysis.json", {"engine": run.info, "variants": results,
                                        "audio": write_pair(tracks, folder, full)})
    write_json(folder / "plans.json", plans)
    write_json(folder / "score.json", doc)
    write(folder / "melody.mid", midi_bytes(doc))


def main():
    parser = command_parser(__doc__)
    parser.add_argument("--decisions-a", type=Path)
    parser.add_argument("--decisions-b", type=Path)
    parser.add_argument("--only", choices=("ablation", "genres"))
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    if args.only != "ablation" and not (args.decisions_a and args.decisions_b):
        parser.error("Genre synthesis requires --decisions-a and --decisions-b")
    args.out.mkdir(parents=True, exist_ok=True)
    songs = read_json(SKILL / "assets/corpus.json")
    with engine_session(args.engine, args.engine_exe, args.out / "engine.log") as engine:
        run = Render(engine, engine.inspect(args.style, args.teacher), args.cache or args.out / ".voicevox-cache")
        if args.only != "genres":
            render_ablations(run, songs["j-pop"], args.out)
        if args.only != "ablation":
            render_genres(run, songs, read_json(args.decisions_a), read_json(args.decisions_b), args.out)


if __name__ == "__main__":
    main()
