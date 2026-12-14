"""Isolated DawDreamer process for VST3 loading, automation and audio render."""

import json
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

RATE = 48000
VST_BLOCK = 64


def run(request):
    import dawdreamer as daw

    engine = daw.RenderEngine(RATE, VST_BLOCK)
    tempo = request['tempo']
    if len(tempo) == 1:
        engine.set_bpm(tempo[0][1])
    else:
        # Host PPQN automation is separate from the MIDI's absolute sample clock.
        tick_resolution = 96
        ticks = np.arange(round(request['clock_beats'] * tick_resolution) + 1) / tick_resolution
        begins, bpms = zip(*tempo, strict=True)
        envelope = np.asarray(bpms, dtype=np.float32)[np.searchsorted(begins, ticks, side='right') - 1]
        engine.set_bpm(envelope, ppqn=tick_resolution)
    plugin = engine.make_plugin_processor('instrument', request['plugin'])
    if request.get('state'):
        plugin.load_state(request['state'])
    if request.get('vstpreset'):
        if not plugin.load_vst3_preset(request['vstpreset']):
            raise ValueError('VST3 preset was rejected')
    wanted = set(request['settings']) | set(request['automation'])
    indices = {}
    for row in plugin.get_parameters_description():
        if row['name'] in wanted:
            if row['name'] in indices:
                raise ValueError(f'Ambiguous VST parameter {row["name"]!r}')
            indices[row['name']] = row['index']
    if missing := wanted - set(indices):
        raise ValueError(f'Version does not expose requested parameters: {sorted(missing)}')
    for name, value in request['settings'].items():
        if plugin.set_parameter(indices[name], value) is False:
            raise ValueError(f'VST rejected parameter {name!r}')
    if not plugin.load_midi(request['midi'], clear_previous=True, beats=False, all_events=True):
        raise ValueError('DawDreamer could not load the track MIDI')
    if plugin.n_midi_events < request['note_events']:
        raise ValueError('DawDreamer did not load all note events')
    if engine.load_graph([(plugin, [])]) is False:
        raise RuntimeError('DawDreamer graph initialization failed')
    reported = int(plugin.get_latency_samples())
    if reported < 0 or reported > 2 * RATE:
        raise ValueError(f'Unexpected plugin latency: {reported} samples')
    latency = request['latency_samples']
    if latency is None:
        latency = reported
    frames = request['frames'] + latency
    samples = np.arange(frames)
    for name, points in request['automation'].items():
        x, y = zip(*points, strict=True)
        lane = np.interp(samples, x, y).astype(np.float32)
        if plugin.set_automation(indices[name], lane) is False:
            raise ValueError(f'DawDreamer could not automate {name!r}')
    if engine.render(frames / RATE + .00002) is False:
        raise RuntimeError('DawDreamer render failed')
    raw = engine.get_audio()
    if raw.ndim != 2 or raw.shape[0] not in (1, 2) or raw.shape[1] < frames:
        raise ValueError(f'Unexpected VST buffer {raw.shape}, expected at least {frames} samples')
    pcm = raw[:, latency:frames].T
    if pcm.shape[1] == 1:
        pcm = np.repeat(pcm, 2, axis=1)
    sf.write(request['audio'], pcm, RATE, subtype='FLOAT')
    return {'reported_latency_samples': reported, 'compensated_latency_samples': latency,
            'midi_events_received': plugin.n_midi_events, 'automation_points': {name: len(points) for name, points in request['automation'].items()},
            'parameter_text': {name: plugin.get_parameter_text(idx) for name, idx in indices.items()}}


if __name__ == '__main__':
    request = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    result = run(request)
    Path(sys.argv[2]).write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
