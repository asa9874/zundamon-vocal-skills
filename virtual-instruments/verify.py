"""Verify the delivered native renders, event transport and live controls."""

from collections import defaultdict
from hashlib import file_digest
from importlib.metadata import version
import json
import subprocess

import numpy as np
import soundfile as sf

from render_instruments import HERE, CATALOG, RATE, json_report, read, render_track
from timeline import compile_tracks, import_midi, onset, total_seconds
from audio_io import load_audio, meters

DEMO = HERE / 'demos'


def project(name, notes, changes=(), beats=8, tempos=None):
    return {'version': 1, 'title': name, 'end_beat': beats, 'leading_seconds': .24, 'trailing_seconds': 1.3,
            'tempo_map': tempos or [{'beat': 0, 'bpm': 120}],
            'meter_map': [{'beat': 0, 'numerator': 4, 'denominator': 4}],
            'tracks': [{'id': 'audition', 'role': 'instrument', 'instrument': name}],
            'notes': [dict(id=f'n{i}', track='audition', midi=key, start_beat=start, duration_beats=duration,
                           velocity=.77, **({'articulation': articulation} if articulation else {}))
                      for i, (key, start, duration, articulation) in enumerate(notes)],
            'instrument_controls': [{'track': 'audition', **row} for row in changes]}


def run(p, catalog):
    item = compile_tracks(p, catalog)[0]
    return render_track(p, item, catalog, HERE, round(total_seconds(p) * RATE))


def section(audio, start, stop):
    return audio[round(start * RATE):round(stop * RATE)]


def rms(audio):
    return float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))


def db_ratio(a, b):
    return round(20 * np.log10(max(a, 1e-8) / max(b, 1e-8)), 2)


