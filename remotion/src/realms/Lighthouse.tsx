import type React from 'react';
import { useId, useMemo } from 'react';
import { AbsoluteFill } from 'remotion';
import { clamp01, fbm, lerp, mix, noise1, rand, rgba } from './lib';
import type { Live } from './scene';
import type { Look, RealmConfig } from './types';
import { Paper, Wash } from './World';

// The lighthouse world (realm.json "world": "lighthouse"): a stone tower on a headland at night, the sea moving
// and the tower still. The scene state is read for this world as:
//   dawn  the lamp (0 dark .. 1 full)      rays   the rotating beam (above 0.9 the beam opens wide)
//   path  the lamp's reflection on the sea  motes  spray on the rocks, lifted on downbeats
//   birds how many stars show               zoom   push-in toward the lamp room (the bridge)
// Everything is drawn in SVG from the realm's palette and seed, like the dawn world.

export type LighthouseGeo = { W: number; H: number; unit: number; horizon: number; towerX: number; headTop: number; lampX: number; lampY: number };

export const lighthouseGeometry = (W: number, H: number, look?: Look): LighthouseGeo => {
  const vertical = H > W;
  const f = (vertical ? look?.vertical : look?.landscape) ?? {};
  const unit = Math.min(W, H);
  const horizon = H * (f.horizon ?? (vertical ? 0.6 : 0.66));
  const towerX = W * (f.sunX ?? (vertical ? 0.66 : 0.72));
  const headTop = horizon - unit * (vertical ? 0.11 : 0.075);
  const lampY = headTop - unit * TOWER.shaft - unit * TOWER.gallery - unit * TOWER.room * 0.5;
  return { W, H, unit, horizon, towerX, headTop, lampX: towerX, lampY };
};

// Tower proportions in units of the frame's short side.
const TOWER = { shaft: 0.3, base: 0.05, top: 0.034, gallery: 0.012, room: 0.052, cap: 0.04 };

type Props = { live: Live; realm: RealmConfig; W: number; H: number };

