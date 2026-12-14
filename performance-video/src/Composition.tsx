import {Audio} from '@remotion/media';
import {memo, useMemo} from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import rawEpisodes from './generated/episodes.json';
import './style.css';

type Track = {src: string; seconds: number; lufs: number; buckets: number[][]};
type Detail = {label: string; text: string};
type Episode = {
  id: string;
  genre: string;
  title: string;
  tempo: number;
  genreIndex: number;
  genreCount: number;
  modeLabel: string;
  details: Detail[];
  tracks: Track[];
  profile: string;
  humanize: boolean;
  timings: (number | null)[];
  pitch: (number | null)[];
};

export const episodes: Episode[] = rawEpisodes;
const PLOT_W = 1696;
const PLOT_H = 114;
const leadSeconds = 0.7;
const switchSeconds = 0.55;
const holdSeconds = 0.65;

export function episodeTiming(episode: Episode, fps: number) {
  const aStart = Math.round(leadSeconds * fps);
  const aFrames = Math.ceil(episode.tracks[0].seconds * fps);
  const bFrames = Math.ceil(episode.tracks[1].seconds * fps);
  const bStart = aStart + aFrames + Math.round(switchSeconds * fps);
  return {aStart, aFrames, bStart, bFrames, total: bStart + bFrames + Math.round(holdSeconds * fps)};
}

export function videoTimeline(fps: number) {
  let current = 0;
  return episodes.map((episode) => {
    const timing = episodeTiming(episode, fps);
    const start = current;
    current += timing.total;
    return {episode, start, ...timing};
  });
}

const n2 = (value: number) => value.toString().padStart(2, '0');
const secondsText = (seconds: number) => {
  const tenths = Math.floor((seconds + 1e-6) * 10);
  return n2(Math.floor(tenths / 600)) + ':' + n2(Math.floor(tenths / 10) % 60) + '.' + tenths % 10;
};

function waveformPath(track: Track, axisSeconds: number, peak: number) {
  const scale = track.seconds / axisSeconds * PLOT_W / (track.buckets.length - 1);
  const middle = PLOT_H / 2;
  const coordinate = (bucket: number, side: number) =>
    (scale * bucket).toFixed(1) + ',' + (middle - track.buckets[bucket][side] / peak * (middle - 6)).toFixed(1);
  const top = track.buckets.map((_, i) => coordinate(i, 1));
  const bottom = track.buckets.map((_, n) => coordinate(track.buckets.length - 1 - n, 0));
  return 'M' + top.join('L') + 'L' + bottom.join('L') + 'Z';
}

function formatPair(values: (number | null)[], digits: number) {
  const formatter = new Intl.NumberFormat('en-US', {
    minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: false,
  });
  return values.map((value) => value === null ? '—' : formatter.format(value)).join('  →  ');
}

const WavePair = memo(({d, progress, active}: {d: string; progress: number; active: boolean}) => (
  <div className="plot">
    <svg className="wave-base" viewBox={'0 0 ' + PLOT_W + ' ' + PLOT_H} aria-hidden>
      <path d={d} fill="#65756c" />
    </svg>
    <svg className="wave-fill" viewBox={'0 0 ' + PLOT_W + ' ' + PLOT_H}
      style={{clipPath: 'inset(0 ' + (1 - progress) * 100 + '% 0 0)'}} aria-hidden>
      <path d={d} fill={active ? '#b2f986' : '#80aa6a'} />
    </svg>
    {active && <div className="cursor" style={{left: progress * PLOT_W}} />}
  </div>
));

