"""Verify the installed engine's reading suggestion and singing phonemes."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'zundamon-composition' / 'scripts'))
from copy import deepcopy

from render_song import Render, command_parser, engine_session, native_query, synthesize
from japanese import reading_candidate
from render_backing import RATE
from score import compile_score
from song_project import write_json


def main():
    parser = command_parser(__doc__)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with engine_session(args.engine, args.engine_exe, args.out / 'engine.log') as engine:
        info = engine.inspect(args.style, args.teacher)
        run = Render(engine, info, args.out / '.voicevox-cache')
        reading = reading_candidate('切符を買って、駅へ。', args.engine)
        doc = {'tempo': 110, 'notes': [{'midi': 65, 'kana': kana, 'beats': .75}
                                      for kana in ('きゃ', 'ん', 'あ', 'っ', 'てぃ', 'が')]}
        compiled = compile_score(doc, run.rate)
        query = native_query(run, compiled)
        audio = synthesize(run, query)
        symbols = [item['phoneme'] for item in query['phonemes']]
        if not {'ky', 'N', 'cl'}.issubset(symbols) or symbols[0] != 'pau' or not audio.any():
            raise ValueError('Probe did not return the requested glide, moraic nasal, closure and audible synthesis')
        multi = deepcopy(compiled)
        multi['notes'][1]['lyric'] = 'あお'
        cases = {'two_morae_in_one_note': multi, 'initial_silence_removed': {'notes': compiled['notes'][1:]}}
        behavior = {}
        for label, candidate in cases.items():
            try:
                returned = run.query(candidate)
            except ValueError as error:
                behavior[label] = {'accepted': False, 'diagnostic': str(error)}
            else:
                behavior[label] = {'accepted': True, 'phoneme_count': len(returned['phonemes'])}
        report = {'engine': info, 'input_reading': reading, 'pronunciation_probe_score': doc,
                  'phonemes': symbols, 'seconds': round(len(audio) / RATE, 6),
                  'edge_cases': behavior}
        write_json(args.out / 'engine-validation.json', report)
        print(f'{info["version"]}: valid reading, score, phonemes and {len(audio) / RATE:.2f} s of singing')


if __name__ == '__main__':
    main()
