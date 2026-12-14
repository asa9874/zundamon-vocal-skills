"""Validate mix plans and describe their public JSON format."""

import json
from pathlib import Path

import numpy as np

from dsp import smoothstep


# Bounds protect the renderer. The listening ranges in the reference are narrower.
PARAMETERS = {
    'gain': {'db': (0, -48, 18)},
    'pan': {'pan': (0, -1, 1)},
    'width': {'width': (1, 0, 2), 'above_hz': (180, 40, 2000)},
    'eq': {'shape': ('bell', 'low_shelf', 'high_shelf', 'highpass', 'lowpass'),
           'hz': (2400, 30, 18000), 'q': (.85, .35, 8), 'db': (0, -18, 12),
           'mix': (1, 0, 1)},
    'ride': {'strength': (.35, 0, 1), 'range_db': (3, 0, 9)},
    'compress': {'threshold_dbfs': (-22, -65, 0), 'ratio': (2.5, 1, 20),
                 'attack_ms': (14, 2, 200), 'release_ms': (110, 10, 1000),
                 'knee_db': (6, 0, 18), 'max_gr_db': (8, 0, 24),
                 'makeup_db': (0, 0, 18), 'mix': (1, 0, 1)},
    'dynamic_eq': {'source': ('self', 'lead'), 'low_hz': (1800, 30, 17000),
                   'high_hz': (4000, 60, 19000), 'threshold_dbfs': (-38, -80, 0),
                   'max_cut_db': (3, 0, 12), 'attack_ms': (12, 2, 200),
                   'release_ms': (110, 10, 1000)},
    'saturate': {'drive_db': (8, 0, 24), 'low_hz': (220, 30, 16000),
                 'high_hz': (6500, 100, 18000), 'mix': (.2, 0, 1), 'trim_db': (0, -12, 6)},
    'reverb': {'color': ('room', 'plate', 'hall'), 'decay_s': (1.2, .15, 6),
               'predelay_ms': (24, 0, 200), 'damping_hz': (5400, 1000, 16000),
               'early': (.35, 0, 1), 'send': (.10, 0, .8), 'low_hz': (200, 30, 8000),
               'high_hz': (6900, 100, 18000), 'duck_db': (4, 0, 18)},
    'delay': {'beats': (.75, .0625, 4), 'ms': (120, 20, 2000),
              'feedback': (.32, 0, .72), 'taps': (4, 1, 12), 'send': (.10, 0, .8),
              'style': ('pingpong', 'mono', 'stereo'), 'low_hz': (240, 30, 8000),
              'high_hz': (4700, 100, 18000), 'duck_db': (4, 0, 18)},
}
AUTOMATABLE = {
    'gain': ('db',), 'pan': ('pan',), 'width': ('width',), 'eq': ('mix',),
    'compress': ('mix', 'threshold_dbfs', 'makeup_db'), 'dynamic_eq': ('max_cut_db',),
    'saturate': ('mix',), 'reverb': ('send',), 'delay': ('send',),
}
SENDS = {'reverb', 'delay'}
RETURNS = {'reverb_return', 'delay_return'}
RESERVED = {'lead', 'backing', 'vocal_bus'} | RETURNS


def fields(data, allowed, required, name):
    if not isinstance(data, dict):
        raise ValueError(f'{name} must be an object')
    unknown, missing = data.keys() - allowed, required - data.keys()
    if unknown or missing:
        raise ValueError(f'{name}: unknown fields {sorted(unknown)}, missing fields {sorted(missing)}')


def number(value, low, high, name):
    if type(value) not in (float, int) or not low <= value <= high:
        raise ValueError(f'{name} must be a number between {low} and {high}')
    return value


