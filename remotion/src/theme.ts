import { Easing } from 'remotion';

// NDCH theme for every Remotion composition. Colours follow lib/caption-law.ts (cream body, gold highlight)
// and the never-full-black rule in TRANSITIONS.md. Never inline a colour or easing in a component.
export const theme = {
  colors: {
    bg: '#0F0E0D', // near-black ground, never #000
    bgAlt: '#1C1B1A', // the caption law's contact-shadow tone
    text: '#F5F2EB', // cream, 4.5:1+ on bg
    gold: '#E9C46A', // highlight, 3:1+ on bg
    goldDeep: '#BC9833',
    glow: 'rgba(233, 196, 106, 0.18)',
    shade: 'rgba(15, 14, 13, 0.6)',
  },
  fonts: {
    display: 'Cormorant Garamond',
  },
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1),
    inOut: Easing.bezier(0.83, 0, 0.17, 1),
    in: Easing.bezier(0.7, 0, 0.84, 0),
  },
  spring: {
    snappy: { damping: 14, stiffness: 160, mass: 0.6 },
    smooth: { damping: 20, stiffness: 90, mass: 1 },
  },
  // Seconds, converted with fps in components.
  time: {
    stagger: 0.13,
    titleIn: 0.35,
    fadeOut: 0.5,
  },
} as const;