export const Lighthouse: React.FC<Props> = ({ live, realm, W, H }) => {
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const g = lighthouseGeometry(W, H, realm.look);
  const p = realm.palette;
  const seed = realm.seed;
  const { unit } = g;
  const lamp = clamp01(live.dawn);
  const gold = p.accent;
  const warm = mix(p.sun, p.light ?? '#FFF1D2', 0.4);

  const rock = useMemo(() => headlandPath(g, seed), [W, H, seed]);
  const stars = useMemo(
    () =>
      Array.from({ length: 110 }, (_, i) => ({
        x: rand(i * 3 + seed) * W,
        y: Math.pow(rand(i * 5 + seed + 1), 1.4) * g.horizon * 0.92,
        r: unit * (0.0012 + 0.0022 * Math.pow(rand(i * 7 + seed + 2), 3)),
        tw: rand(i * 11 + seed + 3) * 6.28,
      })),
    [W, H, seed],
  );

  // Camera: scale about the lamp, so the bridge's push-in travels into the lamp room; far layers move less.
  const cam = (depth: number) => {
    const z = 1 + (live.zoom + live.punch - 1) * (0.25 + 0.75 * depth);
    const tx = -live.pan * W * 0.03 * depth;
    return `translate(${tx} 0) translate(${g.lampX} ${g.lampY}) scale(${z}) translate(${-g.lampX} ${-g.lampY})`;
  };

  // The beam turns once every two bars (eight beats): slow, the way the song moves.
  const bpm = realm.bpm ?? 68;
  const period = (8 * 60) / bpm;
  const phase = (live.t / period) * Math.PI * 2;
  const beamOn = live.rays;
  const wide = clamp01((live.rays - 0.9) / 0.1);
  const beams = [0, Math.PI].map((o) => {
    const a = phase + o;
    return { c: Math.cos(a), s: Math.sin(a) };
  });
  // When a beam swings toward the viewer the lamp flares.
  const glare = beamOn * Math.max(...beams.map((b) => Math.pow(Math.max(0, b.s), 10)));

  const seaTop = mix(p.dusk, p.night, 0.15);
  const skyTop = p.night;
  const skyLow = mix(p.dusk, mix(p.dusk, gold, 0.25), 0.25 * lamp);

  return (
    <AbsoluteFill style={{ filter: `saturate(${live.sat.toFixed(3)})` }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: 'absolute' }}>
        <defs>
          <linearGradient id={`${uid}sky`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={skyTop} />
            <stop offset={((g.horizon / H) * 0.6).toFixed(3)} stopColor={mix(skyTop, p.dusk, 0.55)} />
            <stop offset={(g.horizon / H).toFixed(3)} stopColor={skyLow} />
            <stop offset="1" stopColor={skyLow} />
          </linearGradient>
          <linearGradient id={`${uid}sea`} x1="0" y1={g.horizon} x2="0" y2={H} gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor={mix(seaTop, p.dusk, 0.6)} />
            <stop offset="0.35" stopColor={seaTop} />
            <stop offset="1" stopColor={mix(p.night, '#000000', 0.25)} />
          </linearGradient>
          <radialGradient id={`${uid}glow`}>
            <stop offset="0" stopColor={rgba(warm, 0.9)} />
            <stop offset="0.18" stopColor={rgba(gold, 0.45)} />
            <stop offset="1" stopColor={rgba(gold, 0)} />
          </radialGradient>
          <radialGradient id={`${uid}cloud`}>
            <stop offset="0" stopColor={rgba(mix(p.dusk, p.far, 0.5), 0.55)} />
            <stop offset="1" stopColor={rgba(mix(p.dusk, p.far, 0.5), 0)} />
          </radialGradient>
          <linearGradient id={`${uid}stone`} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor={mix(p.near, p.night, 0.4)} />
            <stop offset="0.55" stopColor={mix(p.mid, p.dusk, 0.3)} />
            <stop offset="0.8" stopColor={mix(p.mid, gold, 0.08 + 0.12 * lamp)} />
            <stop offset="1" stopColor={mix(p.near, p.night, 0.2)} />
          </linearGradient>
          <linearGradient id={`${uid}rock`} x1="0" y1={g.headTop - unit * 0.05} x2="0" y2={g.horizon + unit * 0.05} gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor={mix(p.near, gold, 0.05 + 0.1 * lamp)} />
            <stop offset="1" stopColor={p.ground} />
          </linearGradient>
          <filter id={`${uid}soft`} x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={unit * 0.006} />
          </filter>
        </defs>

        <rect width={W} height={H} fill={`url(#${uid}sky)`} />

        {/* Stars and slow clouds, far back. */}
        <g transform={cam(0.1)}>
          <g opacity={live.birds}>
            {stars.map((s, i) => {
              const tw = 0.55 + 0.45 * Math.sin(live.t * 0.9 + s.tw);
              // The beam's haze washes the stars near it out a little.
              return <circle key={i} cx={s.x} cy={s.y} r={s.r} fill={p.light ?? '#F5F2EB'} opacity={0.75 * tw * (1 - 0.5 * glare)} />;
            })}
          </g>
          {Array.from({ length: 6 }, (_, i) => {
            const y = g.horizon * (0.18 + 0.55 * rand(i + seed * 3));
            const w = unit * (0.5 + 0.6 * rand(i + seed * 5));
            const x = ((rand(i + seed * 7) + live.t * (0.0016 + 0.0012 * rand(i + 9))) % 1.6) * W * 1.1 - W * 0.4;
            return <ellipse key={i} cx={x} cy={y} rx={w} ry={w * 0.09} fill={`url(#${uid}cloud)`} opacity={0.5 + 0.3 * beamOn} />;
          })}
        </g>

        {/* Sea: rows of slow waves in perspective, the lamp's reflection broken across them. */}
        <g transform={cam(0.45)}>
          <rect x={-W} y={g.horizon} width={W * 3} height={H * 2} fill={`url(#${uid}sea)`} />
          <Waves g={g} t={live.t} seed={seed} color={mix(p.dusk, p.light ?? '#F5F2EB', 0.22)} />
          <Reflection g={g} t={live.t} k={lamp * live.path} glare={glare} color={gold} warm={warm} seed={seed} />
        </g>

        {/* The beams, behind the tower, swept through the sea air. */}
        <g transform={cam(1)}>
          {beamOn > 0.01 &&
            beams.map((b, i) => <Beam key={i} uid={`${uid}b${i}`} g={g} c={b.c} s={b.s} k={beamOn * lamp} wide={wide} color={warm} />)}
        </g>

        {/* Headland and tower: the still centre. */}
        <g transform={cam(1)}>
          <path d={rock} fill={`url(#${uid}rock)`} />
          <path d={rock} fill="none" stroke={rgba(mix(gold, p.near, 0.5), 0.25 + 0.25 * lamp)} strokeWidth={unit * 0.002} />
          <Spray g={g} t={live.t} amount={live.motes * (0.35 + 0.65 * live.acc)} color={mix(p.light ?? '#F5F2EB', gold, 0.2)} seed={seed} />
          <Tower uid={uid} g={g} lamp={lamp} p={p} warm={warm} />
          {/* Lamp glow, flaring as a beam turns toward the viewer. */}
          <circle cx={g.lampX} cy={g.lampY} r={unit * (0.1 + 0.25 * lamp + 0.35 * glare)} fill={`url(#${uid}glow)`} opacity={lamp * (0.55 + 0.45 * glare)} />
          <circle cx={g.lampX} cy={g.lampY} r={unit * 0.012 * (1 + 1.5 * glare)} fill={warm} opacity={lamp} filter={`url(#${uid}soft)`} />
        </g>
      </svg>

      <Wash seed={seed} W={W} H={H} />
      <Paper seed={seed} W={W} H={H} />
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at ${((g.lampX / W) * 100).toFixed(1)}% ${((g.lampY / H) * 100 + 10).toFixed(1)}%, transparent 35%, rgba(12,11,14,${(0.3 + 0.6 * live.vignette).toFixed(3)}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};

// The headland: a rock that rises out of the sea on the left, carries the tower on a flat seat and slopes back down
// to the water on the right. Its foot sits on the horizon, so the open sea stays in front of it.
const headlandPath = (g: LighthouseGeo, seed: number) => {
  const { unit, horizon, towerX, headTop } = g;
  const x0 = towerX - unit * 0.42;
  const x1 = towerX + unit * 0.55;
  const foot = horizon + unit * 0.035;
  const steps = 220;
  let d = `M ${x0} ${foot}`;
  for (let i = 0; i <= steps; i++) {
    const x = lerp(x0, x1, i / steps);
    const u = x < towerX ? (x - x0) / (towerX - x0) : (x1 - x) / (x1 - towerX); // 0 at the water, 1 under the tower
    const rise = Math.pow(Math.sin((Math.PI / 2) * clamp01(u)), x < towerX ? 0.6 : 0.45);
    const crag = unit * (0.028 * (fbm((x / unit) * 6, seed + 3) - 0.5) + 0.008 * (noise1((x / unit) * 40, seed + 4) - 0.5));
    // A flat seat for the tower.
    const flat = Math.exp(-Math.pow((x - towerX) / (unit * 0.07), 2));
    const y = lerp(foot, headTop, rise) + crag * (1 - flat) * Math.min(1, u * 3);
    d += ` L ${x.toFixed(1)} ${Math.min(foot, y).toFixed(1)}`;
  }
  return `${d} L ${x1} ${foot} Z`;
};

const Tower: React.FC<{ uid: string; g: LighthouseGeo; lamp: number; p: RealmConfig['palette']; warm: string }> = ({ uid, g, lamp, p, warm }) => {
  const { unit, towerX: x, headTop } = g;
  const b = unit * TOWER.base;
  const tp = unit * TOWER.top;
  const top = headTop - unit * TOWER.shaft;
  const gal = top - unit * TOWER.gallery;
  const roomTop = gal - unit * TOWER.room;
  const rw = tp * 0.8;
  const stoneLine = rgba(mix(p.night, '#000000', 0.3), 0.5);
  return (
    <g>
      {/* Shaft with two faint courses of stone. */}
      <path d={`M ${x - b} ${headTop + unit * 0.01} L ${x - tp} ${top} L ${x + tp} ${top} L ${x + b} ${headTop + unit * 0.01} Z`} fill={`url(#${uid}stone)`} />
      {[0.33, 0.66].map((k) => {
        const y = lerp(headTop, top, k);
        const hw = lerp(b, tp, k);
        return <line key={k} x1={x - hw} y1={y} x2={x + hw} y2={y} stroke={stoneLine} strokeWidth={unit * 0.004} />;
      })}
      {/* A lit window halfway up, and the door. */}
      <rect x={x - unit * 0.005} y={lerp(headTop, top, 0.5) - unit * 0.012} width={unit * 0.01} height={unit * 0.018} rx={unit * 0.004} fill={mix(p.night, warm, 0.25 + 0.5 * lamp)} />
      <path d={`M ${x - unit * 0.011} ${headTop + unit * 0.01} L ${x - unit * 0.011} ${headTop - unit * 0.016} Q ${x} ${headTop - unit * 0.026} ${x + unit * 0.011} ${headTop - unit * 0.016} L ${x + unit * 0.011} ${headTop + unit * 0.01} Z`} fill={mix(p.night, '#000000', 0.4)} />
      {/* Gallery and railing. */}
      <rect x={x - tp * 1.45} y={top - unit * 0.004} width={tp * 2.9} height={unit * 0.008} fill={mix(p.near, p.night, 0.2)} />
      <g stroke={rgba(mix(p.near, warm, 0.25 * lamp), 0.9)} strokeWidth={unit * 0.0022}>
        <line x1={x - tp * 1.4} y1={gal} x2={x + tp * 1.4} y2={gal} />
        {Array.from({ length: 9 }, (_, i) => {
          const xx = x - tp * 1.4 + (tp * 2.8 * i) / 8;
          return <line key={i} x1={xx} y1={gal} x2={xx} y2={top - unit * 0.004} />;
        })}
      </g>
      {/* Lamp room: glazing lit from within, astragals across it. */}
      <rect x={x - rw} y={roomTop} width={rw * 2} height={gal - roomTop} fill={mix(mix(p.night, p.dusk, 0.4), warm, 0.15 + 0.85 * lamp)} />
      <g stroke={rgba(mix(p.night, '#000000', 0.2), 0.85)} strokeWidth={unit * 0.0028}>
        {[-0.5, 0, 0.5].map((k) => (
          <line key={k} x1={x + rw * k} y1={roomTop} x2={x + rw * k} y2={gal} />
        ))}
        <line x1={x - rw} y1={(roomTop + gal) / 2} x2={x + rw} y2={(roomTop + gal) / 2} />
      </g>
      {/* Cap and finial. */}
      <path d={`M ${x - rw * 1.25} ${roomTop} Q ${x} ${roomTop - unit * TOWER.cap * 1.3} ${x + rw * 1.25} ${roomTop} Z`} fill={mix(p.near, p.night, 0.3)} />
      <line x1={x} y1={roomTop - unit * TOWER.cap * 0.62} x2={x} y2={roomTop - unit * TOWER.cap * 1.05} stroke={mix(p.near, warm, 0.3)} strokeWidth={unit * 0.003} />
    </g>
  );
};

// A beam is a long soft wedge from the lamp. c is how far it points left/right; s > 0 means toward the viewer,
// where it shortens and brightens; s < 0, away, where it dims.
const Beam: React.FC<{ uid: string; g: LighthouseGeo; c: number; s: number; k: number; wide: number; color: string }> = ({ uid, g, c, s, k, wide, color }) => {
  const len = g.W * 1.2 * Math.abs(c) + g.unit * 0.05;
  const ex = g.lampX + Math.sign(c || 1) * len;
  const ey = g.lampY + g.unit * 0.03 * Math.abs(c);
  const spread = g.unit * (0.05 + 0.08 * wide) * (1 + 0.8 * Math.max(0, s)) * (0.5 + 0.5 * Math.abs(c));
  const a = k * (0.32 + 0.25 * wide) * (s > 0 ? 1 : 0.55) * (0.3 + 0.7 * Math.abs(c));
  if (a < 0.01) return null;
  return (
    <g opacity={a}>
      <defs>
        <linearGradient id={`${uid}fade`} x1={g.lampX} y1={g.lampY} x2={ex} y2={ey} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={color} stopOpacity={0.9} />
          <stop offset="0.5" stopColor={color} stopOpacity={0.35} />
          <stop offset="1" stopColor={color} stopOpacity={0} />
        </linearGradient>
      </defs>
      {[1.8, 1, 0.45].map((m) => (
        <path
          key={m}
          d={`M ${g.lampX} ${g.lampY - g.unit * 0.006} L ${ex} ${ey - spread * m} L ${ex} ${ey + spread * m} L ${g.lampX} ${g.lampY + g.unit * 0.006} Z`}
          fill={`url(#${uid}fade)`}
          opacity={0.38}
        />
      ))}
    </g>
  );
};

const Waves: React.FC<{ g: LighthouseGeo; t: number; seed: number; color: string }> = ({ g, t, seed, color }) => {
  const rows = 26;
  return (
    <g fill="none" stroke={color} strokeLinecap="round">
      {Array.from({ length: rows }, (_, r) => {
        const u = (r + 1) / rows;
        const y0 = g.horizon + (g.H - g.horizon) * Math.pow(u, 1.7);
        const amp = g.unit * (0.002 + 0.012 * u);
        const freq = 1 / (g.unit * (0.05 + 0.3 * u));
        const speed = 0.25 + 0.2 * rand(r + seed);
        let d = '';
        const n = 60;
        for (let i = 0; i <= n; i++) {
          const x = -g.W * 0.2 + (g.W * 1.4 * i) / n;
          const y = y0 + amp * Math.sin(x * freq * 6.28 + t * speed + r * 1.7) + amp * 0.6 * (fbm(x * freq + t * 0.05, seed + r) - 0.5);
          d += `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)} `;
        }
        return <path key={r} d={d} strokeWidth={g.unit * (0.0012 + 0.0035 * u)} opacity={0.08 + 0.22 * (1 - u * 0.5)} strokeDasharray={`${g.unit * (0.03 + 0.2 * u)} ${g.unit * (0.02 + 0.12 * u)}`} strokeDashoffset={-t * g.unit * 0.01 * (0.5 + u)} />;
      })}
    </g>
  );
};

// The lamp's column on the water: short broken strokes that widen toward the viewer and shimmer.
const Reflection: React.FC<{ g: LighthouseGeo; t: number; k: number; glare: number; color: string; warm: string; seed: number }> = ({ g, t, k, glare, color, warm, seed }) => {
  if (k < 0.01) return null;
  const n = 60;
  return (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const u = Math.pow((i + 0.5) / n, 1.5);
        const y = g.horizon + (g.H - g.horizon) * u;
        const w = g.unit * (0.008 + 0.16 * u) * (0.5 + noise1(i * 0.7 + t * 0.9, seed + 31));
        const dx = g.unit * 0.05 * u * (noise1(i * 0.3 + t * 0.4, seed + 37) - 0.5);
        const flick = 0.4 + 0.6 * noise1(i * 1.3 + t * 2.2, seed + 41);
        // Some strokes drop out as the swell passes, so the column breaks up instead of reading as a ladder.
        const gap = noise1(i * 0.9 - t * 0.7, seed + 43);
        const a = k * flick * (0.55 - 0.3 * u) * (1 + 0.6 * glare) * clamp01((gap - 0.3) * 2.5);
        if (a < 0.01) return null;
        const jy = g.unit * 0.012 * u * (rand(i + seed * 3) - 0.5);
        return <rect key={i} x={g.lampX + dx - w / 2} y={y + jy} width={w} height={g.unit * (0.0015 + 0.005 * u) * (0.6 + 0.8 * rand(i * 3 + seed))} rx={g.unit * 0.002} fill={i % 3 ? color : warm} opacity={a} />;
      })}
    </g>
  );
};

// Spray where the sea meets the rocks on the left, thrown up on the hits.
const Spray: React.FC<{ g: LighthouseGeo; t: number; amount: number; color: string; seed: number }> = ({ g, t, amount, color, seed }) => {
  if (amount < 0.03) return null;
  const x0 = g.towerX - g.unit * 0.42;
  return (
    <g>
      {Array.from({ length: 36 }, (_, i) => {
        const r0 = rand(i * 13 + seed);
        const life = (t * (0.18 + 0.1 * rand(i + 3)) + r0) % 1;
        const x = x0 + g.unit * (-0.02 + 0.12 * rand(i * 5 + seed)) + g.unit * 0.03 * life;
        const y = g.horizon + g.unit * 0.03 - g.unit * 0.08 * Math.sin(Math.PI * life) * (0.4 + rand(i * 7));
        const a = Math.min(1, amount) * Math.sin(Math.PI * life) * 0.5;
        return <circle key={i} cx={x} cy={y} r={g.unit * (0.002 + 0.004 * rand(i * 3))} fill={color} opacity={a} />;
      })}
    </g>
  );
};
