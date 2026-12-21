import type React from 'react';
import { Composition } from 'remotion';
import { NdchTitleCard } from './compositions/NdchTitleCard';
import './fonts';
import { RealmsMV, calculateRealmsMetadata } from './realms/RealmsMV';
import { RemocnDemo, remocnDemoFrames } from './remocn/RemocnDemo';
import type { RealmsProps } from './realms/types';
import { SonnaraPromo } from './sonnara/SonnaraPromo';
import { HeritagePromo } from './sonnara/HeritagePromo';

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
    {/* SONNARA '91 TikTok Shop promos (docs/apparel/PROMO_PLAN.md), 9:16, 12 s, loop to frame one. */}
    <Composition
      id="SonnaraLeavingA"
      component={SonnaraPromo}
      durationInFrames={12 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ design: 'leaving' as const, variant: 'A' as const, withAudio: true }}
    />
    <Composition
      id="SonnaraLeavingB"
      component={SonnaraPromo}
      durationInFrames={12 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ design: 'leaving' as const, variant: 'B' as const, withAudio: true }}
    />
    <Composition
      id="SonnaraMemoriesA"
      component={SonnaraPromo}
      durationInFrames={12 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ design: 'memories' as const, variant: 'A' as const, withAudio: true }}
    />
    <Composition
      id="SonnaraMemoriesB"
      component={SonnaraPromo}
      durationInFrames={12 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ design: 'memories' as const, variant: 'B' as const, withAudio: true }}
    />
    {/* NDCH Golden Studios Etsy listing videos (square, silent) and Pinterest pins (2:3), 10 s loops. */}
    <Composition
      id="HeritageLegacySquare"
      component={HeritagePromo}
      durationInFrames={10 * FPS}
      fps={FPS}
      width={1080}
      height={1080}
      defaultProps={{ design: 'legacy' as const }}
    />
    <Composition
      id="HeritageLegacyPin"
      component={HeritagePromo}
      durationInFrames={10 * FPS}
      fps={FPS}
      width={1080}
      height={1620}
      defaultProps={{ design: 'legacy' as const }}
    />
    <Composition
      id="HeritageSeedsSquare"
      component={HeritagePromo}
      durationInFrames={10 * FPS}
      fps={FPS}
      width={1080}
      height={1080}
      defaultProps={{ design: 'seeds' as const }}
    />
    <Composition
      id="HeritageSeedsPin"
      component={HeritagePromo}
      durationInFrames={10 * FPS}
      fps={FPS}
      width={1080}
      height={1620}
      defaultProps={{ design: 'seeds' as const }}
    />
    {/* NDCH Golden Studios TikTok cuts (9:16, with sound). */}
    <Composition
      id="HeritageLegacyTikTok"
      component={HeritagePromo}
      durationInFrames={10 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ design: 'legacy' as const, withAudio: true }}
    />
    <Composition
      id="HeritageSeedsTikTok"
      component={HeritagePromo}
      durationInFrames={10 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ design: 'seeds' as const, withAudio: true }}
    />
  </>
);
