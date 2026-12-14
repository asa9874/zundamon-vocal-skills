"""Audit experiment controls and write the listening index for completed renders."""

import argparse
import csv
from hashlib import sha256
from html import escape
import json
from pathlib import Path

from build_projects import FAMILIES, STUDY, read
from song_project import analyze, lead_notes, lead_sheet, prosody, voicevox, write_json

LABELS = {
    'composition': ('작곡', 'Composition'),
    'lyrics': ('작사', 'Lyrics'),
    'integrated': ('통합 창작', 'Integrated'),
}
GENRE_EN = {'kawaii': 'Kawaii Vocaloid pop', 'j-pop': 'Emotional J-POP', 'anime': 'Anime song',
            'ballad': 'Power ballad', 'denpa': 'Denpa', 'rock': 'J-Rock', 'jazz-rnb': 'Jazz / R&B'}
FILES = ('mix.mp3', 'lead-dry.flac', 'backing.flac', 'project.json', 'score.json',
         'note-map.json', 'melody.mid', 'arrangement.mid', 'lyrics.md', 'render.json')


def check_pair(family, a, b, a_report, b_report):
    assert a['tempo_map'] == b['tempo_map'] and a['meter_map'] == b['meter_map'], 'Tempo or meter control differs'
    assert a['end_beat'] == b['end_beat'] and a['tracks'] == b['tracks'], 'Duration or timbre control differs'
    assert abs(a_report['seconds'] - b_report['seconds']) < .024, 'Audio duration differs within pair'
    assert a_report['engine'] == b_report['engine'], 'Engine control differs'
    for report in (a_report, b_report):
        assert 89. <= report['seconds'] <= 95.5, 'Length outside 90-second study window'
        assert report['mix']['clipped_samples'] == 0, 'Clipping in decoded mix'
    if family == 'composition':
        text = lambda p: [tuple(item[k] for k in ('ja', 'reading', 'ko')) for item in p['lyrics']]
        assert text(a) == text(b), 'Composition condition altered the fixed full lyric sequence'
        assert lead_notes(a) != lead_notes(b), 'Composition lead is identical'
    elif family == 'lyrics':
        for field in ('sections', 'phrases', 'chords', 'notes'):
            assert a[field] == b[field], f'Lyrics condition altered the fixed {field}'
        assert a_report['artifact_sha256']['backing.flac'] == b_report['artifact_sha256']['backing.flac'], 'Backing stems differ'
    assert a_report['artifact_sha256']['mix.mp3'] != b_report['artifact_sha256']['mix.mp3'], 'A/B mix is identical'


