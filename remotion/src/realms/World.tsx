import type React from 'react';
import { useId, useMemo } from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { clamp01, fbm, lerp, mix, noise1, rand, rgba } from './lib';
import { noiseSvg, useBaked } from './bake';
import type { Live } from './scene';
import type { Look, Palette, RealmConfig } from './types';

// The painted world: sky, sun, light rays, layered hills with watercolour edges, a road of light whose steps
// light on chosen hits, motes in the light, birds, paper and grain. All drawn in SVG from the realm's palette and
// seed, so a song needs no images. Images, when a realm has them, replace the hills as a slow-moving plate.

type Geo = { W: number; H: number; horizon: number; sunX: number };
export const geometry = (W: number, H: number, look?: Look): Geo => {
  const vertical = H > W;
  // The vertical is staged for its own frame: a lower horizon leaves open sky for the words above the hills.
  const f = (vertical ? look?.vertical : look?.landscape) ?? {};
  return { W, H, horizon: H * (f.horizon ?? (vertical ? 0.66 : 0.64)), sunX: W * (f.sunX ?? (vertical ? 0.5 : 0.6)) };
};

const hillPath = (g: Geo, seed: number, base: number, amp: number, freq: number, over = 0.3, valley = 0) => {
  const x0 = -g.W * over;
  const x1 = g.W * (1 + over);
  const steps = 420;
  const unit = Math.min(g.W, g.H);
  let d = `M ${x0} ${g.H * 1.4}`;
  for (let i = 0; i <= steps; i++) {
    const x = lerp(x0, x1, i / steps);
    // The broad ridge, plus a fine pigment wobble so the edge bleeds like watercolour rather than a vector line.
    const wobble = unit * (0.006 * (fbm((x / unit) * 22, seed + 50) - 0.5) + 0.0025 * (noise1((x / unit) * 90, seed + 60) - 0.5));
    const y = base - amp * fbm((x / g.W) * freq, seed) + valley * Math.exp(-Math.pow((x - g.sunX) / (g.W * 0.16), 2)) + wobble;
    d += ` L ${x.toFixed(1)} ${y.toFixed(1)}`;
  }
  return `${d} L ${x1} ${g.H * 1.4} Z`;
};

type Props = { live: Live; realm: RealmConfig; W: number; H: number; imageAt?: (t: number) => { src: string; k: number }[] };

