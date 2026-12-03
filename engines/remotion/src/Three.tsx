// 3D graphics with Three.js inside Remotion (@remotion/three + @react-three/fiber + drei).
// Rule: animate from useCurrentFrame() only (never useFrame / clocks) so every frame renders the same way.
// Render 3D comps with --gl=angle (mograph.remotion does this for comps ending in "3D").
//
// Wireless3D - a phone sends waves/packets to a second device (Bluetooth / WiFi / any wireless idea).
//              bg: "dark" = full-screen cutaway, "none" = transparent overlay.
import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {RoundedBox, Html} from '@react-three/drei';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, staticFile, continueRender, delayRender} from 'remotion';

const HEAD = 'MontserratBlack';
const BODY = 'PoppinsXB';
const useFont = (family: string, file: string) => {
  const [handle] = React.useState(() => delayRender('font ' + family));
  React.useEffect(() => {
    const f = new FontFace(family, `url(${staticFile(file)})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(handle); }).catch(() => continueRender(handle));
  }, []);
};
const clampI = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

// ---- reusable 3D pieces -----------------------------------------------------------------
export const Phone: React.FC<{glow: number; color: string} & JSX.IntrinsicElements['group']> = ({glow, color, ...g}) => (
  <group {...g}>
    <RoundedBox args={[1.5, 3, 0.18]} radius={0.16} smoothness={6}>
      <meshPhysicalMaterial color="#1c1c24" metalness={0.6} roughness={0.25} clearcoat={1} />
    </RoundedBox>
    <mesh position={[0, 0, 0.095]}>
      <planeGeometry args={[1.32, 2.8]} />
      <meshStandardMaterial color="#0a1420" emissive={color} emissiveIntensity={0.12 + glow * 0.35} />
    </mesh>
    {/* little Bluetooth-ish rune on screen */}
    <mesh position={[0, 0.15, 0.1]}>
      <torusGeometry args={[0.32, 0.05, 16, 48]} />
      <meshStandardMaterial color="#ffffff" emissive="#ffffff" emissiveIntensity={0.6 + glow} />
    </mesh>
  </group>
);

export const Earbud: React.FC<{glow: number; color: string} & JSX.IntrinsicElements['group']> = ({glow, color, ...g}) => (
  <group {...g}>
    <mesh>
      <sphereGeometry args={[0.55, 48, 48]} />
      <meshPhysicalMaterial color="#f4f4f6" roughness={0.2} clearcoat={1} />
    </mesh>
    <mesh position={[0, -0.85, 0]}>
      <capsuleGeometry args={[0.18, 0.9, 12, 24]} />
      <meshPhysicalMaterial color="#f4f4f6" roughness={0.2} clearcoat={1} />
    </mesh>
    <mesh position={[0.28, 0.2, 0.42]}>
      <sphereGeometry args={[0.08, 24, 24]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.3 + glow * 2} />
    </mesh>
  </group>
);

// expanding ring that travels from a to b, fading as it goes
const Wave: React.FC<{p: number; a: [number, number, number]; b: [number, number, number]; color: string}> = ({p, a, b, color}) => {
  if (p <= 0 || p >= 1) return null;
  const pos = a.map((v, i) => v + (b[i] - v) * p) as [number, number, number];
  const s = 0.3 + p * 1.1;
  return (
    <mesh position={pos} rotation={[0, Math.PI / 2, 0]} scale={[s, s, s]}>
      <torusGeometry args={[0.6, 0.045, 16, 64]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={1.4} transparent opacity={Math.sin(p * Math.PI)} />
    </mesh>
  );
};

const Packet: React.FC<{p: number; a: [number, number, number]; b: [number, number, number]; color: string}> = ({p, a, b, color}) => {
  if (p <= 0 || p >= 1) return null;
  const pos = a.map((v, i) => v + (b[i] - v) * p) as [number, number, number];
  pos[1] += Math.sin(p * Math.PI) * 0.8;          // small arc
  return (
    <mesh position={pos} rotation={[p * 6, p * 8, 0]}>
      <boxGeometry args={[0.32, 0.32, 0.32]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.8} />
    </mesh>
  );
};

// ---- Wireless3D ------------------------------------------------------------------------
export type Wireless3DProps = {title?: string; from?: string; to?: string; color?: string; bg?: 'dark' | 'none'; dur?: number;
  waves?: number; packets?: boolean};
export const Wireless3D: React.FC<Wireless3DProps> = ({title, from = 'Phone', to = 'Earbuds', color = '#4DA3FF', bg = 'dark', waves = 5, packets = true}) => {
  useFont(HEAD, 'Montserrat-Black.ttf'); useFont(BODY, 'Poppins-ExtraBold.ttf');
  const f = useCurrentFrame();
  const {width, height, fps, durationInFrames} = useVideoConfig();
  const overlay = React.useRef<HTMLDivElement>(null!);   // Html labels portal here (fiber 9 / drei 10 bug: first Html comes up empty otherwise)
  const half = height < 1500;                       // split-layout canvas (1080x960)
  const camD = half ? 12.5 : 21;
  const enter = spring({frame: f, fps, config: {damping: 14}});
  const enter2 = spring({frame: f - 8, fps, config: {damping: 14}});
  const orbit = interpolate(f, [0, durationInFrames], [-0.35, 0.35]);   // slow camera swing
  const A: [number, number, number] = [-1.75, 0.3, 0];
  const B: [number, number, number] = [1.85, 0.5, 0];
  const start = 18, gap = 14, life = 30;
  const waveP = (i: number) => (f - start - i * gap) / life;
  const sending = Array.from({length: waves}, (_, i) => waveP(i)).some((p) => p > 0 && p < 1);
  const recvGlow = Math.max(0, ...Array.from({length: waves}, (_, i) => 1 - Math.abs(waveP(i) - 1) * 4));
  const out = clampI(f, durationInFrames - 8, durationInFrames, 1, 0);
  const label = (txt: string, at: [number, number, number], s: number) => (
    <Html position={at} center zIndexRange={[10, 0]} portal={overlay}>
      <div style={{whiteSpace: 'nowrap', fontFamily: BODY, fontSize: 46, color: '#fff', opacity: s, transform: `translateY(${(1 - s) * 30}px)`}}>{txt}</div>
    </Html>
  );
  return (
    <AbsoluteFill style={{background: bg === 'dark' ? 'radial-gradient(circle at 50% 42%, #1d2433, #0b0b10 70%)' : 'transparent', opacity: out}}>
      <ThreeCanvas width={width} height={height} camera={{fov: 30, position: [Math.sin(orbit) * camD, half ? 0.6 : 1.5, Math.cos(orbit) * camD]}}
        gl={{alpha: true, antialias: true}} onCreated={({camera}) => camera.lookAt(0, half ? -0.4 : 0.2, 0)}>
        <ambientLight intensity={0.5} />
        <directionalLight position={[4, 6, 6]} intensity={2.2} />
        <pointLight position={[-4, -2, 4]} intensity={30} color={color} />
        <Phone glow={sending ? 1 : 0} color={color} position={A} rotation={[0, 0.45 + orbit * 0.5, -0.06]} scale={enter} />
        <Earbud glow={recvGlow} color={color} position={B} rotation={[0.1, -0.5 + Math.sin(f / 20) * 0.1, 0.15]} scale={enter2} />
        {Array.from({length: waves}, (_, i) => <Wave key={i} p={waveP(i)} a={A} b={B} color={color} />)}
        {label(from, [A[0], A[1] - 2.1, 0], enter)}
        {label(to, [B[0], B[1] - 2.1, 0], enter2)}
        {packets && Array.from({length: waves}, (_, i) => <Packet key={'p' + i} p={(f - start - 6 - i * gap) / (life + 6)} a={[A[0] + 0.9, A[1], 0.2]} b={[B[0] - 0.6, B[1], 0.2]} color="#FFE500" />)}
      </ThreeCanvas>
      <div ref={overlay} style={{position: 'absolute', inset: 0, pointerEvents: 'none'}} />
      {title ? <div style={{position: 'absolute', top: half ? 60 : 290, width: '100%', textAlign: 'center', fontFamily: HEAD, fontSize: half ? 66 : 78, color: '#FFE500',
        opacity: enter, transform: `translateY(${(1 - enter) * -30}px)`}}>{title}</div> : null}
    </AbsoluteFill>
  );
};
export const wireless3DFrames = (p: Wireless3DProps) => Math.round((p.dur ?? (18 + (p.waves ?? 5) * 14 + 40) / 30) * 30);
