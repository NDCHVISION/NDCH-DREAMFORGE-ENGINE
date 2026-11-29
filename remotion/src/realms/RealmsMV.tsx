import type React from 'react';
import { useMemo } from 'react';
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, type CalculateMetadataFunction } from 'remotion';
import { noiseSvg, useBaked } from './bake';
import { Captions, buildCues } from './Captions';
import { clamp01, smooth } from './lib';
import { buildTimeline, sceneAt } from './scene';
import { TitleCard } from './TitleCard';
import { Transitions } from './Transitions';
import type { RealmsProps, SongData } from './types';
import { World, geometry, sunYAt } from './World';

// REALMS music video: one composition, two outputs.
//   format "full"  1920x1080, the whole song, title hero on the open, for YouTube.
//   format "short" 1080x1920, a bar-locked window from realm.json (a chorus), for Shorts, Reels and TikTok.
// Per song, the only inputs are the audio, the lyric timing and realm.json (palette, seed, optional images).

const LOOP = 0.7; // seconds: the last stretch crossfades back to frame one, so the replay is seamless

export const calculateRealmsMetadata: CalculateMetadataFunction<RealmsProps> = async ({ props }) => {
  const res = await fetch(staticFile(`realms/${props.trackId}/song.json`));
  const song = (await res.json()) as SongData;
  let window = { start: 0, end: song.duration };
  if (props.format === 'short') {
    // Start on the beat at (or just before) the chosen line and run whole bars, so the loop point is musical.
    const s = song.realm.short.start;
    const start = [...song.beats].reverse().find((b) => b <= s + 0.05) ?? s;
    const i = song.beats.indexOf(start);
    const end = song.beats[i + song.realm.short.bars * 4] ?? Math.min(song.duration, start + 30);
    window = { start, end };
  }
  const vertical = props.format === 'short';
  return {
    durationInFrames: Math.round((window.end - window.start) * song.fps),
    fps: song.fps,
    width: vertical ? 1080 : 1920,
    height: vertical ? 1920 : 1080,
    props: { ...props, song, window },
  };
};

export const RealmsMV: React.FC<RealmsProps> = ({ song, window, format }) => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H, durationInFrames } = useVideoConfig();
  const tl = useMemo(() => (song ? buildTimeline(song) : null), [song]);
  const cues = useMemo(() => (song ? buildCues(song.lines) : []), [song]);
  if (!song || !window || !tl) return <AbsoluteFill style={{ backgroundColor: '#0F0E0D' }} />;

  const vertical = format === 'short';
  const local = frame / fps;
  const total = durationInFrames / fps;
  const t = window.start + local;
  const g = geometry(W, H);
  const live = sceneAt(song, tl, t);
  const loopK = smooth((local - (total - LOOP)) / LOOP); // 0 until the last LOOP seconds, then 0 -> 1
  const imageAt = song.realm.images.length ? (tt: number) => platesAt(song, tt) : undefined;

  // The opening as it looks on frame one, laid over the end so the last frame is the first frame.
  const opening = loopK > 0 ? sceneAt(song, tl, window.start) : null;
  const hero = format === 'full';
  // A Short opens clean on its own line: nothing carried over from before the window.
  const shownCues = vertical ? cues.filter((c) => c.start >= window.start - 0.05) : cues;
  const audioFade = (f: number) =>
    interpolate(f, [0, 2, durationInFrames - 5, durationInFrames - 1], [vertical ? 0.6 : 1, 1, 1, vertical ? 0.6 : 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });

  return (
    <AbsoluteFill style={{ backgroundColor: '#0F0E0D' }}>
      <Audio src={staticFile(song.audio)} trimBefore={Math.round(window.start * fps)} durationInFrames={durationInFrames} volume={audioFade} />
      <World live={live} realm={song.realm} W={W} H={H} imageAt={imageAt} />
      <Transitions tl={tl} t={t} W={W} H={H} p={song.realm.palette} sunX={g.sunX} sunY={sunYAt(g, live.dawn)} horizon={g.horizon} />
      <Captions cues={shownCues} t={t} vertical={vertical} hook={song.realm.hook} hide={local > total - LOOP - 0.3} />
      {hero ? (
        <TitleCard realm={song.realm} local={local} vertical={vertical} mode="hero" exitAt={firstVocal(song) - 9} />
      ) : (
        <TitleCard realm={song.realm} local={local} vertical={vertical} mode="tag" exitAt={0} />
      )}
      {opening && (
        <AbsoluteFill style={{ opacity: loopK }}>
          <World live={opening} realm={song.realm} W={W} H={H} imageAt={imageAt} />
          <Transitions tl={tl} t={window.start} W={W} H={H} p={song.realm.palette} sunX={g.sunX} sunY={sunYAt(g, opening.dawn)} horizon={g.horizon} />
          {hero && <TitleCard realm={song.realm} local={0} vertical={vertical} mode="hero" exitAt={99} />}
          {!hero && <TitleCard realm={song.realm} local={0} vertical={vertical} mode="tag" exitAt={0} />}
        </AbsoluteFill>
      )}
      {!(process.env.REMOTION_OFF ?? '').includes('grain') && <Grain frame={frame} W={W} H={H} />}
    </AbsoluteFill>
  );
};

const firstVocal = (song: SongData) => (song.lines.length ? song.lines[0].start : 12);

// Image plates (optional): each shows over its window with a 0.8 s dissolve at either end.
const platesAt = (song: SongData, t: number) =>
  song.realm.images
    .map((img, i, all) => {
      const from = img.from ?? (i / all.length) * song.duration;
      const to = img.to ?? ((i + 1) / all.length) * song.duration;
      const k = Math.min(clamp01((t - from + 0.4) / 0.8), clamp01((to + 0.4 - t) / 0.8));
      return { src: img.file, k };
    })
    .filter((p) => p.k > 0);

// Film grain: six baked noise frames, cycled every other frame; light enough to read as texture, not noise.
const GRAIN_FRAMES = 6;
const GrainFrame: React.FC<{ i: number; W: number; H: number; on: boolean }> = ({ i, W, H, on }) => {
  const url = useBaked(
    `grain${i}`,
    noiseSvg(W, H, `<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="${i * 7 + 1}"/>`),
    W,
    H,
  );
  return url ? <Img src={url} style={{ position: 'absolute', inset: 0, opacity: on ? 0.06 : 0, mixBlendMode: 'overlay' }} /> : null;
};
const Grain: React.FC<{ frame: number; W: number; H: number }> = ({ frame, W, H }) => {
  const cur = Math.floor(frame / 2) % GRAIN_FRAMES;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {Array.from({ length: GRAIN_FRAMES }, (_, i) => (
        <GrainFrame key={i} i={i} W={W} H={H} on={i === cur} />
      ))}
    </AbsoluteFill>
  );
};
