import {execFileSync} from 'node:child_process';
import {copyFileSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {basename, dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const demos = join(root, '..', 'performance-demos', 'genres');
const config = JSON.parse(readFileSync(join(root, 'data', 'genres.json'), 'utf8'));
const readJson = (directory, filename) => JSON.parse(readFileSync(join(directory, filename), 'utf8'));
const sampleRate = 48000;
const bucketCount = 720;

function readWaveform(path) {
  const pcm = execFileSync('ffmpeg', [
    '-v', 'error', '-i', path, '-map', '0:a:0', '-f', 'f32le', '-ar', String(sampleRate),
    '-ac', '2', 'pipe:1',
  ], {maxBuffer: 32 * 1024 * 1024, windowsHide: true});
  if (!pcm.length || pcm.length % 8) throw new Error('Invalid PCM for ' + path);
  const samples = pcm.length / 8;
  const buckets = Array.from({length: bucketCount}, (_, bucket) => {
    const start = Math.floor(samples * bucket / bucketCount);
    const stop = Math.floor(samples * (bucket + 1) / bucketCount);
    let low = 0;
    let high = 0;
    for (let frame = start; frame < stop; frame++) {
      const l = pcm.readFloatLE(8 * frame);
      const r = pcm.readFloatLE(8 * frame + 4);
      low = Math.min(low, l, r);
      high = Math.max(high, l, r);
    }
    return [Math.round(low * 10000), Math.round(high * 10000)];
  });
  return {seconds: samples / sampleRate, buckets};
}

const episodes = config.flatMap(({slug, details}, genreIndex) => {
  const folder = join(demos, slug);
  const score = readJson(folder, 'score.json');
  const report = readJson(folder, 'analysis.json');
  if (!score.genre || !Number.isFinite(score.tempo) || details.length !== 3) {
    throw new Error('Missing title, tempo or three display notes for ' + slug);
  }
  const mediaDir = join(root, 'public', 'audio', slug);
  mkdirSync(mediaDir, {recursive: true});

  return [['unaccompanied', '무반주'], ['backed', '반주 포함']].map(([mode, modeLabel]) => {
    const group = report.audio[mode].files;
    const tracks = ['a', 'b'].map((side) => {
      const item = group[side];
      if (!item?.file || basename(item.file) !== item.file || !item.file.endsWith('.mp3')) {
        throw new Error('Expected a local ' + mode + ' MP3 for ' + slug);
      }
      const path = join(folder, item.file);
      const wave = readWaveform(path);
      if (Math.abs(item.seconds - wave.seconds) > .015) {
        throw new Error('Decode and report differ in length for ' + path);
      }
      copyFileSync(path, join(mediaDir, item.file));
      return {src: ['audio', slug, item.file].join('/'), lufs: item.integrated_lufs, ...wave};
    });
    const values = (metric) => ['a', 'b'].map((side) => report[side].measurements[metric]);
    return {
      id: slug + '-' + mode, genre: score.genre, title: score.title, tempo: score.tempo,
      genreIndex: genreIndex + 1, genreCount: config.length, modeLabel, details, tracks,
      profile: report.controls.a.profile,
      humanize: Boolean(report.controls.a.humanize),
      timings: values('p90_abs_vowel_grid_ms'),
      pitch: values('median_abs_center_cents'),
    };
  });
});
mkdirSync(join(root, 'src', 'generated'), {recursive: true});
writeFileSync(join(root, 'src', 'generated', 'episodes.json'), JSON.stringify(episodes) + '\n');
console.log('Prepared ' + episodes.length + ' comparison segments from ' + episodes.length * 2 + ' decoded MP3s.');
