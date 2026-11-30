import type React from 'react';
import { useMemo } from 'react';
import { AbsoluteFill, Audio, Freeze, Img, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, type CalculateMetadataFunction } from 'remotion';
import { noiseSvg, useBaked } from './bake';
import { Captions, buildCues } from './Captions';
import { clamp01, smooth } from './lib';
import { buildTimeline, sceneAt } from './scene';
import { TitleCard } from './TitleCard';
import { LogoMark } from './LogoMark';
import { Transitions } from './Transitions';
import type { RealmsProps, SongData } from './types';
import { World, geometry, sunYAt } from './World';
import { Lighthouse, lighthouseGeometry } from './Lighthouse';

// REALMS music video: one composition, two outputs.
//   format "full"  1920x1080, the whole song, title hero on the open, for YouTube.
//   format "vertical" 1080x1920, the whole song, the same title hero, reframed (not cropped) for phones.
//   format "short" 1080x1920, a bar-locked window from realm.json (a chorus), for YouTube Shorts.
//   format "cut3m" 1080x1920, release.cut3m from realm.json: the under-3:00 cut for Reels, TikTok and Facebook.
//   format "hook"  1080x1920, release.hook from realm.json: a 15 to 25 s clip of the strongest hook.
//   cut3m and hook open on the sung hook line (on screen from frame one, with movement), carry the series tag
//   small in the corner instead of a title card, and fade back into their own first frame over release.*.fade.
// Per song, the only inputs are the audio, the lyric timing and realm.json (palette, seed, optional images).
// world "video": the picture is a plate drawn elsewhere (realm.plates, one per frame shape); the template adds the
// captions, the flat mark and the title card, and the same loop and reel rules apply.

const LOOP = 0.7; // seconds: the last stretch crossfades back to frame one, so the replay is seamless

