// Smallest possible topic file (template for the 3d-animator agent). Renders a lit spinning cube.
import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {TopicMeta} from './types';

const Example3D: React.FC<{color?: string}> = ({color = '#4DA3FF'}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: '#0e0e12'}}>
      <ThreeCanvas width={width} height={height} camera={{fov: 30, position: [0, 0, 12]}}>
        <ambientLight intensity={0.5} />
        <directionalLight position={[4, 6, 6]} intensity={2} />
        <mesh rotation={[f / 40, f / 30, 0]}>
          <boxGeometry args={[2, 2, 2]} />
          <meshStandardMaterial color={color} />
        </mesh>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
export const meta: TopicMeta = {id: 'Example3D', component: Example3D, durationInFrames: 60, defaultProps: {}};
