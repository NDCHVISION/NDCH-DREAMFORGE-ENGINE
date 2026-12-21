import type React from 'react';
import { useEffect, useState } from 'react';
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { loadFont } from '@remotion/fonts';
import shirts from './heritage_shirts.json';
import surnames from './surnames.json';
import { sonnara } from './theme';

// NDCH Golden Studios listing videos (Etsy, silent) and Pinterest pins. Same method as the SONNARA promos: the
// print file itself is animated, then a match cut onto the real Etsy product photo, then back into the print so
// the last frame loops into the first. Coordinates are print units (the 3600 x 4800 print canvas).

export type HeritageProps = { design: 'legacy' | 'seeds'; withAudio?: boolean };

type Pose = { cx: number; cy: number; k: number };

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const { ease } = sonnara;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mixPose = (a: Pose, b: Pose, t: number): Pose => ({
  cx: lerp(a.cx, b.cx, t),
  cy: lerp(a.cy, b.cy, t),
  k: Math.exp(lerp(Math.log(a.k), Math.log(b.k), t)),
});
const seg = (f: number, s: number, e: number, easing = ease.inOut) =>
  interpolate(f, [s, e], [0, 1], { ...clamp, easing: easing });

const ink = {
  cream: sonnara.ink.cream,
  gold: sonnara.ink.gold,
  goldDeep: '#8E6F22',
  dark: '#1A1918',
  ground: '#141210',
};

const bitterReady = loadFont({ family: 'Bitter Black', url: staticFile('fonts/BitterBlack.ttf'), weight: '900' });

// timeline (frames at 30 fps, 10 s)
const TL = { hookEnd: 105, pullEnd: 148, matchStart: 150, matchEnd: 186, productEnd: 258 };

// medallion top banner surname (art units of the medallion, placed with the print's own transform)
const NAMES = ['MENSAH', 'GARCIA', 'NGUYEN', 'OKAFOR', 'WILLIAMS', 'JOHNSON'] as const;
const NAME_STEP = 18;
const MED_T = 'translate(-49.33 578.72) scale(2.95302)';

