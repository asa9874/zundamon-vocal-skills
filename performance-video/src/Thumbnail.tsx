import {AbsoluteFill, Img, staticFile} from 'remotion';
import {episodes} from './Composition';

const comparison = episodes.find(({id}) => id === 'j-pop-unaccompanied');
if (!comparison) throw new Error('The J-POP unaccompanied comparison is required for the thumbnail');

const tracks = comparison.tracks;
const width = 754;
const height = 112;
const peak = Math.max(...tracks.flatMap(({buckets}) => buckets.map(([lo, hi]) => Math.max(-lo, hi))));
const duration = Math.max(...tracks.map(({seconds}) => seconds));

function drawTrack({buckets, seconds}: (typeof tracks)[number]) {
  const xScale = width * seconds / (duration * (buckets.length - 1));
  const y = (value: number) => (height / 2 - value / peak * (height / 2 - 4)).toFixed(1);
  const point = (index: number, side: number) => (index * xScale).toFixed(1) + ',' + y(buckets[index][side]);
  const upper = buckets.map((_, index) => point(index, 1));
  const lower = buckets.map((_, index) => point(buckets.length - 1 - index, 0));
  return 'M' + upper.join('L') + 'L' + lower.join('L') + 'Z';
}

const paths = tracks.map(drawTrack);
const cream = '#f7fbf6';
const lime = '#bcff80';
const typeface = '"Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans CJK KR", sans-serif';

function WaveformCard({applied}: {applied: boolean}) {
  const color = applied ? lime : cream;
  return (
    <div style={{
      display: 'flex', alignItems: 'center', width: 1070, height: 162,
      backgroundColor: applied ? '#132218' : '#151c18',
      border: '3px solid ' + (applied ? '#9fde75' : '#50645a'), borderRadius: 22,
      padding: '0 25px', columnGap: 18,
    }}>
      <div style={{display: 'flex', alignItems: 'center', columnGap: 14, color, width: 246, flexShrink: 0}}>
        <span style={{
          display: 'grid', placeItems: 'center', width: 55, height: 55, borderRadius: 9,
          color: '#102114', backgroundColor: color, fontFamily: 'Arial, sans-serif',
          fontSize: 40, fontWeight: 900,
        }}>{applied ? 'B' : 'A'}</span>
        <strong style={{fontSize: 55, fontWeight: 800, letterSpacing: '-0.075em'}}>{applied ? '적용' : '미적용'}</strong>
      </div>
      <svg viewBox={'0 0 ' + width + ' ' + height} width={width} height={height} aria-hidden>
        <path d={'M0 ' + height / 2 + 'H' + width} stroke={applied ? '#5c7e53' : '#58695e'} />
        <path d={paths[applied ? 1 : 0]} fill={applied ? lime : '#e1ece4'} />
      </svg>
    </div>
  );
}

export const GenreThumbnail = () => (
  <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#090d0a', fontFamily: typeface, color: cream}}>
    <Img src={staticFile('thumbnail-backdrop.png')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <AbsoluteFill style={{background: 'linear-gradient(90deg,rgba(7,11,8,.55),rgba(7,11,8,.06) 77%)'}} />
    <div style={{
      position: 'absolute', right: 55, top: 87, width: 633, height: 820, borderRadius: '50%',
      background: 'radial-gradient(ellipse, rgba(136,221,82,.22), rgba(15,37,19,0) 68%)',
    }} />
    <Img src={staticFile('zundamon.png')} style={{
      position: 'absolute', height: 1240, width: 'auto', right: 19, top: 63,
      filter: 'drop-shadow(0 0 11px rgba(162,238,97,.36))',
    }} />
    <div style={{
      position: 'absolute', inset: 'auto 0 0 0', height: 122,
      backgroundImage: 'linear-gradient(transparent, rgba(6,9,7,.56))',
    }} />
    <div style={{position: 'absolute', left: 96, top: 65, display: 'flex', alignItems: 'center', gap: 20}}>
      <span style={{
        backgroundColor: lime, color: '#132016', font: '800 28px Arial, sans-serif', letterSpacing: '.035em',
        padding: '10px 15px', borderRadius: 7,
      }}>VOICEVOX</span>
      <span style={{fontSize: 32, fontWeight: 750, color: '#dceadf'}}>7개 장르</span>
    </div>
    <div style={{position: 'absolute', left: 84, top: 151, fontWeight: 800, lineHeight: 1.07, letterSpacing: '-0.075em'}}>
      <div style={{fontSize: 139}}>즌다몬 가창</div>
      <div style={{fontSize: 125, color: lime}}>스킬 전후 비교</div>
    </div>
    <div style={{position: 'absolute', left: 96, top: 488, display: 'grid', gap: 21}}>
      <WaveformCard applied={false} />
      <WaveformCard applied />
    </div>
    <div style={{position: 'absolute', left: 96, top: 882, fontSize: 29, fontWeight: 700, color: '#c7d5ca'}}>
      실제 J-POP 무반주 파형
    </div>
  </AbsoluteFill>
);
