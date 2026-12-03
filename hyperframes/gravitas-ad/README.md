# HyperFrames test: GRAVITAS ad (NDCH self-promo, 19s, 9:16)

First HyperFrames (HeyGen, Apache-2.0) composition in the hub, built as a trial against the
Remotion/ffmpeg routes. Purpose: an ad cut of NVS 018 GRAVITAS for a small Meta boost.

- Cut: reel 0:00-12.5 (hook lines + gold reveal) → jump to 28.9s gold mandala (12.5-15.25, slow scale-in)
  → end card (logo, GRAVITAS, THE NVS SERIES, Follow @ndchvision), 15.25-19.
- Score runs continuously under the cut (original track, +8 dB, 1.2s fade) → -15.1 LUFS, -2.0 dBTP.
- Render: `npx hyperframes render -q delivery --crf 16` → 1080x1920 H.264, ~7.9 Mbps.

## Assets not committed (large)
Put these in `assets/` before rendering:
- `gravitas.mp4` — final NVS_018 GRAVITAS reel (720x1280, 35.1s)
- `gravitas_audio.m4a` — `ffmpeg -i assets/gravitas.mp4 -vn -c:a aac -b:a 192k assets/gravitas_audio.m4a`

## What HyperFrames gave us vs our ffmpeg edits
- `hyperframes check` caught a hidden-overlay bug, a stuttering letter-spacing tween, unreadably short
  end-card holds and platform safe-zone violations (TikTok/Reels/Shorts) before render. Our ffmpeg route has none of that.
- Layout, type and motion are plain HTML/CSS/GSAP, so ad variants (hooks, end cards, offers) become
  template variables instead of re-cutting by hand.
- Render on the cloud container: ~1m15s for 19s at 1080p (software GL).
- Open item: compare one REALMS track render against Remotion before choosing the default engine.
