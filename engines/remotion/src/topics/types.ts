import React from 'react';
export type TopicMeta = {id: string; component: React.FC<any>; durationInFrames: number; defaultProps?: Record<string, unknown>;
  calc?: (props: any) => number};
