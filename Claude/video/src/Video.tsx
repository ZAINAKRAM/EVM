import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, interpolate} from 'remotion';
import {W, WE, words, FPS} from './lib/anim';
import {Camera, Layer, Page, BlurCtx, NoTextCtx} from './lib/Camera';
import {Cutout, Prop} from './lib/Cutout';
import {Tag, Slam, Caption, COLORS} from './lib/Text';
import {Stamp} from './lib/Stamp';

// ---- timeline: every cut is anchored to a whisper word time ----
const VO_END = Math.round(words[words.length - 1].end * FPS);
export const TOTAL_FRAMES = VO_END + 45;
const CUTS = [0, W(13) - 8, W(26) - 8, W(41) - 6, W(53) - 8, W(63) - 8, TOTAL_FRAMES];
const scene = (n: number) => ({from: CUTS[n], durationInFrames: CUTS[n + 1] - CUTS[n]});
const rel = (n: number) => (i: number) => W(i) - CUTS[n]; // word time inside scene n

const PAGE = {cream: '#EEE6D3', blue: '#2346C8', charcoal: '#2C2C30', navy: '#182A4C', plum: '#3B2D6B', felt: '#1F6A46'};
const DARK = '#2E2E33';

// S1 HOOK: In 2015 Google quietly slipped its own AI chip into its data centers.
const S1: React.FC = () => { const w = rel(0); return (
  <Camera seed={0.3}>
    <Page color={PAGE.cream} />
    <Layer depth={1} z={2}>
      <Cutout src="cutouts/server.png" x={540} y={1110} w={980} at={4} rot={-3} seed={1} />
      <Cutout src="cutouts/tpu3.png" x={1500} y={980} w={520} at={w(4) - 4} rot={8} enter="right" seed={2}
        moves={[{at: w(4), x: 560, y: 1020, rot: -4}, {at: w(11), y: 1110, w: 300, opacity: 0, stiffness: 90}]} />
      <Tag text="2015" at={w(1) - 2} x={540} y={720} color={COLORS.red} size={64} />
      <Tag text="GOOGLE" at={w(2) - 2} x={790} y={1420} color={COLORS.blue} rot={3} />
    </Layer>
    <Layer depth={1.8} z={4}><Prop src="cutouts/chips.png" x={120} y={1800} w={560} rot={-8} /></Layer>
    <Caption line={0} offset={CUTS[0]} color={DARK} />
  </Camera>); };

// S2 SHIFT: For the next ten years, the rest of the AI world paid Nvidia.
const S2: React.FC = () => { const w = rel(1); return (
  <Camera seed={1.7} shakes={[w(16)]}>
    <Page color={PAGE.blue} />
    <Layer depth={0.8} z={1}>
      <Slam text={'10\nYEARS'} at={w(16) - 2} y={930} size={250} />
    </Layer>
    <Layer depth={1} z={2}>
      <Cutout src="cutouts/gpu.png" x={540} y={1330} w={900} at={w(18) - 2} rot={-5} seed={3} />
      <Tag text="NVIDIA" at={w(25) - 2} x={540} y={1640} color={COLORS.green} size={60} />
    </Layer>
    <Caption line={1} offset={CUTS[1]} color="white" />
  </Camera>); };

// S3 MOVE: Google kept building. It called the chip a TPU, and trained Gemini 3 on it.
const S3: React.FC = () => { const w = rel(2); return (
  <Camera seed={2.9} punches={[w(30)]}>
    <Page color={PAGE.charcoal} />
    <Layer depth={1} z={2}>
      <Cutout src="cutouts/server.png" x={540} y={1100} w={900} at={4} rot={2} seed={4} kick={{at: w(29) - 4, dir: 1}} />
      <Cutout src="cutouts/tpu3.png" x={540} y={1090} w={900} at={w(30) - 2} rot={-3} enter="drop" seed={5} />
      <Tag text="TPU" at={w(34) - 2} x={250} y={760} color={COLORS.red} size={70} rot={-5} />
      <Tag text="GEMINI 3" at={w(37) - 2} x={760} y={1440} color={COLORS.blue} rot={3} />
    </Layer>
    <Layer depth={1.8} z={4}><Prop src="cutouts/chips.png" x={1000} y={1820} w={520} rot={12} /></Layer>
    <Caption line={2} offset={CUTS[2]} color="white" />
  </Camera>); };

