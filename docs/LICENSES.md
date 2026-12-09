# 라이선스 및 크레딧

[프로젝트 홈](../README.ko.md) · [가창 조교 연구 보고서](RESEARCH.ko.md) · [샘플 모음](../samples/README.md)

## 음성 크레딧

샘플의 합성 음성 크레딧은 **VOICEVOX:ずんだもん**이다. 각 MP3의 Artist 태그와 샘플별 분석·악보에도 기록했다. 외부에서 합성 음성을 사용할 경우 음성 이용 규약을 따른다. 로컬 엔진 배포에 적용되는 문구는 설치 폴더의 `engine_manifest_assets/terms_of_service.md`에서 확인했다. [즌다몽 음원 이용 규약](https://www.zunko.jp/con_ongen_kiyaku.html) · [VOICEVOX 소프트웨어 이용 약관](https://voicevox.hiroshiba.jp/term/)

## 소프트웨어와 예제 자료

| 대상 | 조건과 사용 범위 |
| --- | --- |
| VOICEVOX Engine / Editor | 공개 소스는 LGPL v3와 별도 계약의 이중 라이선스다. PC에 설치된 바이너리와 모델을 API로 호출하고 엔진, 에디터, 모델은 이 저장소에 포함하지 않는다. [Engine](https://github.com/VOICEVOX/voicevox_engine/blob/master/LICENSE) · [Editor](https://github.com/VOICEVOX/voicevox/blob/main/LICENSE) |
| NumPy 2.2.6 / SciPy 1.16.3 | BSD 3-Clause. 설치된 라이브러리를 수치 계산에 사용하며 그 바이너리를 동봉하지 않는다. 배포판의 종속성 고지는 각 배포판에 포함된다. [NumPy](https://numpy.org/doc/stable/license.html) · [SciPy](https://github.com/scipy/scipy/blob/v1.16.3/LICENSE.txt) |
| FFmpeg / libmp3lame | 별도 실행 파일로 호출했다. 검증에 사용한 FFmpeg 9.1 Essentials 빌드는 GPL 및 version3 설정을 활성화한다. libmp3lame은 LGPL 라이브러리다. 두 바이너리 모두 동봉하지 않는다. [FFmpeg](https://ffmpeg.org/legal.html) · [LAME](https://lame.sourceforge.io/license.txt) |
| 가사·멜로디·예제 미디어 | 샘플용으로 창작한 가사·멜로디와 이 악보를 바탕으로 직접 합성한 음원이다. 제3자 곡·녹음·캐릭터 이미지는 포함하지 않는다. 합성 음성에는 위 크레딧과 음성 이용 규약을 적용한다. |
| 조사 자료 | 문서로 인용했으며 외부 코드, 모델, 녹음 및 그림을 이 저장소에 가져오지 않았다. 프로젝트 코드에 대한 별도의 공개 라이선스는 지정되지 않았다. |
