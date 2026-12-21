import type React from 'react';
import { useEffect, useState } from 'react';
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  filmstrip_cream,
  filmstrip_olive,
  filmstrip_terra,
  filmstrip_text,
  filmstrip_vb,
  floorplan_cream,
  floorplan_text,
  floorplan_vb,
} from './layers';
import route from './route.json';
import shirts from './shirts.json';
import strip from './strip.json';
import { sonnara, sonnaraFontsReady } from './theme';

// SONNARA '91 TikTok Shop promo: the shirt's own artwork animated (vector, from the print files), then a match cut
// onto the real product photo, then a push back into the print so the last frame loops into the first.
// Timeline in seconds at 30 fps (12 s): 0-4 hook + action, 4-5.5 payoff, 5.5-6.7 match cut, 6.7-10 product,
// 10-12 loop return.

export type SonnaraProps = { design: 'leaving' | 'memories'; variant: 'A' | 'B'; withAudio?: boolean };

type Pose = { cx: number; cy: number; k: number; rot: number };

const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const { ease } = sonnara;

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mixPose = (a: Pose, b: Pose, t: number): Pose => ({
  cx: lerp(a.cx, b.cx, t),
  cy: lerp(a.cy, b.cy, t),
  // zoom in log space so big zooms feel even
  k: Math.exp(lerp(Math.log(a.k), Math.log(b.k), t)),
  rot: lerp(a.rot, b.rot, t),
});
const seg = (f: number, s: number, e: number, easing = ease.inOut) =>
  interpolate(f, [s, e], [0, 1], { ...clamp, easing: easing });

// ---------- shared timeline (seconds) ----------
const T = (fps: number) => ({
  routeEnd: Math.round(3.75 * fps), // dot reaches the door
  pullStart: Math.round(4.2 * fps),
  pullEnd: Math.round(5.35 * fps),
  matchStart: Math.round(5.5 * fps),
  matchEnd: Math.round(6.65 * fps),
  productEnd: Math.round(10 * fps),
  loopEnd: Math.round(11.85 * fps),
});

// ---------- route sampling (floor plan) ----------
const RP = route.pts as [number, number][];
const routeAt = (p: number): [number, number] => {
  const x = Math.max(0, Math.min(1, p)) * (RP.length - 1);
  const i = Math.floor(x);
  const j = Math.min(RP.length - 1, i + 1);
  const t = x - i;
  return [lerp(RP[i][0], RP[j][0], t), lerp(RP[i][1], RP[j][1], t)];
};
const ROUTE_D = route.d as string;
const ROUTE_LEN = route.len as number;
const ARROW_P = 0.962; // where the dashes hand over to the arrow
const DOOR_P = 0.845; // where the route crosses the doorway
const P0 = 0.07;