export const World: React.FC<Props> = ({ live, realm, W, H, imageAt }) => {
  // SVG ids are document-wide: the loop overlay draws a second World, so every id is made unique per instance.
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const g = geometry(W, H, realm.look);
  const p = realm.palette;
  const seed = realm.seed;
  const unit = Math.min(W, H);

  // Five ridgelines from far to near; the nearest opens a valley around the sun's column for the road.
  const hills = useMemo(
    () =>
      [
        { base: 0.02, amp: 0.2, freq: 4.2, depth: 0.15 },
        { base: 0.09, amp: 0.2, freq: 3.0, depth: 0.3 },
        { base: 0.17, amp: 0.2, freq: 2.1, depth: 0.5 },
        { base: 0.25, amp: 0.2, freq: 1.5, depth: 0.75 },
        { base: 0.36, amp: 0.22, freq: 1.0, depth: 1 },
      ].map((l, i, all) => ({
        ...l,
        key: `h${i}`,
        d: hillPath(g, seed + i + 1, g.horizon + unit * l.base, unit * l.amp, l.freq, 0.3, i === all.length - 1 ? unit * 0.22 : 0),
      })),
    [W, H, seed],
  );

  const dawn = live.dawn;
  const sky = skyColors(p, dawn);
  const sunY = sunYAt(g, dawn);
  const sunR = unit * (0.06 + 0.012 * live.low) * (1 + 0.04 * live.acc * live.rays);
  const cam = (depth: number) => {
    const z = 1 + (live.zoom + live.punch - 1) * (0.4 + 0.6 * depth);
    const tx = -live.pan * W * 0.04 * depth;
    // Scale about the sun's column at the horizon, so push-ins travel toward the light.
    return `translate(${tx} 0) translate(${g.sunX} ${g.horizon}) scale(${z}) translate(${-g.sunX} ${-g.horizon})`;
  };
  const satFilter = `saturate(${live.sat.toFixed(3)})`;
  const plates = imageAt ? imageAt(live.t) : [];

  return (
    <AbsoluteFill style={{ filter: satFilter }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: 'absolute' }}>
        <defs>
          <linearGradient id={`${uid}sky`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={sky.top} />
            <stop offset="0.55" stopColor={sky.mid} />
            <stop offset={(g.horizon / H).toFixed(3)} stopColor={sky.low} />
            <stop offset="1" stopColor={sky.low} />
          </linearGradient>
          <radialGradient id={`${uid}sunglow`}>
            <stop offset="0" stopColor={rgba(p.sun, 0.75)} />
            <stop offset="0.25" stopColor={rgba(p.horizon, 0.35)} />
            <stop offset="1" stopColor={rgba(p.horizon, 0)} />
          </radialGradient>
          <radialGradient id={`${uid}mote`}>
            <stop offset="0" stopColor={rgba('#FFF4D6', 1)} />
            <stop offset="0.4" stopColor={rgba(p.accent, 0.5)} />
            <stop offset="1" stopColor={rgba(p.accent, 0)} />
          </radialGradient>
          <linearGradient id={`${uid}haze`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={rgba(p.horizon, 0)} />
            <stop offset="1" stopColor={rgba(mix(p.horizon, p.sun, dawn), 0.55 * (0.4 + 0.6 * dawn))} />
          </linearGradient>
          {hills.map((h) => {
            const c = layerColor(p, h.depth, dawn);
            return (
              <linearGradient key={h.key} id={`${uid}fill-${h.key}`} x1="0" y1="0" x2="0" gradientUnits="userSpaceOnUse" y2={H}>
                {/* Rim light on the ridges, pigment pooling darker toward the foot of each hill. */}
                <stop offset={(g.horizon / H + h.base * (unit / H) - h.amp * (unit / H)).toFixed(3)} stopColor={mix(c, p.horizon, 0.3 * dawn * (1 - h.depth * 0.6))} />
                <stop offset={Math.min(1, g.horizon / H + (h.base + 0.25) * (unit / H)).toFixed(3)} stopColor={mix(c, p.night, 0.5)} />
              </linearGradient>
            );
          })}
          <linearGradient id={`${uid}mist`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={rgba(mistColor(p, dawn), 0)} />
            <stop offset="1" stopColor={rgba(mistColor(p, dawn), 0.42)} />
          </linearGradient>
          <filter id={`${uid}sunsoft`} x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={unit * 0.006} />
          </filter>
          <filter id={`${uid}soft`}>
            <feGaussianBlur stdDeviation={unit * 0.004} />
          </filter>
        </defs>

        <rect width={W} height={H} fill={`url(#${uid}sky)`} />

        {/* Sun, glow and rays */}
        <g transform={cam(0.1)}>
          <circle cx={g.sunX} cy={sunY} r={unit * (0.55 + 0.25 * dawn) * (1 + 0.05 * live.low)} fill={`url(#${uid}sunglow)`} />
          <Rays uid={uid} live={live} cx={g.sunX} cy={sunY} unit={unit} color={p.sun} />
          <circle cx={g.sunX} cy={sunY} r={sunR * 1.25} fill={rgba(p.sun, 0.45)} filter={`url(#${uid}sunsoft)`} />
          <circle cx={g.sunX} cy={sunY} r={sunR} fill={mix(p.sun, '#FFF6E0', 0.35 + 0.3 * dawn)} opacity={0.55 + 0.45 * clamp01(dawn * 2)} filter={`url(#${uid}sunsoft)`} />
        </g>

        <Birds live={live} W={W} H={H} unit={unit} color={mix(p.near, p.night, 0.5)} />

        {/* One watercolour displacement over the whole land, not one per ridge: same bleed, a fraction of the render time. */}
        {plates.length === 0 && (
          <g>
          {hills.map((h, i) => (
            <g key={h.key} transform={cam(h.depth)}>
              <path d={h.d} fill={`url(#${uid}fill-${h.key})`} />
              {/* Darker pigment pooling along the ridge. */}
              <path d={h.d} fill="none" stroke={rgba(mix(layerColor(p, h.depth, dawn), p.night, 0.45), 0.6)} strokeWidth={unit * 0.005} />
              {/* Morning mist settling in the fold below each ridge, thinner toward the viewer. */}
              {i < hills.length - 1 && (
                <rect
                  x={-W}
                  y={g.horizon + unit * (h.base - 0.1)}
                  width={W * 3}
                  height={unit * 0.16}
                  fill={`url(#${uid}mist)`}
                  opacity={(1 - h.depth) * (0.6 + 0.4 * Math.sin(live.t * 0.2 + i))}
                />
              )}
              {i === hills.length - 1 && <Road uid={uid} live={live} g={g} unit={unit} p={p} />}
            </g>
          ))}
          </g>
        )}

        <Motes uid={uid} live={live} W={W} H={H} unit={unit} sunX={g.sunX} sunY={sunY} seed={seed} />
      </svg>

      {plates.map((pl) => (
        <Plate key={pl.src} src={pl.src} k={pl.k} live={live} />
      ))}

      {/* Paper, vignette and grain on top. Vignette darkens toward near-black, never #000. */}
      <Wash seed={seed} W={W} H={H} />
      <Paper seed={seed} W={W} H={H} />
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at ${((g.sunX / W) * 100).toFixed(1)}% ${((g.horizon / H) * 100 - 8).toFixed(1)}%, transparent 38%, rgba(15,14,13,${(0.25 + 0.6 * live.vignette).toFixed(3)}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};

const skyColors = (p: Palette, dawn: number) => {
  const d = clamp01(dawn);
  return {
    top: mix(p.night, mix(p.dusk, p.skyHigh ?? '#5B6FA8', 0.5), d * 0.8),
    mid: mix(p.dusk, mix(p.horizon, p.light ?? '#F6C98E', 0.3), d),
    low: mix(mix(p.horizon, p.dusk, 0.45), mix(p.sun, p.light ?? '#FFF1D2', 0.4), d),
  };
};

// Where the sun sits for a given amount of dawn: below the ridge at night, high in the sky by the chorus.
export const sunYAt = (g: Geo, dawn: number) => {
  const unit = Math.min(g.W, g.H);
  return g.horizon + unit * 0.06 - dawn * (g.horizon - unit * 0.22);
};

// Atmospheric perspective: far ridges take the sky's light, near ones keep their pigment.
const layerColor = (p: Palette, depth: number, dawn: number) => {
  const base = depth < 0.5 ? mix(p.far, p.mid, depth / 0.5) : mix(p.mid, p.near, (depth - 0.5) / 0.5);
  return mix(base, p.horizon, (0.42 * (1 - depth) + 0.04) * clamp01(dawn * 1.2));
};
const mistColor = (p: Palette, dawn: number) => mix(mix(p.dusk, p.far, 0.5), mix(p.horizon, p.light ?? '#FFF1D2', 0.35), clamp01(dawn));

const Rays: React.FC<{ uid: string; live: Live; cx: number; cy: number; unit: number; color: string }> = ({ uid, live, cx, cy, unit, color }) => {
  const n = 14;
  const strength = live.rays * (0.62 + 0.38 * live.acc);
  if (strength < 0.01) return null;
  const rot = live.t * 1.6;
  const len = unit * 1.8;
  return (
    // Soft-edged beams without a blur filter: each beam is three nested wedges, widest faintest.
    <g transform={`rotate(${rot} ${cx} ${cy})`} opacity={0.22 * strength}>
      <defs>
        <radialGradient id={`${uid}ray-fade`} cx={cx} cy={cy} r={len} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={color} stopOpacity={1} />
          <stop offset="0.55" stopColor={color} stopOpacity={0.5} />
          <stop offset="1" stopColor={color} stopOpacity={0} />
        </radialGradient>
      </defs>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + rand(i + 3) * 0.2;
        const w0 = 0.035 + rand(i + 9) * 0.05;
        const o = 0.5 + 0.5 * rand(i + 17);
        return [1.7, 1, 0.45].map((k) => {
          const w = w0 * k;
          const x1 = cx + Math.cos(a - w) * len;
          const y1 = cy + Math.sin(a - w) * len;
          const x2 = cx + Math.cos(a + w) * len;
          const y2 = cy + Math.sin(a + w) * len;
          return <path key={`${i}-${k}`} d={`M ${cx} ${cy} L ${x1} ${y1} L ${x2} ${y2} Z`} fill={`url(#${uid}ray-fade)`} opacity={o * 0.4} />;
        });
      })}
    </g>
  );
};

const Road: React.FC<{ uid: string; live: Live; g: Geo; unit: number; p: Palette }> = ({ uid, live, g, unit, p }) => {
  if (live.path < 0.01) return null;
  const vx = g.sunX;
  const vy = g.horizon + unit * 0.1;
  const steps = 11;
  const at = (u: number) => {
    // u 0 = at the viewer, 1 = where it meets the light; perspective squeezes the far end, and it winds.
    const e = Math.pow(u, 0.5);
    const x = vx + Math.sin(u * Math.PI * 1.7 + 0.5) * unit * 0.1 * Math.pow(1 - e, 0.8) - unit * 0.04 * (1 - e);
    const y = lerp(g.H + unit * 0.05, vy, e);
    return { x, y, w: lerp(unit * 0.34, unit * 0.006, e) };
  };
  const pts = Array.from({ length: 61 }, (_, i) => at(i / 60));
  const left = pts.map((q) => `${(q.x - q.w / 2).toFixed(1)},${q.y.toFixed(1)}`).join(' ');
  const right = pts.map((q) => `${(q.x + q.w / 2).toFixed(1)},${q.y.toFixed(1)}`).reverse().join(' ');
  const centre = pts.map((q, i) => `${i ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`).join(' ');
  const lit =
    live.kind === 'pre' ? Math.min(steps, Math.max(1, live.stepsIn)) : live.kind === 'chorus' || live.kind === 'final' ? steps : Math.round(steps * live.path * 0.4);
  const run = (live.beat.since / 0.6) % 1;
  return (
    <g opacity={live.path}>
      <defs>
        {/* The road catches the sunrise where it meets the hills and sinks into shadow at the viewer's feet. */}
        <linearGradient id={`${uid}road`} x1="0" y1={vy} x2="0" y2={g.H} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={rgba(mix(p.horizon, p.sun, 0.4), 0)} />
          <stop offset="0.08" stopColor={rgba(mix(p.horizon, p.sun, 0.4), 0.75 * (0.4 + 0.6 * live.dawn))} />
          <stop offset="0.6" stopColor={rgba(mix(p.mid, p.horizon, 0.45 * live.dawn), 0.5)} />
          <stop offset="1" stopColor={rgba(mix(p.near, p.night, 0.3), 0.35)} />
        </linearGradient>
      </defs>
      <polygon points={`${left} ${right}`} fill={`url(#${uid}road)`} />
      <path d={centre} fill="none" stroke={rgba(p.sun, 0.18 + 0.2 * live.dawn)} strokeWidth={unit * 0.003} filter={`url(#${uid}soft)`} />
      <g filter={`url(#${uid}soft)`}>
      {Array.from({ length: steps }, (_, i) => {
        const u = (i + 0.5) / steps;
        const q = at(u);
        const on = i < lit ? 1 : 0;
        const pulse = live.kind === 'chorus' || live.kind === 'final' ? Math.exp(-Math.pow((u - run) * 6, 2)) * live.acc : 0;
        const fresh = live.kind === 'pre' && i === lit - 1 ? live.acc : 0;
        const a = on * (0.45 + 0.4 * pulse + 0.5 * fresh);
        if (a <= 0) return null;
        return <ellipse key={i} cx={q.x} cy={q.y} rx={q.w * 0.32 * (1 + 0.4 * fresh)} ry={q.w * 0.08} fill={rgba(p.accent, a)} />;
      })}
      </g>
    </g>
  );
};

const Motes: React.FC<{ uid: string; live: Live; W: number; H: number; unit: number; sunX: number; sunY: number; seed: number }> = ({
  uid,
  live,
  W,
  H,
  unit,
  sunX,
  sunY,
  seed,
}) => {
  const n = 70;
  const amount = live.motes;
  if (amount < 0.02) return null;
  return (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const r0 = rand(i * 3 + seed);
        const r1 = rand(i * 7 + seed + 1);
        const r2 = rand(i * 11 + seed + 2);
        const speed = 0.012 + r2 * 0.03;
        const y = (((r1 - live.t * speed) % 1) + 1) % 1;
        const x = (r0 + Math.sin(live.t * 0.3 + i) * 0.012) % 1;
        const px = x * W;
        const py = y * H;
        const nearSun = Math.exp(-Math.hypot(px - sunX, py - sunY) / (unit * 0.9));
        const size = unit * (0.003 + r2 * 0.007) * (1 + 0.6 * live.acc * (live.kind === 'chorus' || live.kind === 'final' ? 1 : 0));
        const a = Math.min(1, amount) * (0.25 + 0.75 * nearSun) * (0.5 + 0.5 * live.high) * (i < n * Math.min(1, amount) ? 1 : 0);
        if (a < 0.02) return null;
        return <circle key={i} cx={px} cy={py} r={size * 3} fill={`url(#${uid}mote)`} opacity={a} />;
      })}
    </g>
  );
};

