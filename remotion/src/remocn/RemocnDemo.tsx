import { TransitionSeries } from '@remotion/transitions';
import type React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import { NDCH_REMOCN, ndchTransition, type NdchRemocn } from './ndch';

// A preview reel of the NDCH remocn set: one moving scene per transition, the transition's name on the
// incoming scene. For the studio and for checking a transition before it goes into a real composition:
//   npx remotion render src/index.ts RemocnDemo out/remocn-demo.mp4
// Scenes are plain moving gradients so the transition is what you look at.

const SCENE_SECS = 1.6;
const HUES: [string, string][] = [
  ['#2A1E14', '#8A5A2B'], ['#101820', '#3D5A73'], ['#1E1410', '#A0452A'], ['#141A14', '#4E6B3A'],
  ['#1A1420', '#5E4A7A'], ['#201A10', '#BC9833'], ['#10181A', '#2F6F73'],
];

const Scene: React.FC<{ label: string; i: number }> = ({ label, i }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = frame / fps;
  const [a, b] = HUES[i % HUES.length];
  // Always moving from its first frame (nothing freezes): the light sweeps, the bar travels.
  const x = 30 + 40 * Math.sin(t * 1.3 + i);
  // linear-ok: a steady travel, so the scene is never still
  const bar = interpolate(t, [0, SCENE_SECS + 1], [0.1, 0.9]);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(80% 60% at ${x}% 40%, ${b}, ${a} 70%, ${theme.colors.bg})` }}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ fontFamily: theme.fonts.display, color: theme.colors.text, fontSize: width * 0.09, letterSpacing: '0.08em', textShadow: `0 4px 18px ${theme.colors.shade}` }}>
          {label.toUpperCase()}
        </div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: `${bar * 100}%`, top: '70%', width: width * 0.04, height: width * 0.04, borderRadius: '50%', background: theme.colors.gold }} />
    </AbsoluteFill>
  );
};

export const remocnDemoFrames = (fps: number) => {
  const scenes = NDCH_REMOCN.length + 1;
  const sceneFrames = Math.round(SCENE_SECS * fps);
  const transFrames = NDCH_REMOCN.reduce((s, n) => s + ndchTransition(n, fps).timing.getDurationInFrames({ fps }), 0);
  return scenes * sceneFrames - transFrames;
};

export const RemocnDemo: React.FC = () => {
  const { fps } = useVideoConfig();
  const sceneFrames = Math.round(SCENE_SECS * fps);
  const names: (NdchRemocn | 'start')[] = ['start', ...NDCH_REMOCN];
  return (
    <TransitionSeries>
      {names.flatMap((name, i) => {
        const scene = (
          <TransitionSeries.Sequence key={`s${i}`} durationInFrames={sceneFrames}>
            <Scene label={name === 'start' ? 'NDCH' : name} i={i} />
          </TransitionSeries.Sequence>
        );
        if (name === 'start') return [scene];
        const t = ndchTransition(name, fps, name === 'whip-pan' ? { direction: 'left' } : {});
        return [<TransitionSeries.Transition key={`t${i}`} presentation={t.presentation} timing={t.timing} />, scene];
      })}
    </TransitionSeries>
  );
};
