# 라이선스 및 크레딧

[프로젝트 홈](../README.ko.md) · [English](#english) · [MIT 원문](../LICENSE)

## 자체 코드와 기술 문서

저장소의 자체 소스 코드, 테스트, 사용 가이드와 Skill 지침에는 MIT 라이선스가 적용됩니다. 코드나 기술 문서의 복제본 또는 상당 부분을 배포할 때는 저작권 표시와 라이선스 고지를 함께 제공하세요. [MIT 라이선스](../LICENSE)

## 샘플 음원과 크레딧

- 이 저장소의 샘플은 직접 작성한 대사·가사·멜로디를 바탕으로 로컬 VOICEVOX에서 합성한 예제입니다. MP3와 WAV 예제의 음성 크레딧은 **VOICEVOX:ずんだもん**입니다. 모든 MP3의 Artist 태그에도 이 표기를 넣었습니다.
- VOICEVOX 출력 음원을 사용할 때는 VOICEVOX 소프트웨어 약관과 즌다몽 음원 이용 규약 및 공통 규약을 따라야 합니다. 다른 사람에게 음원 사용을 허락할 때도 같은 조건을 준수하고 다음 이용자에게 전달하도록 하세요. [VOICEVOX 소프트웨어 이용 약관](https://voicevox.hiroshiba.jp/term/) · [즌다몽 음원과 공통 이용 규약](https://www.zunko.jp/con_ongen_kiyaku.html)
- 예제의 대사·가사·멜로디와 이를 담은 악보·MIDI·샘플 음원은 MIT 라이선스 적용 범위에서 제외됩니다. 해당 창작물의 권리는 각 권리자에게 있습니다. 인용한 외부 자료와 즌다몽 캐릭터의 권리도 해당 권리자에게 있습니다.

## 외부 소프트웨어

| 대상 | 조건과 사용 범위 |
| --- | --- |
| VOICEVOX Engine / Editor | 로컬에 설치된 엔진과 음성 모델을 API로 사용합니다. [Engine 라이선스](https://github.com/VOICEVOX/voicevox_engine/blob/master/LICENSE) · [Editor 라이선스](https://github.com/VOICEVOX/voicevox/blob/main/LICENSE) |
| NumPy 2.2.6 / SciPy 1.16.3 | 별도로 설치하는 BSD 3-Clause 라이브러리입니다. [NumPy 라이선스](https://numpy.org/doc/stable/license.html) · [SciPy 라이선스](https://github.com/scipy/scipy/blob/v1.16.3/LICENSE.txt) |
| FFmpeg / libmp3lame / Rubber Band | 별도로 설치한 FFmpeg를 호출합니다. MP3 인코딩은 `libmp3lame`을, 일부 피치·포먼트 변환은 `rubberband` 필터를 사용합니다. 구체적인 FFmpeg 배포 조건은 설치한 빌드를 확인하세요. [FFmpeg 라이선스](https://ffmpeg.org/legal.html) · [LAME 라이선스](https://lame.sourceforge.io/license.txt) · [Rubber Band 라이선스](https://breakfastquay.com/rubberband/) |

## English

- **Software and technical documentation.** The project's original source code, tests, guides, and skill instructions are available under the [MIT License](../LICENSE).
- **Demo recordings.** Credit the synthesized Zundamon voice as **VOICEVOX:ずんだもん**. Use of these recordings is subject to the VOICEVOX software terms and the Zundamon voice and common terms. When you permit others to use the recordings, require them to follow and pass on those conditions. [VOICEVOX terms](https://voicevox.hiroshiba.jp/term/) · [Zundamon voice terms](https://www.zunko.jp/con_ongen_kiyaku.html)
- **Creative materials and third-party components.** The MIT grant excludes demo recordings, dialogue, lyrics, compositions, and scores or MIDI encoding those works. Rights in those creative works remain with their respective holders. The separately installed dependencies listed above carry their own licenses.
