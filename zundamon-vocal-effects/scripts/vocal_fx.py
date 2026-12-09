"""Apply creative pitch, modulation, tone and space effects to a vocal."""

import argparse
from collections.abc import Callable
from dataclasses import dataclass, field
import json
from pathlib import Path

import numpy as np

from effects import (RATE, bitcrush, chorus, chop, echoes, formant_only, hall,
                     octaves, pitch, radio, reverse_swell, ring, vocoder)
from playful_fx import (auto_pan, broken_signal, cartoon, freeze, reverse_voice, tape, vinyl_stop)
from scene_fx import (announcer, behind_door, censor, ghost, helmet, pa_speaker, underwater, walkie, whisper)
from audio_io import load_audio, matched_levels, meters, write_audio
from context import db, rms
from dsp import smoothstep


CREDIT = 'VOICEVOX:ずんだもん'


@dataclass(frozen=True)
class Preset:
    render: Callable
    mix: float
    settings: dict = field(default_factory=dict)


# A numeric value is described by (default, minimum, maximum). Strings are enumerations.
PRESETS = {
    'radio': Preset(radio, .96, {'low': (410., 100, 2200), 'high': (2800., 500, 7500),
                                 'drive': (13., 0, 30)}),
    'bitcrush': Preset(bitcrush, .91, {'bits': (5, 3, 16), 'rate': (4600., 1400, 24000)}),
    'giant': Preset(pitch, 1., {'semitones': (-8., -12, 12), 'formant': ('shifted', 'preserved')}),
    'chipmunk': Preset(pitch, 1., {'semitones': (8., -12, 12), 'formant': ('shifted', 'preserved')}),
    'formant': Preset(formant_only, 1., {'semitones': (-5., -9, 9)}),
    'octaves': Preset(octaves, .77, {'lower': (-2., -20, 6), 'upper': (-3., -20, 6)}),
    'chorus': Preset(chorus, .66, {'depth_ms': (5.8, 0, 12), 'rate': (.86, .12, 3.5)}),
    'vocoder': Preset(vocoder, .94, {'root': (48, 40, 66), 'bands': (22, 12, 40)}),
    'ring': Preset(ring, .89, {'hz': (83., 18, 1200)}),
    'ping-pong': Preset(echoes, .59, {'beats': (.75, .125, 2), 'feedback': (.57, 0, .9),
                                     'repeats': (4, 1, 6)}),
    'hall': Preset(hall, .64, {'decay': (3.15, .45, 5), 'predelay_ms': (47., 0, 135)}),
    'reverse': Preset(reverse_swell, .72, {'decay': (1.5, .45, 3.5)}),
    'stutter': Preset(chop, .97, {'beats': (.25, .125, 1), 'duty': (.64, .2, .96)}),
    'walkie': Preset(walkie, 1., {'static': (.38, 0., 1.2), 'tone_hz': (1270., 500, 2500)}),
    'pa-speaker': Preset(pa_speaker, 1., {'echo_ms': (112., 38, 250), 'distance': (.76, 0., 1.)}),
    'behind-door': Preset(behind_door, 1., {'cutoff': (540., 220, 2200), 'leak': (.09, 0., .65)}),
    'underwater': Preset(underwater, 1., {'cutoff': (675., 240, 2400), 'wobble': (2.1, .25, 6.)}),
    'helmet': Preset(helmet, .94, {'cavity_ms': (9.1, 2.8, 21.), 'strength': (1.1, .3, 1.8)}),
    'whisper': Preset(whisper, 1., {'bands': (18, 10, 36), 'air': (.34, -.5, .9)}),
    'ghost': Preset(ghost, .85, {'semitones': (7., -10, 10), 'decay': (1.74, .45, 3.1)}),
    'announcer': Preset(announcer, 1., {'drive': (12., 0, 22), 'semitones': (-2.2, -6, 3)}),
    'censor': Preset(censor, 1., {'hz': (1047., 300, 4200), 'kind': ('beep', 'mute')}),
    'tape': Preset(tape, .96, {'wow_ms': (12., 0, 16), 'flutter_ms': (1.48, 0, 2.6)}),
    'broken-signal': Preset(broken_signal, .99, {'hz': (3.2, .4, 8), 'dropout_ms': (72., 25, 215)}),
    'cartoon-wobble': Preset(cartoon, 1., {'hz': (5.2, .5, 10.), 'depth_ms': (11., 1, 18)}),
    'auto-pan': Preset(auto_pan, 1., {'hz': (1.1, .1, 6.), 'depth': (1., 0., 1.)}),
    'vinyl-stop': Preset(vinyl_stop, 1., {'stop_ms': (890., 160, 1900), 'end_speed': (.035, .01, .46)}),
    'freeze': Preset(freeze, 1., {'hold': (1.45, .3, 4.), 'grain_ms': (74., 30, 190)}),
    'reverse-voice': Preset(reverse_voice, 1.),
}


