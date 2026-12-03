# 3d-animator memory
Lessons from past jobs and creator feedback. Read first, update at the end of each job. Short, dated, no duplicates.

## Installed stack (checked 2026-11-27)
- three 0.171, @react-three/fiber 8.17, drei 9.120, React 18. Skills are written for r186 / fiber 9.8 / drei 10.7 /
  React 19: ignore their HDRLoader name (r171 has RGBELoader), Clock/Timer deprecation, and the fiber-9 `Html` portal bug.
- @remotion/three renders with frameloop "never" + advance() per frame, so drei helpers that use useFrame internally
  (ContactShadows, Environment frames={1}) work and stay deterministic.

## Premium look recipe (2026-11-27, BluetoothHop3D, approved-quality look) -> src/topics/BluetoothHop3D.tsx
- Env: drei `<Environment resolution={512} frames={1} environmentIntensity={..}>` + 6 `Lightformer`s (big soft key
  rect, two tall strip rims L/R, top circle, low brand-blue strip, front ring). No network. Animate the reveal through
  `environmentIntensity` + light intensities, not exposure.
- Post: three's EffectComposer (HalfFloat RT, samples 4) + UnrealBloomPass(strength .75, radius .55, threshold 1.05)
  + OutputPass, run in `useFrame(() => composer.render(), 1)`. Threshold must be >1 or white plastic blooms/blows out
  (0.92 did). Glows = MeshBasicMaterial colour multiplied 2.5-4x, additive, depthWrite false.
- Tone mapping: set gl.toneMapping = NeutralToneMapping (keeps whites/greys true). With a composer the per-material
  toneMapped flag is ignored (OutputPass tone-maps everything, backdrop included).
- Backdrop: big plane far behind with radial-gradient CanvasTexture (sRGB) + `<color attach="background">`.
- Camera: fov 30, D 61 -> 55.5 dolly, small orbit -0.12 -> 0.07, lookAt (0.6,-0.4,0); 1 unit = 1 cm.
- Phone (PremiumPhone): ExtrudeGeometry rounded-rect with bevel (groups: [0]=caps back glass, [1]=sides titanium),
  front glass ShapeGeometry, screen ShapeGeometry with normalizeUV + canvas-drawn lock-screen UI as emissiveMap
  (emissiveIntensity 0.85 is fine with a textured UI; flat colour emissive washed out before), camera island + 3 lenses.
  Hero turn: back 3/4 (rotY 3.75->3.35, 0.3-1.0 s) then turn to 0.36 by 2.2 s: shows camera island, then screen.
- Earbuds (StemEarbud): LatheGeometry from SplineCurve profiles (head, silicone tip with sheen, stem), mirrored pair
  via scale x -1, spacing 3.5 units, white #e6e6e4 rough .2 clearcoat 1. Too close together -> they merge into a blob.
- Lanes/paths: perpendicular offsets of a curve make cusps on the inner side; use nested Bezier curves sharing
  endpoints (offset only the control points) instead.
- ShapeGeometry UVs are in shape units, not 0-1: remap before using a texture.

## Lessons (2026-11-27, from the Wireless3D demo)
- `half` canvas (1080x960): camera ~12.5 back, look slightly below centre, title top ~60px.
- Labels: drei `<Html position center portal={overlayRef}>` (2026-11-27: after the fiber 9 upgrade, Html without portal
  dropped the first label). Plain DOM overlays are simpler for fixed titles/pills.
- Packets/waves should start at the edge of the sender, not inside it.
- Render needs --gl=angle (automatic for ids ending in 3D). 7 s full-canvas clip with bloom renders in ~12 s.
  Iterate with `npx remotion still src/index.ts <Id> out.png --frame=N --gl=angle` (fast) before the full render.
- Transparent (overlay) mode works: ThreeCanvas gl alpha + no scene background + ProRes 4444 (untested with composer:
  bloom/OutputPass may break alpha; test before using post in overlay mode).

- 2026-11-27: stack upgraded to three r187 / fiber 9.8 / drei 10.7 / React 19.3; skills now match. BluetoothHop3D
  re-rendered after the upgrade with no visible change.

## Creator preferences
- Realistic but clean; brand palette; used when Manim's flat look isn't enough.
- 2026-11-27 feedback on Wireless3D: "doesn't look premium at all. Very rectangle is considered as a phone there, and
  the earbuds also doesn't look good." -> wants Apple-product-video quality: real proportions, bevelled metal, glass
  reflections, camera island, real UI on screen, lathe-shaped earbuds, studio lighting. Never use primitive boxes/spheres.
- Language on screen: English, Hinglish in Roman script when needed.