// ---------- small pieces ----------
const Grain: React.FC<{ seed: number; opacity: number }> = ({ seed, opacity }) => (
  <AbsoluteFill style={{ opacity, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
    <svg width={W} height={H}>
      <filter id={`g${seed}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width={W} height={H} filter={`url(#g${seed})`} />
    </svg>
  </AbsoluteFill>
);

const Vignette: React.FC<{ strength: number }> = ({ strength }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse 75% 60% at 50% 46%, rgba(18,18,17,0) 55%, rgba(18,18,17,${strength}) 100%)`,
      pointerEvents: 'none',
    }}
  />
);

type Cue = { lines: string[]; hl?: string[]; from: number; to: number; dark?: boolean; instant?: boolean };

const Caption: React.FC<{ cue: Cue }> = ({ cue }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < cue.from - 1 || f > cue.to) return null;
  const exitT = seg(f, cue.to - 8, cue.to, ease.in);
  const words = cue.lines.map((l) => l.split(' '));
  let n = 0;
  const color = cue.dark ? sonnara.ground.textOnStudio : sonnara.ink.cream;
  const hlColor = cue.dark ? sonnara.ink.rust : sonnara.ink.gold;
  const breathe = 1 + 0.006 * Math.sin((f / fps) * Math.PI * 1.2);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {!cue.dark && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: sonnara.caption.centerY - 230,
            height: 460,
            background: 'radial-gradient(ellipse 62% 50% at 50% 50%, rgba(18,18,17,0.82) 0%, rgba(18,18,17,0.55) 55%, rgba(18,18,17,0) 100%)',
            opacity: 1 - exitT,
          }}
        />
      )}
      <div
        style={{
          position: 'absolute',
          left: 40,
          right: 40,
          top: sonnara.caption.centerY,
          transform: `translateY(-50%) scale(${breathe})`,
          textAlign: 'center',
          fontFamily: sonnara.font.hook,
          fontSize: sonnara.caption.size,
          lineHeight: sonnara.caption.lineHeight,
          letterSpacing: 1,
          color,
          textShadow: cue.dark ? 'none' : '0 6px 22px rgba(18,18,17,0.85)',
        }}
      >
        {words.map((ws, li) => (
          <div key={li} style={{ display: 'flex', justifyContent: 'center', gap: 26 }}>
            {ws.map((w) => {
              const i = n++;
              const s = cue.instant
                ? 1
                : spring({ frame: f - cue.from - i * 3, fps, config: sonnara.spring.pop, durationInFrames: 18 });
              const isHl = cue.hl?.includes(w);
              return (
                <span
                  key={`${li}-${w}-${i}`}
                  style={{
                    display: 'inline-block',
                    color: isHl ? hlColor : color,
                    opacity: Math.min(1, s * 1.4) * (1 - exitT),
                    transform: `translateY(${(1 - s) * 60 + exitT * -30}px) scale(${0.86 + 0.14 * s})`,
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

const ProductInfo: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < from || f > to) return null;
  const exitT = seg(f, to - 8, to, ease.in);
  const item = (i: number) => {
    const s = spring({ frame: f - from - i * 5, fps, config: sonnara.spring.smooth, durationInFrames: 24 });
    return { opacity: s * (1 - exitT), transform: `translateY(${(1 - s) * -40}px) scale(${0.94 + 0.06 * s})` };
  };
  return (
    <AbsoluteFill style={{ alignItems: 'center', pointerEvents: 'none' }}>
      <img src={staticFile('sonnara/wordmark_dark.svg')} style={{ position: 'absolute', top: 222, width: 540, ...item(0) }} />
      <div
        style={{
          position: 'absolute',
          top: 318,
          fontFamily: sonnara.font.hook,
          fontSize: 46,
          letterSpacing: 4,
          color: sonnara.ground.textOnStudio,
          ...item(1),
        }}
      >
        COMFORT COLORS HEAVYWEIGHT TEE
      </div>
      <div
        style={{
          position: 'absolute',
          top: 376,
          fontFamily: sonnara.font.label,
          fontSize: 30,
          letterSpacing: 6,
          color: sonnara.ink.rust,
          ...item(2),
        }}
      >
        BLACK · S TO 4XL
      </div>
    </AbsoluteFill>
  );
};

// ---------- main ----------
export const SonnaraPromo: React.FC<SonnaraProps> = ({ design, variant, withAudio = true }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [handle] = useState(() => delayRender('sonnara fonts'));
  useEffect(() => {
    sonnaraFontsReady.then(() => continueRender(handle));
  }, [handle]);

  const t = T(fps);
  const leaving = design === 'leaving';
  const vb = leaving ? floorplan_vb : filmstrip_vb;
  const shirt = leaving ? shirts.leaving : shirts.memories;
  // template-matched placement of the vector art on the product photo: [x, y, photo px per art unit]
  const [ox, oy, kpx] = shirt.align as [number, number, number];
  const shirtCx = (504 - ox) / kpx;
  const shirtCy = (500 - oy) / kpx;
  const shirtK = 740 / (895 / kpx);
  const product0: Pose = { cx: shirtCx, cy: shirtCy + (H / 2 - 860) / shirtK, k: shirtK, rot: 0 };
  const product1: Pose = { ...product0, k: shirtK * 1.045, cy: product0.cy - 18 / shirtK };

  // ----- route progress (floor plan) -----
  let p = 1;
  if (leaving) {
    if (f <= t.routeEnd) p = interpolate(f, [0, t.routeEnd], [P0, 1], { ...clamp, easing: ease.glide });
    else if (f >= t.productEnd + 30) p = interpolate(f, [t.productEnd + 30, t.loopEnd], [1, P0], { ...clamp, easing: ease.inOut });
  }
  const dot = routeAt(Math.min(p, ARROW_P));

  // ----- poses -----
  let pose: Pose;
  if (leaving) {
    const planC = { x: 548, y: 640 };
    const follow = (pp: number, k: number): Pose => {
      const d = routeAt(Math.min(pp, ARROW_P));
      // keep the dot in the upper-middle so the caption never covers the action
      return { cx: lerp(d[0], planC.x, 0.4), cy: d[1] + (H / 2 - 790) / k, k, rot: 0 };
    };
    const pose0 = follow(P0, 1.45);
    const punch = seg(f, 70, 82, ease.out) * (1 - seg(f, 82, t.pullStart, ease.inOut)); // the door swings
    // linear-ok: a slow 1.45 to 1.3 zoom drift that rides under the eased route glide and the eased door punch; kept as posted
    const kRoute = interpolate(f, [0, t.routeEnd], [1.45, 1.3], clamp) + 0.08 * punch;
    const full: Pose = { cx: 548, cy: 770, k: 0.86, rot: 0 };
    if (f < t.pullStart) pose = follow(p, kRoute);
    else if (f < t.matchStart) pose = mixPose(follow(1, 1.3), full, seg(f, t.pullStart, t.pullEnd));
    else if (f < t.productEnd) {
      pose = mixPose(full, product0, seg(f, t.matchStart, t.matchEnd));
      if (f >= t.matchEnd) pose = mixPose(product0, product1, seg(f, t.matchEnd, t.productEnd, ease.inOut));
    } else if (f < t.productEnd + 28) pose = mixPose(product1, full, seg(f, t.productEnd, t.productEnd + 28));
    else pose = mixPose(full, pose0, seg(f, t.productEnd + 28, t.loopEnd));
  } else {
    const F = strip.frames;
    const ctr = (q: number[][]) => ({ x: (q[0][0] + q[2][0]) / 2, y: (q[0][1] + q[2][1]) / 2 });
    const c1 = ctr(F[0]);
    const c3 = ctr(F[2]);
    const rot = -strip.angle;
    const pose0: Pose = { cx: c1.x + 40, cy: c1.y + (H / 2 - 760) / 1.55, k: 1.55, rot };
    const poseEnd: Pose = { cx: c3.x - 20, cy: c3.y + (H / 2 - 760) / 1.5, k: 1.5, rot };
    const full: Pose = { cx: 787, cy: 560, k: 0.64, rot: 0 };
    const pan = interpolate(f, [0, t.routeEnd + 8], [0, 1], { ...clamp, easing: ease.glide });
    if (f < t.pullStart) pose = mixPose(pose0, poseEnd, pan);
    else if (f < t.matchStart) pose = mixPose(poseEnd, full, seg(f, t.pullStart, t.pullEnd));
    else if (f < t.productEnd) {
      pose = mixPose(full, product0, seg(f, t.matchStart, t.matchEnd));
      if (f >= t.matchEnd) pose = mixPose(product0, product1, seg(f, t.matchEnd, t.productEnd, ease.inOut));
    } else if (f < t.productEnd + 28) pose = mixPose(product1, full, seg(f, t.productEnd, t.productEnd + 28));
    else pose = mixPose(full, pose0, seg(f, t.productEnd + 28, t.loopEnd));
  }

  // film gate weave in the dark phase (memories)
  const darkPhase = 1 - seg(f, t.matchStart + 4, t.matchEnd - 4) + seg(f, t.productEnd + 8, t.loopEnd - 10);
  const weave = leaving ? 0 : darkPhase;
  const wx = (random(`wx${f}`) - 0.5) * 2.2 * weave;
  const wy = (random(`wy${f}`) - 0.5) * 2.2 * weave;

  const vw = W / pose.k;
  const vh = H / pose.k;
  const viewBox = `${pose.cx - vw / 2 - wx / pose.k} ${pose.cy - vh / 2 - wy / pose.k} ${vw} ${vh}`;

  // opacities
  const shirtOp = seg(f, t.matchStart, t.matchStart + 18) * (1 - seg(f, t.productEnd + 20, t.productEnd + 32));
  const artOp = 1 - seg(f, t.matchStart + 12, t.matchStart + 24) + seg(f, t.productEnd + 16, t.productEnd + 28);
  const studio = seg(f, t.matchStart + 4, t.matchEnd - 4) * (1 - seg(f, t.productEnd + 12, t.productEnd + 26));
  const tone = Math.min(1, Math.max(0, studio));
  // the printed slogan + wordmark stay hidden while the caption owns the frame; they arrive with the pull back
  const textOp = 0; // the slogan arrives with the product photo, so the caption never fights it

  // ----- floor plan pieces -----
  const doorOpen = leaving ? interpolate(p, [DOOR_P - 0.1, DOOR_P - 0.015], [0, 1], { ...clamp, easing: ease.out }) : 0;
  const dotVisible = leaving && (f < t.routeEnd + 20 || f >= t.productEnd + 28);
  const exitT = leaving ? seg(f, t.routeEnd, t.routeEnd + 18, ease.in) : 0;
  const dotIn = leaving ? seg(f, t.productEnd + 28, t.productEnd + 38, ease.out) : 1;
  const dotPos: [number, number] =
    f >= t.routeEnd && f < t.productEnd ? [routeAt(1)[0], routeAt(1)[1] + exitT * 220] : dot;
  const dotOp = f >= t.productEnd ? dotIn : 1 - exitT;
  const arrowShow = leaving ? interpolate(p, [ARROW_P - 0.005, ARROW_P + 0.02], [0, 1], clamp) : 0;
  const dashLen = ROUTE_LEN * Math.min(p, ARROW_P);

  // ----- film develop (memories) -----
  const dev = [
    interpolate(f, [0, 22], [0.45, 1], { ...clamp, easing: ease.out }),
    interpolate(f, [30, 68], [0, 1], { ...clamp, easing: ease.out }),
    interpolate(f, [70, 108], [0, 1], { ...clamp, easing: ease.out }),
  ].map((d, i) => {
    const back = seg(f, t.productEnd + 6, t.loopEnd - 6);
    const target = i === 0 ? 0.45 : 0;
    return f > t.productEnd ? lerp(1, target, back) : d;
  });

  const bgDark = leaving ? sonnara.ground.dark : sonnara.ground.darkWarm;

  // captions per design / variant
  const cues: Cue[] = leaving
    ? [
        variant === 'A'
          ? { lines: ['YOU AT EVERY PARTY', 'AFTER 10:30.'], hl: ['10:30.'], from: -30, to: t.routeEnd - 2, instant: true }
          : { lines: ['LEAVING EARLY', 'IS A SKILL.'], hl: ['SKILL.'], from: -30, to: t.routeEnd - 2, instant: true },
        { lines: ['OUT BEFORE THE', 'SECOND GOODBYE.'], hl: ['GOODBYE.'], from: t.routeEnd + 4, to: t.matchStart + 10 },
        { lines: ['YOUR EXIT.', 'YOUR TERMS.'], hl: ['TERMS.'], from: t.matchEnd + 2, to: t.productEnd, dark: true },
        variant === 'A'
          ? { lines: ['YOU AT EVERY PARTY', 'AFTER 10:30.'], hl: ['10:30.'], from: t.loopEnd - 22, to: t.loopEnd + 30 }
          : { lines: ['LEAVING EARLY', 'IS A SKILL.'], hl: ['SKILL.'], from: t.loopEnd - 22, to: t.loopEnd + 30 },
      ]
    : [
        variant === 'A'
          ? { lines: ['NOBODY FILMED', 'YOUR BEST SUMMER.'], hl: ['SUMMER.'], from: -30, to: t.routeEnd - 2, instant: true }
          : { lines: ['CAMERA ROLL FULL.', 'NONE OF THESE MADE IT.'], hl: ['NONE'], from: -30, to: t.routeEnd - 2, instant: true },
        { lines: ['SOME DAYS ONLY EXIST', 'IN YOUR HEAD.'], hl: ['HEAD.'], from: t.routeEnd + 4, to: t.matchStart + 10 },
        { lines: ['WEAR WHAT', 'YOU REMEMBER.'], hl: ['REMEMBER.'], from: t.matchEnd + 2, to: t.productEnd, dark: true },
        variant === 'A'
          ? { lines: ['NOBODY FILMED', 'YOUR BEST SUMMER.'], hl: ['SUMMER.'], from: t.loopEnd - 22, to: t.loopEnd + 30 }
          : { lines: ['CAMERA ROLL FULL.', 'NONE OF THESE MADE IT.'], hl: ['NONE'], from: t.loopEnd - 22, to: t.loopEnd + 30 },
      ];

  // screen position of an art point
  const toScreen = (x: number, y: number) => {
    const r = (pose.rot * Math.PI) / 180;
    const dx = x - pose.cx;
    const dy = y - pose.cy;
    return [W / 2 + (dx * Math.cos(r) - dy * Math.sin(r)) * pose.k, H / 2 + (dx * Math.sin(r) + dy * Math.cos(r)) * pose.k];
  };

  const art = (
    <g opacity={artOp}>
      {leaving ? (
        <>
          <g dangerouslySetInnerHTML={{ __html: floorplan_cream }} mask="url(#doorCut)" />
          <g opacity={textOp} dangerouslySetInnerHTML={{ __html: floorplan_text }} />
          {/* door: original door drawing fades in as it opens; the leaf swings on its hinge */}
          <g clipPath="url(#doorClip)" opacity={doorOpen} dangerouslySetInnerHTML={{ __html: floorplan_cream }} />
          <rect
            x={805}
            y={1043}
            width={14}
            height={134}
            fill={sonnara.ink.cream}
            opacity={1 - doorOpen}
            transform={`rotate(${-90 * (1 - doorOpen)} 812 1049)`}
          />
          {/* the route, dashes revealed behind the dot */}
          <path
            d={ROUTE_D}
            fill="none"
            stroke={sonnara.ink.rust}
            strokeWidth={14.5}
            strokeLinecap="round"
            strokeDasharray="15 24"
            mask="url(#routeMask)"
          />
          <g opacity={arrowShow} transform={`translate(869 1171) scale(${0.6 + 0.4 * arrowShow}) translate(-869 -1171)`}>
            <rect x={864} y={1168} width={11} height={46} fill={sonnara.ink.rust} rx={3} />
            <path d="M846 1206 L892 1206 L869 1243 Z" fill={sonnara.ink.rust} />
          </g>
          {dotVisible && (
            <g opacity={dotOp}>
              <circle cx={dotPos[0]} cy={dotPos[1]} r={40} fill={sonnara.ink.rust} opacity={0.18 + 0.08 * Math.sin(f / 3)} />
              <circle cx={dotPos[0]} cy={dotPos[1]} r={25} fill={sonnara.ink.rust} />
            </g>
          )}
        </>
      ) : (
        <>
          <g dangerouslySetInnerHTML={{ __html: filmstrip_olive + filmstrip_terra + filmstrip_cream }} />
          <g opacity={textOp} dangerouslySetInnerHTML={{ __html: filmstrip_text }} />
          {strip.frames.map((q, i) => {
            const d = dev[i];
            if (d >= 0.999) return null;
            return (
              <g key={i} clipPath={`url(#win${i})`}>
                <rect x={0} y={0} width={vb.w} height={vb.h} fill={sonnara.ground.blank} />
                <g
                  filter={`url(#dev${i})`}
                  opacity={Math.min(1, d * 1.5)}
                  dangerouslySetInnerHTML={{ __html: filmstrip_olive + filmstrip_terra + filmstrip_cream }}
                />
                <rect x={0} y={0} width={vb.w} height={vb.h} fill="url(#leak)" opacity={(1 - d) * 0.75} />
              </g>
            );
          })}
        </>
      )}
    </g>
  );

  const shirtLayer = (
    <g opacity={shirtOp}>
      <ellipse
        cx={shirtCx}
        cy={(947 - oy) / kpx}
        rx={1700}
        ry={170}
        fill={sonnara.ground.textOnStudio}
        opacity={0.35}
        filter="url(#soft)"
      />
      <image
        href={staticFile(`sonnara/${design}_shirt.png`)}
        x={-ox / kpx}
        y={-oy / kpx}
        width={1000 / kpx}
        height={1000 / kpx}
      />
    </g>
  );

  // grid for the floor plan (moves with the camera, so it reads as depth)
  const grid = leaving ? (
    <g opacity={0.9 * (1 - tone)}>
      <rect x={-4000} y={-4000} width={9000} height={9000} fill="url(#gridS)" />
      <rect x={-4000} y={-4000} width={9000} height={9000} fill="url(#gridL)" />
    </g>
  ) : null;

  const shards = variant === 'B' && !leaving;

  return (
    <AbsoluteFill style={{ backgroundColor: bgDark }}>
      <AbsoluteFill
        style={{
          opacity: tone,
          background: `radial-gradient(ellipse 80% 60% at 50% 42%, ${sonnara.ground.studio} 0%, ${sonnara.ground.studio} 45%, ${sonnara.ground.studioEdge} 100%)`,
        }}
      />
      {!leaving && (
        <AbsoluteFill
          style={{
            opacity: (1 - tone) * (0.55 + 0.15 * Math.sin(f / 11)),
            background: `radial-gradient(ellipse 70% 45% at ${30 + 40 * ((f % 120) / 120)}% 30%, rgba(192,100,63,0.22) 0%, rgba(192,100,63,0) 70%)`,
            mixBlendMode: 'screen',
          }}
        />
      )}
      <svg width={W} height={H} viewBox={viewBox} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <pattern id="gridS" width={60} height={60} patternUnits="userSpaceOnUse">
            <path d="M60 0 L0 0 0 60" fill="none" stroke={sonnara.ink.cream} strokeOpacity={0.05} strokeWidth={1.5} />
          </pattern>
          <pattern id="gridL" width={300} height={300} patternUnits="userSpaceOnUse">
            <path d="M300 0 L0 0 0 300" fill="none" stroke={sonnara.ink.cream} strokeOpacity={0.09} strokeWidth={2.5} />
          </pattern>
          <mask id="routeMask" maskUnits="userSpaceOnUse" x={-2000} y={-2000} width={6000} height={6000}>
            <path
              d={ROUTE_D}
              fill="none"
              stroke="#fff"
              strokeWidth={60}
              strokeDasharray={`${dashLen} ${ROUTE_LEN * 2}`}
            />
          </mask>
          <mask id="doorCut" maskUnits="userSpaceOnUse" x={-2000} y={-2000} width={6000} height={6000}>
            <rect x={-2000} y={-2000} width={6000} height={6000} fill="#fff" />
            <path d="M804 1043 L902 1043 L902 1093 L925 1093 L925 1180 L804 1180 Z" fill="#000" />
          </mask>
          <clipPath id="doorClip">
            <path d="M804 1043 L902 1043 L902 1093 L925 1093 L925 1180 L804 1180 Z" />
          </clipPath>
          {strip.frames.map((q, i) => (
            <clipPath id={`win${i}`} key={i}>
              <polygon points={q.map((pt) => pt.join(',')).join(' ')} />
            </clipPath>
          ))}
          {dev.map((d, i) => (
            <filter id={`dev${i}`} key={i} x="-10%" y="-10%" width="120%" height="120%">
              <feGaussianBlur stdDeviation={(1 - d) * 9} />
              <feColorMatrix type="saturate" values={String(Math.max(0, Math.min(1, d * d)))} />
              <feComponentTransfer>
                <feFuncR type="linear" slope={1 + 0.5 * (1 - d)} intercept={0.12 * (1 - d)} />
                <feFuncG type="linear" slope={1 + 0.45 * (1 - d)} intercept={0.1 * (1 - d)} />
                <feFuncB type="linear" slope={1 + 0.3 * (1 - d)} intercept={0.06 * (1 - d)} />
              </feComponentTransfer>
            </filter>
          ))}
          <radialGradient id="leak" cx="30%" cy="25%" r="80%">
            <stop offset="0%" stopColor="#FFF4DE" stopOpacity={0.95} />
            <stop offset="60%" stopColor="#F2C9A0" stopOpacity={0.5} />
            <stop offset="100%" stopColor={sonnara.ink.terra} stopOpacity={0.25} />
          </radialGradient>
          <filter id="soft" x="-50%" y="-200%" width="200%" height="500%">
            <feGaussianBlur stdDeviation={120} />
          </filter>
        </defs>
        {grid}
        <g transform={`rotate(${pose.rot} ${pose.cx} ${pose.cy})`}>
          {shirtLayer}
          {art}
        </g>
      </svg>

      {/* B, floor plan: labels pop beside the dot in the first 3 s */}
      {leaving && variant === 'B' &&
        [
          { text: 'COAT ALREADY ON.', at: 8 },
          { text: 'ONE WAVE. NO SPEECH.', at: 38 },
          { text: 'NOBODY NOTICED.', at: 68 },
        ].map((l) => {
          if (f < l.at || f > l.at + 30) return null;
          const s = spring({ frame: f - l.at, fps, config: sonnara.spring.pop, durationInFrames: 16 });
          const out = seg(f, l.at + 22, l.at + 30, ease.in);
          const [sx, sy] = toScreen(dot[0], dot[1]);
          return (
            <div
              key={l.text}
              style={{
                position: 'absolute',
                left: Math.max(60, Math.min(W - 60, sx)),
                top: sy - 190,
                transform: `translate(-50%, ${(1 - s) * 30 - out * 20}px) scale(${0.8 + 0.2 * s})`,
                opacity: s * (1 - out),
                background: sonnara.ink.rust,
                color: sonnara.ink.cream,
                fontFamily: sonnara.font.label,
                fontSize: 58,
                letterSpacing: 2,
                padding: '16px 30px',
                borderRadius: 16,
                whiteSpace: 'nowrap',
                boxShadow: '0 10px 30px rgba(18,18,17,0.5)',
              }}
            >
              {l.text}
            </div>
          );
        })}

      {shards && <StorageCard />}

      {cues.map((c, i) => (
        <Caption key={i} cue={c} />
      ))}
      <ProductInfo from={t.matchEnd} to={t.productEnd} />
      <Grain seed={f % 7} opacity={0.12 * (1 - tone) + 0.07 * tone} />
      <Vignette strength={0.55 * (1 - tone) + 0.18 * tone} />
      {withAudio && <Audio src={staticFile(`sonnara/aud_${design}_${variant}.wav`)} />}
    </AbsoluteFill>
  );
};

