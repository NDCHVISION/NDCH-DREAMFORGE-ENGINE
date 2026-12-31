# Product promo videos: the house method (SONNARA '91 + NDCH Golden Studios)

Status: the standard for every apparel and product promo, set Dec 2026 after the first eight videos
(`docs/apparel/promo/`). Any chatbot or tool making a product video for these shops starts here.
This method can change, but only on purpose: write the change and the reason here first.

**TikTok Shop exception (changed Dec 29, 2026).** Videos promoting a TikTok Shop product cannot be fully animated: TikTok Shop
lists animated content as still frame content, and three SONNARA posts were flagged for it. For those, film the real shirt on a real person
from frame one and use the animation as a short layer (about 2 s) over moving footage, never as the whole video. Model:
`promo/MEMORIES_THE_LAST_PHOTO.md`. The animated method below still applies to Etsy listing videos and Pinterest pins.

Reference renders (the bar to meet or beat):
- TikTok, 9:16, 12 s, with sound: `promo/SONNARA91_The_Art_of_Leaving_Early_Tee_TikTok_A.mp4` (and B),
  `promo/SONNARA91_Memories_Never_Uploaded_Tee_TikTok_A.mp4` (and B)
- Etsy listing video, 1:1, 10 s, silent: `promo/NDCH_Legacy_Custom_Family_Name_Tee_Etsy_Video.mp4`,
  `promo/NDCH_The_Seeds_Were_Never_Just_Seeds_Tee_Etsy_Video.mp4`
- Pinterest video pin, 2:3, 10 s, silent: the `*_Pinterest_Pin.mp4` files

Code: `remotion/src/sonnara/` (`SonnaraPromo.tsx` for TikTok, `HeritagePromo.tsx` for Etsy and Pinterest).
Compositions in `remotion/src/Root.tsx`: `SonnaraLeavingA/B`, `SonnaraMemoriesA/B`,
`HeritageLegacySquare/Pin`, `HeritageSeedsSquare/Pin`. Asset prep: `remotion/scripts/sonnara-*.py`
(written for the cloud workspace; paths at the top of each).

## 1. The idea: the design is the story

The print already tells a joke or a feeling. The video plays it out, using the print itself.
- Leaving Early: the rust dot sneaks across the floor plan, the door swings, it is out.
- Memories: the film strip slides and each frame develops from blank to colour.
- Legacy: the banner name changes (MENSAH, GARCIA, NGUYEN, OKAFOR, WILLIAMS) and lands on JOHNSON.
- Seeds: the hand lowers, the roots grow down from the seed line.
A new design gets a new action that comes from its own artwork. No invented scenes around the product.

## 2. Build from the real files, never generated look-alikes

- Animate the vector print files (`docs/apparel/print/*_print.svg` / `*_art.svg`), split by ink layer.
- The product shot is the real product photo (Printful / Etsy / TikTok listing image), cut out of its white
  background and set on the studio cream ground. Never a generated or flat grey shirt.
- Line the vector art up with the photo by template matching (scale + offset), so the art lands exactly on
  the chest in the match cut. Store the fit (`shirts.json`, `heritage_shirts.json`).

## 3. Structure (every video)

1. **Hook, frame one:** the artwork already moving, filling the frame, the hook line on screen from frame 0.
2. **Payoff by 3 to 4 s:** the event the design promises (door opens, frames develop, name lands, roots grow).
3. **Match cut:** camera pulls back, the art shrinks onto the shirt as the real photo fades in while the
   fabric still fills the frame (no ghost double image), ground goes from dark to studio cream.
4. **Product hold:** shirt with a slow push, brand mark + spec line at the top, product caption below.
5. **Loop:** camera pushes back into the print, art state rewinds (route, develop, roots, name), so the
   last frame matches the first. Check: mean pixel difference frame 0 vs last frame under 3.

A and B versions differ only in the first 3 s (opening line and opening event); everything else identical.

## 4. Look

- Inks only: cream #F2EBDD, gold #C6A94F, rust #B5562E, olive #7A7D5A, terracotta #C0643F (`theme.ts`).
- Ground near-black (#121211 SONNARA, #141210 NDCH), never #000. Product phase on studio cream.
- Fonts: SONNARA captions in Anton, labels Archivo Black. NDCH Golden Studios in Bitter Black.
- Camera always moving with eased curves (no linear moves, no static frame over 2 s). Depth: a moving
  grid or glow behind the art, grain and vignette on top.
- Brand mark in the product phase: SONNARA '91 wordmark, or the NDCH Golden Studios mark (NDCH logo rule).
- Casting rule applies to anything with people (diverse names on Legacy for the same reason).

## 5. Words

- Hook from frame one, at most 5 words a line, 2 lines, caption size and position per `CAPTIONS.md`
  (TikTok 108 px at 72% down), with a dark backing so it reads over the art.
- About the viewer's life, dark and plain, no em dashes, no promises.
- No call to action on screen ("tap the link", "shop now"). The TikTok product tag and Etsy listing do that.
- The printed slogan is shown by the product photo, not duplicated by a caption at the same time.

## 6. Output specs

| Where | Size | Length | Sound |
|---|---|---|---|
| TikTok / Reels / Shorts | 1080x1920 | 12 s | synth bed + timed SFX, -14 LUFS, peak under -1 dB |
| Etsy listing video | 1080x1080 | 10 s | silent (Etsy plays muted) |
| Pinterest video pin | 1080x1620 | 10 s | silent |

H.264, CRF 16, 30 fps, `+faststart`. File names describe the product and channel
(e.g. `NDCH_Legacy_Custom_Family_Name_Tee_Etsy_Video.mp4`), never ids.

## 7. Check before anyone sees it

- Render stills at hook, payoff, match cut, product, loop; look at every one.
- hook-lab: all 8 checks; `hook_frames.sh` SSIM 0.5 s vs 3 s under 0.90.
- Loop seam (frame 0 vs last), loudness (TikTok cuts), no caption over the payoff, no ghosting in the
  crossfades, nothing important in the bottom 15% (TikTok UI and product tag sit there).

## 8. What the rejected versions got wrong (Dec 20, 2026)

Three outside Leaving Early ads (Tag The Friend, Rate My Exit, Social Battery) were reviewed against
this method. The misses, so they are not repeated:
- Flat, static camera on a small floor plan in the middle of an empty frame; nothing fills the thumb.
- Hook text small at the very top, outside the caption zone and too small to read in the feed.
- Double-exposed crossfade: plan and shirt visible at the same time at half opacity.
- A flat grey shirt silhouette instead of the real product photo.
- An on-screen call to action ("tap the shop link below") and comment bait on screen ("drop it below").
- Worth keeping from them: the angles themselves ("tag the friend who is already gone", "rate this exit
  route", "social battery: 3%") are good post captions or first comments. They go in the caption, not
  burned into the video.
- No grade, grain or depth; no loop back to frame one.
