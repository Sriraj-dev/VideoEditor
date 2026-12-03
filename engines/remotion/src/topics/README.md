One file per topic graphic, e.g. `Bluetooth3D.tsx`. Each file is picked up automatically (no edit to Root.tsx).
Each file must export:

    export const meta: TopicMeta = {id: 'Bluetooth3D', component: Bluetooth3D, durationInFrames: 150, defaultProps: {}};

Ids ending in "3D" render with --gl=angle. Lay out from useVideoConfig() (width/height) so the same file works on
the full (1080x1920) and half (1080x960, split layout) canvas.

Labels with drei `<Html>`: always pass `portal={overlayRef}` (overlay div after the canvas), see Wireless3D in ../Three.tsx.
