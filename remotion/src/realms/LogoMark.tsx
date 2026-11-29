import type React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { clamp01, smooth } from './lib';
import type { RealmConfig } from './types';

// Two marks:
//   logoSrc: the full beveled emblem, for the title card only (it turns to mush at watermark size).
//   FlatMark: the flat single-colour mark (assets/brand/flat), the corner watermark. Gold while the sky is dark,
//             cross-fading to cream before the sky turns gold, so it never disappears into the sunrise.
// Corner: 16:9 bottom-right, clear of the centred captions. 9:16 top-left, below the apps' top bar: clear of the
// sun (which rises through the centre), the lyric band and the app buttons on the right.
// It waits until the title (which carries the full emblem) has gone, and gives way in the last LOOP seconds so the
// end matches frame one. The Short has no corner mark: its series line carries the flat mark inline instead.

export const logoSrc = (realm: RealmConfig) =>
  realm.logo === false ? null : staticFile(realm.logo ?? 'brand/ndch-logo.png');

const DEF = { dark: 'brand/flat/ndch_mark_flat_gold.svg', bright: 'brand/flat/ndch_mark_flat_cream.svg', brightFrom: 110, fade: 3, opacity: 0.8 };
export const markSpec = (realm: RealmConfig) => (realm.mark === false ? null : { ...DEF, ...(realm.mark ?? {}) });

/** The flat mark at song time t: gold, then cream from brightFrom over `fade` seconds. */
export const FlatMark: React.FC<{ realm: RealmConfig; t: number; height: number; opacity?: number; style?: React.CSSProperties }> = ({
  realm,
  t,
  height,
  opacity = 1,
  style,
}) => {
  const m = markSpec(realm);
  if (!m) return null;
  const toBright = smooth(clamp01((t - m.brightFrom) / m.fade));
  const img = (src: string, k: number) =>
    k > 0.001 ? (
      <Img
        src={staticFile(src)}
        style={{ position: 'absolute', inset: 0, width: height, height, opacity: k, filter: 'drop-shadow(0 0 4px rgba(15,14,13,0.55))' }}
      />
    ) : null;
  return (
    <div style={{ position: 'relative', width: height, height, opacity: m.opacity * opacity, ...style }}>
      {img(m.dark, 1 - toBright)}
      {img(m.bright, toBright)}
    </div>
  );
};

type Props = { realm: RealmConfig; local: number; t: number; vertical: boolean; hero: boolean; showFrom: number; loopK: number };

export const LogoMark: React.FC<Props> = ({ realm, local, t, vertical, hero, showFrom, loopK }) => {
  if (!hero || !markSpec(realm)) return null;
  const k = smooth(clamp01((local - showFrom) / 1.5)) * (1 - loopK);
  if (k <= 0) return null;
  // The SVG is square with ~8% padding, so the drawn mark is about 84% of this box.
  const h = vertical ? 104 : 76;
  const pos: React.CSSProperties = vertical ? { top: 180, left: 44 } : { bottom: 34, right: 42 };
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <FlatMark realm={realm} t={t} height={h} opacity={k} style={{ position: 'absolute', ...pos }} />
    </AbsoluteFill>
  );
};
