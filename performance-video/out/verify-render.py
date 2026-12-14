import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "out" / "zundamon-genre-comparison.mp4"
FPS = 60
RATE = 12000
SPAN = 1200


def call(program, *args):
    return subprocess.check_output([program, *map(str, args)])


def decode(path):
    data = call("ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", 1,
                "-ar", RATE, "-f", "f32le", "pipe:1")
    return np.frombuffer(data, dtype="<f4").astype(float)


def cursor_counts(frame, x):
    data = call("ffmpeg", "-v", "error", "-ss", f"{(frame+.2)/FPS:.6f}", "-i", VIDEO,
                "-frames:v", 1, "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1")
    pixels = np.frombuffer(data, dtype="uint8").reshape(1080, 1920, 3)
    clips = [pixels[y:y + 105, x - 6:x + 7] for y in (279, 542)]
    return [np.max(np.sum((clip[:, :, 0] > 191) & (clip[:, :, 1] > 208) &
                          (clip[:, :, 2] > 153), axis=0)) for clip in clips]


def measure_track(audio, item, start_frame):
    original = decode(ROOT / "public" / item["src"])
    source = original[RATE:min(len(original) - RATE, RATE * 12)]
    at = round(start_frame * RATE / FPS) + RATE
    candidate = audio[at - SPAN:at + len(source) + SPAN]
    coefficients = correlate(candidate, source, mode="valid", method="fft")
    offset = int(np.argmax(coefficients))
    window = candidate[offset:offset + len(source)]
    similarity = np.dot(source, window)/(np.linalg.norm(source) * np.linalg.norm(window))
    assert similarity > .97, (item["src"], similarity)
    assert abs(offset - SPAN) < RATE * .050, (item["src"], offset - SPAN)
    return similarity, (offset - SPAN) * 1000 / RATE


def main():
    meta = json.loads(call("ffprobe", "-v", "error", "-show_streams", "-show_format",
                           "-of", "json", VIDEO))
    streams = {s["codec_type"]: s for s in meta["streams"]}
    image = streams["video"]
    assert (image["width"], image["height"], image["r_frame_rate"], image["codec_name"]) == (1920, 1080, "60/1", "h264")
    assert streams["audio"]["codec_name"] == "aac" and streams["audio"]["channels"] == 2
    segments = json.loads((ROOT / "src/generated/episodes.json").read_text(encoding="utf-8"))
    audio = decode(VIDEO)
    report = []
    current = 0
    for segment in segments:
        a, b = segment["tracks"]
        axis_seconds = max(a["seconds"], b["seconds"])
        a_start = current + 42
        a_end = a_start + math.ceil(a["seconds"] * FPS)
        b_start = a_end + 33
        b_end = b_start + math.ceil(b["seconds"] * FPS)
        segment_result = {"id": segment["id"], "frame": current, "audio": []}
        gap = audio[round((a_end + 8) * RATE / FPS):round((b_start - 8) * RATE / FPS)]
        assert np.sqrt(np.mean(gap**2)) < .002, segment["id"]
        for index, (item, start) in enumerate(((a, a_start), (b, b_start))):
            correlation, offset_ms = measure_track(audio, item, start)
            expected_x = round(112 + 1696 * 5 / axis_seconds)
            if "--audio-only" not in sys.argv:
                counts = cursor_counts(start + 300, expected_x)
                assert counts[index] > 65 and counts[1 - index] < 30, (segment["id"], index, counts)
            segment_result["audio"].append({"correlation": round(correlation, 5),
                                             "offset_ms": round(offset_ms, 2)})
        report.append(segment_result)
        print(segment_result, flush=True)
        current = b_end + 39
    assert int(image["nb_frames"]) == current
    assert abs(float(meta["format"]["duration"]) - current / FPS) < 1 / FPS
    print(f"Verified all 28 takes, 14 handoffs, {current} frames and {current/FPS:.3f} seconds.")


if __name__ == "__main__":
    main()
