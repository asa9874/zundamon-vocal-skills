"""Prepare QUAPPA-EL's local PMX and write the Bean Step VMD and WAV."""

import argparse
import hashlib
import math
import struct
import wave
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".cache" / "zundamon"
ARCHIVE_HASH = "aed0bd1a4db6664b1f1caf0ebc1aeb57a9b10e0745530e3f48be0b43671b155b"
BEAT = 0.5
BEATS = 16
SAMPLE_RATE = 44100


def prepare_model(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE_HASH:
        raise ValueError("Expected QUAPPA-EL's EL-FPr240_v1_0_5.zip")
    ASSETS.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, metadata_encoding="cp932") as source:
        (ASSETS / "zundamon.pmx").write_bytes(source.read("EL-FPr240/ずんだもん(一般公開版).pmx"))
        (ASSETS / "readme.pdf").write_bytes(source.read("EL-FPr240/readme.pdf"))
        for entry in source.namelist():
            parts = PurePosixPath(entry).parts
            if len(parts) == 4 and parts[:2] == ("EL-FPr240", "Textures") and entry.endswith(".png"):
                target = ASSETS.joinpath(*parts[1:])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read(entry))


def quaternion(pitch, yaw, roll):
    x, y, z = (math.radians(angle) / 2 for angle in (pitch, yaw, roll))
    sx, sy, sz = map(math.sin, (x, y, z))
    cx, cy, cz = map(math.cos, (x, y, z))
    return (
        sx * cy * cz - cx * sy * sz,
        cx * sy * cz + sx * cy * sz,
        cx * cy * sz - sx * sy * cz,
        cx * cy * cz + sx * sy * sz,
    )


# Each beat has a distinct silhouette: wave, alternating side steps, two cross
# accents, a quarter-turn return, and a peace-sign pose. Foot offsets are IK targets.
# Columns are beat, hip x/yaw, stage-left foot x/y/z, stage-right foot x/y/z,
# and left/right arm lift, reach and elbow bend.
POSES = [
    (0,    0.00,   0, (0.2, 0, 0),     (-0.2, 0, 0),   (-24, 17, 29), (-20, 16, 34)),
    (1,    0.12,  -6, (0.2, 0, 0),     (-0.2, 0, 0),   (-20, 17, 39), (57, 10, 70)),
    (2,    0.80,  -8, (1.85, 0, 0),    (-0.2, 0, 0),   (26, 21, 29),  (48, 13, 92)),
    (3,    0.43,   3, (1.85, 0, 0),    (0.58, 0, -0.4),(18, 40, 54),  (67, 12, 45)),
    (4,   -0.73,   9, (0.45, 0, 0),    (-1.67, 0, 0),  (69, 13, 52),  (-16, 26, 37)),
    (5,   -0.34,  -3, (-0.62, 0, -0.4),(-1.67, 0, 0),  (50, 9, 84),   (-24, 24, 41)),
    (6,    0.44, -12, (1.20, 0, -0.22),(-0.2, 0, 0.1), (40, 15, 27),  (6, 48, 60)),
    (7,    0.04,   0, (0.33, 0, 0),    (-0.33, 0, 0),  (11, 62, 56),  (11, 62, 56)),
    (8,   -0.58,  15, (0.15, 0, 0),    (-1.52, 0, -0.45),(-22, 32, 55),(83, 22, 26)),
    (9,   -0.10,   6, (0.15, 0, 0),    (-0.58, 0, -0.3),(13, 38, 42),  (34, 33, 42)),
    (10,   0.65, -16, (1.46, 0, -0.4), (-0.28, 0, 0),  (80, 21, 27),  (-23, 31, 53)),
    (11,   0.39, -27, (1.46, 0, -0.4), (-0.18, 0, 0.6),(24, 18, 42),  (4, 27, 43)),
    (12,  -0.42,  30, (0.75, 0, 0.48), (-0.8, 0, -0.5),(24, 14, 43), (65, 22, 34)),
    (13,  -0.27,  16, (0.42, 0, 0.15), (-0.8, 0, -0.5),(23, 45, 50),  (21, 46, 48)),
    (14,   0.12,  -4, (0.39, 0, -0.4), (-0.35, 0, 0.2),(42, 10, 40),  (46, 15, 54)),
    (15,   0.20,  -6, (0.39, 0, -0.4), (-0.35, 0, 0.2),(-18, 19, 55), (54, 21, 90)),
    (16,   0.20,  -6, (0.39, 0, -0.4), (-0.35, 0, 0.2),(-18, 19, 55), (54, 21, 90)),
]