def measure_controls(catalog):
    def cc(at, number, value):
        return {'beat': at, 'type': 'cc', 'cc': number, 'value': value}

    note = [(60, 0., .45, None)]
    on, _ = run(project('grand-piano', note, [cc(0, 64, 127), cc(5, 64, 0)]), catalog)
    off, _ = run(project('grand-piano', note), catalog)
    pedal = db_ratio(rms(section(on, .8, 2)), rms(section(off, .8, 2)))
    if pedal < 8:
        raise ValueError(f'Salamander sustain pedal did not preserve the note ({pedal} dB)')

    level_note = [(64, .1, 3.5, None)]
    fader_test = project('electric-piano', level_note, [cc(0, 11, 110)])
    hi, centered = run(fader_test, catalog)
    lo, _ = run(project('electric-piano', level_note, [cc(0, 11, 40)]), catalog)
    expression = db_ratio(rms(section(hi, .6, 1.7)), rms(section(lo, .6, 1.7)))
    if expression < 4:
        raise ValueError(f'SF2 CC11 did not change expression ({expression} dB)')
    fader_test['tracks'][0].update(pan=1., gain_db=-6., latency_ms=12.)
    shifted, compensated = run(fader_test, catalog)
    shift = centered['first_active_sample'] - compensated['first_active_sample']
    difference = db_ratio(rms(shifted[20000:30000, 1]), rms(hi[20000 + shift:30000 + shift, 1]))
    if shift != 576 or np.any(shifted[:, 0]) or abs(difference + 6.) > .03:
        raise ValueError(f'SF2 fixed latency, pan or gain disagrees with the request: {shift} samples, {difference} dB')

    v_notes = [(69, .4, 3.2, 'sustain')]
    v_high, _ = run(project('violin', v_notes, [cc(0, 1, 112)]), catalog)
    v_low, _ = run(project('violin', v_notes, [cc(0, 1, 36)]), catalog)
    p_short, _ = run(project('violin', [(69, .4, 3.2, 'pizzicato')], [cc(0, 1, 112)]), catalog)
    mod = db_ratio(rms(section(v_high, .65, 1.2)), rms(section(v_low, .65, 1.2)))
    articulation = db_ratio(rms(section(v_high, 1.45, 1.85)), rms(section(p_short, 1.45, 1.85)))
    if mod < 3 or articulation < 6:
        raise ValueError(f'VPO controls did not change envelope: CC1 {mod} dB, sustain/pizzicato {articulation} dB')

    synth_note = [(69, .2, 6.0, None)]
    wheel = [{'beat': 0, 'type': 'bend', 'value': 0}, {'beat': 2.7, 'type': 'bend', 'value': 4096}]
    plain, _ = run(project('synth-lead', synth_note, wheel), catalog)
    spectrum = {}
    for label, (left, right) in {'before': (.75, 1.15), 'after': (1.82, 2.22)}.items():
        window = section(plain, left, right)
        power = abs(np.fft.rfft(window[:, 0] * np.hanning(len(window)), n=RATE))
        spectrum[label] = int(np.argmax(power[410:490]) + 410)
    if not 23 <= spectrum['after'] - spectrum['before'] <= 30:
        raise ValueError(f'Verified Surge MIDI bend did not raise the note by a semitone: {spectrum}')
    automation = [{'type': 'parameter', 'parameter': 'A Filter 1 Cutoff', 'beat': beat, 'value': x}
                  for beat, x in ((0, .32), (2, .32), (4, .77), (6, .77))]
    swept, details = run(project('synth-lead', synth_note, automation), catalog)
    def brightness(left, right):
        frame = section(swept, left, right)[:, 0]
        ps = np.abs(np.fft.rfft(frame * np.hanning(len(frame)))) ** 2
        freq = np.fft.rfftfreq(len(frame), 1 / RATE)
        return float(np.sum(ps[freq > 900]) / np.sum(ps))

    bright_start, bright_end = brightness(.85, 1.15), brightness(2.50, 2.80)
    if bright_start >= bright_end * .55:
        raise ValueError('Surge cutoff lane did not audibly change the harmonic energy')

    # The MIDI input has already encoded the reference lead-in.
    path = DEMO / 'rendered' / 'flute' / 'midi' / 'flute.mid'
    imported = import_midi(path, {}, 'flute', catalog)
    _, midi = run(imported, catalog)
    if midi['keyswitches'] == 0 or midi['potentially_silent_onset_seconds']:
        raise ValueError('MIDI round-trip lost keyswitches or notes')

    notes = [(72, 1, .14, None), (76, 4, .5, None)]
    variable = project('synth-pluck', notes, tempos=[{'beat': 0, 'bpm': 120}, {'beat': 2, 'bpm': 90}])
    tempo_wave, timeline = run(variable, catalog)
    if timeline['unique_scheduled_onsets'] != 2 or timeline['potentially_silent_onset_seconds']:
        raise ValueError('VST tempo-map fixture lost an event')
    expected = round(onset(variable, 4) * RATE)
    start = expected - round(.035 * RATE)
    envelope = np.max(np.abs(tempo_wave[start:expected + round(.035 * RATE)]), axis=1)
    detected = np.flatnonzero(envelope >= np.max(np.abs(tempo_wave)) * .004)
    if not len(detected):
        raise ValueError('No timed audio event near the second VST note')
    timing_ms = round((start + int(detected[0]) - expected) * 1000 / RATE, 3)
    if abs(timing_ms) > 25:
        raise ValueError(f'VST second note differs from the variable-tempo grid by {timing_ms} ms')
    return {'salamander_pedal_late_rms_delta_db': pedal, 'sf2_cc11_expression_delta_db': expression,
            'sf2_fader_delta_db': difference, 'sf2_manual_latency_shift_samples': shift, 'sf2_hard_pan_right': True,
            'vpo_cc1_delta_db': mod, 'vpo_violin_sustain_vs_pizzicato_late_db': articulation,
            'surge_bend_fundamental_hz': spectrum, 'surge_cutoff_upper_band_ratio': [round(bright_start, 5), round(bright_end, 5)],
            'surge_automation': details['automation_points'], 'vst_tempo_map_second_note_seconds': onset(variable, 4),
            'vst_tempo_map_second_onset_delta_ms': timing_ms,
            'midi_import': {'instrument': 'flute', 'note_on': midi['notes'], 'keyswitches': midi['keyswitches']}}