export const calculateRealmsMetadata: CalculateMetadataFunction<RealmsProps> = async ({ props }) => {
  const res = await fetch(staticFile(`realms/${props.trackId}/song.json`));
  const song = (await res.json()) as SongData;
  let window = { start: song.realm.head ?? 0, end: song.duration };
  // The Short's bar-locked window is worked out by realms-prep, so realms-mux.mjs trims the audio to the same seconds.
  if (props.format === 'short') window = song.shortWindow;
  if (props.format === 'cut3m' || props.format === 'hook') {
    const w = song.realm.release?.[props.format];
    if (!w) throw new Error(`realm.json has no release.${props.format} { start, end, fade }`);
    window = { start: w.start, end: Math.min(w.end, song.duration) };
  }
  const vertical = props.format !== 'full';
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

  const vertical = format !== 'full';
  const local = frame / fps;
  const total = durationInFrames / fps;
  const t = window.start + local;
  const g = geometry(W, H, song.realm.look);
  const live = sceneAt(song, tl, t);
  const lighthouse = song.realm.world === 'lighthouse';
  const plate = song.realm.world === 'video' && song.realm.plates ? (vertical ? song.realm.plates.vertical : song.realm.plates.full) : null;
  const trim = Math.round(window.start * fps);
  const lg = lighthouseGeometry(W, H, song.realm.look);
  // Where transitions bloom from: the sun, or the lamp.
  const focus = (dawn: number) => (lighthouse ? { x: lg.lampX, y: lg.lampY, h: lg.horizon } : { x: g.sunX, y: sunYAt(g, dawn), h: g.horizon });
  // A plain call, not a component defined here, so React keeps each world mounted across frames.
  const scene = (l: typeof live, still = false) =>
    plate ? (
      still ? (
        <Freeze frame={0}>
          <OffthreadVideo src={staticFile(plate)} trimBefore={trim} muted style={{ width: W, height: H }} />
        </Freeze>
      ) : (
        <OffthreadVideo src={staticFile(plate)} trimBefore={trim} muted style={{ width: W, height: H }} />
      )
    ) : lighthouse ? (
      <Lighthouse live={l} realm={song.realm} W={W} H={H} />
    ) : (
      <World live={l} realm={song.realm} W={W} H={H} imageAt={imageAt} />
    );
  // How bright the picture is behind the words: the plate's own setting, the dark lighthouse sea, or the dawn sky.
  const brightAt = (dawn: number) => (plate ? (song.realm.plateBright ?? 1) : lighthouse ? 0 : brightness(dawn));
  const fNow = focus(live.dawn);
  const reel = format === 'cut3m' || format === 'hook';
  // A reel fades back into its first frame over its own fade length; the others over LOOP.
  const loopLen = reel ? Math.max(LOOP, song.realm.release?.[format]?.fade ?? LOOP) : LOOP;
  const loopK = smooth((local - (total - loopLen)) / loopLen); // 0 until the last loopLen seconds, then 0 -> 1
  const imageAt = song.realm.images.length ? (tt: number) => platesAt(song, tt) : undefined;

  // The opening as it looks on frame one, laid over the end so the last frame is the first frame.
  const opening = loopK > 0 ? sceneAt(song, tl, window.start) : null;
  const hero = format === 'full' || format === 'vertical';
  // A Short or a reel opens clean on its own line: nothing carried over from before the window. A reel's first
  // line is already fully on screen at frame one (no fade-in), so the hook reads before anyone can scroll.
  const windowed = format === 'short' || reel;
  const inWindow = windowed ? cues.filter((c) => c.start >= window.start - 0.2) : cues;
  const shownCues = reel ? inWindow.map((c, i) => (i === 0 && c.start < window.start + 0.3 ? { ...c, start: Math.min(c.start, window.start - 0.5) } : c)) : inWindow;
  const firstCue = reel && shownCues[0] && shownCues[0].start < window.start ? shownCues[0] : null;
  const tagMode = reel ? 'corner' : 'tag';
  return (
    <AbsoluteFill style={{ backgroundColor: '#0F0E0D' }}>
      <Audio src={staticFile(song.audio)} trimBefore={Math.round(window.start * fps)} durationInFrames={durationInFrames} />
      {scene(live)}
      {!plate && <Transitions tl={tl} t={t} W={W} H={H} p={song.realm.palette} sunX={fNow.x} sunY={fNow.y} horizon={fNow.h} />}
      <Captions cues={shownCues} t={t} vertical={vertical} hook={song.realm.hook} look={song.realm.look} palette={song.realm.palette} bright={brightAt(live.dawn)} hide={local > total - loopLen - 0.3} />
      {hero ? (
        <TitleCard realm={song.realm} local={local} vertical={vertical} mode="hero" exitAt={titleExit(song, window.start)} />
      ) : (
        <TitleCard realm={song.realm} local={local} vertical={vertical} mode={tagMode} exitAt={0} songT={t} />
      )}
      {opening && (
        <AbsoluteFill style={{ opacity: loopK }}>
          {scene(opening, true)}
          {!plate && <Transitions tl={tl} t={window.start} W={W} H={H} p={song.realm.palette} sunX={focus(opening.dawn).x} sunY={focus(opening.dawn).y} horizon={focus(opening.dawn).h} />}
          {hero && <TitleCard realm={song.realm} local={0} vertical={vertical} mode="hero" exitAt={99} />}
          {firstCue && <Captions cues={[firstCue]} t={window.start} vertical={vertical} hook={song.realm.hook} look={song.realm.look} palette={song.realm.palette} bright={brightAt(opening.dawn)} />}
          {!hero && <TitleCard realm={song.realm} local={0} vertical={vertical} mode={tagMode} exitAt={0} songT={window.start} />}
        </AbsoluteFill>
      )}
      <LogoMark realm={song.realm} local={local} t={t} vertical={vertical} hero={hero} showFrom={titleExit(song, window.start) + 1} loopK={loopK} />
      {!(process.env.REMOTION_OFF ?? '').includes('grain') && <Grain frame={frame} W={W} H={H} />}
    </AbsoluteFill>
  );
};

// How bright the sky is behind the lyrics (0 night .. 1 full gold), from the scene's dawn: the choruses are ~1.
const brightness = (dawn: number) => smooth(clamp01((dawn - 0.3) / 0.3));

const firstVocal = (song: SongData) => (song.lines.length ? song.lines[0].start : 12);
// The title holds the open until 9 s before the first word, and for at least 6 s, but always leaves 1.5 s before the
// first caption (a song that starts singing early, or a video whose quiet open is trimmed by realm.head).
// realm.titleExit (song seconds) overrides it, for an open whose first line is a spoken whisper under the title.
// `start` is where the video starts in the song; the result is in video seconds.
const titleExit = (song: SongData, start = 0) => {
  if (song.realm.titleExit != null) return song.realm.titleExit - start;
  const first = firstVocal(song) - start;
  return Math.max(first - 9, Math.min(6, first - 1.5));
};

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
