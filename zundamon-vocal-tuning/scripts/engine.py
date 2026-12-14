"""VOICEVOX engine discovery, loopback transport and optional process ownership."""

import json
import math
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import ProxyHandler, Request, build_opener


class Engine:
    def __init__(self, base_url):
        url = urlsplit(base_url)
        if (url.scheme != 'http' or url.hostname not in {'localhost', '127.0.0.1', '::1'}
                or url.username or url.path not in {'', '/'} or url.query or url.fragment):
            raise ValueError('Use a loopback HTTP origin, e.g. http://127.0.0.1:50021')
        self.base_url = base_url.rstrip('/')
        self.opener = build_opener(ProxyHandler({}))

    def request(self, endpoint, payload=None, *, style=None, params=None, timeout=120):
        url = self.base_url + '/' + endpoint
        query = dict(params or {})
        if style is not None:
            query['speaker'] = style
        if query:
            url += '?' + urlencode(query)
        body = None if payload is None else json.dumps(payload, allow_nan=False).encode()
        request = Request(url, data=body, headers={'Content-Type': 'application/json'})
        try:
            with self.opener.open(request, timeout=timeout) as response:
                data = response.read()
        except HTTPError as error:
            raise ValueError(f'{endpoint}: HTTP {error.code}: {error.read().decode()}') from error
        return data if endpoint in {'frame_synthesis', 'synthesis'} else json.loads(data)

    def inspect(self, decoder_style=None, teacher_style=None):
        manifest = self.request('engine_manifest')
        singers = self.request('singers')
        paths = self.request('openapi.json')['paths']
        for endpoint in ('/sing_frame_audio_query', '/frame_synthesis'):
            if 'post' not in paths.get(endpoint, {}):
                raise ValueError(f'Engine lacks {endpoint}')
        rate = float(manifest.get('frame_rate', 0))
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError('Engine did not provide a valid singing frame_rate')
        decoders = [style for singer in singers if singer['name'] == 'ずんだもん'
                    for style in singer['styles'] if style.get('type') in {'frame_decode', 'sing'}]
        teachers = [(singer['name'], style) for singer in singers for style in singer['styles']
                    if style.get('type') in {'singing_teacher', 'sing'}]
        decoder = select(decoders, decoder_style)
        preferred = ([style for name, style in teachers if name == 'ずんだもん']
                     or [style for name, style in teachers if name == '波音リツ']
                     or [style for _, style in teachers])
        teacher = select(preferred if teacher_style is None else [s for _, s in teachers],
                         teacher_style)
        name = next(name for name, style in teachers if style['id'] == teacher['id'])
        return {'version': self.request('version'), 'style': decoder, 'teacher': teacher,
                'teacher_character': name, 'frame_rate': rate,
                'can_predict_volume': 'post' in paths.get('/sing_frame_volume', {})}


def select(styles, style_id):
    if style_id is not None:
        styles = [style for style in styles if style['id'] == style_id]
    if not styles:
        raise ValueError('No compatible singing style for the requested role')
    return min(styles, key=lambda style: (style['name'] != 'ノーマル', style['id']))


@contextmanager
def engine_session(base_url, executable=None, log_path=None):
    engine = Engine(base_url)
    if executable is None:
        yield engine
        return
    url = urlsplit(base_url)
    binary = Path(executable).resolve(strict=True)
    if not log_path:
        raise ValueError('An owned engine needs a log path')
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    with Path(log_path).open('wb') as log:
        process = subprocess.Popen([str(binary), '--host', url.hostname, '--port',
                                    str(url.port or 80)], cwd=binary.parent,
                                   stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
        try:
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(f'VOICEVOX exited ({process.returncode}); see {log_path}')
                try:
                    engine.request('version', timeout=2)
                    break
                except (URLError, TimeoutError):
                    time.sleep(0.5)
            else:
                raise RuntimeError(f'VOICEVOX startup timed out; see {log_path}')
            yield engine
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
