# External software, instruments and render credits

The libraries live in the local asset directory. The SHA-256 manifest pins the versions and official download paths. The rendered recordings and the third-party instruments have their own credits and terms. [Asset manifest](downloads.win-x64.json) · [Rendered demos](demos/README.md)

## Software

| Component | Version and license | Source |
| --- | --- | --- |
| FluidSynth | 2.6.3, LGPL-2.1-or-later | [Releases and license](https://github.com/FluidSynth/fluidsynth) |
| sfizz | 1.2.3, BSD 2-Clause | [Project license](https://raw.githubusercontent.com/sfztools/sfizz/1.2.3/LICENSE) · [Release](https://github.com/sfztools/sfizz/releases/tag/1.2.3) |
| DawDreamer | 0.9.0, GPLv3. The renderer invokes its VST host through a child process. | [Project and license](https://github.com/DBraun/DawDreamer) |
| Surge XT | 1.3.4, GPLv3. The project's FAQ permits distribution of music made with Surge XT. | [Source](https://github.com/surge-synthesizer/surge) · [Output FAQ](https://surge-synth-team.org/surge-xt/faq/) |
| Mido | 1.3.3, MIT | [Project and license](https://github.com/mido/mido) |
| SoundFile | 0.14.0, BSD 3-Clause. The local wheel uses libsndfile 1.2.2, LGPL-2.1-or-later. | [SoundFile](https://github.com/bastibe/python-soundfile) · [libsndfile](https://github.com/libsndfile/libsndfile) |
| NumPy and SciPy | 2.2.6 and 1.16.3, BSD 3-Clause | [NumPy license](https://numpy.org/doc/stable/license.html) · [SciPy license](https://github.com/scipy/scipy/blob/v1.16.3/LICENSE.txt) |
| FFmpeg | Validated with the user's 9.1 essentials build. Consult the actual build license because enabled components determine LGPL/GPL terms. | [FFmpeg legal](https://ffmpeg.org/legal.html) · [Windows builds](https://www.gyan.dev/ffmpeg/builds/) |
| pretty_midi | 0.2.11, MIT. Optional MIDI inspection. | [Project and license](https://github.com/craffel/pretty-midi) |

## Instrument assets

| Instrument source | License and credit |
| --- | --- |
| GeneralUser GS 2.0.3 | S. Christian Collins, GeneralUser GS License v2.0. The author grants music production use, including commercial recordings, and describes the mixed provenance of the bank's samples. [Full license](https://github.com/mrbumpy409/GeneralUser-GS/blob/684543d5e5efaef08d02be50dcda8d552478fa60/documentation/LICENSE.txt) |
| Salamander Grand Piano V3+2020-06-02 | Alexander Holm, Yamaha C5 samples, packaged by FreePats. CC BY 3.0. The demo performs new music on the instrument. [Source and credit](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html#Salamander) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| Spanish Classical Guitar (2019-06-18) | Roberto for FreePats, recorded Spanish nylon-string guitar, CC0 1.0. [Instrument and license](https://freepats.zenvoid.org/Guitar/acoustic-guitar.html) |
| FSBS Electric Guitar Clean (2026-08-07) | FreePats FSBS Fender bridge samples with clean amp processing, CC0 1.0. [Instrument and license](https://freepats.zenvoid.org/ElectricGuitar/clean-electric-guitar.html) |
| Picked Bass YR (2019-09-30) | Yamaha RBX bass samples by Andrea Biasior for FreePats, CC0 1.0. [Instrument and license](https://freepats.zenvoid.org/ElectricGuitar/clean-electric-bass.html) |
| Black Pearl 4pc | AVL-Drumkits by Glen MacArthur (2015), SoundFont mapping as distributed by x42. CC BY-SA 3.0 with the upstream exception allowing produced music and works other than sample libraries to carry their own license. [Upstream notice, modifications and exception](https://github.com/x42/avldrums.lv2/blob/9389f16f139410d9a55f9006976bd54cbd8b7806/sf2/README) |
| Virtual Playing Orchestra | Paul Battersby, sample files 3.2 and scripts 3.3. The project's license and source notices cover several contributing libraries. See the project page for the license for making music and the terms for redistribution of the library. [VPO credits and license](https://virtualplaying.com/virtual-playing-orchestra/) |
| VST3 synth presets | Surge XT engine with the project-authored Lead, Pad and Pluck parameter sets in the catalog. [Catalog](catalog.json) · [Output terms](https://surge-synth-team.org/surge-xt/faq/) |
| J-POP vocal | **VOICEVOX:ずんだもん**. The vocal melody and text are from the repository's original 「帰りの灯」. [Repository sample terms](../docs/LICENSES.md) |

The default catalog requires no activation. Ample Guitar M Lite was considered as a separate proprietary freeware VST option. Its vendor supplies installer instructions and license terms. A custom configuration for an installed Lite copy would need its own host and articulation verification. The included acoustic guitar uses FreePats. [Ample Sound downloads](https://www.amplesound.net/en/download.asp?page=1)
