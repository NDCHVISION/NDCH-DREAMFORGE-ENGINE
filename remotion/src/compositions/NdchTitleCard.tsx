import type React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont } from '@remotion/google-fonts/CormorantGaramond';
import { theme } from '../theme';

const { fontFamily } = loadFont('normal', { weights: ['400', '700'], subsets: ['latin'] });
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

export type NdchTitleCardProps = { kicker: string; title: string };

// Starter card: kicker, then the title word by word, a gold rule, idle breathing, and a fade at the very end
// so a loop starts clean. Five layers bottom to top: ground, (assets), type, grade, grain + vignette.
export const NdchTitleCard: React.FC<NdchTitleCardProps> = ({ kicker, title }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;

  const fadeFrames = Math.round(theme.time.fadeOut * fps);
  const exit = interpolate(frame, [durationInFrames - fadeFrames, durationInFrames - 1], [1, 0], {
    ...clamp,
    easing: theme.ease.in,
  });
  const breathe = 1 + 0.008 * Math.sin(t * Math.PI * 0.5);

  const kickerIn = spring({ frame, fps, config: theme.spring.smooth });
  const titleStart = Math.round(theme.time.titleIn * fps);
  const stagger = Math.round(theme.time.stagger * fps);
  const words = title.split(' ');
  const ruleIn = interpolate(frame, [titleStart + words.length * stagger, titleStart + words.length * stagger + fps], [0, 1], {
    ...clamp,
    easing: theme.ease.out,
  });

  return (
    <AbsoluteFill style={{ backgroundColor: theme.colors.bg }}>
      <Ground t={t} />
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          fontFamily,
          opacity: exit,
          transform: `scale(${breathe})`,
        }}
      >
        <div
          style={{
            color: theme.colors.gold,
            fontSize: 40,
            letterSpacing: '0.35em',
            fontWeight: 700,
            opacity: kickerIn,
            transform: `translateY(${(1 - kickerIn) * 24}px)`,
            marginBottom: 36,
          }}
        >
          {kicker}
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 0.3em', maxWidth: 900 }}>
          {words.map((w, i) => {
            const s = spring({ frame: frame - titleStart - i * stagger, fps, config: theme.spring.snappy });
            return (
              <span
                key={`${w}-${i}`}
                style={{
                  color: theme.colors.text,
                  fontSize: 132,
                  fontWeight: 700,
                  lineHeight: 1.05,
                  opacity: s,
                  transform: `translateY(${(1 - s) * 40}px) scale(${0.94 + 0.06 * s})`,
                }}
              >
                {w}
              </span>
            );
          })}
        </div>
        <div
          style={{
            marginTop: 44,
            height: 3,
            width: 420 * ruleIn,
            background: `linear-gradient(90deg, transparent, ${theme.colors.gold}, transparent)`,
          }}
        />
      </AbsoluteFill>
      <Grade />
      <Grain frame={frame} />
      <Vignette />
    </AbsoluteFill>
  );
};

const Ground: React.FC<{ t: number }> = ({ t }) => {
  const y = 42 + 3 * Math.sin(t * 0.6);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(60% 40% at 50% ${y}%, ${theme.colors.glow}, transparent 70%),
          radial-gradient(90% 60% at 20% 95%, ${theme.colors.bgAlt}, transparent 70%), ${theme.colors.bg}`,
      }}
    />
  );
};

const Grade: React.FC = () => (
  <AbsoluteFill
    style={{
      mixBlendMode: 'soft-light',
      background: `linear-gradient(180deg, rgba(233,196,106,0.06), transparent 40%, ${theme.colors.shade})`,
    }}
  />
);

const Grain: React.FC<{ frame: number }> = ({ frame }) => (
  <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: 'overlay' }}>
    <svg width="100%" height="100%">
      <filter id="ndch-grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 12} />
      </filter>
      <rect width="100%" height="100%" filter="url(#ndch-grain)" />
    </svg>
  </AbsoluteFill>
);

// Darkens edges toward near-black, never to #000.
const Vignette: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, transparent 55%, ${theme.colors.shade} 100%)` }} />
);
