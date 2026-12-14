"""Generate the original PMX 2.0, VMD 0002 and WAV smoke-test assets."""

import math
import struct
import wave
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "public" / "fixtures"
DURATION = 4
SAMPLE_RATE = 22050


def packed(layout, *values):
    return struct.pack("<" + layout, *values)


def pmx_text(value):
    encoded = value.encode("utf-8")
    return packed("i", len(encoded)) + encoded


def pmx_model():
    # Boxes with split face normals, grouped by material. Each vertex is BDEF1.
    vertices, indices, materials = [], [], []

    def boxes(name, color, parts):
        start = len(indices)
        for center, size, bone in parts:
            for axis in range(3):
                tangent, bitangent = (axis + 1) % 3, (axis + 2) % 3
                for side in (-1, 1):
                    first = len(vertices)
                    normal = [0, 0, 0]
                    normal[axis] = side
                    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        position = list(center)
                        position[axis] += side * size[axis] / 2
                        position[tangent] += u * size[tangent] / 2
                        position[bitangent] += v * size[bitangent] / 2
                        vertices.append(packed("8fBbf", *position, *normal, (u+1)/2, (v+1)/2, 0, bone, 1))
                    order = (0, 1, 2, 0, 2, 3) if side > 0 else (0, 2, 1, 0, 3, 2)
                    indices.extend(first + index for index in order)
        materials.append(
            pmx_text(name) * 2
            + packed("11fB5fbbBBB", *color, 1, 0.12, 0.12, 0.12, 12,
                     *(component * 0.38 for component in color), 1, 0, 0, 0, 1, 0,
                     -1, -1, 0, 1, 0)
            + pmx_text("")
            + packed("i", len(indices) - start)
        )

    boxes("Ceramic", (0.29, 0.78, 0.87), [
        ((0, 3.15, 0), (1.70, 1.15, 1.25), 0),
        ((0, 1.87, 0), (1.16, 1.23, 0.93), 0),
        ((0.96, 1.98, 0), (0.38, 1.04, 0.40), 1),
        ((-0.89, 1.94, 0), (0.36, 0.98, 0.41), 0),
    ])
    boxes("Graphite", (0.12, 0.18, 0.27), [
        ((0, 3.16, -0.63), (1.36, 0.57, 0.13), 0),
        ((0.34, 0.66, 0), (0.45, 1.17, 0.57), 0),
        ((-0.34, 0.66, 0), (0.45, 1.17, 0.57), 0),
    ])
    boxes("Amber", (1.0, 0.64, 0.20), [
        ((0.29, 3.17, -0.71), (0.21, 0.21, 0.04), 0),
        ((-0.29, 3.17, -0.71), (0.21, 0.21, 0.04), 0),
        ((0, 2.11, -0.48), (0.39, 0.27, 0.11), 0),
        ((-0.14, 3.96, 0.09), (0.14, 0.68, 0.17), 2),
        ((-0.14, 4.33, 0.09), (0.25, 0.24, 0.25), 2),
    ])

    def bone(name, position, parent):
        return pmx_text(name) * 2 + packed("3fbIH3f", *position, parent, 0, 0x001E, 0, 0.4, 0)

    def body(name, bone_index, position, size, mode):
        return pmx_text(name) * 2 + packed(
            "bBH B 14f B", bone_index, 0, 0, 0, size, size, size,
            *position, 0, 0, 0, 1, 0.15, 0.2, 0, 0.45, mode,
        )

    joint = pmx_text("Spring") * 2 + packed(
        "Bbb24f", 0, 0, 1,
        -0.14, 3.62, 0.09, 0, 0, 0,  # pivot and rotation
        0, 0, 0, 0, 0, 0,  # locked translation
        -1.25, -0.25, -1.25, 1.25, 0.25, 1.25,  # rotation limits
        0, 0, 0, 24, 5, 24,  # springs
    )
    return b"".join([
        b"PMX ", packed("f9B", 2.0, 8, 1, 0, 2, 1, 1, 1, 1, 1),
        pmx_text("Orbit") * 2, pmx_text("Original MMD development fixture") * 2,
        packed("i", len(vertices)), *vertices, packed("i", len(indices)),
        packed(f"{len(indices)}H", *indices), packed("i", 0),
        packed("i", len(materials)), *materials, packed("i", 3),
        bone("Root", (0, 0, 0), -1),
        bone("Arm", (0.96, 2.46, 0), 0),
        bone("Antenna", (-0.14, 3.62, 0.09), 0),
        packed("3i", 0, 0, 2),  # zero morphs, zero display frames, two bodies
        body("Anchor", 0, (-0.14, 3.51, 0.09), 0.15, 0),
        body("Tip", 2, (-0.14, 4.17, 0.09), 0.18, 1),
        packed("i", 1), joint,
    ])


def vmd_motion():
    # The VMD clock is 30 fps. Use ASCII bone names for Shift-JIS compatibility.
    keyframes = []
    interpolation = bytes([20] * 8 + [107] * 8) * 4
    for frame, x, tilt, swing in [
        (0, 0, 0, 0), (15, 0.68, -0.18, 0.85), (30, 0, 0.06, 0.1),
        (45, -0.68, 0.18, 1.2), (60, 0, 0, 0.3), (75, 0.70, -0.20, 1.1),
        (90, 0, 0, 0.2), (105, -0.58, 0.16, 0.95), (120, 0, 0, 0),
    ]:
        for name, position, angle in [("Root", (x, 0, 0), tilt), ("Arm", (0, 0, 0), swing)]:
            keyframes.append(
                packed("15sI7f", name.encode("ascii"), frame, *position,
                       0, 0, math.sin(angle / 2), math.cos(angle / 2)) + interpolation
            )
    return b"".join([
        packed("30s20sI", b"Vocaloid Motion Data 0002", b"Orbit", len(keyframes)),
        *keyframes, packed("5I", 0, 0, 0, 0, 0),
    ])


def write_audio():
    frames = bytearray()
    for index in range(DURATION * SAMPLE_RATE):
        beat, phase = divmod(index / SAMPLE_RATE, 0.5)
        fundamental = (110, 130.81, 146.83, 164.81)[int(beat) % 4]
        bass = math.sin(math.tau * fundamental * phase) * math.exp(-9 * phase)
        click = math.sin(math.tau * 1500 * phase) * math.exp(-100 * phase)
        attack = min(1, phase / 0.004)
        frames += packed("h", round(32767 * attack * (0.30 * bass + 0.42 * click)))
    with wave.open(str(ASSETS / "pulse.wav"), "wb") as audio:
        audio.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        audio.writeframes(frames)


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "orbit.pmx").write_bytes(pmx_model())
    (ASSETS / "orbit.vmd").write_bytes(vmd_motion())
    write_audio()