def setting(name, raw, rule):
    if isinstance(rule[0], str):
        if raw not in rule:
            raise ValueError(f'{name} must be one of {", ".join(rule)}')
        return raw
    default, low, high = rule
    value = int(raw) if type(default) is int else float(raw)
    if not low <= value <= high:
        raise ValueError(f'{name} must lie in [{low}, {high}]')
    return value


def parse_effect(text):
    name, sep, detail = text.partition(':')
    if name not in PRESETS:
        raise ValueError(f'Unknown effect {name!r}. Use --list.')
    preset = PRESETS[name]
    rules = {'mix': (preset.mix, 0., 1.), **preset.settings}
    values = {k: rule[0] for k, rule in rules.items()}
    if sep:
        seen = set()
        for part in detail.split(','):
            key, equals, raw = part.partition('=')
            if not equals or key not in rules or key in seen:
                raise ValueError(f'Invalid option {part!r} for {name}')
            values[key] = setting(key, raw, rules[key])
            seen.add(key)
    return name, values


def time_aligned(audio, before, length):
    return np.pad(audio, ((before, length - before - len(audio)), (0, 0)))


def apply_chain(audio, stages, bpm):
    source_start = 0
    shaped = audio
    for name, values in stages:
        mix = values['mix']
        if not mix:
            continue
        parameters = {k: v for k, v in values.items() if k != 'mix'}
        result = PRESETS[name].render(shaped, bpm, **parameters)
        size = max(len(result.audio), len(shaped) + result.lead_in)
        dry = time_aligned(shaped, result.lead_in, size)
        wet = time_aligned(result.audio, 0, size)
        shaped = dry * (1 - mix) + wet * mix
        source_start += result.lead_in
    return shaped, source_start


def apply_region(audio, stages, bpm, bounds):
    if bounds is None:
        render, offset = apply_chain(audio, stages, bpm)
        return render, time_aligned(audio, offset, len(render)), offset
    start, stop = bounds
    field = audio[start:stop].copy()
    replacing = any(name == 'censor' and values['mix'] == 1 for name, values in stages)
    if not replacing:
        t = np.arange(len(field)) / RATE
        edge = smoothstep(t / .012) * smoothstep((t[-1] - t) / .012)
        field *= edge[:, None]
    changed, own_lead = apply_chain(field, stages, bpm)
    origin = max(0, own_lead - start)
    destination = origin + start - own_lead
    size = max(len(audio) + origin, len(changed) + destination)
    original = time_aligned(audio, origin, size)
    render = original.copy()
    if replacing:
        left = min(start, round(.008 * RATE))
        right = min(len(audio) - stop, round(.008 * RATE))
        render[origin + start - left:origin + start] *= np.linspace(1, 0, left)[:, None]
        render[origin + stop:origin + stop + right] *= np.linspace(0, 1, right)[:, None]
    render[origin + start:origin + stop] -= field
    render[destination:destination + len(changed)] += changed
    return render, original, origin


def read_bpm(explicit, score):
    bpm = explicit
    source = 'override'
    if bpm is None and score:
        bpm = float(json.loads(score.read_text(encoding='utf-8-sig'))['tempo'])
        source = 'score'
    if bpm is None:
        return 120., 'fallback'
    if not 35 <= bpm <= 280:
        raise ValueError('Tempo must lie in [35, 280] BPM')
    return bpm, source


