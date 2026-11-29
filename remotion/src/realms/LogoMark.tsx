import type React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { clamp01, smooth } from './lib';
import type { RealmConfig } from './types';

// The NDCH mark, small and quiet, in a corner the lyrics never use:
//   16:9  bottom-right, clear of the centred captions.
//   9:16  top-left, below the apps' top bar: clear of the sun (which rises through the centre), the lyric band
//         and the app buttons on the right.
// It waits until the title (which carries a larger mark) has gone, and gives way in the last LOOP seconds so the
// end matches frame one. The Short has no corner mark: its series line carries the mark inline instead.

export const logoSrc = (realm: RealmConfig) =>
  realm.logo === false ? null : staticFile(realm.logo ?? 'brand/ndch-logo.png');

type Props = {
  realm: RealmConfig;
  local: number;
  total: number;
  vertical: boolean;
  hero: boolean;
  showFrom: number;
  loopK: number;
};

export const LogoMark: React.FC<Props> = ({
  realm,
  local,
  vertical,
  hero,
  showFrom,
  loopK,
}) => {
  const src = logoSrc(realm);
  if (!src || !hero) return null;
  const k = hero ? smooth(clamp01((local - showFrom) / 1.5)) * (1 - loopK) : 1;
  if (k <= 0) return null;
  const h = vertical ? 76 : 58;
  const pos: React.CSSProperties = vertical
    ? { top: 190, left: 56 }
    : { bottom: 44, right: 52 };
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <Img
        src={src}
        style={{
          position: 'absolute',
          ...pos,
          height: h,
          width: 'auto',
          opacity: 0.62 * k,
          filter: 'drop-shadow(0 0 6px rgba(15,14,13,0.7))',
        }}
      />
    </AbsoluteFill>
  );
};