def interpolate_pose(a, b, fraction):
    return tuple(x + (y - x) * fraction for x, y in zip(a, b))


def write_motion():
    records = []
    zero = (0, 0, 0)
    # Linear Bézier channels. The motion curves are baked at every VMD frame.
    interpolation = bytes([20] * 8 + [107] * 8) * 4
    face = {"まばたき": [], "笑い": [], "にこり": [], "ワ": [], "右手チョキ": [], "ウィンク": []}

    def bone(name, frame, position=zero, angles=zero):
        name_bytes = name.encode("cp932")
        if len(name_bytes) > 15:
            raise ValueError(f"VMD bone name is too long: {name}")
        records.append(struct.pack("<15sI7f", name_bytes, frame, *position, *quaternion(*angles))
                       + interpolation)

    for frame in range(round(BEATS * BEAT * 30) + 1):
        beat = frame / (30 * BEAT)
        start = min(int(beat), BEATS - 1)
        fraction = beat - start
        eased = 0.5 - 0.5 * math.cos(math.pi * fraction)
        _, hip, yaw, left_foot, right_foot, left_arm, right_arm = POSES[start]
        _, next_hip, next_yaw, next_left, next_right, next_la, next_ra = POSES[start + 1]
        finish = min(1, max(0, beat - 15))
        bounce = (1 - finish) * math.cos(beat * math.tau)
        hip_x = hip + (next_hip - hip) * eased
        yaw += (next_yaw - yaw) * eased
        bone("センター", frame, (hip_x, -0.31 - 0.19 * bounce, 0), (0, yaw * 0.42, -hip_x * 3))
        bone("上半身", frame, (0, 0, 0), (2.5 * bounce, yaw * 0.52, -hip_x * 8))
        bone("上半身2", frame, (0, 0, 0), (-2, yaw * 0.25, -hip_x * 3))
        bone("頭", frame, zero, (-3 + 2 * bounce, -yaw * 0.42, hip_x * 6 - 3 * finish))
        for side, sign, stride, stride_end, arm, arm_end in (
            ("左", 1, left_foot, next_left, left_arm, next_la),
            ("右", -1, right_foot, next_right, right_arm, next_ra),
        ):
            x, y, z = interpolate_pose(stride, stride_end, eased)
            distance = math.hypot(stride_end[0] - stride[0], stride_end[2] - stride[2])
            lift = min(0.92, 0.6 * distance) * math.sin(math.pi * fraction) ** 2
            bone(side + "足ＩＫ", frame, (x, y + lift, z), (-4 * lift, yaw * 0.35 - sign * 7, 0))
            raise_arm, reach, fold = interpolate_pose(arm, arm_end, eased)
            bone(side + "肩", frame, zero, (0, sign * reach * 0.17, sign * raise_arm * 0.067))
            bone(side + "腕", frame, zero, (sign * 3, sign * reach, sign * (raise_arm + 2 * bounce)))
            bone(side + "ひじ", frame, zero, (0, sign * fold * 0.46, sign * fold * 0.59))
            bone(side + "手首", frame, zero, (3 * bounce, -sign * 11, sign * (4 + 7 * bounce)))

        def accent(center, width):
            return max(0, 1 - abs(beat - center) / width)

        face["まばたき"].append(max(accent(2.7, 0.28), accent(7.43, 0.27), accent(11.5, 0.29)))
        face["笑い"].append(0.18 + 0.48 * accent(8.04, 0.6))
        face["にこり"].append(0.5)
        face["ワ"].append(0.23 + 0.48 * max(accent(1, 0.65), accent(8, 0.6), accent(14.9, 1)))
        face["右手チョキ"].append(min(1, max(0, 2 * (beat - 13.8))))
        face["ウィンク"].append(0.90 * accent(15.15, 0.65))

    morphs = [
        struct.pack("<15sIf", name.encode("cp932"), frame, value)
        for name, track in face.items() for frame, value in enumerate(track)
    ]
    with (ASSETS / "bean-step.vmd").open("wb") as stream:
        stream.write(struct.pack("<30s20sI", b"Vocaloid Motion Data 0002", "ずんだもん".encode("cp932"), len(records)))
        stream.writelines(records)
        stream.write(struct.pack("<I", len(morphs)))
        stream.writelines(morphs)
        stream.write(struct.pack("<4I", 0, 0, 0, 0))  # camera, light, shadow, IK visibility


