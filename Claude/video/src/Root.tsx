import {Composition, Still} from 'remotion';
import {Video, Cover, TOTAL_FRAMES} from './Video';
export const RemotionRoot: React.FC = () => (<>
  <Composition id="Short" component={Video} durationInFrames={TOTAL_FRAMES} fps={60} width={1080} height={1920}
    defaultProps={{blur: true}} />
  <Composition id="Cover" component={Cover} durationInFrames={TOTAL_FRAMES} fps={60} width={1080} height={1920} />
</>);
