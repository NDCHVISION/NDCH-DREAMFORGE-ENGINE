import type React from 'react';
import { AbsoluteFill } from 'remotion';
import { clamp01, easeOut } from './lib';
import type { Line, Look, Palette, Word } from './types';
import { theme } from '../theme';

// Sung-lyric captions under the caption law (CAPTIONS.md): bold serif, at most 5 words a cue and 2 lines,
// cream body (#F5F2EB) and gold highlight (#E9C46A) with a dark halo, in the sky above the hills on vertical (realm.json look can move it).
// The whole cue shows faintly so it reads at a glance; each word lights as it is sung; hook words turn gold.
// An echo line in brackets answers from below in italic gold, like the group call-and-response.

export type Cue = { words: Word[]; start: number; end: number; echo: boolean; fade: number };

const MAX = 5;
const splitEven = (words: Word[]) => {
  if (words.length <= MAX) return [words];
  const parts = Math.ceil(words.length / MAX);
  const base = Math.floor(words.length / parts);
  let extra = words.length - base * parts;
  const out: Word[][] = [];
  let i = 0;
  // The longer parts go last ("Not the work / that keeps it turning.").
  for (let k = 0; k < parts; k++) {
    const n = base + (k >= parts - extra ? 1 : 0);
    out.push(words.slice(i, i + n));
    i += n;
  }
  extra = 0;
  return out;
};

export const buildCues = (lines: Line[]): Cue[] => {
  const cues: Cue[] = [];
  for (const line of lines) {
    const echo = line.text.trim().startsWith('(');
    for (const ws of splitEven(line.words)) cues.push({ words: ws, start: ws[0].start - 0.12, end: ws[ws.length - 1].end, echo, fade: 0.25 });
  }
  // Hold each cue at most 1.2 s after its last word, and clear it before the next one fades in,
  // so two cues never sit on top of each other. A tight handover gets a quicker fade-out.
  cues.forEach((c, i) => {
    const next = cues[i + 1];
    const sung = c.end;
    if (!next) return void (c.end = sung + 1.2);
    const nextIn = next.start - 0.15;
    // If the singer runs straight into the next line, the incoming cue wins.
    c.end = Math.min(Math.max(sung, Math.min(sung + 1.2, nextIn - 0.25)), nextIn - 0.08);
    c.fade = Math.max(0.06, Math.min(0.25, nextIn - c.end));
  });
  return cues;
};

const clean = (w: string) => w.toLowerCase().replace(/[^a-z']/g, '');
const show = (w: string) => w.replace(/[()]/g, '');

type Props = { cues: Cue[]; t: number; vertical: boolean; hook: string[]; look?: Look; palette?: Palette; hide?: boolean; bright?: number };

export const Captions: React.FC<Props> = ({ cues, t, vertical, hook, look, palette, hide, bright = 0 }) => {
  // Contrast on a bright sky: a soft dark pool behind each cue, deeper as the sky brightens, and the
  // upcoming (unsung) words lifted from 30% to 62% opacity so they never vanish into the gold.
  const upcoming = 0.3 + 0.32 * bright;
  // captionPool (realm look) sets a floor for the pool, for a plate whose bright patches sit under the words.
  const floor = (vertical ? look?.vertical?.captionPool : look?.landscape?.captionPool) ?? 0;
  const pool = Math.max(floor, 0.2 + 0.22 * bright);
  const body = palette?.type ?? theme.colors.text;
  const gold = palette?.hook ?? theme.colors.gold;
  if (hide) return null;
  const active = cues.filter((c) => t >= c.start - 0.15 && t < c.end + c.fade);
  if (!active.length) return null;
  const size = vertical ? 108 : 88;
  // On the vertical the words sit in the open sky above the hills, clear of the road and the platform UI.
  const cb = (vertical ? look?.vertical?.captionBottom : look?.landscape?.captionBottom) ?? (vertical ? 0.4 : 0.15);
  const bottom = `${(cb * 100).toFixed(1)}%`;
  const upper = look?.captionCase === 'upper';
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: bottom }}>
      {active.map((c) => {
        const inK = easeOut((t - (c.start - 0.15)) / 0.25);
        const outK = clamp01((c.end + c.fade - t) / c.fade);
        const k = Math.min(inK, outK);
        return (
          <div
            key={`${c.start}`}
            style={{
              position: 'absolute',
              bottom: bottom,
              width: vertical ? '88%' : '74%',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: `0 ${(size * 0.26).toFixed(0)}px`,
              fontFamily: theme.fonts.display,
              fontWeight: look?.captionWeight ?? 700,
              textTransform: upper ? 'uppercase' : undefined,
              letterSpacing: upper ? '0.04em' : undefined,
              fontStyle: c.echo ? 'italic' : 'normal',
              fontSize: c.echo ? size * 0.82 : size,
              lineHeight: 1.08,
              opacity: k,
              transform: `translateY(${((1 - inK) * 18 - (1 - outK) * 14 + (c.echo ? size * 0.9 : 0)).toFixed(1)}px)`,
              filter: k < 0.98 ? `blur(${((1 - k) * 6).toFixed(2)}px)` : undefined,
            }}
          >
            <div
              style={{
                position: 'absolute',
                inset: `${(-size * 0.32).toFixed(0)}px ${(-size * 0.55).toFixed(0)}px`,
                zIndex: -1,
                borderRadius: '50%',
                background: `radial-gradient(closest-side, rgba(15,14,13,${pool.toFixed(3)}), rgba(15,14,13,${(pool * 0.55).toFixed(3)}) 60%, rgba(15,14,13,0) 100%)`,
                filter: 'blur(14px)',
              }}
            />
            {c.words.map((w, i) => {
              const sung = t >= w.start - 0.04;
              const now = t >= w.start - 0.04 && t < w.end + 0.08;
              const pop = easeOut((t - (w.start - 0.04)) / 0.18);
              const isHook = hook.includes(clean(w.w));
              const color = c.echo ? gold : sung && isHook ? gold : body;
              return (
                <span
                  key={i}
                  style={{
                    color,
                    opacity: sung ? 0.45 + 0.55 * pop : upcoming,
                    transform: `translateY(${sung ? (1 - pop) * 10 : 6}px) scale(${now ? 1.035 : 1})`,
                    display: 'inline-block',
                    textShadow: [
                      '0 0 2px rgba(15,14,13,0.95)',
                      '0 0 8px rgba(15,14,13,0.75)',
                      '0 3px 0 rgba(28,27,26,0.75)',
                      '0 2px 7px rgba(0,0,0,0.42)',
                      now && isHook ? `0 0 28px ${theme.colors.glow}, 0 0 14px rgba(233,196,106,0.45)` : '',
                    ]
                      .filter(Boolean)
                      .join(', '),
                  }}
                >
                  {show(w.w)}
                </span>
              );
            })}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
