import type React from 'react';
import { AbsoluteFill, Img } from 'remotion';
import { FlatMark, logoSrc } from './LogoMark';
import { clamp01, easeOut } from './lib';
import type { RealmConfig } from './types';
import { theme } from '../theme';

// The hook: the song's title is already moving on frame one and readable inside 2 s.
// Full video: big centred title over the dawn, lifting away into the light before the first verse.
// Short: a small series line at the top that stays, so the first caption carries the hook.

type Props = {
  realm: RealmConfig;
  local: number;
  vertical: boolean;
  mode: 'hero' | 'tag' | 'corner'; // corner: the reels' small series tag, top-left where the vertical mark sits
  exitAt: number;
  songT?: number; // song seconds, for the flat mark's gold-to-cream change in the tag
};

export const TitleCard: React.FC<Props> = ({
  realm,
  local,
  vertical,
  mode,
  exitAt,
  songT = 0,
}) => {
  if (mode === 'corner') {
    return (
      <AbsoluteFill>
        <div style={{ position: 'absolute', top: vertical ? 180 : 34, left: vertical ? 44 : 42, display: 'flex', alignItems: 'center', gap: 12 }}>
          <FlatMark realm={realm} t={songT} height={vertical ? 46 : 38} opacity={1} />
          <div
            style={{
              fontFamily: theme.fonts.display,
              fontWeight: 700,
              fontSize: vertical ? 24 : 20,
              letterSpacing: '0.22em',
              color: realm.palette.type ?? theme.colors.text,
              opacity: 0.85,
              textShadow: '0 0 6px rgba(15,14,13,0.9)',
            }}
          >
            {`${realm.series} · ${realm.number}`}
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (mode === 'tag') {
    return (
      <AbsoluteFill
        style={{ alignItems: 'center', paddingTop: vertical ? '15%' : '5%' }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: vertical ? 18 : 14,
          }}
        >
          <FlatMark realm={realm} t={songT} height={vertical ? 62 : 48} opacity={0.9 / 0.8} />
          <div
            style={{
              fontFamily: theme.fonts.display,
              fontWeight: 700,
              fontSize: vertical ? 32 : 26,
              letterSpacing: '0.26em',
              color: realm.palette.hook ?? theme.colors.gold,
              opacity: 0.9,
              textShadow: '0 0 6px rgba(15,14,13,0.9)',
            }}
          >
            {`${realm.series} · ${realm.number} · ${realm.realm}`}
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  // Starts 0.5 s "into" its entrance so frame one already shows the first word moving.
  const t = local + 0.5;
  const exit = clamp01((local - exitAt) / 1.1);
  if (exit >= 1) return null;
  const words = realm.title.split(' ');
  const big = vertical ? 150 : 150;
  const kickerK = easeOut(t / 0.6);
  const ruleK = easeOut((t - 0.9) / 0.8);
  const logo = logoSrc(realm);
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'center',
        alignItems: 'center',
        fontFamily: theme.fonts.display,
        transform: `translateY(${(-exit * 60).toFixed(1)}px) scale(${(1 + 0.006 * Math.sin(local * 1.4) + exit * 0.05).toFixed(4)})`,
        opacity: 1 - exit,
        filter: exit > 0 ? `blur(${(exit * 10).toFixed(2)}px)` : undefined,
        paddingBottom: vertical ? '22%' : '8%',
      }}
    >
      {realm.titleScrim ? (
        // A busy picture plate (cut paper, glass, light beams) needs a soft pool behind the title so the small
        // protocol lines stay readable; it is the realm's night colour, never black, and leaves with the title.
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `radial-gradient(ellipse ${vertical ? '95% 42%' : '62% 62%'} at 50% ${vertical ? '39%' : '46%'}, ${hexA(realm.palette.night, realm.titleScrim)} 0%, ${hexA(realm.palette.night, realm.titleScrim * 0.8)} 55%, ${hexA(realm.palette.night, 0)} 100%)`,
            opacity: kickerK,
          }}
        />
      ) : null}
      {logo && (
        <Img
          src={logo}
          style={{
            height: vertical ? 132 : 104,
            width: 'auto',
            marginBottom: 22,
            opacity: 0.92 * kickerK,
            transform: `translateY(${((1 - kickerK) * 16).toFixed(1)}px)`,
            filter: 'drop-shadow(0 0 10px rgba(15,14,13,0.75))',
          }}
        />
      )}
      <div
        style={{
          color: realm.palette.hook ?? theme.colors.gold,
          fontWeight: 700,
          fontSize: vertical ? 42 : 34,
          letterSpacing: '0.42em',
          opacity: kickerK,
          transform: `translateY(${((1 - kickerK) * 16).toFixed(1)}px)`,
          marginBottom: 26,
          textShadow: '0 0 8px rgba(15,14,13,0.8)',
        }}
      >
        {`${realm.series} · ${realm.number}`}
      </div>
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: `0 ${Math.round(big * 0.3)}px`,
          maxWidth: vertical ? 950 : 1600,
        }}
      >
        {words.map((w, i) => {
          const k = easeOut((t - 0.08 - i * 0.18) / 0.55);
          return (
            <span
              key={i}
              style={{
                color: theme.colors.text,
                fontWeight: 700,
                fontSize: big,
                lineHeight: 1,
                letterSpacing: '0.04em',
                opacity: k,
                transform: `translateY(${((1 - k) * 34).toFixed(1)}px)`,
                filter:
                  k < 0.99 ? `blur(${((1 - k) * 8).toFixed(2)}px)` : undefined,
                textShadow:
                  '0 0 3px rgba(15,14,13,0.9), 0 0 24px rgba(15,14,13,0.55), 0 4px 0 rgba(28,27,26,0.6)',
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
      <div
        style={{
          marginTop: 30,
          height: 3,
          width: (vertical ? 380 : 520) * ruleK,
          background: `linear-gradient(90deg, transparent, ${theme.colors.gold}, transparent)`,
        }}
      />
      <div
        style={{
          marginTop: 22,
          color: theme.colors.text,
          fontSize: vertical ? 40 : 34,
          letterSpacing: '0.6em',
          opacity: 0.85 * ruleK,
          textShadow: '0 0 6px rgba(15,14,13,0.9)',
        }}
      >
        {realm.realm}
      </div>
      {realm.subtitle?.split('\n').map((line, i) => (
        <div
          key={i}
          style={{
            marginTop: i ? (vertical ? 8 : 6) : vertical ? 30 : 24,
            color: realm.palette.hook ?? theme.colors.gold,
            fontWeight: 700,
            fontSize: vertical ? 30 : 26,
            letterSpacing: '0.12em',
            opacity: 0.92 * ruleK,
            textShadow: '0 0 8px rgba(15,14,13,0.8)',
            whiteSpace: 'nowrap',
          }}
        >
          {line}
        </div>
      ))}
    </AbsoluteFill>
  );
};

const hexA = (hex: string, a: number) => {
  const n = parseInt(hex.replace('#', ''), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${Math.max(0, Math.min(1, a)).toFixed(3)})`;
};
