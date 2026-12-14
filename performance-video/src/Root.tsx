import {Composition, Still} from 'remotion';
import {GenreComparisons, videoTimeline} from './Composition';
import {GenreThumbnail} from './Thumbnail';

const fps = 60;
const duration = videoTimeline(fps).reduce((sum, episode) => sum + episode.total, 0);

export const RemotionRoot = () => (
  <>
    <Composition id="GenreComparisons" component={GenreComparisons}
      width={1920} height={1080} fps={fps} durationInFrames={duration} />
    <Still id="GenreThumbnail" component={GenreThumbnail} width={1920} height={1080} />
  </>
);
