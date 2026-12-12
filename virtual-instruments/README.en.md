# Virtual instrument rendering

[한국어](README.md) · [Demos](demos/README.md) · [Instrument catalog](catalog.json) · [Licenses](LICENSES.md)

Render authored Song Projects or Type 0/1 MIDI with FluidSynth SF2, sfizz SFZ and DawDreamer-hosted VST3. Choose a catalog instrument per track. Notes, velocity, MIDI controllers, pitch bend, keyswitches and supported VST automation can share the same beat timeline.

Use Windows x64 with Python 3.13 and FFmpeg on PATH. Run these commands from the repository root.

```powershell
python virtual-instruments/setup.py
$vi = ".\virtual-instruments\.venv\Scripts\python.exe"
& $vi virtual-instruments/render_instruments.py list
& $vi virtual-instruments/render_instruments.py render virtual-instruments/demos/projects/j-pop.json --out my-render --strict
& $vi virtual-instruments/render_instruments.py midi phrase.mid --instrument grand-piano --out my-phrase
```

The render writes a stereo backing WAV and MP3, aligned PCM24 stems, arrangement and track MIDI, and a measurement report. The installer keeps pinned assets and native binaries in `.assets/`. No DAW window or sign-in is needed for the supplied catalog. Use a custom catalog for assets installed elsewhere or for each platform's native binaries. [Controller and project format](README.md#연주와-렌더링)

To pair the rendered backing with the existing VOICEVOX pipeline, pass `--backing my-render/backing.wav` to `zundamon-composition/scripts/render_song.py` with the same Song Project. The [J-POP demo](demos/README.md) includes an eight-track backing and the verified vocal mix. Listening quality remains open for audition.
