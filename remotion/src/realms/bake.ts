import { useEffect, useState } from 'react';
import { continueRender, delayRender } from 'remotion';

// Static textures (paper, pigment wash, film grain) are SVG turbulence, which Chrome recomputes on every frame
// and which made renders crawl. Each render tab now rasterises each texture once into a PNG and reuses it.
const cache = new Map<string, string>();
const pending = new Map<string, Promise<string>>();

const bake = (svg: string, W: number, H: number) => {
  const img = new Image();
  return new Promise<string>((resolve, reject) => {
    img.onload = () => {
      const c = document.createElement('canvas');
      c.width = W;
      c.height = H;
      c.getContext('2d')!.drawImage(img, 0, 0, W, H);
      resolve(c.toDataURL('image/png'));
    };
    img.onerror = reject;
    img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
  });
};

export const useBaked = (key: string, svg: string, W: number, H: number) => {
  const id = `${key}:${W}x${H}`;
  const [url, setUrl] = useState(cache.get(id) ?? null);
  const [handle] = useState(() => (cache.has(id) ? null : delayRender(`bake ${id}`)));
  useEffect(() => {
    if (url) return;
    let p = pending.get(id);
    if (!p) {
      p = bake(svg, W, H).then((u) => (cache.set(id, u), u));
      pending.set(id, p);
    }
    p.then((u) => {
      setUrl(u);
      if (handle !== null) continueRender(handle);
    });
  }, [id]);
  return url;
};

// A full-frame SVG holding one turbulence filter.
export const noiseSvg = (W: number, H: number, filter: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><filter id="f" x="0" y="0" width="100%" height="100%">${filter}</filter><rect width="100%" height="100%" filter="url(#f)"/></svg>`;