const Birds: React.FC<{ live: Live; W: number; H: number; unit: number; color: string }> = ({ live, W, H, unit, color }) => {
  if (live.birds < 0.02) return null;
  return (
    <g opacity={live.birds * 0.8} stroke={color} strokeWidth={unit * 0.0035} fill="none" strokeLinecap="round">
      {Array.from({ length: 5 }, (_, i) => {
        const x = ((rand(i + 40) + live.t * (0.008 + rand(i + 50) * 0.006)) % 1.2) * W - W * 0.1;
        const y = H * (0.18 + rand(i + 60) * 0.2) + Math.sin(live.t * 0.7 + i) * unit * 0.01;
        const s = unit * (0.012 + rand(i + 70) * 0.01);
        const flap = Math.sin(live.t * 7 + i * 2) * 0.6;
        return <path key={i} d={`M ${x - s} ${y - s * flap} Q ${x - s * 0.4} ${y - s * 0.2} ${x} ${y} Q ${x + s * 0.4} ${y - s * 0.2} ${x + s} ${y - s * flap}`} />;
      })}
    </g>
  );
};

// Paper fibre texture: fixed seed, so it doesn't crawl. Multiply keeps it inside the paint.
export const Paper: React.FC<{ seed: number; W: number; H: number }> = ({ seed, W, H }) => {
  const url = useBaked(
    `paper${seed}`,
    noiseSvg(
      W,
      H,
      `<feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="${seed}"/><feColorMatrix type="matrix" values="0 0 0 0 0.93  0 0 0 0 0.9  0 0 0 0 0.84  0 0 0 -1.1 1.15"/>`,
    ),
    W,
    H,
  );
  return url ? <Img src={url} style={{ position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: 0.18 }} /> : null;
};

