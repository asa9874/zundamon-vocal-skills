"""Inspect a score or render a loudness-matched VOICEVOX performance comparison."""

import argparse
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parent
sys.path[:0] = [str(REPO / folder / "scripts") for folder in
                ("zundamon-vocal-tuning", "zundamon-vocal-mixing")]

from audio import estimate_pitch
from audio_io import load_audio, matched_levels, meters, write_audio
from engine import engine_session
from performance import apply_plan, grid, inspect_notes
from render import CREDIT, Render, read_json, write, write_json
from score import compile_score, midi_bytes

RATE = 48000


def synthesize(render, query):
    rate, audio = render.decode(query)
    if np.max(np.abs(audio)) >= 32766 / 32768:
        raise ValueError("VOICEVOX PCM clips. Lower the shared synthesis scale for both takes.")
    from math import gcd
    divisor = gcd(rate, RATE)
    stereo = np.repeat(resample_poly(audio, RATE // divisor, rate // divisor)[:, None], 2, axis=1)
    return stereo


def native_query(render, score):
    # Leave headroom for query volume accents in all A/B conditions.
    return {**render.query(score), "volumeScale": .7}


def quantile(values, q=.5):
    return round(float(np.quantile(values, q)), 3) if len(values) else None


def measurements(audio, document, score, query, rate, details=None):
    notes = inspect_notes(document, score, query, rate, details)
    mono = audio[:, 0]
    samples_per_frame = RATE / rate
    pitch = []
    acoustics = []
    for note in notes:
        if note["vowel_frame"] is None:
            continue
        left = round(note["vowel_frame"] * samples_per_frame)
        release = min(len(mono), round(note["release_frame"] * samples_per_frame))
        right = min(len(mono), round(note["phoneme_end_frame"] * samples_per_frame))
        length = release - left
        if length < .045 * RATE:
            continue
        center = left + length // 2
        radius = min(round(.023 * RATE), length // 4)
        segment = mono[center - radius:center + radius]
        mid_rms = float(np.sqrt(np.mean(segment ** 2)))
        expected = 440 * 2 ** ((note["midi"] - 69) / 12)
        found = estimate_pitch(segment, RATE, expected)
        cents = round(float(1200 * np.log2(found / expected)), 2) if found else None
        if cents is not None:
            pitch.append(abs(cents))
        step = round(.005 * RATE)
        threshold = max(.0015, mid_rms * .19)
        windows = np.arange(left, right - step + 1, step)
        loud = [int(start) for start in windows if np.sqrt(np.mean(mono[start:start + step] ** 2)) >= threshold]
        # Search within the assigned vowel. This is an acoustic energy proxy, not forced alignment.
        acoustic_start = round((loud[0] - left) * 1000 / RATE, 2) if loud else None
        acoustic_end = round((loud[-1] + step - left) * 1000 / RATE, 2) if loud else None
        db = round(float(20 * np.log10(max(1e-9, mid_rms))), 2)
        acoustics.append(db)
        note.update(vowel_mid_dbfs=db, center_pitch_error_cents=cents,
                    acoustic_attack_after_query_ms=acoustic_start,
                    acoustic_window_ms=None if acoustic_start is None else round(acoustic_end - acoustic_start, 2))
    ordinary = [n for n in notes if n["vowel_minus_grid_ms"] is not None]
    gaps = [n["gap_to_next_sound_ms"] for n in notes if n["vowel_frame"] is not None]
    errors = [abs(n["vowel_minus_grid_ms"]) for n in ordinary]
    return {
        "seconds": round(len(audio) / RATE, 4), "measurements": {
            "median_abs_center_cents": quantile(pitch), "pitch_windows_tracked": len(pitch),
            "median_abs_vowel_grid_ms": quantile(errors), "p90_abs_vowel_grid_ms": quantile(errors, .9),
            "median_vowel_window_ms": quantile([n["vowel_window_ms"] for n in ordinary]),
            "p90_gap_to_next_sound_ms": quantile(gaps, .9),
            "inter_vowel_rms_sd_db": round(float(np.std(acoustics)), 3) if acoustics else None,
            "quiet_center_windows": sum(db < -50 for db in acoustics),
            "audible_vowel_windows": sum(n.get("acoustic_window_ms") is not None for n in ordinary),
            "ordinary_vowels": len(ordinary), "limited_edits": (details or {}).get("limited", []),
        }, "notes": notes,
    }


def raw_hash(data):
    return hashlib.sha256(np.asarray(data, dtype="<f4").tobytes()).hexdigest()


def encode_comparison(tracks, output, suffix, target=-20.):
    gains, level = matched_levels(tracks.values(), RATE, target)
    rendered = {}
    for (name, track), gain in zip(tracks.items(), gains, strict=True):
        path = output / f"{name}{suffix}.mp3"
        write_audio(path, track * gain, RATE, CREDIT)
        decoded = load_audio(path, RATE, 2)
        rendered[name] = {"file": path.name, "seconds": round(len(decoded) / RATE, 4),
                          "gain_db": round(float(20 * np.log10(gain)), 3), **meters(decoded, RATE)}
    return dict(zip(tracks, gains, strict=True)), {"target_lufs": target, "matched_lufs": level, "files": rendered}


def write_pair(tracks, folder, backing=None):
    gains, dry = encode_comparison(tracks, folder, "-dry")
    out = {"unaccompanied": dry}
    if backing is not None:
        length = len(next(iter(tracks.values())))
        if any(len(track) != length for track in tracks.values()) or abs(len(backing) - length) > RATE:
            raise ValueError("Backing must share the score's start and duration")
        backing = np.pad(backing[:length], ((0, max(0, length - len(backing))), (0, 0)))
        level = meters(backing, RATE)["integrated_lufs"]
        if level is None:
            raise ValueError("Backing was silent or too short to meter")
        background = backing * 10 ** ((-25.5 - level) / 20)
        mixtures = {k: v * gains[k] + background for k, v in tracks.items()}
        _, out["backed"] = encode_comparison(mixtures, folder, "-backed")
        out["backing_pcm_sha256"] = raw_hash(backing)
    return out


def command_parser(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--engine", default="http://127.0.0.1:50021")
    parser.add_argument("--engine-exe", type=Path)
    parser.add_argument("--style", type=int, help="Optional VOICEVOX decoder style ID")
    parser.add_argument("--teacher", type=int, help="Optional VOICEVOX query teacher style ID")
    return parser


def main():
    parser = command_parser(__doc__)
    parser.add_argument("mode", choices=("inspect", "render"))
    parser.add_argument("score", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--backing", type=Path)
    args = parser.parse_args()
    if args.mode == "render" and not args.plan:
        parser.error("render requires --plan")
    args.out.mkdir(parents=True, exist_ok=True)
    document = read_json(args.score)
    with engine_session(args.engine, args.engine_exe, args.out / "engine.log") as engine:
        info = engine.inspect(args.style, args.teacher)
        run = Render(engine, info, args.out / ".voicevox-cache")
        score = compile_score(document, run.rate)
        guide = native_query(run, score)
        report = {"engine": info, "beat_grid": grid(document, score),
                  "engine_notes": inspect_notes(document, score, guide, run.rate)}
        if args.mode == "render":
            plan = read_json(args.plan)
            changed, details = apply_plan(guide, document, score, run.rate, plan)
            tracks = {"a": synthesize(run, guide), "b": synthesize(run, changed)}
            report["a"] = measurements(tracks["a"], document, score, guide, run.rate)
            report["b"] = measurements(tracks["b"], document, score, changed, run.rate, details)
            background = load_audio(args.backing, RATE, 2) if args.backing else None
            report["audio"] = write_pair(tracks, args.out, background)
            write_json(args.out / "plan.json", plan)
            write(args.out / "melody.mid", midi_bytes(document))
        write_json(args.out / "analysis.json", report)


if __name__ == "__main__":
    main()
