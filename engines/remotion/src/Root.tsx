// Motion graphics for reels. Rendered with alpha (ProRes 4444) and overlaid by the vedit pipeline.
// Compositions: IconPop (animated icons instead of emoji), Counter, KineticTitle, LowerThird.
import React from 'react';
import {KeywordPop, Checklist, SplitCompare, checklistFrames, splitFrames} from './Explainer';
import {Wireless3D, wireless3DFrames} from './Three';
import type {TopicMeta} from './topics/types';
import {StickScene, stickFrames, LottieClip, RiveClip} from './Stickman';

// every src/topics/*.tsx that exports `meta` becomes a composition (agents add files, never edit this one)
declare const require: any;
const ctx = require.context('./topics', false, /\.tsx$/);
const TOPICS: TopicMeta[] = ctx.keys().map((k: string) => ctx(k).meta).filter(Boolean);
import {AbsoluteFill, Composition, interpolate, spring, useCurrentFrame, useVideoConfig, staticFile, continueRender, delayRender} from 'remotion';

const FPS = 30;

const useFont = (family: string, file: string) => {
  const [handle] = React.useState(() => delayRender('font ' + family));
  React.useEffect(() => {
    const f = new FontFace(family, `url(${staticFile(file)})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(handle); }).catch(() => continueRender(handle));
  }, []);
};

// ---- Icons (simple vector shapes, animated) ----------------------------------------
const ICONS: Record<string, (c: string) => React.ReactNode> = {
  fire: (c) => <path d="M50 5 C60 30 85 40 80 70 C77 90 62 98 50 98 C35 98 20 88 20 68 C20 50 35 45 38 25 C45 35 48 40 50 45 C52 30 50 15 50 5Z" fill={c} />,
  heart: (c) => <path d="M50 90 L15 55 C0 40 8 12 30 12 C40 12 46 18 50 25 C54 18 60 12 70 12 C92 12 100 40 85 55Z" fill={c} />,
  money: (c) => <g><rect x="8" y="25" width="84" height="50" rx="8" fill={c} /><circle cx="50" cy="50" r="15" fill="#0b3d1a" /><text x="50" y="58" fontSize="22" textAnchor="middle" fill={c} fontWeight="900">₹</text></g>,
  laugh: (c) => <g><circle cx="50" cy="50" r="44" fill={c} /><path d="M25 38 Q32 30 39 38" stroke="#222" strokeWidth="5" fill="none" /><path d="M61 38 Q68 30 75 38" stroke="#222" strokeWidth="5" fill="none" /><path d="M25 55 Q50 90 75 55Z" fill="#222" /></g>,
  thumbs: (c) => <path d="M30 45 L45 15 C52 15 56 22 54 30 L52 40 L80 40 C88 40 92 48 89 55 L80 85 C78 90 74 92 70 92 L30 92Z M10 45 H25 V92 H10Z" fill={c} />,
  shock: (c) => <g><circle cx="50" cy="50" r="44" fill={c} /><circle cx="35" cy="40" r="7" fill="#222" /><circle cx="65" cy="40" r="7" fill="#222" /><ellipse cx="50" cy="68" rx="10" ry="14" fill="#222" /></g>,
  check: (c) => <path d="M10 55 L38 82 L92 22" stroke={c} strokeWidth="14" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
  cross: (c) => <path d="M18 18 L82 82 M82 18 L18 82" stroke={c} strokeWidth="14" strokeLinecap="round" />,
};

export const IconPop: React.FC<{icon: string; color: string; label?: string}> = ({icon, color, label}) => {
  useFont('Anton', 'Anton-Regular.ttf');
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 9, stiffness: 160}});
  const out = interpolate(f, [durationInFrames - 8, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const wob = Math.sin(f / 4) * 6 * (1 - Math.min(1, f / 30));
  const rays = Array.from({length: 10});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: out}}>
      <svg width="420" height="420" viewBox="-20 -20 140 140" style={{position: 'absolute'}}>
        {rays.map((_, i) => {
          const a = (i / rays.length) * Math.PI * 2;
          const r1 = 52 + 10 * s, r2 = 52 + 28 * s;
          return <line key={i} x1={50 + Math.cos(a) * r1} y1={50 + Math.sin(a) * r1} x2={50 + Math.cos(a) * r2} y2={50 + Math.sin(a) * r2}
            stroke={color} strokeWidth="4" strokeLinecap="round" opacity={interpolate(f, [4, 18], [1, 0], {extrapolateRight: 'clamp'})} />;
        })}
      </svg>
      <svg width="300" height="300" viewBox="0 0 100 100" style={{transform: `scale(${s}) rotate(${wob}deg)`, filter: 'drop-shadow(0 8px 10px rgba(0,0,0,.45))'}}>
        {(ICONS[icon] || ICONS.fire)(color)}
      </svg>
      {label ? <div style={{position: 'absolute', top: 640, fontFamily: 'Anton', fontSize: 90, color: 'white', WebkitTextStroke: '6px black', paintOrder: 'stroke', transform: `translateY(${(1 - s) * 60}px)`}}>{label}</div> : null}
    </AbsoluteFill>
  );
};

export const Counter: React.FC<{from: number; to: number; prefix?: string; suffix?: string; label?: string}> = ({from, to, prefix = '', suffix = '', label}) => {
  useFont('Anton', 'Anton-Regular.ttf');
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = interpolate(f, [0, durationInFrames * 0.7], [0, 1], {extrapolateRight: 'clamp', easing: (t) => 1 - Math.pow(1 - t, 3)});
  const v = Math.round(from + (to - from) * p);
  const pop = f > durationInFrames * 0.7 ? 1 + 0.12 * Math.exp(-(f - durationInFrames * 0.7) / 4) : 1;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
      <div style={{fontFamily: 'Anton', fontSize: 220, color: '#FFE500', WebkitTextStroke: '10px black', paintOrder: 'stroke', transform: `scale(${pop})`}}>
        {prefix}{v.toLocaleString('en-IN')}{suffix}
      </div>
      {label ? <div style={{fontFamily: 'Anton', fontSize: 70, color: 'white', WebkitTextStroke: '5px black', paintOrder: 'stroke'}}>{label}</div> : null}
    </AbsoluteFill>
  );
};

export const KineticTitle: React.FC<{words: string[]; colors?: string[]}> = ({words, colors = ['#ffffff', '#FFE500', '#7AFF66']}) => {
  useFont('Anton', 'Anton-Regular.ttf');
  useFont('Bangers', 'Bangers-Regular.ttf');
  useFont('PermanentMarker', 'PermanentMarker-Regular.ttf');
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const fams = ['Anton', 'PermanentMarker', 'Bangers'];
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 10}}>
      {words.map((w, i) => {
        const s = spring({frame: f - i * 6, fps, config: {damping: 11}});
        return <div key={i} style={{fontFamily: fams[i % 3], fontSize: i % 3 === 1 ? 120 : 150, color: colors[i % colors.length],
          WebkitTextStroke: '8px black', paintOrder: 'stroke', transform: `translateX(${(1 - s) * (i % 2 ? 600 : -600)}px) rotate(${(1 - s) * 12}deg)`, opacity: s}}>{w}</div>;
      })}
    </AbsoluteFill>
  );
};

export const LowerThird: React.FC<{title: string; sub?: string}> = ({title, sub}) => {
  useFont('Anton', 'Anton-Regular.ttf');
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 14}});
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 70, top: 1250, transform: `translateX(${(1 - s) * -700}px)`}}>
        <div style={{background: '#FFE500', color: '#111', fontFamily: 'Anton', fontSize: 72, padding: '6px 26px'}}>{title}</div>
        {sub ? <div style={{background: '#111', color: '#fff', fontFamily: 'Anton', fontSize: 44, padding: '4px 26px', display: 'inline-block'}}>{sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

export const Root: React.FC = () => (
  <>
    <Composition id="IconPop" component={IconPop} width={1080} height={1920} fps={FPS} durationInFrames={36} defaultProps={{icon: 'fire', color: '#FF7A00', label: ''}} />
    <Composition id="Counter" component={Counter} width={1080} height={1920} fps={FPS} durationInFrames={60} defaultProps={{from: 0, to: 1000, prefix: '₹', suffix: '', label: ''}} />
    <Composition id="KineticTitle" component={KineticTitle} width={1080} height={1920} fps={FPS} durationInFrames={60} defaultProps={{words: ['YE', 'kya', 'HUA?']}} />
    <Composition id="KeywordPop" component={KeywordPop} width={1080} height={1920} fps={FPS} durationInFrames={54}
      defaultProps={{word: 'CACHE', sub: 'fast memory', color: '#FFE500'}}
      calculateMetadata={({props}) => ({durationInFrames: Math.round((props.dur ?? 1.8) * FPS)})} />
    <Composition id="Checklist" component={Checklist} width={1080} height={1920} fps={FPS} durationInFrames={90}
      defaultProps={{title: '3 steps', items: ['One', 'Two', 'Three']} as any}
      calculateMetadata={({props}) => ({durationInFrames: checklistFrames(props as any)})} />
    <Composition id="SplitCompare" component={SplitCompare} width={1080} height={1920} fps={FPS} durationInFrames={120}
      defaultProps={{top: {title: 'Old way', points: ['slow']}, bottom: {title: 'New way', points: ['fast']}} as any}
      calculateMetadata={({props}) => ({durationInFrames: splitFrames(props as any)})} />
    <Composition id="Wireless3D" component={Wireless3D} width={1080} height={1920} fps={FPS} durationInFrames={128}
      defaultProps={{title: 'Bluetooth', from: 'Phone', to: 'Earbuds'} as any}
      calculateMetadata={({props}) => ({durationInFrames: wireless3DFrames(props as any)})} />
    <Composition id="StickScene" component={StickScene} width={1080} height={1920} fps={FPS} durationInFrames={120}
      defaultProps={{title: 'Hi!', actors: [{track: [{t: 0, pose: 'stand'}, {t: 0.6, pose: 'wave'}]}]} as any}
      calculateMetadata={({props}) => ({durationInFrames: stickFrames(props as any)})} />
    <Composition id="LottieClip" component={LottieClip} width={1080} height={1920} fps={FPS} durationInFrames={90}
      defaultProps={{src: 'lottie/_test_pulse.json'} as any}
      calculateMetadata={({props}) => ({durationInFrames: Math.round(((props as any).dur ?? 3) * FPS)})} />
    <Composition id="RiveClip" component={RiveClip} width={1080} height={1920} fps={FPS} durationInFrames={90}
      defaultProps={{src: 'rive/example.riv'} as any}
      calculateMetadata={({props}) => ({durationInFrames: Math.round(((props as any).dur ?? 3) * FPS)})} />
    {TOPICS.map((t) => (
      <Composition key={t.id} id={t.id} component={t.component} width={1080} height={1920} fps={FPS}
        durationInFrames={t.durationInFrames} defaultProps={(t.defaultProps ?? {}) as any}
        calculateMetadata={t.calc ? ({props}) => ({durationInFrames: t.calc!(props)}) : undefined} />
    ))}
    <Composition id="LowerThird" component={LowerThird} width={1080} height={1920} fps={FPS} durationInFrames={75} defaultProps={{title: 'NAME', sub: 'subtitle'}} />
  </>
);
