"""Exercise local audio analysis on the four-second synthesized fixture."""

import argparse
import json
from pathlib import Path

import librosa
import numpy as np
import scipy
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motion-report", type=Path, help="report.json from npm run verify")
    args = parser.parse_args()
    audio, sample_rate = librosa.load(ROOT / "public" / "fixtures" / "pulse.wav", sr=None)
    hop = 128
    envelope = librosa.onset.onset_strength(y=audio, sr=sample_rate, hop_length=hop)
    peaks, _ = find_peaks(envelope, distance=round(0.35 * sample_rate / hop),
                          prominence=0.18 * float(np.max(envelope)))
    onsets = librosa.frames_to_time(peaks, sr=sample_rate, hop_length=hop)
    # The initial pulse starts at the file boundary, outside the peak detector.
    expected = np.arange(0.5, 4.0, 0.5)
    if onsets.shape != expected.shape or not np.allclose(onsets, expected, rtol=0, atol=0.09):
        raise RuntimeError(f"Unexpected fixture onsets: {onsets}")
    if len(audio) != sample_rate * 4:
        raise RuntimeError("Fixture must contain four seconds of audio")
    result = {
        "versions": {"librosa": librosa.__version__, "numpy": np.__version__, "scipy": scipy.__version__},
        "sampleRateHz": int(sample_rate),
        "durationSeconds": len(audio) / sample_rate,
        "onsetsSeconds": np.round(onsets, 4).tolist(),
        "bpmFromMedianInterval": round(float(60 / np.median(np.diff(onsets))), 2),
    }
    if args.motion_report:
        report = json.loads(args.motion_report.read_text(encoding="utf-8"))
        fps = report["command"]["fps"]
        root_x = np.asarray(report["rootXByFrame"])
        turns, _ = find_peaks(np.abs(root_x), distance=fps // 2, prominence=0.35)
        turn_seconds = turns / fps
        expected_turns = np.arange(0.5, 4.0, 1.0)
        if turn_seconds.shape != expected_turns.shape or not np.allclose(
            turn_seconds, expected_turns, rtol=0, atol=1 / fps
        ):
            raise RuntimeError(f"Unexpected VMD extrema in capture: {turn_seconds}")
        offsets = [float(onsets[np.argmin(np.abs(onsets - turn))] - turn) for turn in turn_seconds]
        result["motion"] = {
            "source": str(args.motion_report),
            "rootTurnSeconds": turn_seconds.tolist(),
            "nearestAudioOnsetOffsetMs": (1000 * np.asarray(offsets)).round(1).tolist(),
        }
    output = ROOT / "out" / "audio-analysis.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