// ---------- B, film strip: storage card that cracks and shatters into the strip ----------
const SHARDS: [number, number][][] = [
  [[0, 0], [42, 0], [36, 48], [0, 62]],
  [[42, 0], [100, 0], [100, 30], [60, 44], [36, 48]],
  [[0, 62], [36, 48], [52, 100], [0, 100]],
  [[36, 48], [60, 44], [72, 100], [52, 100]],
  [[60, 44], [100, 30], [100, 100], [72, 100]],
];
// crack lines radiate from the impact point (percent of the card)
const CRACKS: [number, number, number, number][] = [
  [60, 44, 42, 0],
  [60, 44, 100, 30],
  [60, 44, 36, 48],
  [36, 48, 0, 62],
  [60, 44, 72, 100],
  [36, 48, 52, 100],
  [60, 44, 100, 74],
];
const StorageCard: React.FC = () => {
  let f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { durationInFrames } = useVideoConfig();
  const breakAt = Math.round(1.3 * fps);
  // at the end the shards fly back together (time-reversed shatter) so the last frame matches frame one
  const back = f >= durationInFrames - 26;
  if (back) f = breakAt + (durationInFrames - 1 - f);
  if (f > breakAt + 26) return null;
  const shake = back ? 0 : Math.min(1, f / breakAt) * 9;
  const sx = (random(`sx${f}`) - 0.5) * shake;
  const sy = (random(`sy${f}`) - 0.5) * shake;
  const crack = back ? 0 : interpolate(f, [4, breakAt - 2], [0, 1], { ...clamp, easing: Easing2 });
  const scrim = 1 - seg(f, breakAt, breakAt + 14, sonnara.ease.out);
  const cardW = 960;
  const cardH = 560;
  const card = (
    <div
      style={{
        width: cardW,
        height: cardH,
        borderRadius: 48,
        background: '#1E1C1A',
        border: `3px solid rgba(242,235,221,0.12)`,
        padding: '52px 60px',
        boxSizing: 'border-box',
        color: sonnara.ink.cream,
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      <div style={{ fontFamily: sonnara.font.label, fontSize: 62, letterSpacing: 1 }}>Storage</div>
      <div style={{ fontFamily: sonnara.font.hook, fontSize: 150, lineHeight: 1.05, color: sonnara.ink.rust, marginTop: 4, letterSpacing: 3 }}>
        FULL
      </div>
      <div style={{ marginTop: 18, height: 56, borderRadius: 28, background: 'rgba(242,235,221,0.14)', display: 'flex', overflow: 'hidden' }}>
        <div style={{ width: '64%', background: sonnara.ink.rust }} />
        <div style={{ width: '22%', background: sonnara.ink.gold }} />
        <div style={{ width: '14%', background: sonnara.ink.olive }} />
      </div>
      <div style={{ display: 'flex', gap: 40, marginTop: 24, fontFamily: sonnara.font.label, fontSize: 36, opacity: 0.8 }}>
        <span style={{ color: sonnara.ink.rust }}>● Photos</span>
        <span style={{ color: sonnara.ink.gold }}>● Apps</span>
        <span style={{ color: sonnara.ink.olive }}>● Other</span>
      </div>
      <svg width={cardW} height={cardH} style={{ position: 'absolute', left: 0, top: 0 }}>
        {CRACKS.map(([x1, y1, x2, y2], i) => {
          const u = Math.max(0, Math.min(1, crack * 1.6 - i * 0.12));
          if (u <= 0) return null;
          const X1 = (x1 / 100) * cardW;
          const Y1 = (y1 / 100) * cardH;
          const X2 = X1 + ((x2 / 100) * cardW - X1) * u;
          const Y2 = Y1 + ((y2 / 100) * cardH - Y1) * u;
          return <line key={i} x1={X1} y1={Y1} x2={X2} y2={Y2} stroke={sonnara.ink.cream} strokeWidth={3.5} strokeLinecap="round" opacity={0.85} />;
        })}
      </svg>
    </div>
  );
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: 'rgba(18,18,17,0.72)', opacity: scrim }} />
      {f < breakAt ? (
        <div style={{ position: 'absolute', left: (W - cardW) / 2 + sx, top: 430 + sy }}>{card}</div>
      ) : (
        SHARDS.map((poly, i) => {
          const u = (f - breakAt) / 26;
          const cx = poly.reduce((a, q) => a + q[0], 0) / poly.length - 50;
          const cy = poly.reduce((a, q) => a + q[1], 0) / poly.length - 50;
          const dx = cx * 9 * u + (random(`dx${i}`) - 0.5) * 120 * u;
          const dy = cy * 7 * u + 900 * u * u;
          const r = (random(`r${i}`) - 0.5) * 90 * u;
          return (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: (W - cardW) / 2,
                top: 430,
                clipPath: `polygon(${poly.map((q) => `${q[0]}% ${q[1]}%`).join(',')})`,
                transform: `translate(${dx}px, ${dy}px) rotate(${r}deg)`,
                opacity: 1 - u,
              }}
            >
              {card}
            </div>
          );
        })
      )}
    </AbsoluteFill>
  );
};
const Easing2 = sonnara.ease.inOut;