def audit_single_notes(catalog, slug, source):
    instrument = catalog['instruments'][slug]
    verified = defaultdict(set)
    for note in source['notes']:
        verified[note.get('articulation')].add(note['midi'])
    note_list = [(key, art) for art, keys in verified.items() for key in sorted(keys)]
    probe = project(slug, [(key, i * 4.6, 1.30, art) for i, (key, art) in enumerate(note_list)],
                    beats=4.6 * len(note_list))
    _, report = run(probe, catalog)
    if report['potentially_silent_onset_seconds']:
        raise ValueError(f'{slug} isolated note probe has missing signal: {report["potentially_silent_onset_seconds"]}')
    return {'backend': instrument['backend'], 'first_delta_ms': report['first_onset_delta_ms'],
            'isolated_pitches_and_articulations': {art or 'default': sorted(keys) for art, keys in verified.items()}}


def check_outputs(folder):
    report = read(folder / 'render.json')
    wave, rate = sf.read(folder / 'backing.wav')
    assert rate == RATE and len(wave) == round(report['duration_s'] * RATE)
    assert wave.ndim == 2 and wave.shape[1] == 2 and np.max(abs(wave)) < 1
    summation = np.zeros_like(wave)
    for name, check in report['stems'].items():
        stem, sr = sf.read(folder / 'stems' / f'{name}.wav')
        assert sr == rate and len(stem) == len(wave) and 0 < np.max(abs(stem)) < 1
        assert not check['potentially_silent_onset_seconds']
        summation += stem
    residual = float(np.max(np.abs(summation - wave)))
    assert residual <= (len(report['stems']) + 1) / 2 ** 23
    # Read the actual MP3 container and stream through the separate FFmpeg decoder.
    mp3 = load_audio(folder / 'backing.mp3', RATE, 2)
    info = meters(mp3, RATE)
    assert abs(len(mp3) - len(wave)) <= 1 and np.max(np.abs(mp3)) < 1
    return {'seconds': report['duration_s'], 'tracks': len(report['stems']), 'pcm24_sum_error': residual, 'mp3': info}


def sha(path):
    with path.open('rb') as handle:
        return file_digest(handle, 'sha256').hexdigest()


def main():
    catalog = read(CATALOG)
    outputs, notes = {}, {}
    for name in catalog['instruments']:
        outputs[name] = check_outputs(DEMO / 'rendered' / name)
        notes[name] = audit_single_notes(catalog, name, read(DEMO / 'projects' / (name + '.json')))
    controls = measure_controls(catalog)
    full = DEMO / 'rendered' / 'j-pop'
    outputs['j-pop'] = check_outputs(full)
    vocal = read(full / 'vocal-render.json')
    assert vocal['backing_source']['sha256'] == sha(full / 'backing.wav')
    assert vocal['artifact_sha256']['mix.mp3'] == sha(full / 'with-zundamon.mp3')
    assert vocal['mix']['clipped_samples'] == 0 and 89 < vocal['seconds'] < 96
    mix_wave = load_audio(full / 'with-zundamon.mp3', RATE, 2)
    mix_info = meters(mix_wave, RATE)
    assert abs(len(mix_wave) / RATE - vocal['seconds']) < .001 and np.max(np.abs(mix_wave)) < 1
    ffmpeg = subprocess.check_output(['ffmpeg', '-version'], text=True).splitlines()[0]
    result = {'python_version': __import__('platform').python_version(),
              'packages': {p: version(p) for p in ('dawdreamer', 'mido', 'soundfile', 'numpy', 'scipy')},
              'ffmpeg': ffmpeg, 'note_probes': notes, 'controls': controls, 'outputs': outputs,
              'voicevox_seconds': vocal['seconds'], 'voicevox_engine': vocal['engine']['version'], 'voicevox_mp3': mix_info,
              'voicevox_initial_grid_difference_ms': round((vocal['backing_source']['voicevox_first_beat_seconds'] -
                                                            vocal['backing_source']['authored_first_beat_seconds']) * 1000, 3)}
    json_report(DEMO / 'validation.json', result)
    print(json.dumps({'instruments': len(notes), 'controls': controls, 'j-pop': outputs['j-pop'],
                      'voicevox_seconds': vocal['seconds']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