def audit(out, briefs):
    complete, missing = [], []
    for family in FAMILIES:
        for slug, brief in briefs.items():
            base = Path('tracks') / family / slug
            folders = [out / base / condition for condition in ('a', 'b')]
            if not all((folder / name).exists() for folder in folders for name in FILES):
                missing.append(f'{family}/{slug}')
                continue
            projects = [read(folder / 'project.json') for folder in folders]
            reports = [read(folder / 'render.json') for folder in folders]
            check_pair(family, *projects, *reports)
            entry = {'family': family, 'slug': slug, 'genre': brief['genre'], 'bpm': brief['bpm'],
                     'base': base.as_posix(), 'takes': []}
            entry['brief_sha256'] = sha256(json.dumps(brief, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()
            row_name = f'{family}/{slug}'
            entry['blind_order'] = 'ba' if sha256(f'zundamon-study-v1:{row_name}'.encode()).digest()[0] & 1 else 'ab'
            for condition, project, report, folder in zip(('a', 'b'), projects, reports, folders, strict=True):
                summary = analyze(project)
                entry['takes'].append({'side': condition, 'title': project['title'], 'seconds': report['seconds'],
                                       'mix': report['mix'], 'engine': report['engine'],
                                       'lead': summary['lead'], 'section_count': len(project['sections']),
                                       'lyric_lines': len(project['lyrics']),
                                       'has_lead_sheet': (folder / 'lead-sheet.musicxml').exists()})
            complete.append(entry)
    return complete, missing


def make_readme(rows, missing, english=False):
    title = '# Zundamon composition and lyric writing study' if english else '# 즌다몬 작곡·작사 A/B 완성곡'
    navigation = ('[한국어](README.md) · [Blind listening](blind.html) · [Protocol](protocol.md) · [Results](results.ko.md)'
                  if english else '[English](README.en.md) · [블라인드 청취](blind.html) · [실험 조건](protocol.md) · [검증 결과](results.ko.md)')
    lines = [title, '', navigation, '']
    description = ('A uses the independent control author. B uses the two new skills. Each MP3 plays a full original song.'
                   if english else 'A는 독립 대조군, B는 신규 Skill 사용군이다. 각 MP3는 약 90초짜리 오리지널 완성곡이다.')
    local_player = ('To use the blind player, clone or download the repository and open `songwriting-demos/blind.html` in a browser.'
                    if english else '블라인드 플레이어는 저장소를 클론하거나 내려받은 뒤 브라우저에서 `songwriting-demos/blind.html`을 연다.')
    lines += [description, '', local_player, '']
    if missing:
        lines += [f'Rendered pairs · **{len(rows)}/21**', '']
    for family in FAMILIES:
        name = LABELS[family][english]
        lines += [f'## {name}', '', '| Genre | A | B |' if english else '| 장르 | A 미사용 | B 적용 |', '| --- | --- | --- |']
        for entry in rows:
            if entry['family'] != family:
                continue
            sides = []
            for take in entry['takes']:
                base = entry['base'] + '/' + take['side']
                sound = f'[{take["title"]}]({base}/mix.mp3)'
                words = 'Lyrics' if english else '가사·번역'
                notation = 'Score' if english else '악보'
                sheet = f' · [{notation}]({base}/lead-sheet.musicxml)' if take['has_lead_sheet'] else ''
                side = f'{sound} · [{words}]({base}/lyrics.md) · [MIDI]({base}/arrangement.mid){sheet} · [Stems]({base}/)'
                sides.append(side)
            genre = GENRE_EN[entry['slug']] if english else entry['genre']
            lines.append(f'| {genre} | {sides[0]} | {sides[1]} |')
        lines.append('')
    lines += ['**Voice · VOICEVOX:ずんだもん**', '']
    return '\n'.join(lines)


def blind_html(rows):
    contents = []
    for index, row in enumerate(rows, 1):
        players = []
        for number, side in enumerate(row['blind_order'], 1):
            source = escape(f'{row["base"]}/{side}/mix.mp3', quote=True)
            players.append(f'<div><p>버전 {number}</p><audio controls preload="none" src="{source}"></audio></div>')
        family = LABELS[row['family']][0]
        reveal = ' · '.join(f'버전 {i} = {"Skill 사용" if side == "b" else "Skill 미사용"}'
                            for i, side in enumerate(row['blind_order'], 1))
        contents.append(f'<article><h2>{index:02}. {escape(family)} / {escape(row["genre"])}</h2>'
                        f'<div class="tracks">{"".join(players)}</div>'
                        f'<details><summary>채점 후 조건 확인</summary><p>{reveal}</p></details></article>')
    return """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>즌다몬 블라인드 청취</title>
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:auto;max-width:1100px;padding:3rem 1.25rem;background:#0b100d;color:#eef4ef;font:1rem/1.55 system-ui,sans-serif}
h1{margin:0;font-size:clamp(2rem,5vw,3.25rem);letter-spacing:-.05em}
h2{font-size:1.15rem;margin:0;color:#b6f49d}
article{padding:1.2rem;margin-top:1rem;border:1px solid #334736;border-radius:12px;background:#141d17}
.tracks{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:1rem}
.tracks p{margin:.6rem 0 .25rem}
audio{width:100%}
details{margin-top:.65rem}
summary{cursor:pointer;color:#cbd9cc}
</style></head><body>
<main><h1>즌다몬 블라인드 청취</h1>
<p>같은 비교 안에서 1번과 2번을 한 번씩 듣고, 선호와 이유를 기록한 뒤 조건을 확인하세요.</p>
<p><a href="listening-ratings.csv" download>채점표 CSV</a></p>
""" + '\n'.join(contents) + '\n<p>VOICEVOX:ずんだもん</p></main></body></html>\n'


def write_ratings(path, rows):
    columns = ('pair', 'family', 'genre', 'version', 'listener', 'hook_recall_1_to_7', 'melody_1_to_7',
               'rhythm_1_to_7', 'harmony_1_to_7', 'structure_1_to_7', 'japanese_1_to_7',
               'meaning_1_to_7', 'singability_1_to_7', 'emotion_1_to_7',
               'overall_1_to_7', 'preferred_version', 'timestamp', 'notes')
    with path.open('w', newline='', encoding='utf-8-sig') as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for index, row in enumerate(rows, 1):
            for version in (1, 2):
                writer.writerow({'pair': index, 'family': row['family'], 'genre': row['genre'], 'version': version})


def results(rows, missing):
    tracks = [take for row in rows for take in row['takes']]
    lines = ['# 작곡·작사 비교 검증 결과', '', '[완성곡과 가사](README.md) · [실험 조건과 청취 절차](protocol.md)', '',
             f'**완료 {len(tracks)}곡 / 42곡.** 기술 검증과 사람의 청취 평가는 별개다. 청취자 선호도, 가사 인식률 및 훅 회상은 측정하지 않았다.', '']
    if tracks:
        loudness = [item['mix']['integrated_lufs'] for item in tracks]
        durations = [item['seconds'] for item in tracks]
        max_delta = max(abs(row['takes'][0]['mix']['integrated_lufs'] - row['takes'][1]['mix']['integrated_lufs']) for row in rows)
        peak = max(item['mix']['true_peak_dbtp'] for item in tracks)
        info = tracks[0]['engine']
        lines += [f'음원 길이 **{min(durations):.2f}–{max(durations):.2f}초**, 디코딩한 MP3 음량 **{min(loudness):.2f}–{max(loudness):.2f} LUFS**, 쌍별 최대 차이 **{max_delta:.2f} LU**, 최고 트루피크 **{peak:.2f} dBTP**. 클리핑 샘플은 없었다.',
                  f'VOICEVOX {info["version"]}, 즌다몬 {info["style"]["name"]} ID {info["style"]["id"]}, '
                  f'가창 쿼리 {info["teacher_character"]} ID {info["teacher"]["id"]}, {info["frame_rate"]:g} fps. '
                  '[실제 독음·가창 검증](engine-validation.json)', '',
                  '작곡은 일본어 가사·독음·번역의 전체 순서를 비교했다. 작사는 음표·구조·화성과 반주 FLAC을 확인했다. 모든 쌍의 엔진, BPM, 박자, 길이와 악기 배정을 대조했다.', '',
                  '| 비교 | 상황 | 길이 | A/B LUFS | 리드 음역 A → B (MIDI) |',
                  '| --- | --- | --- | --- | --- |']
        for row in rows:
            a, b = row['takes']
            lufs = f'{a["mix"]["integrated_lufs"]:.2f} / {b["mix"]["integrated_lufs"]:.2f}'
            tone = ' → '.join('–'.join(map(str, item['lead']['range'])) for item in (a, b))
            lines.append(f'| {LABELS[row["family"]][0]} | {row["genre"]} | {a["seconds"]:.2f}초 | {lufs} | {tone} |')
        lines += ['', '템포·길이·스테레오 배치는 통제했으며, 반주 음색은 작곡 의도를 들어볼 수 있도록 로컬 합성으로 구현했다. 스튜디오 연주나 상용 악기 음원의 질감은 이 평가의 범위 밖이다. 가사 평가에서는 모라가 맞아도 뜻이나 일본어 말맛은 직접 들어서 확인해야 한다.', '']
    if missing:
        lines += ['## 미완료 쌍', '', *[f'- `{row}`' for row in missing], '']
    lines += ['## 재현', '', '```powershell', 'python -m pip install -r requirements.txt',
              'python songwriting-demos/probe_engine.py --out songwriting-demos',
              'python songwriting-demos/render_study.py --check-only',
              'python songwriting-demos/render_study.py --engine http://127.0.0.1:50021 --workers 2',
              'python songwriting-demos/study_index.py --refresh-scores --match-pairs',
              'python -m unittest discover -s tests', '```', '',
              'VOICEVOX Editor를 먼저 실행한다. 별도의 실행 파일을 사용하려면 렌더 명령에 `--engine-exe`를 전달한다. 파일별 측정과 설정은 각 뮤직 폴더의 `render.json`에서 볼 수 있다.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=STUDY)
    parser.add_argument('--match-pairs', action='store_true', help='Lower the louder take from lossless stems when the gap exceeds .05 LU')
    parser.add_argument('--refresh-scores', action='store_true', help='Refresh lead sheets, diagnostics and score adapters without decoding audio')
    args = parser.parse_args()
    if args.refresh_scores:
        for report_path in (args.out / 'tracks').glob('*/*/*/render.json'):
            folder = report_path.parent
            project = read(folder / 'project.json')
            rate = read(report_path)['engine']['frame_rate']
            score, mapping = voicevox(project, rate)
            write_json(folder / 'score.json', score)
            write_json(folder / 'note-map.json', mapping)
            write_json(folder / 'diagnostics.json', {'composition': analyze(project), 'lyrics': prosody(project)})
            (folder / 'lead-sheet.musicxml').write_bytes(lead_sheet(project))
    rows, missing = audit(args.out, read(STUDY / 'briefs.json'))
    if args.match_pairs:
        from render_song import remaster_from_stems

        for row in rows:
            lower, higher = sorted(row['takes'], key=lambda item: item['mix']['integrated_lufs'])
            threshold = lower['mix']['integrated_lufs']
            if higher['mix']['integrated_lufs'] - threshold > .05001:
                folder = args.out / row['base'] / higher['side']
                measurement = remaster_from_stems(folder, threshold)
                print(f'{row["family"]}/{row["slug"]}: matched {higher["side"]} at {measurement["integrated_lufs"]:.2f} LUFS',
                      flush=True)
        rows, missing = audit(args.out, read(STUDY / 'briefs.json'))
    (args.out / 'README.md').write_text(make_readme(rows, missing), encoding='utf-8')
    (args.out / 'README.en.md').write_text(make_readme(rows, missing, english=True), encoding='utf-8')
    (args.out / 'blind.html').write_text(blind_html(rows), encoding='utf-8')
    (args.out / 'results.ko.md').write_text(results(rows, missing), encoding='utf-8')
    write_ratings(args.out / 'listening-ratings.csv', rows)
    write_json(args.out / 'index.json', {'pairs': rows, 'missing': missing})
    print(f'{len(rows)} checked pairs, {len(missing)} pending pairs')


if __name__ == '__main__':
    main()