// S4: Then Anthropic signed up for as many as one million of them.
const S4: React.FC = () => { const w = rel(3); return (
  <Camera seed={4.1} shakes={[w(49)]}>
    <Page color={PAGE.navy} />
    <Layer depth={0.8} z={1}><Slam text="1,000,000" at={w(49) - 2} y={870} size={170} spacing={-6} /></Layer>
    <Layer depth={1} z={2}>
      <Tag text="ANTHROPIC" at={w(42) - 2} x={540} y={700} color={COLORS.coral} size={62} />
      <Tag text="OCT 2025" at={w(44)} x={820} y={1580} color={COLORS.red} size={44} rot={4} />
      <Cutout src="cutouts/tpu4.png" x={540} y={1320} w={760} at={w(42) + 8} rot={4} seed={6} moves={[{at: w(49), y: 1360, rot: -2}]} />
    </Layer>
    <Caption line={3} offset={CUTS[3]} color="white" />
  </Camera>); };

// S5 PROOF: Now Meta is reportedly in talks to buy them too.
const S5: React.FC = () => { const w = rel(4); return (
  <Camera seed={5.3} shakes={[w(53) + 4, w(54)]}>
    <Page color={PAGE.plum} />
    <Layer depth={1} z={2}>
      <Stamp src="stamps/gemini.jpg" name="Gemini 3" sub="2025" at={w(53) - 2} x={300} y={880} rot={-5} seed={1} />
      <Stamp src="stamps/anthropic.jpg" name="Anthropic" sub="2025" at={w(53) + 6} x={780} y={900} rot={4} seed={2} />
      <Stamp src="stamps/meta.jpg" name="Meta" sub="2027?" at={w(54) - 2} x={540} y={1380} rot={-2} seed={3} />
      <Tag text="IN TALKS" at={w(58) - 2} x={760} y={1650} color={COLORS.red} size={58} rot={-6} />
    </Layer>
    <Caption line={4} offset={CUTS[4]} color="white" />
  </Camera>); };

// S6 PAYOFF: Nvidia still holds the best hand at the table. But for the first time since 2015, Google is dealing.
const S6: React.FC = () => { const w = rel(5); const ace = w(79) - 4; return (
  <Camera seed={6.6} punches={[ace + 6]} shakes={[w(78), ace + 8]} extraPush={{at: w(72), amount: 0.05}}>
    <Page color={PAGE.felt} />
    <Layer depth={0.8} z={1}><Slam text="2015" at={w(78) - 2} y={720} size={300} color="rgba(255,255,255,0.95)" /></Layer>
    <Layer depth={1} z={2}>
      <Cutout src="cutouts/jack.png" x={540} y={1150} w={430} at={6} rot={-4} enter="deal" seed={7}
        moves={[{at: w(67), x: 330, y: 1200, rot: -16}]} />
      <Cutout src="cutouts/queen.png" x={540} y={1150} w={430} at={12} rot={2} enter="deal" seed={8}
        moves={[{at: w(67) + 4, x: 440, y: 1170, rot: -7}]} />
      <Cutout src="cutouts/king.png" x={540} y={1150} w={430} at={w(63)} rot={-2} enter="deal" seed={9}
        moves={[{at: w(67) + 8, x: 560, y: 1160, rot: 3}]}>
      </Cutout>
      <Tag text="NVIDIA" at={w(63) + 8} x={330} y={1500} color={COLORS.green} size={56} rot={2} />
      <Cutout src="cutouts/ace.png" x={600} y={1110} w={470} at={ace} rot={8} enter="right" seed={10} z={6} />
      <Tag text="GOOGLE" at={ace + 10} x={740} y={1520} color={COLORS.blue} size={64} rot={-3} z={7} />
    </Layer>
    <Layer depth={1.8} z={4}><Prop src="cutouts/chips.png" x={110} y={1790} w={600} rot={-10} /></Layer>
    <Caption line={5} offset={CUTS[5]} color="white" until={w(72) - 6} />
    <Sequence from={w(72) - 6}><CaptionSwap /></Sequence>
  </Camera>); };
// line 6 replaces line 5 in the same scene
const CaptionSwap: React.FC = () => <Caption line={6} offset={W(72) - 6} color="white" />;

