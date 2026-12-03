// Stickman characters + Lottie/Rive clips for explainer reels.
//
// StickScene  - one or more stick figures acting out an idea: poses on a timeline (eased), walking, face moods,
//               blinking, speech bubbles, "idea" lightbulbs, plus optional Lottie animations placed in the scene.
// LottieClip  - plays a local Lottie JSON (public/lottie/*.json) as a clip.
// RiveClip    - plays a local Rive file (public/rive/*.riv) as a clip.
//
// Everything is driven by useCurrentFrame() so renders are identical every time.
// Assets are LOCAL ONLY (staticFile): never fetch from the internet at render time.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig, continueRender, delayRender, cancelRender} from 'remotion';
import {Lottie, LottieAnimationData} from '@remotion/lottie';
import {RemotionRiveCanvas} from '@remotion/rive';

const HEAD = 'MontserratBlack';
const BODY = 'PoppinsXB';
const useFont = (family: string, file: string) => {
  const [handle] = React.useState(() => delayRender('font ' + family));
  React.useEffect(() => {
    const f = new FontFace(family, `url(${staticFile(file)})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(handle); }).catch(() => continueRender(handle));
  }, []);
};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// ---- skeleton --------------------------------------------------------------------------------
// Angles in degrees. 0 = pointing straight down, +90 = pointing to screen-right, 180 = straight up.
// Arms: s = shoulder (absolute from body), e = elbow (relative bend). Legs: h = hip, k = knee.
export type Pose = {torso: number; head: number; ls: number; le: number; rs: number; re: number; lh: number; lk: number; rh: number; rk: number};
export const POSES: Record<string, Pose> = {
  stand:     {torso: 0, head: 0, ls: -14, le: 8, rs: 14, re: -8, lh: -8, lk: 0, rh: 8, rk: 0},
  wave:      {torso: -3, head: 4, ls: -14, le: 8, rs: 135, re: 35, lh: -8, lk: 0, rh: 8, rk: 0},
  point:     {torso: 3, head: 6, ls: -14, le: 8, rs: 95, re: -4, lh: -8, lk: 0, rh: 9, rk: 0},
  pointLeft: {torso: -3, head: -6, ls: -95, le: 4, rs: 14, re: -8, lh: -9, lk: 0, rh: 8, rk: 0},
  pointUp:   {torso: 0, head: 8, ls: -14, le: 8, rs: 155, re: 0, lh: -8, lk: 0, rh: 8, rk: 0},
  think:     {torso: 0, head: 10, ls: -30, le: 95, rs: 28, re: 150, lh: -6, lk: 0, rh: 8, rk: 0},
  shrug:     {torso: 0, head: 8, ls: -62, le: -80, rs: 62, re: 80, lh: -8, lk: 0, rh: 8, rk: 0},
  cheer:     {torso: 0, head: 0, ls: -150, le: -12, rs: 150, re: 12, lh: -12, lk: 0, rh: 12, rk: 0},
  explain:   {torso: 0, head: -4, ls: -38, le: -72, rs: 38, re: 72, lh: -8, lk: 0, rh: 8, rk: 0},
  facepalm:  {torso: 4, head: 12, ls: -14, le: 8, rs: 22, re: 158, lh: -8, lk: 0, rh: 8, rk: 0},
  surprised: {torso: -4, head: 0, ls: -48, le: -105, rs: 48, re: 105, lh: -12, lk: 0, rh: 12, rk: 0},
  sad:       {torso: 6, head: 18, ls: -6, le: 2, rs: 6, re: -2, lh: -5, lk: 0, rh: 5, rk: 0},
  run:       {torso: 10, head: 0, ls: 40, le: 80, rs: -40, re: 80, lh: -30, lk: 10, rh: 35, rk: -60},
  sit:       {torso: -4, head: 0, ls: -10, le: 40, rs: 10, re: -40, lh: -80, lk: -90, rh: 80, rk: 90},
  // both hands meet in front of the belly (holding a phone / game pad); legs standing
  phone:     {torso: 0, head: 4, ls: -45, le: 100, rs: 45, re: -100, lh: -8, lk: 0, rh: 8, rk: 0},
  // same hands, seated legs (use with actor.seat for a stool)
  sitPhone:  {torso: 0, head: 4, ls: -45, le: 100, rs: 45, re: -100, lh: -80, lk: 80, rh: 80, rk: -80},
};
type Mood = 'happy' | 'neutral' | 'wow' | 'sad' | 'think' | 'angry';

const dir = (a: number) => [Math.sin((a * Math.PI) / 180), Math.cos((a * Math.PI) / 180)];
const lerpPose = (a: Pose, b: Pose, p: number): Pose =>
  Object.fromEntries(Object.keys(a).map((k) => [k, (a as any)[k] + ((b as any)[k] - (a as any)[k]) * p])) as Pose;

export type Key = {t: number; pose: string | Partial<Pose>; mood?: Mood; dur?: number; face?: number};  // face: -1 look left .. 1 look right
export type Actor = {
  x?: number; y?: number;         // feet position as 0..1 of the canvas (default 0.5, 0.78)
  size?: number;                  // figure height in px (default 32% of canvas height)
  color?: string;                 // line colour (default near-white)
  accent?: string;                // shirt / name colour
  name?: string;                  // small name tag under the feet
  track?: Key[];                  // poses over time (seconds, scene-local)
  walk?: {t0: number; t1: number; x0: number; x1: number}[];
  say?: {t: number; dur: number; text: string}[];   // speech bubble above the head; mouth moves while it shows
  bulb?: number[];                // times when an idea lightbulb pops above the head
  enter?: number;                 // time the figure pops in (default 0)
  phone?: boolean | {t0?: number; t1?: number; color?: string};  // phone in hand(s): between both hands when they are
                                  // close, else in the lower hand. color = screen glow (default accent)
  seat?: boolean;                 // small stool under the hip (for sit / sitPhone poses)
  mark?: {t: number; dur?: number; text?: string; color?: string}[];  // pop-up symbol above the head ("?", "!", "...")
  stroke?: number;                // line width multiplier (default 1; ~0.55 = thin)
  face?: number;                  // eyes/mouth look direction -1 (left) .. 1 (right); keys can override over time
  shadow?: boolean;               // floor shadow (default true)
  // hands grab fixed canvas points (px) via arm IK, e.g. an object drawn by another layer. Blends in/out over `ease` s.
  // mask = [x, y, w, h] px: body lines inside this rect are hidden (the object is "in front"); hands stay visible.
  hold?: {l: [number, number]; r: [number, number]; t0?: number; t1?: number; ease?: number; mask?: [number, number, number, number]};
};
// packets ("dots") that zip between two actors' phones (or hands): actor indices
export type DotStream = {from: number; to: number; t0?: number; t1?: number; every?: number; travel?: number; color?: string; arc?: number; r?: number; offset?: number};
// small status badge (e.g. crossed-out Wi-Fi), position as 0..1 of the canvas
export type Badge = {t: number; dur?: number; kind?: 'nowifi' | 'noglobe'; x?: number; y?: number; size?: number; label?: string; color?: string};

const defSize = (H: number) => H * (H < 1500 ? 0.52 : 0.32);   // half canvas: bigger figures
const defY = (H: number) => (H < 1500 ? 0.9 : 0.78);
export const actorX = (a: Actor, t: number) => {
  const w = (a.walk ?? []).find((w) => t >= w.t0 && t <= w.t1);
  if (w) return w.x0 + (w.x1 - w.x0) * (t - w.t0) / Math.max(0.01, w.t1 - w.t0);
  const last = (a.walk ?? []).filter((w) => t > w.t1).pop();
  return last ? last.x1 : (a.x ?? 0.5);
};

const poseAt = (track: Key[] | undefined, t: number): {pose: Pose; mood: Mood; face?: number} => {
  const ks = (track && track.length ? track : [{t: 0, pose: 'stand'}]).slice().sort((a, b) => a.t - b.t);
  const resolve = (p: Key['pose']): Pose => (typeof p === 'string' ? POSES[p] ?? POSES.stand : {...POSES.stand, ...p});
  let pose = resolve(ks[0].pose);
  let mood: Mood = ks[0].mood ?? 'happy';
  let face: number | undefined = ks[0].face;
  for (let i = 1; i < ks.length; i++) {
    const k = ks[i];
    if (t < k.t) break;
    const d = k.dur ?? 0.35;
    const p = interpolate(t, [k.t, k.t + d], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
    pose = lerpPose(pose, resolve(k.pose), p);
    if (k.mood && p > 0.4) mood = k.mood;
    if (k.face !== undefined) face = (face ?? 0) + (k.face - (face ?? 0)) * p;
  }
  return {pose, mood, face};
};

const rig = (a: Actor, t: number, f: number, W: number, H: number) => {
  const size = a.size ?? defSize(H);
  const u = size / 100;                              // 1 unit = 1% of figure height
  const color = a.color ?? '#F2F2F2';
  const sw = Math.max(6, u * 4.2) * (a.stroke ?? 1);
  let {pose, mood, face: kFace} = poseAt(a.track, t);
  const face = kFace ?? a.face ?? 0;
  // walking: move x, swing limbs
  let x = (a.x ?? 0.5) * W;
  const walk = (a.walk ?? []).find((w) => t >= w.t0 && t <= w.t1);
  if (walk) {
    const p = (t - walk.t0) / Math.max(0.01, walk.t1 - walk.t0);
    x = (walk.x0 + (walk.x1 - walk.x0) * p) * W;
    const ph = Math.sin((t - walk.t0) * Math.PI * 3.2);
    pose = {...pose, lh: -22 * ph, rh: 22 * ph, lk: -Math.max(0, ph) * 30, rk: -Math.max(0, -ph) * 30 * -1,
      ls: 22 * ph - 6, rs: -22 * ph + 6, le: 14, re: -14, torso: 3};
  } else {
    const last = (a.walk ?? []).filter((w) => t > w.t1).pop();
    if (last) x = last.x1 * W;
  }
  // idle: gentle breathing + bob
  const breath = Math.sin(f / 18) * 1.2;
  const bob = walk ? Math.abs(Math.sin((t - walk.t0) * Math.PI * 3.2)) * -u * 2 : 0;
  // seated (actor.seat): hip drops so the lowest foot touches the floor
  const legDrop = (h: number, k: number) => 20 * Math.cos((h * Math.PI) / 180) + 20 * Math.cos(((h + k) * Math.PI) / 180);
  const legL = a.seat ? Math.max(8, legDrop(pose.lh, pose.lk), legDrop(pose.rh, pose.rk)) * u : 40 * u;
  // forward kinematics, hip = origin
  const [tx, ty] = dir(pose.torso + 180 + breath * 0.3);
  const hip = [0, -legL + bob];
  const shoulder = [hip[0] + tx * 30 * u, hip[1] + ty * 30 * u];
  const neckTop = [shoulder[0] + tx * 5 * u, shoulder[1] + ty * 5 * u];
  const [hx, hy] = dir(pose.torso + pose.head + 180);
  const headC = [neckTop[0] + hx * 9.5 * u, neckTop[1] + hy * 9.5 * u];
  const limb = (o: number[], a1: number, l1: number, a2: number, l2: number) => {
    const [d1x, d1y] = dir(a1); const j = [o[0] + d1x * l1 * u, o[1] + d1y * l1 * u];
    const [d2x, d2y] = dir(a1 + a2); const e = [j[0] + d2x * l2 * u, j[1] + d2y * l2 * u];
    return {j, e};
  };
  const wave = (a.track ?? []).some((k) => k.pose === 'wave' && t >= k.t) && poseAt(a.track, t).pose.rs > 100
    ? Math.sin(f / 3.2) * 16 : 0;
  const footY = (a.y ?? defY(H)) * H;
  // hold: two-bone IK toward fixed canvas points, elbows bend outward; blended with the pose by weight hw
  const ho = a.hold;
  const hEase = ho?.ease ?? 0.35;
  const hw = !ho ? 0 : Math.min(interpolate(t, [(ho.t0 ?? -1) - hEase, ho.t0 ?? -1], [0, 1], clamp),
    interpolate(t, [ho.t1 ?? 1e9, (ho.t1 ?? 1e9) + hEase], [1, 0], clamp));
  const ik = (target: [number, number], side: -1 | 1, base1: number, base2: number): [number, number] => {
    if (!ho || hw <= 0) return [base1, base2];
    const T = [target[0] - x, target[1] - footY];
    const dx = T[0] - shoulder[0], dy = T[1] - shoulder[1];
    const l1 = 16 * u, l2 = 15 * u;
    const d = Math.min(Math.hypot(dx, dy), (l1 + l2) * 0.999);
    const baseA = (Math.atan2(dx, dy) * 180) / Math.PI;
    const al = (Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))) * 180) / Math.PI;
    const a1 = baseA + side * al;
    const [jx, jy] = dir(a1); const j = [shoulder[0] + jx * l1, shoulder[1] + jy * l1];
    let a2 = (Math.atan2(T[0] - j[0], T[1] - j[1]) * 180) / Math.PI - a1;
    a2 = ((a2 + 540) % 360) - 180;
    return [base1 + (a1 - base1) * hw, base2 + (a2 - base2) * hw];
  };
  const [la1, la2] = ik(ho?.l ?? [0, 0], -1, pose.torso + pose.ls, pose.le);
  const [ra1, ra2] = ik(ho?.r ?? [0, 0], 1, pose.torso + pose.rs, pose.re + wave);
  const L = limb(shoulder, la1, 16, la2, 15);
  const R = limb(shoulder, ra1, 16, ra2, 15);
  const LL = limb(hip, pose.lh, 20, pose.lk, 20);
  const RL = limb(hip, pose.rh, 20, pose.rk, 20);
  // phone: between the hands if close, else in the lower hand
  const ph = a.phone ? (typeof a.phone === 'object' ? a.phone : {}) : null;
  const hasPhone = !!ph && t >= (ph.t0 ?? -1) && t <= (ph.t1 ?? 1e9);
  const handGap = Math.hypot(L.e[0] - R.e[0], L.e[1] - R.e[1]);
  const phoneAt = handGap < 14 * u ? [(L.e[0] + R.e[0]) / 2, (L.e[1] + R.e[1]) / 2 - 2 * u]
    : (L.e[1] > R.e[1] + 2 * u ? L.e : R.e);
  return {hw, face, size, u, color, sw, pose, mood, x, footY, hip, shoulder, neckTop, headC, L, R, LL, RL, hasPhone, phoneAt, phoneColor: (ph && ph.color) || a.accent || '#4DA3FF'};
};
// world position of an actor's phone (or right hand if no phone)
export const phoneWorld = (a: Actor, t: number, f: number, W: number, H: number) => {
  const r = rig(a, t, f, W, H);
  return [r.x + r.phoneAt[0], r.footY + r.phoneAt[1]];
};

const Figure: React.FC<{a: Actor; t: number; f: number; W: number; H: number}> = ({a, t, f, W, H}) => {
  const {fps} = useVideoConfig();
  const pop = spring({frame: f - Math.round((a.enter ?? 0) * fps), fps, config: {damping: 12, stiffness: 160}});
  if (pop <= 0.001) return null;
  const {hw, face, u, color, sw, pose, mood, x, footY, hip, shoulder, neckTop, headC, L, R, LL, RL, hasPhone, phoneAt, phoneColor} = rig(a, t, f, W, H);
  const fx = face * u * 2.6;                         // eyes/mouth shift = looking sideways
  const maskRect = a.hold?.mask;
  const maskId = maskRect ? `hold-mask-${Math.round(maskRect[0])}-${Math.round(maskRect[1])}` : undefined;
  const P = (p: number[]) => `${p[0]},${p[1]}`;
  const path = (pts: number[][]) => 'M' + pts.map(P).join(' L');
  // face
  const blink = (f % 75) < 3;
  const er = u * 1.1;
  const ex = u * 3.2, ey = -u * 1.5;
  const talking = (a.say ?? []).some((b) => t >= b.t && t <= b.t + b.dur - 0.1);
  const mouth = (() => {
    const mw = u * 4, my = u * 3.4;
    if (talking) return <ellipse cx={0} cy={my} rx={u * 2.6} ry={u * (0.5 + 1.9 * Math.abs(Math.sin(f / 2.3)))} fill={color} />;
    switch (mood) {
      case 'wow': return <ellipse cx={0} cy={my} rx={u * 1.8} ry={u * 2.4} fill={color} />;
      case 'sad': return <path d={`M${-mw},${my + u} Q0,${my - u * 1.6} ${mw},${my + u}`} stroke={color} strokeWidth={sw * 0.45} fill="none" strokeLinecap="round" />;
      case 'neutral': case 'think': return <path d={`M${-mw * 0.7},${my} L${mw * 0.7},${my + (mood === 'think' ? -u * 0.8 : 0)}`} stroke={color} strokeWidth={sw * 0.45} strokeLinecap="round" />;
      case 'angry': return <path d={`M${-mw},${my + u * 0.6} Q0,${my - u * 0.6} ${mw},${my + u * 0.6}`} stroke={color} strokeWidth={sw * 0.45} fill="none" strokeLinecap="round" />;
      default: return <path d={`M${-mw},${my - u * 0.6} Q0,${my + u * 2.6} ${mw},${my - u * 0.6}`} stroke={color} strokeWidth={sw * 0.45} fill="none" strokeLinecap="round" />;
    }
  })();
  const brows = mood === 'angry' || mood === 'think' || mood === 'wow';
  // bulb
  const bulbT = (a.bulb ?? []).filter((b) => t >= b).pop();
  const bulbS = bulbT !== undefined ? spring({frame: f - Math.round(bulbT * fps), fps, config: {damping: 9, stiffness: 180}}) : 0;
  const bulbOut = bulbT !== undefined ? interpolate(t, [bulbT + 1.6, bulbT + 1.9], [1, 0], clamp) : 0;
  return (
    <g transform={`translate(${x},${footY}) scale(${pop})`}>
      {maskRect ? <defs><mask id={maskId} maskUnits="userSpaceOnUse" x={-1e4} y={-1e4} width={2e4} height={2e4}>
        <rect x={-1e4} y={-1e4} width={2e4} height={2e4} fill="#fff" />
        <rect x={(maskRect[0] - x) / pop} y={(maskRect[1] - footY) / pop} width={maskRect[2] / pop} height={maskRect[3] / pop} rx={Math.min(maskRect[2], maskRect[3]) * 0.16 / pop} fill="#000" />
      </mask></defs> : null}
      {a.shadow === false ? null : <ellipse cx={0} cy={u * 1.5} rx={u * 18} ry={u * 2.6} fill="#000" opacity={0.35} />}
      {a.seat ? <g>
        <rect x={-u * 11} y={hip[1] + u * 2} width={u * 22} height={u * 4.5} rx={u * 1.5} fill="#3a3a46" />
        <path d={`M${-u * 8},${hip[1] + u * 6} L${-u * 9.5},0 M${u * 8},${hip[1] + u * 6} L${u * 9.5},0`} stroke="#3a3a46" strokeWidth={u * 2.2} strokeLinecap="round" />
      </g> : null}
      <g stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" fill="none" mask={maskId ? `url(#${maskId})` : undefined}>
        <path d={path([hip, LL.j, LL.e])} />
        <path d={path([hip, RL.j, RL.e])} />
        <path d={path([hip, shoulder, neckTop])} stroke={a.accent ?? color} strokeWidth={sw * 1.25} />
        <path d={path([shoulder, L.j, L.e])} />
        <path d={path([shoulder, R.j, R.e])} />
        <circle cx={L.e[0]} cy={L.e[1]} r={sw * (0.55 + 0.4 * hw)} fill={color} stroke="none" />
        <circle cx={R.e[0]} cy={R.e[1]} r={sw * (0.55 + 0.4 * hw)} fill={color} stroke="none" />
      </g>
      {maskId && hw > 0.7 ? <g fill={color} opacity={(hw - 0.7) / 0.3}>{/* gripping hands sit ON the held object's edges */}
        <circle cx={L.e[0]} cy={L.e[1]} r={sw * (0.55 + 0.4 * hw)} />
        <circle cx={R.e[0]} cy={R.e[1]} r={sw * (0.55 + 0.4 * hw)} />
      </g> : null}
      {hasPhone ? <g transform={`translate(${phoneAt[0]},${phoneAt[1]})`}>
        <rect x={-u * 4.6} y={-u * 7.4} width={u * 9.2} height={u * 14.8} rx={u * 1.8} fill="#1c1c24" stroke={color} strokeWidth={sw * 0.45} />
        <rect x={-u * 3.2} y={-u * 5.8} width={u * 6.4} height={u * 10.6} rx={u * 0.8} fill={phoneColor} opacity={0.85 + 0.15 * Math.sin(f / 4)} />
        <circle cx={0} cy={u * 6} r={u * 0.6} fill={color} />
      </g> : null}
      <g transform={`translate(${headC[0]},${headC[1]}) rotate(${-(pose.head + pose.torso) * 0.5})`}>
        <circle r={u * 9.5} fill="#15151b" stroke={color} strokeWidth={sw} />
        <g transform={`translate(${fx},0)`}>
        {blink
          ? <g stroke={color} strokeWidth={sw * 0.4} strokeLinecap="round"><line x1={-ex - er} y1={ey} x2={-ex + er} y2={ey} /><line x1={ex - er} y1={ey} x2={ex + er} y2={ey} /></g>
          : <g fill={color}><circle cx={-ex} cy={ey} r={er * (mood === 'wow' ? 1.3 : 1)} /><circle cx={ex} cy={ey} r={er * (mood === 'wow' ? 1.3 : 1)} /></g>}
        {brows ? <g stroke={color} strokeWidth={sw * 0.35} strokeLinecap="round">
          <line x1={-ex - er * 1.6} y1={ey - u * (mood === 'angry' ? 2.4 : 3.2)} x2={-ex + er * 1.6} y2={ey - u * (mood === 'angry' ? 1.6 : 3.6)} />
          <line x1={ex + er * 1.6} y1={ey - u * (mood === 'angry' ? 2.4 : 3.2)} x2={ex - er * 1.6} y2={ey - u * (mood === 'angry' ? 1.6 : 3.6)} /></g> : null}
        {mouth}
        </g>
      </g>
      {bulbS > 0.01 && bulbOut > 0 ? (
        <g transform={`translate(${headC[0]},${headC[1] - u * 27}) scale(${bulbS * bulbOut})`} opacity={bulbOut}>
          {[...Array(8)].map((_, i) => { const [dx, dy] = dir(i * 45); return <line key={i} x1={dx * u * 9} y1={dy * u * 9} x2={dx * u * 13} y2={dy * u * 13} stroke="#FFE500" strokeWidth={sw * 0.5} strokeLinecap="round" />; })}
          <circle r={u * 6} fill="#FFE500" />
          <rect x={-u * 2.6} y={u * 5} width={u * 5.2} height={u * 3.4} rx={u} fill="#bdbdc7" />
        </g>) : null}
      {(a.mark ?? []).map((m, i) => {
        if (t < m.t || t > m.t + (m.dur ?? 1.4)) return null;
        const s = spring({frame: f - Math.round(m.t * fps), fps, config: {damping: 8, stiffness: 200}})
          * interpolate(t, [m.t + (m.dur ?? 1.4) - 0.2, m.t + (m.dur ?? 1.4)], [1, 0], clamp);
        const wob = Math.sin((t - m.t) * 7) * 8;
        return <g key={i} transform={`translate(${headC[0] + u * 5},${headC[1] - u * 21}) rotate(${wob}) scale(${Math.max(0.01, s)})`}>
          <text textAnchor="middle" dominantBaseline="central" fontFamily={HEAD} fontSize={u * 20} fill={m.color ?? '#FFE500'}
            stroke="#0c0c10" strokeWidth={u * 1.4} paintOrder="stroke">{m.text ?? '?'}</text></g>;
      })}
      {a.name ? <text x={0} y={u * 11} textAnchor="middle" fontFamily={BODY} fontSize={u * 6.5} fill={a.accent ?? color}>{a.name}</text> : null}
    </g>
  );
};

const Bubble: React.FC<{text: string; hx: number; y: number; s: number; maxW: number; W: number}> = ({text, hx, y, s, maxW, W}) => {
  const longest = text.split('\n').reduce((m, l) => (l.length > m.length ? l : m), '');   // '\n' = forced line break
  const cw = [...longest].reduce((n, c) => n + (/[A-Z0-9]/.test(c) ? 32 : /[ .,!'il]/.test(c) ? 15 : 25), 0);
  const w = Math.min(maxW, cw + 76);                                  // approx width (PoppinsXB 44px)
  const left = Math.min(Math.max(hx - w / 2, 50), W - 50 - w);
  const tail = Math.min(Math.max(hx - left - 16, 24), w - 56);
  return (
    <div style={{position: 'absolute', left, top: y, width: w, boxSizing: 'border-box', transform: `translateY(-100%) scale(${s})`,
      transformOrigin: `${tail + 16}px 100%`, background: '#ffffff', color: '#111', fontFamily: BODY, fontSize: 44, lineHeight: 1.2,
      padding: '18px 28px', borderRadius: 30, boxShadow: '0 12px 30px rgba(0,0,0,.4)', opacity: s, textAlign: 'center', whiteSpace: 'pre-line'}}>
      {text}
      <div style={{position: 'absolute', bottom: -18, left: tail, width: 0, height: 0,
        borderLeft: '16px solid transparent', borderRight: '16px solid transparent', borderTop: '20px solid #ffffff'}} />
    </div>
  );
};

// ---- Lottie (local files only) -----------------------------------------------------------------
const useLottie = (src: string) => {
  const [handle] = React.useState(() => delayRender('lottie ' + src));
  const [data, setData] = React.useState<LottieAnimationData | null>(null);
  React.useEffect(() => {
    fetch(staticFile(src)).then((r) => r.json()).then((j) => { setData(j); continueRender(handle); }).catch((e) => cancelRender(e));
  }, [src]);
  return data;
};
export type LottieItem = {src: string; t?: number; dur?: number; x?: number; y?: number; w?: number; loop?: boolean; speed?: number};
const LottieAt: React.FC<{it: LottieItem; W: number; H: number}> = ({it, W, H}) => {
  const data = useLottie(it.src);
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t0 = Math.round((it.t ?? 0) * fps), t1 = it.dur ? t0 + Math.round(it.dur * fps) : Infinity;
  if (!data || f < t0 || f > t1) return null;
  const w = (it.w ?? 0.4) * W;
  const fade = Math.min(interpolate(f, [t0, t0 + 5], [0, 1], clamp), t1 === Infinity ? 1 : interpolate(f, [t1 - 5, t1], [1, 0], clamp));
  return (
    <div style={{position: 'absolute', left: (it.x ?? 0.5) * W - w / 2, top: (it.y ?? 0.5) * H - w / 2, width: w, height: w, opacity: fade}}>
      {/* Sequence-like offset: Lottie reads the frame from context, so shift it to start at t0 */}
      <FrameShift by={t0}><Lottie animationData={data} loop={it.loop ?? true} playbackRate={it.speed ?? 1} /></FrameShift>
    </div>
  );
};
const FrameShift: React.FC<{by: number; children: React.ReactNode}> = ({by, children}) => (
  <Sequence from={by} layout="none">{children}</Sequence>
);

// ---- StickScene ------------------------------------------------------------------------------
const Dots: React.FC<{d: DotStream; actors: Actor[]; t: number; f: number; W: number; H: number}> = ({d, actors, t, f, W, H}) => {
  const A = actors[d.from], B = actors[d.to];
  if (!A || !B) return null;
  const every = d.every ?? 0.6, travel = d.travel ?? 0.55, t0 = (d.t0 ?? 0) + (d.offset ?? 0), t1 = d.t1 ?? 1e9;
  const p0 = phoneWorld(A, t, f, W, H), p1 = phoneWorld(B, t, f, W, H);
  const arc = d.arc ?? 0.18 * Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
  const r = d.r ?? 11, col = d.color ?? '#FFE500';
  const at = (p: number) => [p0[0] + (p1[0] - p0[0]) * p, p0[1] + (p1[1] - p0[1]) * p - Math.sin(p * Math.PI) * arc];
  const out: React.ReactNode[] = [];
  for (let k = Math.max(0, Math.floor((t - t0 - travel) / every)); ; k++) {
    const s = t0 + k * every;
    if (s > t || s > t1) break;
    const p = (t - s) / travel;
    if (p < 0 || p > 1) continue;
    const e = Easing.inOut(Easing.quad)(p);
    [0.12, 0.06, 0].forEach((lag, i) => {
      const q = Math.max(0, e - lag); const [x, y] = at(q);
      out.push(<circle key={`${k}-${i}`} cx={x} cy={y} r={r * (i === 2 ? 1 : 0.55 + i * 0.15)} fill={col} opacity={i === 2 ? 1 : 0.3 + i * 0.2}
        style={i === 2 ? {filter: `drop-shadow(0 0 ${r}px ${col})`} : undefined} />);
    });
  }
  return <g>{out}</g>;
};

const BadgeView: React.FC<{b: Badge; t: number; f: number; W: number; H: number}> = ({b, t, f, W, H}) => {
  const {fps} = useVideoConfig();
  if (t < b.t || (b.dur !== undefined && t > b.t + b.dur)) return null;
  const s = spring({frame: f - Math.round(b.t * fps), fps, config: {damping: 9, stiffness: 190}})
    * (b.dur !== undefined ? interpolate(t, [b.t + b.dur - 0.2, b.t + b.dur], [1, 0], clamp) : 1);
  const R = (b.size ?? 0.085) * W, red = b.color ?? '#FF5A5A';
  const shake = interpolate(t - b.t, [0.25, 0.6], [1, 0], clamp) * Math.sin((t - b.t) * 40) * 6;
  const cx = (b.x ?? 0.85) * W, cy = (b.y ?? 0.14) * H;
  const icon = (b.kind ?? 'nowifi') === 'nowifi'
    ? <g stroke="#F2F2F2" strokeWidth={R * 0.11} strokeLinecap="round" fill="none">
        {[0.62, 0.42, 0.22].map((rr, i) => <path key={i} d={`M${-R * rr * 0.92},${R * 0.2 - R * rr * 0.55} A${R * rr},${R * rr} 0 0 1 ${R * rr * 0.92},${R * 0.2 - R * rr * 0.55}`} />)}
        <circle cx={0} cy={R * 0.28} r={R * 0.06} fill="#F2F2F2" stroke="none" />
      </g>
    : <g stroke="#F2F2F2" strokeWidth={R * 0.08} fill="none">
        <circle r={R * 0.55} /><ellipse rx={R * 0.24} ry={R * 0.55} /><line x1={-R * 0.55} x2={R * 0.55} y1={0} y2={0} />
      </g>;
  return (
    <g transform={`translate(${cx + shake},${cy}) scale(${s})`}>
      <circle r={R} fill="#17171e" stroke={red} strokeWidth={R * 0.1} />
      {icon}
      <line x1={-R * 0.68} y1={-R * 0.68} x2={R * 0.68} y2={R * 0.68} stroke={red} strokeWidth={R * 0.13} strokeLinecap="round" />
      {b.label ? <text y={R * 1.5} textAnchor="middle" fontFamily={HEAD} fontSize={R * 0.36} fill={red}
        stroke="#0c0c10" strokeWidth={R * 0.06} paintOrder="stroke">{b.label}</text> : null}
    </g>
  );
};

export type StickSceneProps = {title?: string; bg?: 'dark' | 'none'; dur?: number; actors: Actor[]; lottie?: LottieItem[];
  dots?: DotStream[]; badges?: Badge[]};
export const StickScene: React.FC<StickSceneProps> = ({title, bg = 'dark', actors, lottie, dots, badges}) => {
  useFont(HEAD, 'Montserrat-Black.ttf'); useFont(BODY, 'Poppins-ExtraBold.ttf');
  const f = useCurrentFrame();
  const {fps, width: W, height: H, durationInFrames} = useVideoConfig();
  const t = f / fps;
  const half = H < 1500;
  const tIn = spring({frame: f, fps, config: {damping: 14}});
  const out = interpolate(f, [durationInFrames - 6, durationInFrames], [1, 0], clamp);
  return (
    <AbsoluteFill style={{background: bg === 'dark' ? 'radial-gradient(circle at 50% 40%, #23232b, #0c0c10 75%)' : 'transparent', opacity: out}}>
      {title ? <div style={{position: 'absolute', top: half ? 50 : 270, width: '100%', textAlign: 'center', fontFamily: HEAD,
        fontSize: half ? 62 : 74, color: '#FFE500', opacity: tIn, transform: `translateY(${(1 - tIn) * -24}px)`, padding: '0 70px', boxSizing: 'border-box'}}>{title}</div> : null}
      {(lottie ?? []).map((it, i) => <LottieAt key={i} it={it} W={W} H={H} />)}
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {actors.map((a, i) => <Figure key={i} a={a} t={t} f={f} W={W} H={H} />)}
        {(dots ?? []).map((d, i) => <Dots key={i} d={d} actors={actors} t={t} f={f} W={W} H={H} />)}
        {(badges ?? []).map((b, i) => <BadgeView key={i} b={b} t={t} f={f} W={W} H={H} />)}
      </svg>
      {actors.flatMap((a, i) => (a.say ?? []).map((b, j) => {
        if (t < b.t - 0.05 || t > b.t + b.dur) return null;
        const s = Math.min(spring({frame: f - Math.round(b.t * fps), fps, config: {damping: 13, stiffness: 200}}),
          interpolate(t, [b.t + b.dur - 0.15, b.t + b.dur], [1, 0], clamp));
        const r = rig(a, t, f, W, H);
        const hx = r.x;
        const hy = r.footY + r.headC[1] - r.u * 21.5;     // 12% of height above the head top
        return <Bubble key={`${i}-${j}`} text={b.text} hx={hx} y={hy} s={s} maxW={W * 0.62} W={W} />;
      }))}
    </AbsoluteFill>
  );
};
export const stickFrames = (p: StickSceneProps) => {
  const ends = p.actors.flatMap((a) => [...(a.track ?? []).map((k) => k.t + (k.dur ?? 0.35)), ...(a.say ?? []).map((s) => s.t + s.dur),
    ...(a.walk ?? []).map((w) => w.t1), ...(a.bulb ?? []).map((b) => b + 1.9), ...(a.mark ?? []).map((m) => m.t + (m.dur ?? 1.4))]);
  return Math.round((p.dur ?? Math.max(2, ...ends) + 0.8) * 30);
};

// ---- LottieClip / RiveClip -------------------------------------------------------------------
export type LottieClipProps = {src: string; dur?: number; bg?: 'dark' | 'none'; w?: number; loop?: boolean; speed?: number};
export const LottieClip: React.FC<LottieClipProps> = ({src, bg = 'none', w = 0.8, loop = true, speed = 1}) => {
  const {width: W, height: H} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: bg === 'dark' ? '#0e0e12' : 'transparent'}}>
      <LottieAt it={{src, x: 0.5, y: 0.5, w, loop, speed}} W={W} H={H} />
    </AbsoluteFill>
  );
};
export type RiveClipProps = {src: string; dur?: number; bg?: 'dark' | 'none'; artboard?: string; animation?: string};
export const RiveClip: React.FC<RiveClipProps> = ({src, bg = 'none', artboard, animation}) => (
  <AbsoluteFill style={{background: bg === 'dark' ? '#0e0e12' : 'transparent'}}>
    <RemotionRiveCanvas src={staticFile(src)} fit="contain" artboard={artboard} animation={animation} />
  </AbsoluteFill>
);
