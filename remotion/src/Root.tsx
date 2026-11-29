import type React from 'react';
import { Composition } from 'remotion';
import { NdchTitleCard } from './compositions/NdchTitleCard';

const FPS = 30;

export const RemotionRoot: React.FC = () => (
  <>
    {/* Vertical 1080x1920 at 30 fps, the Reels / Shorts / TikTok size. 5 s. */}
    <Composition
      id="NdchTitleCard"
      component={NdchTitleCard}
      durationInFrames={5 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ kicker: 'NDCH FREQ 002', title: 'MASTER MY FOCUS' }}
    />
  </>
);