def clip_region(text, length):
    if text is None:
        return None
    left, colon, right = text.partition(':')
    if not colon:
        raise ValueError('--region expects start:end in seconds')
    start, stop = (round(float(value) * RATE) for value in (left, right))
    if not 0 <= start < stop <= length or stop - start < round(.08 * RATE):
        raise ValueError('--region must select at least 80 ms within the input')
    return start, stop


def print_presets():
    for name, preset in PRESETS.items():
        defaults = ', '.join(f'{k}={rule[0]}' for k, rule in preset.settings.items())
        suffix = f', {defaults}' if defaults else ''
        print(f'{name:16} mix={preset.mix:g}{suffix}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vocal', nargs='?', type=Path)
    parser.add_argument('--fx', action='append', default=[], metavar='NAME[:KEY=VALUE,...]',
                        help='Append an effect to the chain. Each stage supports mix=0..1.')
    parser.add_argument('--list', action='store_true', help='Print available effects and defaults')
    parser.add_argument('--score', type=Path, help='Read tempo from a matching tuning score JSON')
    parser.add_argument('--bpm', type=float, help='Tempo override for timed effects')
    parser.add_argument('--region', help='Time range in seconds, e.g. 2.2:4.5')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--target-lufs', type=float, default=-19.)
    parser.add_argument('--compare', action='store_true', help='Write dry-then-effect MP3')
    args = parser.parse_args()
    if args.list:
        print_presets()
        return
    if not args.vocal or not args.out or not 1 <= len(args.fx) <= 8:
        parser.error('Provide a vocal, --out and between one and eight --fx stages')
    if not -36 <= args.target_lufs <= -12:
        parser.error('--target-lufs must lie in [-36, -12]')
    try:
        output_names = ('effect.wav', 'dry-reference.wav', 'analysis.json', 'compare.mp3')
        source_files = [name.resolve() for name in (args.vocal, args.score) if name]
        if any((args.out / name).resolve() in source_files for name in output_names):
            raise ValueError('An output would overwrite the input')
        audio = load_audio(args.vocal, RATE, 2)
        stages = [parse_effect(text) for text in args.fx]
        bpm, source = read_bpm(args.bpm, args.score)
        scored = clip_region(args.region, len(audio))
        render, original, offset = apply_region(audio, stages, bpm, scored)
        if not np.isfinite(render).all():
            raise ValueError('An effect produced non-finite samples')
        if not np.any(render):
            (a,), target = matched_levels((original,), RATE, args.target_lufs)
            b = 1.
        else:
            (a, b), target = matched_levels((original, render), RATE, args.target_lufs)
        dry, wet = original * a, render * b
        args.out.mkdir(parents=True, exist_ok=True)
        write_audio(args.out / 'effect.wav', wet, RATE, CREDIT)
        write_audio(args.out / 'dry-reference.wav', dry, RATE, CREDIT)
        if args.compare:
            pair = np.concatenate((dry, np.zeros((round(.4 * RATE), 2)), wet))
            write_audio(args.out / 'compare.mp3', pair, RATE, CREDIT)
        report = {'input': args.vocal.name, 'credit': CREDIT,
                  'effects': [{'name': name, **settings} for name, settings in stages],
                  'bpm': bpm, 'bpm_source': source, 'output_lufs_target': round(target, 2),
                  'input_seconds': len(audio) / RATE, 'output_seconds': len(wet) / RATE,
                  'source_start_offset_seconds': offset / RATE, 'region_seconds': args.region,
                  'dry': meters(dry, RATE), 'effect': meters(wet, RATE),
                  'difference_rms_relative_to_dry_db': round(float(db(rms(wet - dry) / max(1e-9, rms(dry)))), 2)}
        (args.out / 'analysis.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n',
                                                encoding='utf-8')
        print(f'{args.out} | {len(stages)} effect stages | {target:.2f} LUFS', flush=True)
    except (ValueError, OSError, KeyError, RuntimeError, OverflowError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
