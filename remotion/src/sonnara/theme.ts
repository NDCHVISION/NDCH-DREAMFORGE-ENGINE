import { loadFont } from '@remotion/fonts';
import { Easing, staticFile } from 'remotion';

// SONNARA '91 theme. Inks match the printed shirts (docs/apparel/print/tools/compose.py). Ground is near-black,
// never #000. Never inline a colour or easing in a component.
export const sonnara = {
  ink: {
    cream: '#F2EBDD',
    gold: '#C6A94F',
    rust: '#B5562E',
    olive: '#7A7D5A',
    terra: '#C0643F',
  },
  ground: {
    dark: '#121211',
    darkWarm: '#17130F',
    studio: '#ECE3D3',
    studioEdge: '#D9CDB8',
    textOnStudio: '#1A1918',
    blank: '#E4DACA',
  },
  font: { hook: 'Anton', label: 'Archivo Black' },
  caption: { size: 108, lineHeight: 1.02, centerY: 1920 * 0.72 },
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1),
    inOut: Easing.bezier(0.65, 0, 0.35, 1),
    in: Easing.bezier(0.7, 0, 0.84, 0),
    glide: Easing.bezier(0.3, 0.25, 0.6, 0.92),
  },
  spring: {
    pop: { damping: 13, stiffness: 190, mass: 0.6 },
    smooth: { damping: 20, stiffness: 90, mass: 1 },
  },
} as const;

export const sonnaraFontsReady = Promise.all([
  loadFont({ family: 'Anton', url: staticFile('fonts/Anton-Regular.ttf'), weight: '400' }),
  loadFont({ family: 'Archivo Black', url: staticFile('fonts/ArchivoBlack-Regular.ttf'), weight: '400' }),
]);
