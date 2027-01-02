# NDCH LEDGER

Instagram carousel page in the money discipline niche, for a broad audience (Jan 2027 on; 001 to 010 were written for men). Account: [@ndch.ledger](https://www.instagram.com/ndch.ledger/). Facebook Page: NDCH Ledger (Creator), linked in Meta Business Suite under the "NDCH LEDGER | Money Discipline" portfolio.

Full copy, research and post kits live in the Claude doc "Money Discipline Page: Names and First 5 Carousels" (https://claude.ai/artifact/J1Q3D1odAmoGCFb92w6CQu). This file is the status board any assistant can read.

## Rules carried over from NDCH

- NDCH logo on every hook slide and cover. No em dashes. No heart emojis, 💪 only.
- Hashtags on every post, a landmark location tag, and the first comment within a minute of going live.
- Dark, gritty, grounded voice. No hype, no income claims, no fake scarcity, no posting-cadence promises.
- Diverse casting (women and men), grounded, no posing. Every close slide says Education, not financial advice.
- Posting slots come from `docs/POSTING_TIMES.md`. Schedule as early as possible.

## Post system

- 4:5 carousels, 1080 x 1350, 10 slides: hook, re-hook, 6 body, peak, close (send line + save line).
- Five formats on rotation: THE LIST, THE TWO MEN, THE MATH, THE AUDIT, THE LEDGER LINE.
- Primary metric: sends per reach. Then saves per reach and follows per post.

## Production kit (`kit/`)

- Hook images: ChatGPT project NDCH _IMAGE_AESTHETIC, chat "Generate Image". Rules prefix: portrait 4:5, no text, bottom 40% dark and clean, face in the upper half, gold and black palette, photoreal, film grain.
- `render_slides.js`: renders all slides in a browser canvas on chatgpt.com. Needs `window.__ENTRIES` (see `entries_006_010.json`), `window.__H` (hook ImageBitmaps, one per entry), the `ndchLedgerKit` localStorage logo, and `anton_sub2.woff2` stored as `ndchA2`.
- `facebook_cover.py`: builds the 1640 x 624 Facebook cover.
- File names: `ndch_ledger_v2_entry_<NNN>_<slug>_<NN>.png`.
- Hook Reels: `kit/hook_reels.py` with the beats in `kit/reel_beats.json` (needs the Anton font, free from `@fontsource/anton`). Hook, three hard-cut beats with the key words in gold, end card, back to frame one. No "SWIPE" on a Reel, and text stays clear of Instagram's right-hand buttons. New beats go through Astra before rendering. Files come out silent: add music with `kit/reel_music.py` before scheduling.
- Wording review (ENTRY 021 on): after the ChatGPT sharpen, send all slides, captions and first comments to Gemini for line-level fixes only, then confirm each proposed change with Astra 6.3 (Astra decides ties) before rendering.
- First comments never ask the audience what to make next. ENTRY 015's was changed for this on Dec 31 (Astra 6.3: 9.6).
- Uploading in Business Suite: attach in two batches (01 to 05, then 06 to 10) and check order before scheduling.

## Status

- [x] Niche, name, page system (Dec 9, 2026)
- [x] Instagram account @ndch.ledger, bio, profile photo, notes
- [x] Facebook Page created and linked to @ndch.ledger (Dec 12)
- [x] Facebook cover made (`assets/ndch_ledger_facebook_cover.png`); Page profile photo added
- [x] ENTRY 001 to 005 written, rendered, scheduled
- [x] ENTRY 006 to 010 researched, sharpened in ChatGPT, rendered, scheduled
- [x] First-comment reminders set for all 10
- [ ] Pin ENTRY 001 and 002 after 002 posts (Dec 15)
- [ ] Facebook cover through the ChatGPT 9.3+ loop
- [x] DM auto reply on (Instagram and Messenger, first message): "Most people avoid facing their own numbers. You showed up. Start with ENTRY 001 on the grid. Count honestly. Your message is welcome here. 💪" (Dec 13, rewritten for a broad audience, ChatGPT 9.5)
- [x] ENTRY 011 to 015, the Level series (LEVEL 01 beginner to LEVEL 05 advanced), researched, sharpened in ChatGPT, rendered (`kit/render_slides_v3.js`), scheduled through Supermetrics (Dec 13). First comments post through Supermetrics; location tags added by hand in the app.
- [x] ENTRY 016 to 020, THE FINE PRINT series (credit score, tax refund, inflation vs savings, pay in 4, sinking funds), researched (IRS, Fed G.19, BLS CPI, FDIC, LendingTree, myFICO), sharpened in ChatGPT (all 9.2 to 9.7), rendered, scheduled in Business Suite (Dec 28): Instagram only, location tags set. No collaborator field in the composer. First-comment reminders set (manual: the Supermetrics trial ends Dec 31). Hook Reels (8 s, silent) in `reels/`, not scheduled: they need audio added in the Instagram app first.
- [x] ENTRY 016 to 020 Gemini wording review (Dec 28): Gemini proposed 9 line fixes, Astra 6.3 kept 6, kept the original on 3 and reworded 1. Slides re-rendered and swapped in the scheduled posts: 016 slide 7, 017 slide 8, 018 slide 5, 020 slides 7 and 8. 019 caption now opens "Splitting a bill doesn't shrink it." Times and locations unchanged.
- [x] Hook Reels for 011 to 015 made and 016 to 020 remade (Dec 31). The first version (one long card, "SWIPE" left in) was rejected: Gemini scored it 5.5 to 8. The new beats use only facts from the carousels (Astra 6.3: 9.4 to 9.8). Each goes up the day after its carousel, once the owner has added audio.
- [x] Hook Reels round 3 (Dec 31). Gemini 4 Neon scored 011 to 015 at 7, 8, 7, 8.5 and 6.5: middle shots didn't pay off the title, and 1.5 s shots were too fast. 011 to 015 reworded (Astra 6.3: 9.5 to 9.7) with the carousels' own numbers; 011 to 020 re-timed to 2 s or more a shot and a 2.4 s end card. Gemini 4 Neon re-score (Jan 1): 8.5, 8, 8.5, 8.5, 8.
- [x] Hook Reels round 4 (Jan 1, 2027), Gemini's fix for a 9 on each: "MOVE 01 OF 06" and "RULE 01 OF 06" labels on 011 and 015, 012's first card cut to one line of thought with the date in its label, darker paper behind the logo, and text shots held about 3 s (words / 3.5 + 1 s) on 011 to 020. New wording Astra 6.3, Jan 1: 9.6 to 9.8. Gemini has not scored this round.
- [x] Hook Reels 011 to 015 scheduled in Business Suite (Jan 1, 2027; owner's go-ahead), Instagram only, 11:00 AM CT: 011 Jan 3, 012 Jan 5, 013 Jan 7, 014 Jan 10, 015 Jan 13. Captions are the entries' approved ones. Music added to the files from unused library takes: 011 Gold Ledger (158 s take), 012 Glass Ledger, 013 Midnight Glass Office, 014 Gold Ledger (176 s take), 015 Laws in Glass. Don't reuse them elsewhere. Meta found no copyright issues. Location and first comment go on by hand when each is live (the Reel composer's location is Facebook only).
- [x] Hook Reels round 5 (Jan 1, 2027): the owner caught that a bare "0.39%" means nothing to a beginner. Lesson: say what a number does to someone's money ($4 vs. $40 a year), then give the rate; name what every percentage is. 011 to 015 reworded (Astra 6.3), 011 and 013 given new music (Silent Protocol, both takes; the first ones were too soft). Gemini 4 Neon: 9.0 on all five. ENTRY 011 slide 3 and ENTRY 012 slides 2 and 4 fixed the same way. Swapped in Business Suite the same day with the owner's yes: the five old scheduled Reels deleted and the new files booked in the same slots with the same captions (Meta: no copyright issues), and the corrected slides put in the scheduled ENTRY 011 and 012. Planner checked: one post per slot.
- [ ] Hook Reels 016 to 020 (Jan 1, 2027): reworded so every number explains itself (Astra 6.3, replacements under 9.5 applied), new cover photo on 020, music added (Three Note Pressure, Gold Glass Hours both takes, Subterranean Architecture two takes; don't reuse). Gemini 4 Neon scored the first cut 8, 8.5, 8, 9, 8.5 and its notes are applied; it stalled twice on the final cut, so the owner has the file and prompt (rule 36). Next: his Gemini run and his yes, then schedule for Jan 15, 17, 19, 21 and 24.
- [x] ENTRY 012 slide 4 dated (Dec 31): 0.39% was the FDIC average for November 2026, and ENTRY 018 uses December's 0.43%. Astra 6.3: 9.5. Swapped in the scheduled post; same time, caption and location.
- [x] ENTRY 011 slide 3 dated the same way (Dec 31): "Average savings account in November 2026: 0.39%." Astra 6.3: 9.4. Swapped in the scheduled post; same time, caption and location.
- [ ] Day 30 review: sends, saves, follows per post; keep or switch niche

## Schedule (Instagram only, CT)

| Entry | Format | Post | When |
| --- | --- | --- | --- |
| 001 | LIST | 7 habits that keep men broke | Sun Dec 13, 9:00 PM |
| 002 | TWO MEN | Same raise | Tue Dec 15, 7:00 PM |
| 003 | MATH | $500 a month, 30 years | Thu Dec 17, 9:00 AM |
| 004 | AUDIT | 5 questions before you buy | Sat Dec 19, 9:00 PM |
| 005 | TWO MEN | Looks rich vs is rich | Mon Dec 21, 7:00 PM |
| 006 | LEDGER LINE | 7 truths your Christmas table won't admit | Wed Dec 23, 12:00 PM |
| 007 | LIST | 6 leaks draining your account | Sat Dec 26, 9:00 PM |
| 008 | TWO MEN | Same paycheck, different December | Mon Dec 28, 7:00 PM |
| 009 | MATH | One Christmas, $1,223, 7+ years | Wed Dec 30, 12:00 PM |
| 010 | AUDIT | 6 numbers to know before midnight | Thu Dec 31, 9:00 AM |
| 011 | LIST | L01: 6 money moves nobody taught you at 18 | Sat Jan 2, 9:00 PM |
| 012 | MATH | L02: Your money doubles in 185 years | Mon Jan 4, 7:00 PM |
| 013 | TWO PEOPLE | L03: Same job, same pay, different retirements | Wed Jan 6, 12:00 PM |
| 014 | AUDIT | L04: A small fee, a $101,744 difference | Sat Jan 9, 9:00 PM |
| 015 | LEDGER LINE | L05: 6 money rules beyond the basics | Tue Jan 12, 7:00 PM |
| 016 | LIST | FP01: 5 things that move your credit score | Thu Jan 14, 9:00 AM |
| 017 | TWO PEOPLE | FP02: Same refund, $753 apart | Sat Jan 16, 9:00 PM |
| 018 | MATH | FP03: Your savings grew, you fell behind | Mon Jan 18, 7:00 PM |
| 019 | AUDIT | FP04: Pay in 4 is still debt | Wed Jan 20, 12:00 PM |
| 020 | LEDGER LINE | FP05: Your tires didn't wear out overnight | Sat Jan 23, 9:00 PM |

011 to 015 moved from Supermetrics to Business Suite on Dec 23, 2026, because the Supermetrics trial ends Dec 31. All five are in Meta's scheduled list (Instagram only, location tags set in the composer), and their Supermetrics copies (149506 to 149510) are cancelled.

- First comments for 011 to 015: the reminders set earlier point at Supermetrics. After the trial, post the comment in the Instagram app (text in `kit/entries_011_015_post_kits.json`).
- Meta's composer showed no collaborator field, so the @ndchvision collab is not set. Add it from the Instagram app if wanted.
- Slide JPEGs in `slides/` are no longer needed as public URLs once 015 is live (Jan 12).
- [x] ENTRY 017 slide 5 and ENTRY 018 slides 4 and 8 say what each percentage is (Astra 6.3: 9.2 to 9.9, its one fix applied). Swapped into the scheduled posts Jan 1, 2027 with the owner's yes.
- [x] ENTRY 020 cover: new worn-tire photo (the old one showed an open hood). On the Reel and swapped into the scheduled carousel Jan 1, 2027 with the owner's yes.
