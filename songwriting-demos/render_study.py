"""Render and resume the complete seven-genre A/B listening study."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import sys

from build_projects import CONDITIONS, FAMILIES, REPO, STUDY, TIMBRES, load_take, read
from render_song import Render, engine_session, render_project
from engine import Engine
from song_project import write_json


def jobs(out, families, genres, conditions, check_only):
    work = []
    pending = 0
    for family in families:
        for slug in genres:
            for side in conditions:
                try:
                    project = load_take(family, side, slug)
                except (FileNotFoundError, KeyError) as error:
                    print(f'Waiting for authored {family}/{slug}/{side}: {error}', flush=True)
                    pending += 1
                    continue
                folder = out / family / slug / side
                label = f'{family}/{slug}/{side}'
                fingerprint = sha256(json.dumps(project, sort_keys=True).encode()).hexdigest()
                if check_only:
                    print(f'Validated {label}', flush=True)
                    continue
                report = folder / 'render.json'
                if report.exists() and read(report).get('project_fingerprint') == fingerprint:
                    print(f'Already rendered {label}', flush=True)
                else:
                    work.append((label, folder, fingerprint, project))
    return work, pending


def run_one(job, url, info, cache):
    label, folder, fingerprint, project = job
    print(f'Rendering {label}', flush=True)
    run = Render(Engine(url), info, cache / label)
    report = render_project(project, run, folder)
    write_json(folder / 'render.json', {**report, 'project_fingerprint': fingerprint})
    print(f'{label}: {report["seconds"]:.2f} s, {report["mix"]["integrated_lufs"]:.2f} LUFS', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=STUDY / 'tracks')
    parser.add_argument('--family', choices=FAMILIES, action='append')
    parser.add_argument('--genre', choices=TIMBRES, action='append')
    parser.add_argument('--condition', choices=CONDITIONS, action='append')
    parser.add_argument('--check-only', action='store_true')
    parser.add_argument('--workers', type=int, choices=(1, 2, 3, 4), default=1)
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--engine-exe', type=Path)
    args = parser.parse_args()
    work, pending = jobs(args.out, args.family or FAMILIES, args.genre or TIMBRES,
                         args.condition or CONDITIONS, args.check_only)
    failures = []
    if work:
        cache = REPO / '.voicevox-cache' / 'songwriting' / 'renders'
        cache.mkdir(parents=True, exist_ok=True)
        with engine_session(args.engine, args.engine_exe, cache / 'owned-engine.log') as engine:
            info = engine.inspect()
            with ThreadPoolExecutor(max_workers=args.workers) as executor:
                tasks = {executor.submit(run_one, item, args.engine, info, cache): item[0] for item in work}
                for task in as_completed(tasks):
                    try:
                        task.result()
                    except (OSError, RuntimeError, TypeError, ValueError) as error:
                        print(f'FAILED {tasks[task]}: {error}', file=sys.stderr, flush=True)
                        failures.append(tasks[task])
    if pending or failures:
        parser.exit(1, f'{pending} inputs pending, {len(failures)} renders failed\n')


if __name__ == '__main__':
    main()
