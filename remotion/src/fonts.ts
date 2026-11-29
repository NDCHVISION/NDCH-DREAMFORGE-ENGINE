import { loadFont } from '@remotion/fonts';
import { staticFile } from 'remotion';

// Cormorant Garamond from the repo's own font files (OFL, see public/fonts/OFL.txt), loaded locally so renders
// never depend on Google Fonts being reachable.
export const fontFamily = 'Cormorant Garamond';
export const fontsReady = Promise.all([
  loadFont({ family: fontFamily, url: staticFile('fonts/CormorantGaramond-Regular.ttf'), weight: '400' }),
  loadFont({ family: fontFamily, url: staticFile('fonts/CormorantGaramond-Bold.ttf'), weight: '700' }),
  loadFont({ family: fontFamily, url: staticFile('fonts/CormorantGaramond-Bold.ttf'), weight: '700', style: 'italic' }),
]);