def write_audio():
    rng = np.random.default_rng(420)
    mix = np.zeros((round(BEATS * BEAT * SAMPLE_RATE), 2))

    def add(beat, seconds, voice, volume, pan=0):
        start = round(beat * BEAT * SAMPLE_RATE)
        count = min(round(seconds * SAMPLE_RATE), len(mix) - start)
        t = np.arange(count) / SAMPLE_RATE
        signal = voice(t) * volume * np.minimum(t / 0.003, 1)
        mix[start:start + count, 0] += signal * np.sqrt((1 - pan) / 2)
        mix[start:start + count, 1] += signal * np.sqrt((1 + pan) / 2)

    def note(beat, pitch, duration, volume, pan, tone="bell"):
        hz = 440 * 2 ** ((pitch - 69) / 12)

        def voice(t):
            phase = math.tau * hz * t
            if tone == "bass":
                return (np.sin(phase) + 0.24 * np.sin(2 * phase)) * np.exp(-8 * t)
            return np.sin(phase + 0.75 * np.sin(2.01 * phase) * np.exp(-16 * t)) * np.exp(-11 * t)

        add(beat, duration, voice, volume, pan)

    for beat in range(BEATS):
        if beat % 4 in (0, 2) or beat in (5, 11, 15):
            add(beat, 0.24, lambda t: np.sin(math.tau * (46 * t + 1.9 * (1 - np.exp(-28 * t))))
                * np.exp(-17 * t), 0.64)
        if beat % 4 in (1, 3):
            add(beat + 0.018, 0.17, lambda t: (0.73 * rng.uniform(-1, 1, size=t.size)
                + 0.25 * np.sin(math.tau * 175 * t)) * np.exp(-27 * t), 0.38, 0.06)
        for offset, level in ((0.03, 0.09), (0.54, 0.14)):
            add(beat + offset, 0.070, lambda t: np.diff(rng.uniform(-1, 1, size=t.size + 1))
                * np.exp(-92 * t), level, -0.42 if offset < 0.1 else 0.31)
    for bar, (root, chord) in enumerate([(36, (55, 59, 64)), (33, (55, 60, 64)),
                                        (38, (57, 60, 65)), (31, (55, 59, 65))]):
        for offset, interval in ((0, 0), (0.76, 12), (1.55, 7), (2.53, 0), (3.25, 12)):
            note(4 * bar + offset, root + interval, 0.38, 0.40 if offset == 0 else 0.30, 0, "bass")
        for beat in (0.53, 1.55, 2.54, 3.55):
            for index, pitch in enumerate(chord):
                note(4 * bar + beat + index * 0.014, pitch, 0.29, 0.085, (index - 1) * 0.4)
    for beat, pitch in [(0.5, 76), (1, 79), (1.5, 74), (2.5, 76), (3.25, 72),
                        (4.25, 72), (4.75, 76), (5.5, 79), (6.5, 81), (7.25, 76),
                        (8, 77), (8.5, 81), (9, 84), (9.75, 77), (10.5, 76), (11.5, 74),
                        (12, 71), (12.75, 74), (13.25, 79), (14, 77), (14.5, 74), (15, 72)]:
        note(beat, pitch, 0.45, 0.28, 0.07)
        note(beat + 0.37, pitch, 0.26, 0.055, -0.46)
    fade = round(0.23 * SAMPLE_RATE)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    mix *= 0.87 / np.max(np.abs(mix))
    with wave.open(str(ASSETS / "bean-step.wav"), "wb") as stream:
        stream.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        stream.writeframes(np.round(mix * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    prepare_model(args.archive)
    write_motion()
    write_audio()
    print(ASSETS)
