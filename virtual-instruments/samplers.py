"""Offline native SoundFont and SFZ engines on the Song Project sample clock."""

import ctypes as c
from functools import lru_cache
import os

import numpy as np

from timeline import BLOCK, RATE, onset

PTR = c.c_void_p
INT = c.c_int
F32 = c.c_float
STR = c.c_char_p
BUFFER = c.POINTER(F32)


@lru_cache(maxsize=8)
def library(path):
    # Keep the Windows DLL directory open for as long as its plugins may call into it.
    handle = os.add_dll_directory(str(path.parent)) if os.name == 'nt' else None
    dll = c.CDLL(str(path))
    return dll, handle


def bind(dll, name, kind, *args):
    function = getattr(dll, name)
    function.argtypes = args
    function.restype = kind
    return function


class Fluid:
    def __init__(self, binary, patch, instrument):
        dll, _ = library(binary)
        self.delete_settings = bind(dll, 'delete_fluid_settings', None, PTR)
        self.delete_synth = bind(dll, 'delete_fluid_synth', None, PTR)
        self.settings = bind(dll, 'new_fluid_settings', PTR)()
        self.synth = None
        if not self.settings:
            raise RuntimeError('FluidSynth settings initialization failed')
        try:
            set_num = bind(dll, 'fluid_settings_setnum', INT, PTR, STR, c.c_double)
            set_int = bind(dll, 'fluid_settings_setint', INT, PTR, STR, INT)
            set_num(self.settings, b'synth.sample-rate', RATE)
            set_num(self.settings, b'synth.gain', .48)
            set_int(self.settings, b'synth.reverb.active', 0)
            set_int(self.settings, b'synth.chorus.active', 0)
            self.synth = bind(dll, 'new_fluid_synth', PTR, PTR)(self.settings)
            if not self.synth:
                raise RuntimeError('FluidSynth engine initialization failed')
            self.channel = 9 if instrument.get('drum_kit') else 0
            font = bind(dll, 'fluid_synth_sfload', INT, PTR, STR, INT)(self.synth, str(patch).encode('utf-8'), 0)
            if font < 0:
                raise ValueError(f'FluidSynth could not load {patch}')
            select = bind(dll, 'fluid_synth_program_select', INT, PTR, INT, INT, INT, INT)
            bank, program = instrument.get('bank', 0), instrument.get('program', 0)
            if select(self.synth, self.channel, font, bank, program) != 0:
                raise ValueError(f'SoundFont has no selectible bank {bank} program {program} in {patch.name}')
            self.actions = {
                'note_on': bind(dll, 'fluid_synth_noteon', INT, PTR, INT, INT, INT),
                'note_off': bind(dll, 'fluid_synth_noteoff', INT, PTR, INT, INT),
                'cc': bind(dll, 'fluid_synth_cc', INT, PTR, INT, INT, INT),
                'bend': bind(dll, 'fluid_synth_pitch_bend', INT, PTR, INT, INT),
            }
            self.write = bind(dll, 'fluid_synth_write_float', INT, PTR, INT, PTR, INT, INT, PTR, INT, INT)
        except Exception:
            self.close()
            raise

    def send(self, event):
        kind, values = event.kind, event.data
        if kind == 'bend':
            values = (values[0] + 8192,)
        elif kind == 'note_off':
            values = values[:1]
        status = self.actions[kind](self.synth, self.channel, *values)
        if status and kind != 'note_off':
            raise ValueError(f'FluidSynth rejected {kind} {event.data} at beat {event.beat:g}')

    def render_into(self, output):
        # sndfile and NumPy see the same interleaved L/R buffer.
        address = output.ctypes.data
        if self.write(self.synth, len(output), address, 0, 2, address, 1, 2) != 0:
            raise RuntimeError('FluidSynth audio rendering failed')

    def close(self):
        if self.synth:
            self.delete_synth(self.synth)
        self.delete_settings(self.settings)


class Sfizz:
    def __init__(self, binary, patch, instrument):
        dll, _ = library(binary)
        self.free = bind(dll, 'sfizz_free', None, PTR)
        self.synth = bind(dll, 'sfizz_create_synth', PTR)()
        if not self.synth:
            raise RuntimeError('sfizz engine initialization failed')
        try:
            bind(dll, 'sfizz_set_sample_rate', None, PTR, F32)(self.synth, RATE)
            bind(dll, 'sfizz_set_samples_per_block', None, PTR, INT)(self.synth, BLOCK)
            bind(dll, 'sfizz_enable_freewheeling', None, PTR)(self.synth)
            load = bind(dll, 'sfizz_load_file', c.c_bool, PTR, STR)
            # sfizz 1.2.3 uses a narrow filesystem path on Windows.
            encoding = 'mbcs' if os.name == 'nt' else 'utf-8'
            if not load(self.synth, str(patch).encode(encoding)):
                raise ValueError(f'sfizz could not load {patch}')
            if bind(dll, 'sfizz_get_num_regions', INT, PTR)(self.synth) < 1:
                raise ValueError(f'SFZ contains no playable regions: {patch}')
            off = bind(dll, 'sfizz_send_note_off', None, PTR, INT, INT, INT)
            on = bind(dll, 'sfizz_send_note_on', None, PTR, INT, INT, INT)
            self.actions = {
                'note_on': on, 'switch_on': on, 'note_off': off, 'switch_off': off,
                'cc': bind(dll, 'sfizz_send_cc', None, PTR, INT, INT, INT),
                'bend': bind(dll, 'sfizz_send_pitch_wheel', None, PTR, INT, INT),
            }
            self.write = bind(dll, 'sfizz_render_block', None, PTR, c.POINTER(BUFFER), INT, INT)
            self.buffer = np.empty((2, BLOCK), dtype=np.float32)
            self.channels = (BUFFER * 2)(*(row.ctypes.data_as(BUFFER) for row in self.buffer))
        except Exception:
            self.close()
            raise

    def send(self, event):
        self.actions[event.kind](self.synth, 0, *event.data)

    def render_into(self, output):
        for i in range(0, len(output), BLOCK):
            frame = min(BLOCK, len(output) - i)
            self.write(self.synth, self.channels, 2, frame)
            output[i:i + frame] = self.buffer[:, :frame].T

    def close(self):
        self.free(self.synth)


def render_sampler(project, events, instrument, binary, patch, frames):
    worker = Fluid if instrument['backend'] == 'sf2' else Sfizz
    engine = worker(binary, patch, instrument)
    try:
        pcm = np.empty((frames, 2), dtype=np.float32)
        cursor = 0
        for event in events:
            sample = min(frames, round(onset(project, event.beat) * RATE))
            if sample > cursor:
                engine.render_into(pcm[cursor:sample])
                cursor = sample
            if sample < frames:
                engine.send(event)
        if cursor < frames:
            engine.render_into(pcm[cursor:])
        return pcm
    finally:
        engine.close()
