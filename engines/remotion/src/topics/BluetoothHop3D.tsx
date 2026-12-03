// BluetoothHop3D - premium product-style 3D: a modern phone (bevelled titanium frame, glass, camera island, real UI
// screen) and a pair of stem earbuds (lathe geometry, glossy white). Radio waves travel phone -> buds, then the signal
// frequency-hops across 7 glowing channel lanes. Studio lighting from a local Lightformer environment (no downloads),
// contact shadows, selective-looking bloom via EffectComposer (threshold so only emissive parts glow).
// Animated ONLY from useCurrentFrame(); the composer runs inside useFrame purely as the render call (no time state).
import React, {useLayoutEffect, useMemo} from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import {ContactShadows, Environment, Lightformer} from '@react-three/drei';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {TopicMeta} from './types';

const HEAD = 'MontserratBlack';
const BODY = 'PoppinsXB';
const BLUE = '#4DA3FF';
const YELLOW = '#FFE500';
const useFont = (family: string, file: string) => {
  const [handle] = React.useState(() => delayRender('font ' + family));
  React.useEffect(() => {
    const f = new FontFace(family, `url(${staticFile(file)})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(handle); }).catch(() => continueRender(handle));
  }, []);
};
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const io = Easing.bezier(0.45, 0, 0.55, 1);
const ramp = (f: number, a: number, b: number, e: (t: number) => number = ease) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

// ---------- geometry helpers ----------
const rrShape = (w: number, h: number, r: number) => {
  const s = new THREE.Shape();
  const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
};
const normalizeUV = (g: THREE.BufferGeometry) => {
  g.computeBoundingBox();
  const bb = g.boundingBox!; const p = g.attributes.position; const uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - bb.min.x) / (bb.max.x - bb.min.x), (p.getY(i) - bb.min.y) / (bb.max.y - bb.min.y));
  uv.needsUpdate = true; return g;
};
const lathe = (pts: [number, number][], seg = 96) =>
  new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(80), seg);

// soft radial glow sprite (skill: radial-gradient CanvasTexture, sRGB colour space)
const makeGlowTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d')!; const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

// ---------- phone screen UI (drawn once to a canvas) ----------
const makeScreenTex = () => {
  const W = 900, H = 1860; const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d')!;
  const SF = '"SF Pro Display","Helvetica Neue",Helvetica,Arial,sans-serif';
  // wallpaper: deep navy with soft brand-colour blooms
  const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#071029'); bg.addColorStop(0.55, '#0d0a2a'); bg.addColorStop(1, '#04050c');
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const blob = (x: number, y: number, r: number, col: string, a: number) => {
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, col.replace('A', String(a))); gr.addColorStop(1, col.replace('A', '0'));
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
  };
  blob(180, 1250, 700, 'rgba(77,163,255,A)', 0.55);
  blob(760, 900, 620, 'rgba(180,105,255,A)', 0.5);
  blob(450, 1750, 600, 'rgba(40,90,255,A)', 0.45);
  // status bar + dynamic island
  g.fillStyle = '#fff'; g.font = `600 44px ${SF}`; g.textBaseline = 'middle'; g.fillText('9:41', 96, 92);
  g.fillStyle = '#000'; g.beginPath(); (g as any).roundRect(W / 2 - 150, 52, 300, 84, 42); g.fill();
  g.fillStyle = '#fff';
  [0, 1, 2, 3].forEach((i) => { g.beginPath(); (g as any).roundRect(640 + i * 17, 104 - 10 - i * 7, 11, 18 + i * 7, 3); g.fill(); });
  g.strokeStyle = 'rgba(255,255,255,0.6)'; g.lineWidth = 3; g.beginPath(); (g as any).roundRect(735, 76, 70, 34, 9); g.stroke();
  g.beginPath(); (g as any).roundRect(740, 81, 52, 24, 6); g.fill();
  // lock-screen clock
  g.textAlign = 'center'; g.fillStyle = 'rgba(255,255,255,0.85)'; g.font = `600 46px ${SF}`; g.fillText('Thursday, 27 November', W / 2, 300);
  g.fillStyle = '#fff'; g.font = `700 250px ${SF}`; g.fillText('9:41', W / 2, 470);
  // Bluetooth "connected" card (frosted)
  const cy = 1330;
  g.fillStyle = 'rgba(255,255,255,0.14)'; g.beginPath(); (g as any).roundRect(60, cy, W - 120, 330, 56); g.fill();
  g.strokeStyle = 'rgba(255,255,255,0.18)'; g.lineWidth = 2; g.stroke();
  // BT icon disc
  g.fillStyle = BLUE; g.beginPath(); g.arc(160, cy + 110, 58, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#fff'; g.lineWidth = 9; g.lineJoin = 'round'; g.lineCap = 'round'; g.beginPath();
  g.moveTo(138, cy + 88); g.lineTo(184, cy + 132); g.lineTo(160, cy + 154); g.lineTo(160, cy + 66); g.lineTo(184, cy + 88); g.lineTo(138, cy + 132); g.stroke();
  g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = `700 54px ${SF}`; g.fillText('Buds Pro', 250, cy + 92);
  g.fillStyle = 'rgba(255,255,255,0.7)'; g.font = `500 40px ${SF}`; g.fillText('Connected', 250, cy + 148);
  // battery rows
  const bat = (x: number, lab: string, pct: number) => {
    g.fillStyle = 'rgba(255,255,255,0.75)'; g.font = `600 38px ${SF}`; g.fillText(lab, x, cy + 250);
    g.fillStyle = 'rgba(255,255,255,0.2)'; g.beginPath(); (g as any).roundRect(x + 50, cy + 232, 170, 36, 18); g.fill();
    g.fillStyle = '#4BE37A'; g.beginPath(); (g as any).roundRect(x + 50, cy + 232, 170 * pct, 36, 18); g.fill();
    g.fillStyle = '#fff'; g.fillText(Math.round(pct * 100) + '%', x + 236, cy + 250);
  };
  bat(110, 'L', 0.92); bat(470, 'R', 0.9);
  // bottom home indicator
  g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); (g as any).roundRect(W / 2 - 140, H - 50, 280, 12, 6); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};

// ---------- Phone ----------
const PW = 7.1, PH = 14.7, PD = 0.8, PR = 1.05, BEV = 0.16;   // 1 unit = 1 cm (~71 x 147 x 8 mm)
export const PremiumPhone: React.FC<{screenOn: number} & JSX.IntrinsicElements['group']> = ({screenOn, ...g}) => {
  const geo = useMemo(() => {
    const body = new THREE.ExtrudeGeometry(rrShape(PW - 2 * BEV, PH - 2 * BEV, PR - BEV),
      {depth: PD - 2 * BEV, bevelEnabled: true, bevelThickness: BEV, bevelSize: BEV, bevelSegments: 10, curveSegments: 32});
    body.translate(0, 0, -(PD - 2 * BEV) / 2);
    const glass = new THREE.ShapeGeometry(rrShape(PW - 0.14, PH - 0.14, PR - 0.07), 32);
    const screen = normalizeUV(new THREE.ShapeGeometry(rrShape(PW - 0.5, PH - 0.5, PR - 0.25), 32));
    const island = new THREE.ExtrudeGeometry(rrShape(2.9, 2.95, 0.8), {depth: 0.05, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 6, curveSegments: 24});
    return {body, glass, screen, island};
  }, []);
  const tex = useMemo(makeScreenTex, []);
  const mats = useMemo(() => {
    const titanium = new THREE.MeshPhysicalMaterial({color: '#9a9ca3', metalness: 1, roughness: 0.22, clearcoat: 0.3, clearcoatRoughness: 0.2});
    const backGlass = new THREE.MeshPhysicalMaterial({color: '#5b5e67', metalness: 0, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.35});
    return {titanium, backGlass, body: [backGlass, titanium]};
  }, []);
  const bx = PW / 2 - 0.32 - 1.45, by = PH / 2 - 0.32 - 1.48;   // camera island centre (top-left seen from back)
  const lens = (x: number, y: number, k: number) => (
    <group key={k} position={[bx + x, by + y, -PD / 2 - 0.13]} rotation={[Math.PI / 2, 0, 0]}>
      <mesh material={mats.titanium}><cylinderGeometry args={[0.58, 0.6, 0.2, 64]} /></mesh>
      <mesh position={[0, -0.101, 0]}><cylinderGeometry args={[0.47, 0.47, 0.01, 64]} />
        <meshPhysicalMaterial color="#020204" roughness={0.02} clearcoat={1} clearcoatRoughness={0} /></mesh>
      <mesh position={[0, -0.106, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.27, 0.035, 12, 64]} />
        <meshPhysicalMaterial color="#2c3170" metalness={0.6} roughness={0.15} /></mesh>
      <mesh position={[0, -0.108, 0]}><cylinderGeometry args={[0.13, 0.13, 0.01, 32]} />
        <meshPhysicalMaterial color="#0b0d22" roughness={0} clearcoat={1} /></mesh>
    </group>
  );
  return (
    <group {...g}>
      <mesh geometry={geo.body} material={mats.body} />
      {/* front black glass + live screen (screen reflects env via clearcoat, emits the UI texture) */}
      <mesh geometry={geo.glass} position={[0, 0, PD / 2 + 0.002]}>
        <meshPhysicalMaterial color="#030304" roughness={0.03} clearcoat={1} clearcoatRoughness={0.02} />
      </mesh>
      <mesh geometry={geo.screen} position={[0, 0, PD / 2 + 0.004]}>
        <meshPhysicalMaterial color="#000" emissive="#fff" emissiveMap={tex} emissiveIntensity={screenOn * 0.85}
          roughness={0.04} clearcoat={1} clearcoatRoughness={0.02} />
      </mesh>
      {/* back camera island + lenses + flash */}
      <mesh geometry={geo.island} position={[bx, by, -PD / 2 - 0.05]} rotation={[0, Math.PI, 0]}>
        <meshPhysicalMaterial color="#666a74" roughness={0.18} clearcoat={1} clearcoatRoughness={0.1} />
      </mesh>
      {lens(0.62, 0.68, 0)}{lens(0.62, -0.68, 1)}{lens(-0.62, 0, 2)}
      <mesh position={[bx - 0.68, by + 0.86, -PD / 2 - 0.115]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.2, 0.2, 0.03, 32]} />
        <meshPhysicalMaterial color="#efe6c8" roughness={0.35} clearcoat={1} /></mesh>
      <mesh position={[bx - 0.68, by - 0.86, -PD / 2 - 0.115]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.15, 0.15, 0.03, 32]} />
        <meshPhysicalMaterial color="#0a0a0c" roughness={0.1} clearcoat={1} /></mesh>
      {/* side buttons */}
      {[[-1, 4.6, 0.55], [-1, 3.2, 1.0], [-1, 1.8, 1.0], [1, 3.0, 1.7]].map(([s, y, l], i) => (
        <mesh key={i} position={[s * (PW / 2 + 0.025), y, 0]} material={mats.titanium}>
          <capsuleGeometry args={[0.1, l, 6, 16]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- Earbud (stem style, lathe-built) ----------
export const StemEarbud: React.FC<JSX.IntrinsicElements['group']> = (g) => {
  const geo = useMemo(() => ({
    head: lathe([[0.001, -1.0], [0.46, -0.94], [0.8, -0.74], [0.99, -0.4], [1.03, -0.02], [0.97, 0.36], [0.82, 0.66], [0.66, 0.85], [0.57, 0.96], [0.001, 0.99]]),
    tip: lathe([[0.001, 0.92], [0.5, 0.92], [0.64, 1.04], [0.7, 1.24], [0.64, 1.44], [0.44, 1.58], [0.2, 1.63], [0.001, 1.64]]),
    stem: lathe([[0.001, 0.25], [0.36, 0.22], [0.4, 0.0], [0.37, -0.9], [0.33, -2.0], [0.315, -2.5], [0.29, -2.66], [0.001, -2.68]]),
  }), []);
  const white = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#e6e6e4', roughness: 0.2, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.06}), []);
  return (
    <group {...g}>
      {/* head: tilted so the ear tip points inward + toward camera */}
      <group rotation={[0.35, 0, 1.15]} scale={[1, 1, 0.9]}>
        <mesh geometry={geo.head} material={white} />
        <mesh geometry={geo.tip}>
          <meshPhysicalMaterial color="#e2e3e6" roughness={0.55} sheen={0.8} sheenRoughness={0.5} sheenColor="#ffffff" />
        </mesh>
        <mesh position={[0, 1.645, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.2, 32]} />
          <meshStandardMaterial color="#2a2b30" roughness={0.9} /></mesh>
        {/* black acoustic mesh vent on the shell */}
        <mesh position={[0.18, -0.25, 0.99]} rotation={[0.1, 0.18, 0]}><circleGeometry args={[0.17, 32]} />
          <meshStandardMaterial color="#111114" roughness={0.85} /></mesh>
      </group>
      {/* stem hanging down from the head's underside */}
      <group position={[0.22, -0.55, 0.05]} rotation={[0, 0, 0.12]} scale={[0.88, 1, 1]}>
        <mesh geometry={geo.stem} material={white} />
        <mesh position={[0, -2.685, 0]} rotation={[Math.PI / 2, 0, 0]}><circleGeometry args={[0.24, 32]} />
          <meshStandardMaterial color="#c9ccd2" metalness={1} roughness={0.25} /></mesh>
        <mesh position={[0, -0.35, 0.385]} rotation={[0.08, 0, 0]}><capsuleGeometry args={[0.07, 0.32, 4, 12]} />
          <meshStandardMaterial color="#141418" roughness={0.6} /></mesh>
      </group>
    </group>
  );
};

// ---------- post (bloom) ----------
const Post: React.FC<{strength: number}> = ({strength}) => {
  const {gl, scene, camera, size} = useThree();
  const pipe = useMemo(() => {
    const dpr = gl.getPixelRatio();
    const rt = new THREE.WebGLRenderTarget(size.width * dpr, size.height * dpr, {type: THREE.HalfFloatType, samples: 4});
    const composer = new EffectComposer(gl, rt);
    composer.addPass(new RenderPass(scene, camera));
    const bloom = new UnrealBloomPass(new THREE.Vector2(size.width, size.height), strength, 0.55, 1.05);
    composer.addPass(bloom);
    composer.addPass(new OutputPass());
    return {composer, bloom};
  }, [gl, scene, camera, size.width, size.height]);
  useLayoutEffect(() => {
    gl.toneMapping = THREE.NeutralToneMapping;      // Khronos PBR Neutral: keeps product whites/greys true
    gl.toneMappingExposure = 1.0;
    pipe.composer.setPixelRatio(gl.getPixelRatio());
    pipe.composer.setSize(size.width, size.height);
  }, [pipe]);
  pipe.bloom.strength = strength;
  useFrame(() => pipe.composer.render(), 1);       // render call only; all motion comes from useCurrentFrame()
  return null;
};

// camera rig: set from the frame every render (deterministic)
const Rig: React.FC<{f: number; total: number}> = ({f, total}) => {
  const camera = useThree((s) => s.camera);
  const t = interpolate(f, [0, total], [0, 1], {easing: io});
  const D = interpolate(t, [0, 1], [61, 55.5]);
  const orb = interpolate(t, [0, 1], [-0.12, 0.07]);
  const y = interpolate(t, [0, 1], [3.2, 1.4]);
  camera.position.set(Math.sin(orb) * D, y, Math.cos(orb) * D);
  camera.lookAt(0.6, -0.4, 0);
  return null;
};

// ---------- signal path + lanes ----------
const P0 = new THREE.Vector3(2.15, 3.3, -0.4), P1 = new THREE.Vector3(6.4, 1.6, 0.4), P2 = new THREE.Vector3(6.0, -4.2, 1.4), P3 = new THREE.Vector3(2.9, -5.25, 2.2);
const PATH = new THREE.CubicBezierCurve3(P0, P1, P2, P3);
const LANES = 7, LANE_GAP = 0.5;
const laneOff = (k: number) => (k - (LANES - 1) / 2) * LANE_GAP;
// lanes = nested Bezier arcs sharing both endpoints (perpendicular offsets made cusps on the inner side)
const LANE_CURVES = Array.from({length: LANES}, (_, k) => { const o = laneOff(k) * 1.5;
  return new THREE.CubicBezierCurve3(P0, P1.clone().add(new THREE.Vector3(o, o * 0.3, 0)), P2.clone().add(new THREE.Vector3(o, -o * 0.25, 0)), P3); });
const offsetPoint = (t: number, k: number) => LANE_CURVES[k].getPointAt(Math.min(1, Math.max(0, t)));
// seeded hop sequence (no repeats)
const HOPS = (() => { let s = 7; const out: number[] = []; let prev = 3;
  for (let i = 0; i < 64; i++) { let k; do { s = (s * 1103515245 + 12345) % 2147483648; k = s % LANES; } while (k === prev); out.push(k); prev = k; }
  return out; })();

const C = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);

const Scene: React.FC = () => {
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const s = (sec: number) => sec * fps;
  const glowTex = useMemo(makeGlowTex, []);
  const laneGeo = useMemo(() => Array.from({length: LANES}, (_, k) =>
    new THREE.TubeGeometry(LANE_CURVES[k], 160, 0.06, 10)), []);
  const guideGeo = useMemo(() => new THREE.TubeGeometry(PATH, 160, 0.03, 8), []);

  // timeline
  const light = ramp(f, s(0.1), s(1.0), io);                    // studio lights come up
  const phoneIn = ramp(f, s(0.3), s(2.1));                       // hero turn
  const budsIn = ramp(f, s(1.2), s(2.1));
  const screenOn = ramp(f, s(1.0), s(1.5), io);
  const waveOn = ramp(f, s(2.0), s(2.2)) * (1 - ramp(f, s(4.1), s(4.45)));
  const hopT0 = s(4.2), hopT1 = s(6.5), HOP_EVERY = 3;
  const lanesIn = ramp(f, s(4.15), s(4.55));
  const lanesOut = 1 - 0.65 * ramp(f, hopT1, hopT1 + 8);
  const hopIdx = Math.floor((Math.min(f, hopT1) - hopT0) / HOP_EVERY);
  const hopping = f >= hopT0 && f < hopT1;

  // phone pose
  // back 3/4 view (camera island) drifts slowly 0.3-1.0 s, then the hero turn to the screen
  const phoneRotY = interpolate(f, [s(0.3), s(1.0), s(2.2)], [3.75, 3.35, 0.36], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: io}) + interpolate(f, [s(2.1), durationInFrames], [0, 0.07], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const phoneY = 1.6 + interpolate(phoneIn, [0, 1], [-1.6, 0]) + Math.sin(f / 30) * 0.06;
  // buds pose
  const budsY = -6.5 + interpolate(budsIn, [0, 1], [-2.4, 0]) + Math.sin(f / 26 + 1) * 0.08;
  const budsScale = interpolate(budsIn, [0, 1], [0.75, 1]) * 1.02;

  // waves (2.0 - 4.2 s): arcs travelling along the path + particle stream
  const waves = Array.from({length: 9}, (_, i) => {
    const p = (f - s(2.0) - i * 8) / 30;
    if (p <= 0 || p >= 1 || f > s(4.3)) return null;
    const pos = PATH.getPointAt(p); const tg = PATH.getTangentAt(p);
    const ang = Math.atan2(tg.y, tg.x); const sc = 0.55 + p * 1.0; const a = Math.sin(p * Math.PI);
    return (
      <group key={'w' + i} position={pos} rotation={[0, 0, ang]} scale={sc}>
        <mesh rotation={[0, 0, -0.7]}>
          <torusGeometry args={[1.15, 0.06, 12, 48, 1.4]} />
          <meshBasicMaterial color={C(BLUE, 2.6 * a)} transparent opacity={a} depthWrite={false} blending={THREE.AdditiveBlending} />
        </mesh>
      </group>
    );
  });
  const parts = Array.from({length: 16}, (_, i) => {
    const t = (((f - s(2.0)) / 26 + i / 16) % 1 + 1) % 1;
    const a = waveOn * Math.sin(t * Math.PI) ** 0.5;
    if (a < 0.02) return null;
    const pos = PATH.getPointAt(t);
    return (
      <sprite key={'p' + i} position={pos} scale={0.55}>
        <spriteMaterial map={glowTex} color={C('#9fd0ff', 2.2 * a)} transparent depthWrite={false} blending={THREE.AdditiveBlending} />
      </sprite>
    );
  });

  // lane brightness from recent hops (afterglow decays over ~7 frames)
  const laneB = Array.from({length: LANES}, () => 0);
  if (f >= hopT0) {
    for (let h = Math.max(0, hopIdx - 4); h <= hopIdx; h++) {
      const age = (Math.min(f, hopT1) - hopT0) - h * HOP_EVERY;
      const b = Math.exp(-age / 3.2) * (hopping || f < hopT1 + 6 ? 1 : 0);
      laneB[HOPS[h]] = Math.max(laneB[HOPS[h]], b);
    }
  }
  const active = HOPS[Math.max(0, hopIdx)];
  const packets = hopping ? Array.from({length: 4}, (_, i) => {
    const t = (((f - hopT0) / 16 + i / 4) % 1);
    const pos = offsetPoint(t, active);
    const a = Math.sin(t * Math.PI) ** 0.4;
    return (
      <group key={'k' + i} position={pos}>
        <mesh><sphereGeometry args={[0.13, 16, 16]} /><meshBasicMaterial color={C('#ffffff', 3 * a)} /></mesh>
        <sprite scale={1.2}><spriteMaterial map={glowTex} color={C(BLUE, 2.4 * a)} transparent depthWrite={false} blending={THREE.AdditiveBlending} /></sprite>
      </group>
    );
  }) : null;
  const recv = hopping ? 0.7 + 0.3 * Math.sin(f * 1.7) : waveOn * (0.5 + 0.5 * Math.sin(f / 4)) * ramp(f, s(2.4), s(2.7));

  return (
    <>
      <Rig f={f} total={durationInFrames} />
      <color attach="background" args={['#0b0b10']} />
      {/* studio backdrop: soft pool of light behind the products */}
      <mesh position={[0.5, 1, -26]}>
        <planeGeometry args={[90, 140]} />
        <meshBasicMaterial map={useMemo(() => { const c = document.createElement('canvas'); c.width = 256; c.height = 400; const g = c.getContext('2d')!;
          const gr = g.createRadialGradient(128, 170, 0, 128, 170, 230); gr.addColorStop(0, '#1e2638'); gr.addColorStop(0.55, '#12141d'); gr.addColorStop(1, '#0b0b10');
          g.fillStyle = gr; g.fillRect(0, 0, 256, 400); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, [])}
          color={new THREE.Color(1, 1, 1).multiplyScalar(0.35 + 0.65 * light)} />
      </mesh>

      {/* local studio environment: Lightformers baked into a cube map, no network */}
      <Environment resolution={512} frames={1} environmentIntensity={0.15 + 0.85 * light}>
        <Lightformer form="rect" intensity={3.2} color="#ffffff" position={[-6, 6, 9]} scale={[10, 6, 1]} target={[0, 0, 0]} />
        <Lightformer form="rect" intensity={5} color="#e8f1ff" position={[9, 1, -4]} scale={[2, 18, 1]} target={[0, 0, 0]} />
        <Lightformer form="rect" intensity={2.4} color="#ffffff" position={[-9, -1, -2]} scale={[1.5, 16, 1]} target={[0, 0, 0]} />
        <Lightformer form="circle" intensity={2.5} color="#ffffff" position={[0, 12, 2]} scale={6} target={[0, 0, 0]} />
        <Lightformer form="rect" intensity={1.4} color={BLUE} position={[4, -8, 5]} scale={[12, 3, 1]} target={[0, 0, 0]} />
        <Lightformer form="ring" intensity={1.2} color="#b9c6ff" position={[0, 0, 14]} scale={9} target={[0, 0, 0]} />
      </Environment>

      {/* key + rim + fill */}
      <directionalLight position={[-7, 9, 10]} intensity={2.2 * light} color="#fff6ea" />
      <directionalLight position={[9, 4, -8]} intensity={3.2 * light} color="#bcd8ff" />
      <hemisphereLight args={['#c8d4ff', '#0b0b10', 0.25 * light]} />
      <pointLight position={[5.5, -8.5, 4]} intensity={14 * light} distance={16} color={BLUE} />

      <PremiumPhone screenOn={screenOn} position={[-1.7, phoneY, 0]} rotation={[0.04, phoneRotY, -0.05]} visible={f >= s(0.2)} />

      <group position={[2.9, budsY, 2.2]} scale={budsScale} rotation={[0.08, -0.12, 0]} visible={f >= s(1.15)}>
        <StemEarbud position={[1.75, 0, 0]} />
        <group position={[-1.75, 0.2, -0.5]} scale={[-1, 1, 1]}><StemEarbud /></group>
        <sprite position={[0, 0.6, -0.8]} scale={7}>
          <spriteMaterial map={glowTex} color={C(BLUE, 0.22 * recv)} transparent depthWrite={false} blending={THREE.AdditiveBlending} />
        </sprite>
      </group>
      <ContactShadows position={[2.9, -10.1, 2.2]} scale={14} blur={2.6} far={4.5} opacity={0.6 * light} resolution={512} color="#000" />

      {/* phase 2: radio waves */}
      <mesh geometry={guideGeo}>
        <meshBasicMaterial color={C(BLUE, 0.9)} transparent opacity={0.35 * waveOn * (1 - lanesIn)} depthWrite={false} blending={THREE.AdditiveBlending} />
      </mesh>
      {waves}{parts}

      {/* phase 3: channel lanes + hopping packets */}
      {laneGeo.map((geo, k) => {
        const appear = lanesIn * ramp(f, hopT0 - 3 + Math.abs(k - 3) * 2, hopT0 + 6 + Math.abs(k - 3) * 2);
        const b = laneB[k] * lanesOut;
        return (
          <mesh key={'l' + k} geometry={geo}>
            <meshBasicMaterial color={C(k === active && hopping ? '#a8d4ff' : BLUE, 0.45 + b * 4.5)}
              transparent opacity={appear * (0.16 + 0.84 * b) * (0.6 + 0.4 * lanesOut)} depthWrite={false} blending={THREE.AdditiveBlending} />
          </mesh>
        );
      })}
      {packets}

      <Post strength={0.75} />
    </>
  );
};

const BluetoothHop3D: React.FC = () => {
  useFont(HEAD, 'Montserrat-Black.ttf'); useFont(BODY, 'Poppins-ExtraBold.ttf');
  const f = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const s = (sec: number) => sec * fps;
  const title = ramp(f, s(0.3), s(1.1));
  const lab1 = ramp(f, s(4.4), s(4.8));
  const lab2 = ramp(f, s(5.2), s(5.6));
  const k = width / 1080;
  const pill = (a: number, num: string, rest: string, col: string, top: number) => (
    <div style={{position: 'absolute', top: top * k, left: 0, width: '100%', display: 'flex', justifyContent: 'center', opacity: a,
      transform: `translateY(${(1 - a) * 26}px)`}}>
      <div style={{fontFamily: BODY, fontSize: 52 * k, color: '#fff', padding: `${14 * k}px ${36 * k}px`, borderRadius: 999,
        background: 'rgba(255,255,255,0.07)', border: '1.5px solid rgba(255,255,255,0.16)', whiteSpace: 'nowrap', backdropFilter: 'blur(6px)'}}>
        <span style={{color: col}}>{num}</span> {rest}
      </div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#0b0b10'}}>
      <ThreeCanvas width={width} height={height} camera={{fov: 30, near: 1, far: 200, position: [0, 2, 60]}} gl={{antialias: true}}>
        <Scene />
      </ThreeCanvas>
      <div style={{position: 'absolute', top: 170 * k, width: '100%', textAlign: 'center', fontFamily: HEAD, fontSize: 104 * k, color: '#fff',
        letterSpacing: -1, opacity: title, transform: `translateY(${(1 - title) * -24}px)`, textShadow: '0 0 40px rgba(77,163,255,0.35)'}}>
        Bluetooth
      </div>
      <div style={{position: 'absolute', top: 300 * k, width: '100%', display: 'flex', justifyContent: 'center', opacity: title}}>
        <div style={{width: 120 * k * title, height: 6 * k, borderRadius: 3, background: YELLOW}} />
      </div>
      {pill(lab1, '79', 'channels', BLUE, 1675)}
      {pill(lab2, '1600', 'hops / sec', YELLOW, 1785)}
    </AbsoluteFill>
  );
};

export const meta: TopicMeta = {id: 'BluetoothHop3D', component: BluetoothHop3D, durationInFrames: 210, defaultProps: {}};