const TrackPanel = ({
  take, track, offset, length, axisSeconds, peak, profile,
}: {
  take: 'A' | 'B'; track: Track; offset: number; length: number; axisSeconds: number;
  peak: number; profile: string;
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const localFrame = frame - offset;
  const elapsed = Math.min(track.seconds, Math.max(0, localFrame / fps));
  const active = localFrame >= 0 && localFrame < length;
  const completed = localFrame >= length;
  const progress = elapsed / axisSeconds;
  const d = useMemo(() => waveformPath(track, axisSeconds, peak), [track, axisSeconds, peak]);
  const ticks = Array.from({length: Math.floor(axisSeconds / 5) + 1}, (_, i) => i * 5);
  const status = active ? '재생 중' : completed ? '재생 완료' : '대기';

  return (
    <section className={'panel panel-' + take.toLowerCase() + (active ? ' active' : '')}>
      <header className="track-head">
        <span className="take-letter">{take}</span>
        <strong>{take === 'A' ? 'Skill 미적용' : 'Skill 적용'}</strong>
        <span className="track-workflow">{profile}</span>
        <div className="track-right">
          <span className="track-time">{secondsText(elapsed)}<em> / </em>{secondsText(track.seconds)}</span>
          <span className="track-level">{track.lufs.toFixed(2)} LUFS</span>
          <span className="track-status"><i />{status}</span>
        </div>
      </header>
      <div className="graph">
        <div className="zero" />
        {ticks.map((second) => (
          <div className="grid-tick" key={second} style={{left: second / axisSeconds * PLOT_W}} />
        ))}
        <WavePair d={d} progress={progress} active={active} />
      </div>
      <footer className="track-foot">
        <div className="ticks">
          {ticks.map((second) => (
            <span key={second} style={{left: second / axisSeconds * PLOT_W}}>
              {second === 0 ? '0 s' : second}
            </span>
          ))}
        </div>
      </footer>
    </section>
  );
};

const Details = memo(({episode}: {episode: Episode}) => (
  <aside className="details">
    <h2><span>B</span> 적용 세부사항</h2>
    <dl>
      {episode.details.map(({label, text}) => (
        <div className="detail-row" key={label}>
          <dt>{label}</dt><dd>{text}</dd>
        </div>
      ))}
    </dl>
    <div className="metrics">
      <div><span>모음–박 편차 P90</span><strong>{formatPair(episode.timings, 1)} ms</strong></div>
      <div><span>중앙 음정 절대오차</span><strong>{formatPair(episode.pitch, 2)} cent</strong></div>
      <small>악보 기준 측정값 · A → B</small>
    </div>
    <div className="character">
      <Img className="mascot" src={staticFile('zundamon.png')} />
    </div>
  </aside>
));

export const Comparison = ({episode}: {episode: Episode}) => {
  const {fps} = useVideoConfig();
  const timing = episodeTiming(episode, fps);
  const [a, b] = episode.tracks;
  const axisSeconds = Math.max(a.seconds, b.seconds);
  const peak = useMemo(() => Math.max(1, ...episode.tracks.flatMap((track) =>
    track.buckets.map(([lo, hi]) => Math.max(-lo, hi)))), [episode.tracks]);

  return (
    <AbsoluteFill className="scene">
      <header className="page-head">
        <div className="eyebrow"><i /> 즌다몬 가창 비교</div>
        <div className="series-count">장르  {n2(episode.genreIndex)} <span>/ {n2(episode.genreCount)}</span></div>
      </header>
      <div className="scene-title">
        <h1>{episode.genre}</h1><span lang="ja">「{episode.title}」</span>
        <div className="mode"><b>{episode.modeLabel}</b><span>{episode.tempo} BPM</span></div>
      </div>
      <TrackPanel take="A" track={a} offset={timing.aStart} length={timing.aFrames}
        axisSeconds={axisSeconds} peak={peak} profile={episode.profile + (episode.humanize ? ' · 기존 Humanize' : ' · 기존 조교')} />
      <TrackPanel take="B" track={b} offset={timing.bStart} length={timing.bFrames}
        axisSeconds={axisSeconds} peak={peak} profile="Vocal Performance Skill" />
      <Details episode={episode} />
      <footer className="credits">
        <span>동일 악보·노멀 음색 · 목표 −20 LUFS · 실제 MP3 파형</span>
        <span>VOICEVOX:ずんだもん <i /> 캐릭터 © SSS LLC</span>
      </footer>
      <Sequence name="A · 기존 가창" from={timing.aStart} durationInFrames={timing.aFrames} layout="none">
        <Audio src={staticFile(a.src)} />
      </Sequence>
      <Sequence name="B · Skill 적용" from={timing.bStart} durationInFrames={timing.bFrames} layout="none">
        <Audio src={staticFile(b.src)} />
      </Sequence>
    </AbsoluteFill>
  );
};

export const GenreComparisons = () => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{backgroundColor: '#080a09'}}>
      {videoTimeline(fps).map(({episode, start, total}) => (
        <Sequence key={episode.id} name={episode.genre + ' · ' + episode.modeLabel}
          from={start} durationInFrames={total}>
          <Comparison episode={episode} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