// ---- sound: whooshes on cuts, pops on tags, thuds on slams/stamps, card slides ----
type Cue = {at: number; src: string; vol?: number};
const CUES: Cue[] = [
  ...CUTS.slice(1, 6).map((c) => ({at: c - 6, src: 'sfx/whoosh_fast_1490.mp3', vol: 0.45})),
  {at: 4, src: 'sfx/whoosh_air_1489.mp3', vol: 0.4},
  {at: W(1) - 2, src: 'sfx/pop_hard_2364.mp3', vol: 0.5}, {at: W(2) - 2, src: 'sfx/pop_dry_2356.mp3', vol: 0.6},
  {at: W(4) - 4, src: 'sfx/whoosh_sweep_166.mp3', vol: 0.5},
  {at: W(16) - 2, src: 'sfx/slam_zoom_impact_772.mp3', vol: 0.55}, {at: W(18) - 2, src: 'sfx/whoosh_sweep_166.mp3', vol: 0.4},
  {at: W(25) - 2, src: 'sfx/pop_hard_2364.mp3', vol: 0.5},
  {at: W(29) - 4, src: 'sfx/whoosh_sweep_166.mp3', vol: 0.6}, {at: W(30) + 6, src: 'sfx/thud_wood_2182.mp3', vol: 0.5},
  {at: W(34) - 2, src: 'sfx/pop_dry_2356.mp3', vol: 0.6}, {at: W(37) - 2, src: 'sfx/pop_dry_2356.mp3', vol: 0.6},
  {at: W(42) - 2, src: 'sfx/pop_hard_2364.mp3', vol: 0.5}, {at: W(44), src: 'sfx/pop_dry_2356.mp3', vol: 0.5},
  {at: W(42) + 8, src: "sfx/whoosh_sweep_166.mp3", vol: 0.4},
  {at: W(49) - 2, src: 'sfx/slam_zoom_impact_772.mp3', vol: 0.55},
  {at: W(53) - 2, src: 'sfx/thud_wood_2182.mp3', vol: 0.6}, {at: W(53) + 6, src: 'sfx/thud_wood_2182.mp3', vol: 0.6},
  {at: W(54) - 2, src: 'sfx/thud_wood_2182.mp3', vol: 0.6}, {at: W(58) - 2, src: 'sfx/pop_hard_2364.mp3', vol: 0.5},
  {at: CUTS[5] + 6, src: 'sfx/card_slide_1530.mp3', vol: 0.5}, {at: CUTS[5] + 12, src: 'sfx/card_slide_1530.mp3', vol: 0.4},
  {at: W(63), src: 'sfx/card_flick_2380.mp3', vol: 0.6}, {at: W(63) + 8, src: 'sfx/pop_dry_2356.mp3', vol: 0.5},
  {at: W(67), src: 'sfx/card_slide_1530.mp3', vol: 0.4},
  {at: W(78) - 2, src: 'sfx/slam_zoom_impact_772.mp3', vol: 0.5},
  {at: W(79) - 4, src: 'sfx/card_flick_2380.mp3', vol: 0.7}, {at: W(79) + 6, src: 'sfx/pop_hard_2364.mp3', vol: 0.55},
  {at: CUTS[5] + 4, src: 'sfx/chips_handling_1939.mp3', vol: 0.3},
];
// speech intervals for music ducking
const SPEECH = words.map((w) => [Math.round(w.start * FPS), Math.round(w.end * FPS)]);
const musicVol = (f: number) => {
  const near = SPEECH.some(([s, e]) => f >= s - 10 && f <= e + 14);
  const base = near ? 0.033 : 0.06;          // ~-20 dB under voice, lifts a little in gaps
  const fadeOut = interpolate(f, [TOTAL_FRAMES - 40, TOTAL_FRAMES], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const fadeIn = interpolate(f, [0, 12], [0.4, 1], {extrapolateRight: 'clamp'});
  return base * fadeOut * fadeIn;
};

export const Video: React.FC<{blur?: boolean}> = ({blur = true}) => (
  <BlurCtx.Provider value={blur}>
    <AbsoluteFill style={{background: PAGE.charcoal}}>
      {[S1, S2, S3, S4, S5, S6].map((S, i) => <Sequence key={i} {...scene(i)}><S /></Sequence>)}
      <Audio src={staticFile('audio/vo.wav')} />
      <Audio src={staticFile('audio/music.mp3')} startFrom={60 * 8} volume={musicVol} />
      {CUES.map((c, i) => <Sequence key={`c${i}`} from={Math.max(0, c.at)}><Audio src={staticFile(c.src)} volume={c.vol ?? 0.5} /></Sequence>)}
    </AbsoluteFill>
  </BlurCtx.Provider>
);
void WE;

// Cover: clean frame of the payoff, no text
export const COVER_FRAME = TOTAL_FRAMES - 20;
export const Cover: React.FC = () => (
  <NoTextCtx.Provider value={true}><BlurCtx.Provider value={false}>
    <AbsoluteFill><Sequence {...scene(5)}><S6 /></Sequence></AbsoluteFill>
  </BlurCtx.Provider></NoTextCtx.Provider>
);
