# Apparel catalog (live tees)

One place for every shirt: where it sells, what it costs, where its files are. Update when anything changes.
All four are Comfort Colors 1717 (garment-dyed heavyweight), Black, S to 4XL, printed by Printful (DTG).
Print files: `docs/apparel/print/` (the `*_print.png` / `.svg` are the lowered v2 placement, Dec 16, 2026).

| Tee | Store | Status | Price (S-XL / 2XL / 3XL / 4XL) | Listing / product id | Printful |
|---|---|---|---|---|---|
| Custom Family Name Legacy (personalized surname) | Etsy, NDCH Golden Studios | Live | $34.99 / $36.99 / $38.99 / $40.99 | Etsy 4641514276 | store 19246766, product 509354797 (surname text layer on `NDCH_Legacy_SURNAME_base_v2.png`) |
| The Seeds Were Never Just Seeds | Etsy, NDCH Golden Studios | Live (Dec 16, 2026) | $32.99 / $34.99 / $36.99 / $38.99 | Etsy 4642106130 | store 19246766 |
| The Art of Leaving Early | TikTok Shop, SONNARA '91 | Active (Dec 16, 2026) | $29.99 / $31.99 / $33.99 / $35.99 | TikTok 1732976525794055028 | store 19246788, product 509637924 |
| Memories Never Uploaded | TikTok Shop, SONNARA '91 | Active (Dec 16, 2026) | $29.99 / $31.99 / $33.99 / $35.99 | TikTok 1732976527138394996 | store 19246788, product 509639184 |

Etsy orders import to Printful as drafts and wait for manual confirm (personalization check). Packing slips are
branded per store (see README "Brand packaging").

## Promo videos (`docs/apparel/promo/`)

Built in Remotion (`remotion/src/sonnara/`), 12 s, 9:16, loop to frame one. A and B differ only in the first 3 s.
Product photos used for the match cut: `promo/source/`.

| Video | Status |
|---|---|
| SONNARA91_The_Art_of_Leaving_Early_Tee_TikTok_A | Scheduled on TikTok @psychtrendz, Thu Dec 17, 2026, 7:00 PM CT, product-tagged |
| SONNARA91_The_Art_of_Leaving_Early_Tee_TikTok_Worn_v3 | Rendered Dec 21, 2026, not posted. Gemini review not passed: `reviews/SONNARA91_LEAVING_EARLY_WORN/rounds.md` |
| SONNARA91_Memories_Never_Uploaded_Tee_TikTok_A | Scheduled on TikTok @psychtrendz, Fri Dec 18, 2026, 7:00 PM CT, product-tagged, disclosure on (Your brand) |
| SONNARA91_The_Art_of_Leaving_Early_Tee_TikTok_B | Scheduled on TikTok @psychtrendz, Sat Dec 19, 2026, 7:00 PM CT, product-tagged, disclosure on (Your brand) |
| SONNARA91_Memories_Never_Uploaded_Tee_TikTok_B | Scheduled on TikTok @psychtrendz, Sun Dec 20, 2026, 7:00 PM CT, product-tagged, disclosure on (Your brand) |

| NDCH_Legacy_Custom_Family_Name_Tee_Etsy_Video (1:1, silent) | Live on Etsy listing 4641514276 (Dec 20, 2026) |
| NDCH_The_Seeds_Were_Never_Just_Seeds_Tee_Etsy_Video (1:1, silent) | Live on Etsy listing 4642106130 (Dec 20, 2026) |
| NDCH_Legacy_Custom_Family_Name_Tee_Pinterest_Pin (2:3) | Live on Pinterest (NDCH Golden Studios, board Heritage Apparel), links to Etsy 4641514276, AI-modified label on, cover = NDCH logo + shirt frame (Dec 20, 2026) |
| NDCH_The_Seeds_Were_Never_Just_Seeds_Tee_Pinterest_Pin (2:3) | Live on Pinterest (board Heritage Apparel), links to Etsy 4642106130, AI-modified label on, cover = NDCH logo + shirt frame (Dec 20, 2026) |
| NDCH_Legacy_Custom_Family_Name_Tee_TikTok_Voiced (9:16, voice + music) | Not posted. The Dec 22 slot was deleted Dec 21, 2026 and given to Seeds; a new voice mix is waiting on the owner |
| NDCH_Legacy_Custom_Family_Name_Tee_TikTok (9:16, music only) | Scheduled on @ndchgoldencoast, Mon Dec 28, 2026, 7:00 PM CT, own caption |
| NDCH_The_Seeds_Were_Never_Just_Seeds_Tee_TikTok_Voiced (9:16, voice + music) | Live on @ndchgoldencoast since Tue Dec 22, 2026, 7:00 PM CT, with the owner's own recorded voice (Your brand + AI labels, logo cover). The Dec 26 slot was deleted |
| NDCH_The_Seeds_Were_Never_Just_Seeds_Tee_TikTok (9:16, music only) | Scheduled on @ndchgoldencoast, Wed Dec 30, 2026, 7:00 PM CT, own caption |

Pinterest covers: Pinterest picks the first frame unless told otherwise, and a cover cannot be changed after publishing. Always pick the late frame with the NDCH logo (owner rule: every cover carries the logo).

Seeds closing line changed Dec 20, 2026 from "WEAR WHERE YOU COME FROM." to "HONOR THOSE WHO PLANTED." (owner: the old line implied a claim about origin; picked with ChatGPT 6.3 Astra). Seeds Etsy video replaced and Seeds pin re-posted with the new line the same night.

