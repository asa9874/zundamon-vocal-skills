"""Set up the pinned Windows x64 renderers and local instrument assets."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import venv

HERE = Path(__file__).resolve().parent
ASSETS = HERE / '.assets'
ENV = HERE / '.venv'


def checksum(path):
    with path.open('rb') as file:
        return file_digest(file, 'sha256').hexdigest()


def assets(verify):
    manifest = json.loads((HERE / 'downloads.win-x64.json').read_text(encoding='utf-8'))
    if not verify:
        curl = shutil.which('curl.exe')
        extractor = shutil.which('tar.exe')
        if not curl or not extractor:
            raise RuntimeError('The Windows curl.exe and tar.exe commands must be available on PATH')
        ASSETS.mkdir(exist_ok=True)
    for asset in manifest:
        path = ASSETS / asset['file']
        marker = ASSETS / asset['marker']
        if not path.exists() and not verify:
            download = path.with_suffix(path.suffix + '.part')
            try:
                subprocess.run([curl, '-fLsS', '--retry', '2', '--connect-timeout', '20',
                                asset['url'], '-o', str(download)], check=True)
                if checksum(download) != asset['sha256']:
                    raise ValueError(f'Unexpected SHA-256 for {asset["file"]}')
                download.replace(path)
            finally:
                download.unlink(missing_ok=True)
        if not path.is_file() or checksum(path) != asset['sha256']:
            raise ValueError(f'Asset missing or SHA-256 mismatch: {path}')
        if not marker.exists() and not verify and asset.get('extract'):
            directory = ASSETS / asset['extract']
            directory.mkdir(exist_ok=True)
            subprocess.run([extractor, '-xf', str(path), '-C', str(directory)], check=True)
        if not marker.exists():
            raise FileNotFoundError(f'Distribution did not install {marker}')
        print(f'Verified {asset["file"]}', flush=True)
    if not verify:
        (ASSETS / 'surge' / 'Surge Synth Team' / 'SurgeXTUserData').mkdir(exist_ok=True)


def python_environment():
    interpreter = ENV / 'Scripts' / 'python.exe'
    if not interpreter.exists():
        venv.EnvBuilder(with_pip=True).create(ENV)
    subprocess.run([str(interpreter), '-m', 'pip', 'install', '-r', str(HERE / 'requirements.txt')], check=True)
    subprocess.run([str(interpreter), '-c',
                    "import dawdreamer, mido, soundfile, numpy, scipy; print('Python audio imports OK')"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='Check existing downloads and installed asset locations')
    parser.add_argument('--assets-only', action='store_true', help='Install native binaries and instruments only')
    args = parser.parse_args()
    if sys.platform != 'win32' or platform.machine().lower() not in ('amd64', 'x86_64'):
        parser.error('This distribution installer is for Windows x64. For other systems, provide equivalent paths in a custom catalog.')
    try:
        assets(args.verify)
        if not args.verify and not args.assets_only:
            python_environment()
        if not shutil.which('ffmpeg'):
            print('Install FFmpeg on PATH to export and measure the demo MP3s.')
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
