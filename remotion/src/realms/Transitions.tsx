import type React from 'react';
import { useId } from 'react';
import { AbsoluteFill } from 'remotion';
import { clamp01, easeOut, mix, rgba, smooth } from './lib';
import type { Timeline } from './scene';
import type { Palette } from './types';

// One overlay per section change, chosen for the moment it marks (TRANSITIONS.md: 0.5 to 0.8 s, never a flash
// of flat colour, never full black). The scene underneath already eases between states; these give each change
// its own gesture.
//
//   dawn-breath  intro into the first verse   light lifts from the horizon like a held breath let go
//   ink-wash     into a later verse           a pigment wash sweeps across with a ragged watercolour edge
//   road-light   into a pre-chorus            a line of light runs up the road toward the sun
//   sunburst     into a chorus                gold bloom from the sun, peaking on the downbeat
//   drift        into an instrumental break   a slow sideways veil, the camera leans away
//   breath-out   into the bridge              the edges close in and colour drains, the room gets quiet
//   impact       into the final chorus        the missing beat lands: a gold ring and a punch on the one
//   settle       into the outro               a long warm dissolve as the morning settles

type Props = { tl: Timeline; t: number; W: number; H: number; p: Palette; sunX: number; sunY: number; horizon: number };

export const Transitions: React.FC<Props> = ({ tl, t, W, H, p, sunX, sunY, horizon }) => {
  const active = tl.transitions.filter((x) => t > x.at - x.dur && t < x.at + x.dur);
  if (!active.length) return null;
  const unit = Math.min(W, H);
  const sx = `${((sunX / W) * 100).toFixed(1)}%`;
  const hy = `${((horizon / H) * 100).toFixed(1)}%`;
  return (
    <AbsoluteFill>
      {active.map((x) => {
        const u = (t - (x.at - x.dur)) / (2 * x.dur); // 0..1 across the window, 0.5 on the boundary
        const bell = Math.sin(Math.PI * clamp01(u)); // 0 -> 1 -> 0
        switch (x.kind) {
          case 'dawn-breath':
            return (
              <AbsoluteFill
                key={x.at}
                style={{
                  background: `radial-gradient(70% 45% at ${sx} ${hy}, ${rgba(mix(p.horizon, (p.light ?? '#FFF1D2'), 0.5), 0.42 * bell)}, transparent 75%)`,
                }}
              />
            );
          case 'sunburst': {
            const r = 20 + 90 * easeOut(u * 1.3);
            return (
              <AbsoluteFill
                key={x.at}
                style={{
                  mixBlendMode: 'screen',
                  background: `radial-gradient(circle at ${sx} ${((sunY / H) * 100).toFixed(1)}%, ${rgba((p.light ?? '#FFF1D2'), 0.55 * bell)} 0%, ${rgba(p.accent, 0.35 * bell)} ${(r * 0.4).toFixed(1)}%, transparent ${r.toFixed(1)}%)`,
                }}
              />
            );
          }
          case 'road-light': {
            const y = 100 - 55 * smooth(u * 1.2);
            return (
              <AbsoluteFill
                key={x.at}
                style={{
                  mixBlendMode: 'screen',
                  background: `radial-gradient(18% 10% at ${sx} ${y.toFixed(1)}%, ${rgba(p.accent, 0.5 * bell)}, transparent 80%)`,
                }}
              />
            );
          }
          case 'ink-wash':
            return <InkWash key={x.at} u={u} W={W} H={H} color={mix(p.dusk, p.night, 0.3)} unit={unit} />;
          case 'drift':
            return (
              <AbsoluteFill
                key={x.at}
                style={{
                  background: `linear-gradient(90deg, transparent ${(-40 + 140 * u).toFixed(1)}%, ${rgba(mix(p.horizon, p.dusk, 0.5), 0.28 * bell)} ${(-15 + 140 * u).toFixed(1)}%, transparent ${(10 + 140 * u).toFixed(1)}%)`,
                }}
              />
            );
          case 'breath-out':
            return (
              <AbsoluteFill
                key={x.at}
                style={{ background: `radial-gradient(ellipse at 50% 45%, transparent ${(60 - 25 * bell).toFixed(1)}%, rgba(15,14,13,${(0.55 * bell).toFixed(3)}) 100%)` }}
              />
            );
          case 'impact': {
            if (t < x.at) {
              // The held breath before the one: a slight draw-in.
              const k = clamp01((t - (x.at - x.dur)) / x.dur);
              return <AbsoluteFill key={x.at} style={{ background: `radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(15,14,13,${(0.35 * k).toFixed(3)}) 100%)` }} />;
            }
            const since = t - x.at;
            const ring = easeOut(since / 0.6);
            const fade = Math.exp(-since / 0.28);
            return (
              <AbsoluteFill key={x.at} style={{ mixBlendMode: 'screen' }}>
                <AbsoluteFill style={{ background: rgba(mix(p.accent, (p.light ?? '#FFF1D2'), 0.4), 0.3 * fade) }} />
                <svg width={W} height={H} style={{ position: 'absolute' }}>
                  <circle cx={sunX} cy={sunY} r={unit * (0.08 + 1.1 * ring)} fill="none" stroke={rgba(p.pulse ?? p.accent, 0.8 * (1 - ring))} strokeWidth={unit * 0.012 * (1 - ring) + 1} />
                </svg>
              </AbsoluteFill>
            );
          }
          case 'settle':
            return <AbsoluteFill key={x.at} style={{ background: rgba(mix(p.sun, (p.light ?? '#FFF1D2'), 0.5), 0.22 * bell), mixBlendMode: 'soft-light' }} />;
          default:
            return null;
        }
      })}
    </AbsoluteFill>
  );
};

// A pigment band with a torn watercolour edge, swept left to right.
const InkWash: React.FC<{ u: number; W: number; H: number; color: string; unit: number }> = ({ u, W, H, color, unit }) => {
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const x = -W * 0.6 + W * 2.0 * smooth(u);
  const bell = Math.sin(Math.PI * clamp01(u));
  return (
    <svg width={W} height={H} style={{ position: 'absolute' }}>
      <filter id={`${uid}wash`} x="-20%" y="-20%" width="140%" height="140%">
        <feTurbulence type="fractalNoise" baseFrequency="0.008 0.03" numOctaves={4} seed={9} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={unit * 0.12} />
        <feGaussianBlur stdDeviation={unit * 0.01} />
      </filter>
      <rect x={x} y={-H * 0.1} width={W * 0.55} height={H * 1.2} fill={color} opacity={0.62 * bell} filter={`url(#${uid}wash)`} />
    </svg>
  );
};
