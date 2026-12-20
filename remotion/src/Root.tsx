import type React from 'react';
import { Composition } from 'remotion';
import { NdchTitleCard } from './compositions/NdchTitleCard';
import './fonts';
import { RealmsMV, calculateRealmsMetadata } from './realms/RealmsMV';
import { RemocnDemo, remocnDemoFrames } from './remocn/RemocnDemo';
import type { RealmsProps } from './realms/types';

const FPS = 30;

// Default REALMS track for the studio and the npm scripts; pass --props='{"trackId":"..."}' for another.
const REALMS_TRACK = '004_GENESIS';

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
    {/* The NDCH remocn transition set (src/remocn/README.md), one scene each. Vertical, for checking a transition. */}
    <Composition id="RemocnDemo" component={RemocnDemo} durationInFrames={remocnDemoFrames(FPS)} fps={FPS} width={1080} height={1920} />
    {/* REALMS music video, full song, 16:9. Size and length come from the track's song.json. */}
    <Composition
      id="RealmsMV"
      component={RealmsMV}
      durationInFrames={FPS}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{ trackId: REALMS_TRACK, format: 'full' } satisfies RealmsProps}
      calculateMetadata={calculateRealmsMetadata}
    />
    {/* REALMS vertical, 9:16, full song: the same video reframed for phones (Reels, TikTok, YouTube vertical). */}
    <Composition
      id="RealmsVertical"
      component={RealmsMV}
      durationInFrames={FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ trackId: REALMS_TRACK, format: 'vertical' } satisfies RealmsProps}
      calculateMetadata={calculateRealmsMetadata}
    />
    {/* REALMS Short, 9:16: the bar-locked chorus window from realm.json, looping cleanly. */}
    <Composition
      id="RealmsShort"
      component={RealmsMV}
      durationInFrames={FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ trackId: REALMS_TRACK, format: 'short' } satisfies RealmsProps}
      calculateMetadata={calculateRealmsMetadata}
    />
    {/* The Reels, TikTok and Facebook cuts, 9:16: release.cut3m (under 3:00) and release.hook (15 to 25 s) from
        realm.json. Both open on the sung hook line with the series tag in the corner, and fade back to frame one. */}
    <Composition
      id="RealmsCut3m"
      component={RealmsMV}
      durationInFrames={FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ trackId: REALMS_TRACK, format: 'cut3m' } satisfies RealmsProps}
      calculateMetadata={calculateRealmsMetadata}
    />
    <Composition
      id="RealmsHook"
      component={RealmsMV}
      durationInFrames={FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ trackId: REALMS_TRACK, format: 'hook' } satisfies RealmsProps}
      calculateMetadata={calculateRealmsMetadata}
    />
  </>
);