// Watercolour wash: large, slow blooms of warmer and cooler pigment across the whole picture (fixed, not animated).
export const Wash: React.FC<{ seed: number; W: number; H: number }> = ({ seed, W, H }) => {
  const url = useBaked(
    `washL${seed}`,
    noiseSvg(
      W,
      H,
      `<feTurbulence type="fractalNoise" baseFrequency="${(0.0032 * 1920) / W} ${(0.0045 * 1080) / H}" numOctaves="4" seed="${seed + 21}"/><feColorMatrix type="matrix" values="1.3 0 0 0 -0.12  1.3 0 0 0 -0.12  1.3 0 0 0 -0.12  0 0 0 0 0.75"/>`,
    ),
    W,
    H,
  );
  return url ? <Img src={url} style={{ position: 'absolute', inset: 0, mixBlendMode: 'soft-light', opacity: 0.3 }} /> : null;
};

const Plate: React.FC<{ src: string; k: number; live: Live }> = ({ src, k, live }) => (
  <AbsoluteFill style={{ opacity: k, overflow: 'hidden' }}>
    <Img
      src={staticFile(src)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${(live.zoom + live.punch) * 1.06}) translateX(${(-live.pan * 1.5).toFixed(2)}%)`,
        mixBlendMode: 'normal',
      }}
    />
  </AbsoluteFill>
);