export const HeritagePromo: React.FC<HeritageProps> = ({ design, withAudio = false }) => {
  const f = useCurrentFrame();
  const { fps, width: W, height: H, durationInFrames } = useVideoConfig();
  const [handle] = useState(() => delayRender('heritage font'));
  useEffect(() => {
    bitterReady.then(() => continueRender(handle));
  }, [handle]);

  const square = H / W < 1.2;
  const legacy = design === 'legacy';
  const shirt = legacy ? shirts.legacy : shirts.seeds;
  const [ox, oy, kpx] = shirt.align as [number, number, number];
  const [sx, sy, sw, sh] = shirt.shirt as [number, number, number, number];
  const loopStart = TL.productEnd;
  const last = durationInFrames - 1;

  // ----- layout per format -----
  // tall = TikTok 9:16: captions sit above the app's bottom caption/UI zone, logo below its top bar
  const tall = H / W > 1.7;
  const L = square
    ? { capY: H * 0.875, capSize: 70, logoW: 190, logoTop: 26, specTop: 124, specSize: 26, shirtH: 600, shirtY: 500 }
    : tall
      ? { capY: H * 0.72, capSize: 92, logoW: 260, logoTop: 170, specTop: 306, specSize: 32, shirtH: 880, shirtY: 790 }
      : { capY: H * 0.83, capSize: 86, logoW: 250, logoTop: 46, specTop: 176, specSize: 32, shirtH: 900, shirtY: 720 };

  // ----- poses -----
  const shirtCx = (sx + sw / 2 - ox) / kpx;
  const shirtCy = (sy + sh / 2 - oy) / kpx;
  const kProd = L.shirtH / (sh / kpx);
  const product0: Pose = { cx: shirtCx, cy: shirtCy + (H / 2 - L.shirtY) / kProd, k: kProd };
  const product1: Pose = { ...product0, k: kProd * 1.04 };

  let pose0: Pose;
  let hookEnd: Pose;
  let full: Pose;
  if (legacy) {
    const kFull = (square ? 0.82 : 0.86) * Math.min(W, H * 0.62) / 3304;
    full = { cx: 1800, cy: 2428 + (H / 2 - H * (square ? 0.42 : 0.37)) / kFull, k: kFull };
    // start close on the top banner, push in while the names change
    const kIn = square ? 0.42 : 0.46;
    pose0 = { cx: 1800, cy: 1500 + (H / 2 - H * 0.3) / kIn, k: kIn };
    hookEnd = { cx: 1800, cy: 1450 + (H / 2 - H * 0.3) / (kIn * 1.15), k: kIn * 1.15 };
  } else {
    const kFull = Math.min((0.86 * W) / 2508, (0.66 * H) / 3204);
    full = { cx: 1798, cy: 2350 + (H / 2 - H * 0.43) / kFull, k: kFull };
    const kIn = square ? 0.36 : 0.42;
    pose0 = { cx: 1798, cy: 1900 + (H / 2 - H * 0.36) / kIn, k: kIn };
    hookEnd = { cx: 1798, cy: 2700 + (H / 2 - H * 0.36) / (kIn * 0.92), k: kIn * 0.92 };
  }

  let pose: Pose;
  if (f < TL.hookEnd) pose = mixPose(pose0, hookEnd, seg(f, 0, TL.hookEnd, ease.glide));
  else if (f < TL.matchStart) pose = mixPose(hookEnd, full, seg(f, TL.hookEnd, TL.pullEnd));
  else if (f < loopStart) {
    pose = mixPose(full, product0, seg(f, TL.matchStart, TL.matchEnd));
    if (f >= TL.matchEnd) pose = mixPose(product0, product1, seg(f, TL.matchEnd, loopStart));
  } else if (f < loopStart + 18) pose = mixPose(product1, full, seg(f, loopStart, loopStart + 18));
  else pose = mixPose(full, pose0, seg(f, loopStart + 18, last));

  const vw = W / pose.k;
  const vh = H / pose.k;
  const viewBox = `${pose.cx - vw / 2} ${pose.cy - vh / 2} ${vw} ${vh}`;

  // ----- crossfades -----
  const shirtOp = seg(f, TL.matchStart, TL.matchStart + 16) * (1 - seg(f, loopStart + 10, loopStart + 22));
  const artOp = 1 - seg(f, TL.matchStart + 10, TL.matchStart + 22) + seg(f, loopStart + 8, loopStart + 20);
  const tone = Math.max(0, Math.min(1, seg(f, TL.matchStart + 4, TL.matchEnd - 4) * (1 - seg(f, loopStart + 6, loopStart + 18))));

  // ----- legacy: surname flip -----
  const nameLayer = (() => {
    if (!legacy) return null;
    // which names are on screen and how far through the flip
    const items: { n: string; op: number; dy: number }[] = [];
    const flip = 6;
    const showName = (n: string, from: number, to: number) => {
      if (f < from - flip || f > to + flip) return;
      const inT = from <= 0 ? 1 : seg(f, from - flip, from, ease.out);
      const outT = to >= last ? 0 : seg(f, to, to + flip, ease.in);
      items.push({ n, op: inT * (1 - outT), dy: (1 - inT) * 26 - outT * 26 });
    };
    NAMES.forEach((n, i) => {
      if (i < 5) showName(n, i * NAME_STEP, (i + 1) * NAME_STEP - flip);
    });
    // JOHNSON lands, holds through the product, then hands back to the first name for the loop
    const backAt = last - 12;
    showName('JOHNSON', 5 * NAME_STEP, backAt);
    showName('MENSAH', backAt + flip, last + 30);
    return (
      <g transform={MED_T}>
        {items.map((it) => (
          <path
            key={it.n + it.dy.toFixed(2)}
            d={(surnames as Record<string, { d: string }>)[it.n].d}
            fill={ink.dark}
            opacity={it.op}
            transform={`translate(0 ${it.dy})`}
          />
        ))}
      </g>
    );
  })();

  const shimmerT = legacy ? seg(f, 5 * NAME_STEP - 2, 5 * NAME_STEP + 24, ease.inOut) : 0;

  // ----- seeds: roots grow -----
  const roots = legacy
    ? 1
    : f < loopStart
      ? interpolate(f, [0, TL.hookEnd - 10], [0.12, 1], { ...clamp, easing: ease.glide })
      : interpolate(f, [loopStart + 14, last], [1, 0.12], { ...clamp, easing: ease.inOut });
  const rootFront = 1990 + roots * (4560 - 1990);
  const handDrop = legacy ? 0 : interpolate(f, [0, 30], [-70, 0], { ...clamp, easing: ease.out }) + 6 * Math.sin(f / 14);
  const headline = legacy ? 1 : seg(f, TL.hookEnd - 18, TL.hookEnd + 14, ease.out) * (f < loopStart ? 1 : 1 - seg(f, loopStart + 10, loopStart + 20));

  const printHref = staticFile(`sonnara/${legacy ? 'legacy' : 'seeds'}_print.svg`);

  const art = legacy ? (
    <g opacity={artOp}>
      <image href={printHref} x={0} y={0} width={3600} height={4800} clipPath="url(#noImprint)" />
      {nameLayer}
      <g mask="url(#printMask)" opacity={Math.sin(shimmerT * Math.PI)}>
        <rect x={-600 + shimmerT * 4600} y={0} width={700} height={4800} fill="url(#shine)" transform="skewX(-18)" />
      </g>
    </g>
  ) : (
    <g opacity={artOp}>
      {/* ground line + roots, revealed down to the root front */}
      <image href={printHref} x={0} y={0} width={3600} height={4800} clipPath="url(#groundClip)" mask="url(#rootMask)" />
      {/* headline */}
      <g clipPath="url(#headClip)" opacity={Math.min(1, headline * 1.4)}>
        <image href={printHref} x={0} y={0} width={3600} height={4800} transform={`translate(0 ${(1 - headline) * 40})`} />
      </g>
      {/* the hand, lowering into place */}
      <g transform={`translate(0 ${handDrop})`}>
        <image href={printHref} x={0} y={0} width={3600} height={4800} clipPath="url(#handClip)" />
      </g>
    </g>
  );

  const shirtLayer = (
    <g opacity={shirtOp}>
      <ellipse
        cx={shirtCx}
        cy={(sy + sh - oy) / kpx + 60}
        rx={(sw / kpx) * 0.42}
        ry={(sw / kpx) * 0.05}
        fill={ink.dark}
        opacity={0.35}
        filter="url(#soft)"
      />
      <image
        href={staticFile(`sonnara/${design}_shirt.png`)}
        x={-ox / kpx}
        y={-oy / kpx}
        width={shirt.size[0] / kpx}
        height={shirt.size[1] / kpx}
      />
    </g>
  );

  // ----- captions -----
  type Cue = { lines: string[]; hl: string[]; from: number; to: number; dark?: boolean; instant?: boolean };
  const cues: Cue[] = legacy
    ? [
        { lines: ['YOUR NAME.', 'YOUR LEGACY.'], hl: ['LEGACY.'], from: -30, to: TL.hookEnd + 6, instant: true },
        { lines: ['ANY SURNAME.', 'MADE TO ORDER.'], hl: ['ORDER.'], from: TL.hookEnd + 10, to: TL.matchStart + 6 },
        { lines: ['CARRY THE NAME', 'FORWARD.'], hl: ['FORWARD.'], from: TL.matchEnd + 2, to: loopStart, dark: true },
        { lines: ['YOUR NAME.', 'YOUR LEGACY.'], hl: ['LEGACY.'], from: last - 20, to: last + 30 },
      ]
    : [
        { lines: ['WHAT THEY BURIED', 'GREW ROOTS.'], hl: ['ROOTS.'], from: -30, to: TL.hookEnd - 20, instant: true },
        { lines: ['HONOR THOSE', 'WHO PLANTED.'], hl: ['PLANTED.'], from: TL.matchEnd + 2, to: loopStart, dark: true },
        { lines: ['WHAT THEY BURIED', 'GREW ROOTS.'], hl: ['ROOTS.'], from: last - 20, to: last + 30 },
      ];

  const caption = (c: Cue, i: number) => {
    if (f < c.from - 1 || f > c.to) return null;
    const exitT = seg(f, c.to - 8, c.to, ease.in);
    let n = 0;
    const color = c.dark ? ink.dark : ink.cream;
    const hl = c.dark ? ink.goldDeep : ink.gold;
    return (
      <AbsoluteFill key={i} style={{ pointerEvents: 'none' }}>
        {!c.dark && (
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              top: L.capY - L.capSize * 2.2,
              height: L.capSize * 4.4,
              background: 'radial-gradient(ellipse 65% 50% at 50% 50%, rgba(20,18,16,0.85) 0%, rgba(20,18,16,0.5) 55%, rgba(20,18,16,0) 100%)',
              opacity: 1 - exitT,
            }}
          />
        )}
        <div
          style={{
            position: 'absolute',
            left: 30,
            right: 30,
            top: L.capY,
            transform: 'translateY(-50%)',
            textAlign: 'center',
            fontFamily: 'Bitter Black',
            fontSize: L.capSize,
            lineHeight: 1.08,
            letterSpacing: 2,
            color,
            textShadow: c.dark ? 'none' : '0 5px 20px rgba(20,18,16,0.85)',
          }}
        >
          {c.lines.map((line, li) => (
            <div key={li} style={{ display: 'flex', justifyContent: 'center', gap: L.capSize * 0.28 }}>
              {line.split(' ').map((w) => {
                const k = n++;
                const s = c.instant ? 1 : spring({ frame: f - c.from - k * 3, fps, config: sonnara.spring.pop, durationInFrames: 18 });
                return (
                  <span
                    key={`${li}-${w}-${k}`}
                    style={{
                      display: 'inline-block',
                      color: c.hl.includes(w) ? hl : color,
                      opacity: Math.min(1, s * 1.4) * (1 - exitT),
                      transform: `translateY(${(1 - s) * 40 - exitT * 20}px) scale(${0.88 + 0.12 * s})`,
                    }}
                  >
                    {w}
                  </span>
                );
              })}
            </div>
          ))}
        </div>
      </AbsoluteFill>
    );
  };

  // product info (brand mark + spec), staggered in
  const info = (() => {
    if (f < TL.matchEnd || f > loopStart) return null;
    const out = seg(f, loopStart - 8, loopStart, ease.in);
    const item = (i: number) => {
      const s = spring({ frame: f - TL.matchEnd - i * 5, fps, config: sonnara.spring.smooth, durationInFrames: 24 });
      return { opacity: s * (1 - out), transform: `translateY(${(1 - s) * -30}px)` };
    };
    return (
      <AbsoluteFill style={{ alignItems: 'center', pointerEvents: 'none' }}>
        <img src={staticFile('sonnara/ndch_dark.svg')} style={{ position: 'absolute', top: L.logoTop, width: L.logoW, ...item(0) }} />
        <div
          style={{
            position: 'absolute',
            top: L.specTop,
            fontFamily: 'Bitter Black',
            fontSize: L.specSize,
            letterSpacing: 3,
            color: ink.dark,
            ...item(1),
          }}
        >
          COMFORT COLORS HEAVYWEIGHT · BLACK · S TO 4XL
        </div>
      </AbsoluteFill>
    );
  })();

  return (
    <AbsoluteFill style={{ backgroundColor: ink.ground }}>
      <AbsoluteFill
        style={{
          opacity: tone,
          background: `radial-gradient(ellipse 80% 65% at 50% 45%, ${sonnara.ground.studio} 0%, ${sonnara.ground.studio} 45%, ${sonnara.ground.studioEdge} 100%)`,
        }}
      />
      {/* warm glow behind the art in the dark phase */}
      <AbsoluteFill
        style={{
          opacity: (1 - tone) * (0.7 + 0.1 * Math.sin(f / 16)),
          background: 'radial-gradient(ellipse 60% 45% at 50% 40%, rgba(198,169,79,0.16) 0%, rgba(198,169,79,0) 70%)',
        }}
      />
      <svg width={W} height={H} viewBox={viewBox} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <clipPath id="noImprint">
            <rect x={0} y={0} width={3600} height={4180} />
          </clipPath>
          <mask id="printMask" maskUnits="userSpaceOnUse" x={0} y={0} width={3600} height={4800}>
            <image href={printHref} x={0} y={0} width={3600} height={4800} />
          </mask>
          <linearGradient id="shine" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0" stopColor="#FFF8E6" stopOpacity={0} />
            <stop offset="0.5" stopColor="#FFF8E6" stopOpacity={0.85} />
            <stop offset="1" stopColor="#FFF8E6" stopOpacity={0} />
          </linearGradient>
          <clipPath id="handClip">
            <rect x={0} y={0} width={3600} height={1636} />
          </clipPath>
          <clipPath id="headClip">
            <rect x={0} y={1636} width={3600} height={330} />
          </clipPath>
          <clipPath id="groundClip">
            <rect x={0} y={1966} width={3600} height={2030} />
          </clipPath>
          <linearGradient id="rootFade" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#fff" />
            <stop offset="0.82" stopColor="#fff" />
            <stop offset="1" stopColor="#000" />
          </linearGradient>
          <filter id="rootEdge" x="-10%" y="-10%" width="120%" height="120%">
            <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed={3} />
            <feDisplacementMap in="SourceGraphic" scale={160} />
          </filter>
          <mask id="rootMask" maskUnits="userSpaceOnUse" x={0} y={0} width={3600} height={4800}>
            <rect x={0} y={1900} width={3600} height={Math.max(1, rootFront - 1900)} fill="url(#rootFade)" filter="url(#rootEdge)" />
          </mask>
          <filter id="soft" x="-50%" y="-300%" width="200%" height="700%">
            <feGaussianBlur stdDeviation={90} />
          </filter>
        </defs>
        {shirtLayer}
        {art}
      </svg>
      {cues.map(caption)}
      {info}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 80% 70% at 50% 46%, rgba(20,18,16,0) 55%, rgba(20,18,16,${0.5 * (1 - tone) + 0.15 * tone}) 100%)`,
          pointerEvents: 'none',
        }}
      />
      {withAudio && <Audio src={staticFile(`sonnara/aud_heritage_${design}.wav`)} />}
    </AbsoluteFill>
  );
};