TikTok cuts' music: free ACE-Step lane (release `free-heritage-tiktok-beds`, prompts in `free-gen/request.json` on branch `free-gen/heritage-tiktok-beds`), 10 s windows (Legacy from 12.5 s, Seeds from 13.5 s), loudnorm to -14 LUFS, true peak under -1 dBTP.

How these are made, and the standard every new one must meet: `PROMO_STYLE.md`.

Judge A vs B on average watch time and 3 s hold after ~72 h, not likes.

## Results

Read Dec 20, 2026, 7:30 PM CT (TikTok Studio, @psychtrendz).

| Post | Views | Avg watch | 3 s hold | Full watch | Commercial disclosure |
| --- | --- | --- | --- | --- | --- |
| Leaving Early A, Dec 17 | 278 (all on day 1, 100% For You) | 4.4 s of 12 | 36% (67% at 1 s, 20% at 6 s) | 6.8% | Off (web edit allowed) |
| Memories A, Dec 18 | 8 | 2.5 s | n/a | 0% | On (Your brand) |
| Leaving Early B, Dec 19 | 8 | 3.8 s | n/a | 0% | On (Your brand) |
| Memories B, Dec 20 | 0 (30 min old) | n/a | n/a | n/a | On (Your brand) |

Read: no A/B verdict yet. Only Leaving A was shown to strangers; the three disclosed posts reached about 8 people each, so their openings were never tested. Two things changed together after Dec 17 (disclosure on, and repeated captions), so the cause is not proven. Disclosure stays on: TikTok requires it when promoting your own products.

Leaving A lost a third of viewers in the first second and two thirds by 3 s. The floor plan reads slowly at thumbnail size; the next opening has to be legible in frame one.

### Re-read, Dec 23, 2026, 7:40 PM CT

Public view counts only. Chrome was signed in to another account, so average watch and 3 s hold were not read; at 1 to 9 views they would not mean anything.

| Post | Views Dec 20 | Views Dec 23 | Disclosure |
| --- | --- | --- | --- |
| Leaving Early A, Dec 17 | 278 | 278 | Off (web edit allowed) |
| Memories A, Dec 18 | 8 | 8 | On (Your brand) |
| Leaving Early B, Dec 19 | 8 | 9 | On (Your brand) |
| Memories B, Dec 20 | 0 | 1 | On (Your brand) |
| Comparison: Seeds tee, @ndchgoldencoast, Dec 22 | n/a | 84 after one day | On (Your brand + AI) |

Read: the three disclosed SONNARA posts got no distribution, and the openings are still untested. Disclosure by itself does not block reach: the Seeds tee post has the same label, plus the AI label, and got 84 views in a day. More likely causes, not proven: a new account with 2 followers, the same caption used twice per shirt, and four near-identical looks in four days. Disclosure stays on.

Cause found Dec 29, 2026: the Dec 18, 19 and 20 posts were each flagged by TikTok Shop as still frame content, and its rules name animated content in that category. This is a stronger explanation for the low reach than the ones above, though not proven. Do not post another fully animated or AI-model SONNARA video on TikTok, with or without the product link. Next video: real footage of the real shirt with animation layered on top, `promo/MEMORIES_THE_LAST_PHOTO.md`.

## Next
- [x] Schedule the other three SONNARA videos (same caption per shirt, product tag, commercial content disclosure on). Done Dec 17, 2026. Disclosure on the Thu Dec 17 post could not be confirmed (scheduled posts cannot be opened for editing)
- [x] TikTok Shop affiliate open collaboration for both SONNARA tees: already on at 14.5% standard commission, auto-add new products on (checked Dec 20, 2026). Free samples not offered yet (each costs a printed shirt plus shipping)
- [x] Etsy listing videos for Legacy and Seeds, plus Pinterest pin cuts (Dec 20, 2026)
- [x] Upload the two Etsy videos to their listings (Dec 20, 2026; uploaded as 2.6 Mbps copies, Etsy re-encodes anyway)
- [x] Post the two Pinterest pins (Dec 20, 2026)
- [x] Heritage TikToks scheduled on @ndchgoldencoast (Dec 20, 2026): voiced Legacy Dec 22, voiced Seeds Dec 26, music-only Legacy Dec 28, music-only Seeds Dec 30, all 7:00 PM CT. Test: voice vs music only, judged on avg watch time and 3 s hold
- [ ] Read the voice vs music-only test after Dec 30 + 72 h

Voiceovers (Dec 20, 2026): ElevenLabs credits were out, so the lines were made free with Chatterbox (Resemble AI, MIT licence, commercial use allowed), cloning the owner's NDCH Legacy voice from his existing narration clips (kept privately in the B line). Checks: Whisper transcript matches every word; voice match 0.86 to 0.90 against the real clips (real vs real 0.95 to 0.98); each sentence placed on its beat; voice about 10 dB over the bed; -14 LUFS, true peak -1.5. Scripts written with ChatGPT 6.3 Astra. Legacy: "That name carries weight. Every letter holds a story. Every generation gets to decide what comes next." Seeds: "Some never saw the harvest. They planted anyway. You carry their memory close to your heart." Scripts in `remotion/scripts/heritage-vo-chatterbox.py` and `heritage-vo-mix.py`.
- [x] First read of results (Dec 20, 2026; table above)
- [x] Re-read Memories A, Leaving B and Memories B (Dec 23, 2026: 8, 9 and 1 views; table above)
- [ ] Film and post THE LAST PHOTO (Memories, real shirt and person from frame one, own caption): `promo/MEMORIES_THE_LAST_PHOTO.md`. Needs one Printful sample first, on hold until February 2027 (owner)