def validate_plan(plan, inputs, bpm, duration):
    fields(plan, {'version', 'description', 'operations'}, {'version', 'operations'}, 'plan')
    if type(plan['version']) is not int or plan['version'] != 1:
        raise ValueError('plan version must be 1')
    if not isinstance(plan.get('description', ''), str):
        raise ValueError('plan description must be text')
    if not isinstance(plan['operations'], list):
        raise ValueError('operations must be a list')
    present = set(inputs) | {'vocal_bus'}
    bus_used = False
    for index, op in enumerate(plan['operations'], 1):
        name = f'operation {index}'
        fields(op, {'type', 'target', 'params', 'automation', 'reason'}, {'type', 'target'}, name)
        kind, target = op['type'], op['target']
        if not isinstance(kind, str) or kind not in PARAMETERS:
            raise ValueError(f'{name}: unknown effect {kind!r}')
        if not isinstance(target, str) or target not in present:
            raise ValueError(f'{name}: unavailable target {target!r}')
        if not isinstance(op.get('reason', ''), str):
            raise ValueError(f'{name}: reason must be text')
        if bus_used and kind not in SENDS and target in inputs - {'backing'}:
            raise ValueError(f'{name}: {target} must be processed before vocal_bus')
        if target == 'lead' and kind in {'pan', 'width'}:
            raise ValueError(f'{name}: keep the direct lead centered and widen layers or returns')
        if kind in SENDS:
            if target in RETURNS | {'backing'}:
                raise ValueError(f'{name}: sends must come from a vocal track or vocal_bus')
            present.add(kind + '_return')
        bus_used |= target == 'vocal_bus'

        specs = PARAMETERS[kind]
        values = op.get('params', {})
        fields(values, specs.keys(), set(), f'{name} params')
        for key, value in values.items():
            spec = specs[key]
            label = f'{name} {key}'
            if isinstance(spec[0], str):
                if value not in spec:
                    raise ValueError(f'{label} must be one of {spec}')
            else:
                number(value, *spec[1:], label)
        if 'low_hz' in specs and values.get('low_hz', specs['low_hz'][0]) >= values.get('high_hz', specs['high_hz'][0]):
            raise ValueError(f'{name}: low_hz must be less than high_hz')
        if kind == 'delay':
            if 'ms' in values and 'beats' in values:
                raise ValueError(f'{name}: specify ms or beats for delay')
            if 'ms' not in values and not bpm:
                raise ValueError(f'{name}: tempo delay requires BPM or a score')
            if type(values.get('taps', 4)) is not int:
                raise ValueError(f'{name}: taps must be an integer')
        if kind == 'dynamic_eq' and values.get('source') == 'lead' and target != 'backing':
            raise ValueError(f'{name}: use lead as an external key on backing only')

        automation = op.get('automation', {})
        fields(automation, set(AUTOMATABLE.get(kind, ())), set(), f'{name} automation')
        for key, points in automation.items():
            if not isinstance(points, list) or len(points) < 2:
                raise ValueError(f'{name} {key}: automation requires at least two points')
            previous = -1.
            for point in points:
                fields(point, {'time_s', 'value', 'curve'}, {'time_s', 'value'}, f'{name} point')
                time = number(point['time_s'], 0, duration, f'{name} time_s')
                number(point['value'], *specs[key][1:], f'{name} {key}')
                if time <= previous or point.get('curve', 'smooth') not in ('smooth', 'linear'):
                    raise ValueError(f'{name}: point times must increase, curve must be smooth or linear')
                previous = time
    return plan


def envelope(points, rate, length):
    values = np.full(length, points[0]['value'], dtype=float)
    for left, right in zip(points, points[1:]):
        start = min(length, round(rate * left['time_s']))
        stop = min(length, round(rate * right['time_s']))
        fraction = np.arange(stop - start) / max(1, stop - start)
        if right.get('curve', 'smooth') == 'smooth':
            fraction = smoothstep(fraction)
        values[start:stop] = left['value'] + (right['value'] - left['value']) * fraction
    values[stop:] = points[-1]['value']
    return values


def schema():
    variants = []
    for kind, specs in PARAMETERS.items():
        params, lanes = {}, {}
        for key, spec in specs.items():
            if isinstance(spec[0], str):
                params[key] = {'enum': list(spec), 'default': spec[0]}
            else:
                default, low, high = spec
                limits = {'type': 'integer' if key == 'taps' else 'number', 'minimum': low, 'maximum': high}
                params[key] = {**limits, 'default': default}
                if key in AUTOMATABLE.get(kind, ()):
                    lanes[key] = {'type': 'array', 'minItems': 2, 'items': {
                        'type': 'object', 'required': ['time_s', 'value'], 'additionalProperties': False,
                        'properties': {'time_s': {'type': 'number', 'minimum': 0}, 'value': limits,
                                       'curve': {'enum': ['smooth', 'linear'], 'default': 'smooth'}}}}
        variants.append({'type': 'object', 'required': ['type', 'target'], 'additionalProperties': False,
                         'properties': {'type': {'const': kind}, 'target': {'type': 'string'},
                                        'params': {'type': 'object', 'properties': params, 'additionalProperties': False},
                                        'automation': {'type': 'object', 'properties': lanes, 'additionalProperties': False},
                                        'reason': {'type': 'string'}}})
    return {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'title': 'Zundamon vocal mix plan',
            'type': 'object', 'additionalProperties': False, 'required': ['version', 'operations'],
            'properties': {'version': {'type': 'integer', 'const': 1}, 'description': {'type': 'string'},
                           'operations': {'type': 'array', 'items': {'oneOf': variants}}}}


if __name__ == '__main__':
    target = Path(__file__).resolve().parents[1] / 'references' / 'mix-plan.schema.json'
    target.write_text(json.dumps(schema(), indent=2) + '\n', encoding='utf-8')
