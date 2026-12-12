"""Kana analysis, contextual VOICEVOX reading suggestions, and explicit lyric alignment."""

import argparse
import json
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
SMALL = 'ゃゅょぁぃぅぇぉゎ'
SEPARATORS = '、。・！？!?／/「」『』（）()，,．.　'


def vowel(mora):
    # Keep the tables explicit so unfamiliar loanword compounds can be audited.
    groups = {
        'あ': 'あかがさざただなはばぱまやらわぁゃゎ',
        'い': 'いきぎしじちぢにひびぴみりゐぃ',
        'う': 'うくぐすずつづぬふぶぷむゆるぅゅゔ',
        'え': 'えけげせぜてでねへべぺめれゑぇ',
        'お': 'おこごそぞとどのほぼぽもよろをぉょ',
    }
    return next((key for key, kana in groups.items() if mora[-1] in kana), None)


def moras(text):
    result = []
    boundary = True
    for char in unicodedata.normalize('NFKC', text):
        if char.isspace() or char in SEPARATORS:
            boundary = True
            continue
        if 'ァ' <= char <= 'ヶ':
            char = chr(ord(char) - 96)
        if char in SMALL:
            if boundary or not result or result[-1] in ('ん', 'っ', 'ー') or len(result[-1]) != 1:
                raise ValueError(f'Unattached small kana {char!r} in {text!r}')
            result[-1] += char
        elif ('あ' <= char <= 'ゔ') or char == 'ー':
            result.append(char)
        else:
            raise ValueError(f'Provide an explicit kana reading for {char!r} in {text!r}')
        boundary = False
    return result


def engine_units(units):
    out = []
    for mora in units:
        if mora == 'ー':
            physical = vowel(out[-1]) if out else None
            if not physical:
                raise ValueError('A written long mark needs a preceding vowel or an explicit sung reading')
            out.append(physical)
        else:
            out.append(mora)
    return out


def reading_candidate(text, engine_url, style=None):
    sys.path.insert(0, str(ROOT / 'zundamon-vocal-tuning' / 'scripts'))
    from engine import Engine

    engine = Engine(engine_url)
    if style is None:
        candidates = [entry for speaker in engine.request('speakers') if speaker['name'] == 'ずんだもん'
                      for entry in speaker['styles'] if entry.get('type') in ('talk', 'streaming_talk', None)]
        if not candidates:
            raise ValueError('Engine did not expose a Zundamon speech style. Supply --style for a speech model.')
        style = min(candidates, key=lambda item: (item['name'] != 'ノーマル', item['id']))['id']
    result = engine.request('audio_query', {}, style=style, params={'text': text})
    phrases = []
    for phrase in result['accent_phrases']:
        kana = ''.join(row['text'] for row in phrase['moras'])
        phrases.append({'kana': kana, 'moras': moras(kana), 'accent_nucleus': phrase['accent']})
    return {'text': text, 'reading': ''.join(phrase['kana'] for phrase in phrases),
            'accent_phrases': phrases, 'style': style, 'source': 'VOICEVOX speech audio_query candidate'}


def alignment_for(project):
    lead = {track['id'] for track in project['tracks'] if track['role'] == 'lead'}
    by_phrase = {}
    for note in project['notes']:
        if note['track'] in lead:
            by_phrase.setdefault(note.get('phrase_id'), []).append(note)
    by_id = {}
    for lyric in project['lyrics']:
        if lyric['phrase_id'] in by_id:
            raise ValueError('Automatic alignment takes one lyric entry per phrase. Author explicit groups for several entries.')
        by_id[lyric['phrase_id']] = lyric
    rows = []
    for phrase, notes in by_phrase.items():
        if phrase not in by_id:
            raise ValueError(f'Phrase {phrase!r} needs a lyric entry and an explicit reading')
        lyric = by_id[phrase]
        units = moras(lyric['reading'])
        notes = sorted(notes, key=lambda item: item['start_beat'])
        if len(units) != len(notes):
            raise ValueError(f'{phrase}: {len(units)} morae for {len(notes)} notes. Edit the wording, notes or alignment.')
        rows += [{'id': f'{note["id"]}-text', 'note_ids': [note['id']], 'lyric_id': lyric['id'],
                  'mora_indices': [index], 'mode': 'single'} for index, note in enumerate(notes)]
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('moras', 'reading', 'align', 'prosody'))
    parser.add_argument('source')
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--style', type=int)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    try:
        run(args)
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


def run(args):
    if args.action == 'moras':
        units = moras(args.source)
        result = {'moras': units, 'count': len(units), 'vowels': [vowel(m) for m in engine_units(units)]}
    elif args.action == 'reading':
        result = reading_candidate(args.source, args.engine, args.style)
    else:
        sys.path.insert(0, str(ROOT / 'zundamon-composition' / 'scripts'))
        from song_project import prosody, read_project

        project = read_project(Path(args.source))
        if args.action == 'align':
            if project.get('alignments'):
                raise ValueError('Source already has explicit alignments. Use prosody to inspect them.')
            result = {**project, 'alignments': alignment_for(project)}
        else:
            result = prosody(project)
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        if args.action in {'prosody', 'align'} and args.out.resolve() == Path(args.source).resolve():
            raise ValueError('Write to a separate output path')
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(serialized + '\n', encoding='utf-8')
    else:
        print(serialized)


if __name__ == '__main__':
    main()
