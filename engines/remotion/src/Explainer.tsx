// Explainer graphics: clean look for "how does X work" videos.
// KeywordPop  - the key word pops up next to the speaker while they say it (alpha overlay)
// Checklist   - steps tick in one by one, synced to speech via `times` (alpha overlay)
// SplitCompare - full-screen "A vs B" comparison card (opaque cutaway; voice keeps playing)
import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, staticFile, continueRender, delayRender} from 'remotion';

export const FPS = 30;
const HEAD = 'MontserratBlack';
const BODY = 'PoppinsXB';

const useFont = (family: string, file: string) => {
  const [handle] = React.useState(() => delayRender('font ' + family));
  React.useEffect(() => {
    const f = new FontFace(family, `url(${staticFile(file)})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(handle); }).catch(() => continueRender(handle));
  }, []);
};
const useFonts = () => { useFont(HEAD, 'Montserrat-Black.ttf'); useFont(BODY, 'Poppins-ExtraBold.ttf'); };

const fadeOut = (f: number, total: number, n = 8) =>
  interpolate(f, [total - n, total], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

const clampI = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

// ---- KeywordPop -------------------------------------------------------------------
export type KeywordProps = {word: string; sub?: string; color?: string; dur?: number};
export const KeywordPop: React.FC<KeywordProps> = ({word, sub, color = '#FFE500'}) => {
  useFonts();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 12, stiffness: 180}});
  const line = clampI(f, 5, 16);
  const subIn = spring({frame: f - 7, fps, config: {damping: 14}});
  const size = word.length > 12 ? 92 : word.length > 8 ? 112 : 132;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: fadeOut(f, durationInFrames)}}>
      <div style={{transform: `scale(${0.6 + 0.4 * s})`, opacity: s, display: 'flex', flexDirection: 'column', alignItems: 'center',
        background: 'rgba(14,14,18,0.86)', borderRadius: 30, padding: '26px 46px 30px', boxShadow: '0 18px 40px rgba(0,0,0,.45)',
        border: `4px solid ${color}`, maxWidth: 900}}>
        <div style={{fontFamily: HEAD, fontSize: size, color: '#fff', lineHeight: 1.05, textAlign: 'center', letterSpacing: 1}}>{word}</div>
        <div style={{height: 12, width: `${line * 100}%`, background: color, borderRadius: 6, marginTop: 10}} />
        {sub ? <div style={{fontFamily: BODY, fontSize: 46, color: '#e8e8ee', marginTop: 14, opacity: subIn,
          transform: `translateY(${(1 - subIn) * 20}px)`, textAlign: 'center'}}>{sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

// ---- Checklist ----------------------------------------------------------------------
export type ChecklistProps = {title?: string; items: string[]; times?: number[]; dur?: number; color?: string; numbered?: boolean};
const Tick: React.FC<{p: number; color: string; n?: number}> = ({p, color, n}) => (
  <svg width="78" height="78" viewBox="0 0 100 100" style={{flex: 'none'}}>
    <circle cx="50" cy="50" r="44" fill={p > 0 ? color : 'transparent'} stroke={p > 0 ? color : '#666'} strokeWidth="8"
      style={{transform: `scale(${0.7 + 0.3 * Math.min(1, p * 2)})`, transformOrigin: '50% 50%'}} />
    {n !== undefined && p < 0.5
      ? <text x="50" y="66" fontSize="46" textAnchor="middle" fill="#aaa" fontFamily={HEAD}>{n}</text>
      : <path d="M27 52 L44 68 L74 34" stroke="#111" strokeWidth="11" fill="none" strokeLinecap="round" strokeLinejoin="round"
          strokeDasharray="80" strokeDashoffset={80 * (1 - Math.max(0, p * 2 - 1))} />}
  </svg>
);
export const Checklist: React.FC<ChecklistProps> = ({title, items, times, color = '#7AFF66', numbered = true}) => {
  useFonts();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const at = (i: number) => Math.round(((times && times[i] !== undefined) ? times[i] : 0.4 + i * 0.9) * fps);
  const card = spring({frame: f, fps, config: {damping: 15}});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: fadeOut(f, durationInFrames)}}>
      <div style={{width: 900, background: 'rgba(14,14,18,0.88)', borderRadius: 34, padding: '38px 46px', boxShadow: '0 18px 40px rgba(0,0,0,.45)',
        transform: `translateY(${(1 - card) * 120}px)`, opacity: card}}>
        {title ? <div style={{fontFamily: HEAD, fontSize: 64, color, marginBottom: 22, lineHeight: 1.1}}>{title}</div> : null}
        {items.map((it, i) => {
          const p = clampI(f, at(i), at(i) + 12);
          const show = spring({frame: f - at(i) + 6, fps, config: {damping: 14}});
          const visible = f >= at(i) - 6;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 24, padding: '14px 0', opacity: visible ? 0.35 + 0.65 * show : 0.35,
              borderTop: i ? '2px solid rgba(255,255,255,.08)' : 'none'}}>
              <Tick p={p} color={color} n={numbered ? i + 1 : undefined} />
              <div style={{fontFamily: BODY, fontSize: 52, color: p > 0 ? '#fff' : '#9a9aa6', lineHeight: 1.15,
                transform: `translateX(${visible ? (1 - show) * 40 : 0}px)`}}>{it}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
export const checklistFrames = (p: ChecklistProps) => {
  const last = p.times && p.times.length ? Math.max(...p.times) : 0.4 + (p.items.length - 1) * 0.9;
  return Math.round((p.dur ?? last + 1.6) * FPS);
};

// ---- SplitCompare -------------------------------------------------------------------
type Side = {title: string; points: string[]; color?: string; mark?: 'cross' | 'check' | 'none'};
export type SplitProps = {top: Side; bottom: Side; heading?: string; times?: number[]; dur?: number};
const Panel: React.FC<{side: Side; startF: number; from: number; defColor: string; defMark: 'cross' | 'check'}> = ({side, startF, from, defColor, defMark}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const c = side.color || defColor;
  const mark = side.mark || defMark;
  const s = spring({frame: f - startF, fps, config: {damping: 16}});
  return (
    <div style={{flex: 1, margin: '0 60px', borderRadius: 36, background: `linear-gradient(160deg, ${c}33, ${c}11)`, border: `5px solid ${c}`,
      padding: '34px 44px', transform: `translateX(${(1 - s) * from}px)`, opacity: s, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
      <div style={{fontFamily: HEAD, fontSize: 76, color: c, marginBottom: 18, lineHeight: 1.05}}>{side.title}</div>
      {side.points.map((raw, i) => {
        // "+ text" = check mark, "- text" = cross, otherwise the side's default mark
        const m = raw.startsWith('+ ') ? 'check' : raw.startsWith('- ') ? 'cross' : mark;
        const p = /^[+-] /.test(raw) ? raw.slice(2) : raw;
        const q = spring({frame: f - startF - 8 - i * 7, fps, config: {damping: 14}});
        return (
          <div key={i} style={{display: 'flex', gap: 18, alignItems: 'center', margin: '10px 0', opacity: q, transform: `translateY(${(1 - q) * 24}px)`}}>
            {m === 'none' ? null : (
              <svg width="54" height="54" viewBox="0 0 100 100" style={{flex: 'none'}}>
                <circle cx="50" cy="50" r="46" fill={c} />
                {m === 'check'
                  ? <path d="M27 52 L44 68 L74 34" stroke="#111" strokeWidth="12" fill="none" strokeLinecap="round" strokeLinejoin="round" />
                  : <path d="M32 32 L68 68 M68 32 L32 68" stroke="#111" strokeWidth="12" strokeLinecap="round" />}
              </svg>)}
            <div style={{fontFamily: BODY, fontSize: 50, color: '#fff', lineHeight: 1.15}}>{p}</div>
          </div>
        );
      })}
    </div>
  );
};
export const SplitCompare: React.FC<SplitProps> = ({top, bottom, heading, times}) => {
  useFonts();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t0 = Math.round(((times && times[0]) ?? 0) * fps);
  const t1 = Math.round(((times && times[1]) ?? 0.8) * fps);
  const vs = spring({frame: f - t1 + 4, fps, config: {damping: 9, stiffness: 200}});
  const fadeIn = clampI(f, 0, 6);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 40%, #23232b, #0c0c10 75%)', opacity: Math.min(fadeIn, fadeOut(f, durationInFrames, 6))}}>
      <div style={{position: 'absolute', top: 270, bottom: 450, left: 0, right: 0, display: 'flex', flexDirection: 'column', gap: 90}}>
        {heading ? <div style={{position: 'absolute', top: -10, width: '100%', textAlign: 'center', fontFamily: HEAD, fontSize: 60, color: '#fff'}}>{heading}</div> : null}
        <div style={{flex: 1, display: 'flex', marginTop: heading ? 90 : 0}}><Panel side={top} startF={t0} from={-900} defColor="#FF5A5A" defMark="cross" /></div>
        <div style={{flex: 1, display: 'flex'}}><Panel side={bottom} startF={t1} from={900} defColor="#4BE37A" defMark="check" /></div>
        <div style={{position: 'absolute', left: '50%', top: heading ? 'calc(50% + 45px)' : '50%', width: 150, height: 150, marginLeft: -75, marginTop: -75,
          borderRadius: 75, background: '#FFE500', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: HEAD, fontSize: 64, color: '#111',
          transform: `scale(${vs}) rotate(${(1 - vs) * -90}deg)`, boxShadow: '0 10px 30px rgba(0,0,0,.5)'}}>VS</div>
      </div>
    </AbsoluteFill>
  );
};
export const splitFrames = (p: SplitProps) => Math.round((p.dur ?? (((p.times && p.times[1]) ?? 0.8) + 3)) * FPS);
