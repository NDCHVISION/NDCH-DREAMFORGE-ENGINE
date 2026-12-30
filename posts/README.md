# NDCH post kit

The published copy for every reel lives here: titles, descriptions, captions, hashtags and pinned comments for YouTube, Instagram, TikTok, Facebook and LinkedIn.

- `reels/<posting>_<TITLE>.json`: one file per reel. This is the source of truth.
- `freq/<posting>_<TITLE>.json`: NDCH FREQ, the affirmation tracks (`"series": "freq"`, own numbering from 001). Titles read `FREQ 001 | I LOVE MYSELF …`. YouTube and Instagram are required; the other platforms are added when FREQ starts posting there.
- `POST_KIT.md`: every reel in one readable page, generated from the JSON. Don't edit it by hand.
- `instagram/`: what is live on Instagram (`INSTAGRAM_LOG.md`), the baseline, and `REEL_STATS.md`, where each reel's 24h and 72h numbers and peer critiques are logged. The rules they feed are in `INSTAGRAM_PLAYBOOK.md` at the repo root, under the priorities in `GROWTH_PLAYBOOK.md`.
- `SENDING.md`: the Instagram profile note and how new reels are sent to friends. Its data is `instagram/notes.json` and `sends.json`.
- `linkedin/LINKEDIN_LOG.md`: what is live on the LinkedIn page, what is left, and the upload prompt.

## Pull up copy

```bash
npm run posts                    # list every reel with status and YouTube date
npm run posts -- 026             # one reel, all platforms (or: npm run posts -- inventory)
npm run posts -- 026 linkedin    # one reel, one platform
npm run posts -- all             # everything
npm run posts -- freq 001        # an NDCH FREQ track
```

## Add a reel

1. Copy the latest file in `reels/` to `<posting>_<TITLE>.json` (the posting number printed on the cover, not the engine ID).
2. Fill in `engine_id`, `emoji`, `schedule`, `cover`, `alt_text`, `location` and the five platforms.
3. Run `npm run posts -- --write` to validate and regenerate `POST_KIT.md`, `npm run copy:lint` for wording warnings, then `npm test`.

`status` is `draft`, `scheduled` or `posted`; update it as the reel goes out.

**Schedule as early as each platform allows (owner's rule, Dec 11, 2026; replaces "the night before" from Dec 7).** The moment a post is approved, set it in every platform scheduler whose window already reaches its date. Where the date is still past a window, the post goes in on the first day that window reaches it, with a real reminder set for that day; never leave a far-out post for the night before. Day-of posting still never happens. A slot that passes unscheduled moves to the next opening on the release calendar. Only the first comments wait for go-live.

**Never forget X (owner's rule, Dec 22, 2026).** Every post, in every series, also goes on X (@ndch_vision), the same day and time as Instagram. Write `platforms.x` (`text`, 280 characters at most, and `first_reply`) and `schedule.x` when you write the kit. `POST_KIT.md` opens with "Don't forget X", a list of every upcoming post that still lacks it; a post isn't fully scheduled while it is on that list.

Native windows (the scheduler's own date picker is the final word; check it, and update this table when it disagrees):

| Platform | How far ahead | Notes |
| --- | --- | --- |
| YouTube Studio | no practical limit | upload as Private with a publish time |
| Meta Business Suite (Instagram, Facebook) | about 29 days for reels; Instagram's own app allows longer (sources disagree: 30 to 75 days) | |
| X (x.com composer, calendar icon) | took a date 69 days out on Dec 28, 2026; limit not reached | attach the video natively; turn on Content disclosure > Made with AI; check the button reads Schedule, not Post. Tag location was greyed out on the account |
| TikTok Studio (desktop web) | 30 days (seen on our account Dec 28, 2026: Jan 27 was the last open day; it was 10 days on Dec 23). Check the avatar first: it can be signed in as NDCH Golden Studios | scheduled posts cannot be edited, only deleted and re-uploaded, so check the caption and hashtags before scheduling |

## House format

- **YouTube title:** `<posting> | <TITLE> <emoji> #philosophy #motivation` (max 100 characters). The description opens with the hook line, ends with `<TITLE> · <posting> · NDCH Dreamforge` and six hashtags.
- **Instagram:** no title; the first line is the hook, the cover carries the title. At most 5 hashtags.
- **TikTok:** `<posting>| <TITLE>` (e.g. `023| AXIOM`), a blank line, the one line from the reel that carries its idea, then a blank line and up to five hashtags (the post's Instagram set, `#NDCH` first). No sign-off. The pinned comment still goes in `first_comment`. Artifact posts (carousels, motion reels) carry no number or title line: the blurb, then the hashtags.
- **Hashtags everywhere the platform allows (owner's rule, Dec 10, 2026):** every post carries hashtags on every platform, for breadth. Keep them in proportion: on TikTok they only steer which viewers a post is tested on first; what decides reach is the first slide or first second, the caption's words, the sound, and saves, shares and comments. So a post already scheduled or live without them is left alone, never deleted and rebuilt just for hashtags.
- **TikTok editing limits (checked Dec 10, 2026):** a scheduled post can't be edited at all ("Scheduled posts cannot be edited"); fixing one means deleting it and setting it up again, slides or video re-attached. A live post's caption can be edited only within 7 days of posting and once a day, and posts with commercial content only in the app. Get the caption right before scheduling: hashtags with a space between each (`#inventory#gratitude` runs together into one broken tag).
- **Facebook:** title `<TITLE> · NDCH <posting>`, tighter caption, 3 hashtags.
- **LinkedIn:** four blocks separated by blank lines: `<posting> | <TITLE>` (e.g. `020 | SECOND MOVE`), the reel's line, one short paragraph that opens the idea up, then `#NDCH` followed by two broad topic hashtags people follow on LinkedIn (e.g. `#NDCH #Leadership #CriticalThinking`); three in total, never more. The video title is `<posting> | <TITLE>`. Vertical cover as the thumbnail.
- **Location tag (rule, every post):** `location.name` is a real, monumental landmark whose story echoes the reel's idea (023 AXIOM: Leaning Tower of Pisa). Tag it on Instagram, TikTok, Facebook and YouTube (Studio: Video location); LinkedIn has no location field. `location.why` records the link for us and is never posted. Pick a different landmark each time and spread them across the world. The tests fail if a post has no location.
- Pinned comments ask the viewer one question in the reel's own terms.
- **Reposts (rule, owner Dec 28, 2026):** a new cut posted where an earlier cut is already live carries a Roman numeral after the posted number (`032 II`) in every title, signature and cover number line on that platform. Details: `docs/NUMBERING.md`, "Reposts carry a Roman numeral".
- **No cadence promises (rule, everywhere):** captions, descriptions, blurbs and bios never promise when the next post comes (no "every Monday", "weekly", "every week", "new films every …"). Release dates stay in each post's `schedule` and in `freq/CALENDAR.md`, which are never posted.
- **Clips point to the full song (rule, owner Dec 9, 2026):** any cut that is not the whole video (REALMS and FREQ `_cut3m`, `_short`, `_hook`, and any reel clipped from a longer piece) tells viewers where the full song is: YouTube, with the exact link (e.g. `https://youtu.be/vzefLR3z2Ks` for REALMS 001). Put it in the caption where the platform allows, and post it as a comment right after the first comment on every platform (Instagram and TikTok don't make caption links clickable). If the full video isn't live yet when the clip posts, come back and add the link the moment it is.
- **No heart emojis (rule, everywhere):** use 💪 where a heart would go, in titles, captions and comments.
- **No em dashes, no invisible characters, no "noise", no "the work" (rule, everywhere):** `validatePost` blocks them in every draft kit and the release gate blocks them in on-screen captions (`lib/copy-lint.ts`). `npm run copy:lint` shows them plus stock-wording warnings; `npm run copy:lint -- --fix` makes the mechanical fixes (a `—` divider line is dropped, other dashes become commas). The signature close is just `<TITLE> · <posting> · NDCH Dreamforge` after a blank line.

The test suite (`post-kit.test.ts`) checks every file against these limits and fails if `POST_KIT.md` is out of date.

## Release calendar

`POST_KIT.md` opens with a release calendar built from every post's `schedule`, across reels, FREQ and REALMS. Keep each `schedule` matching what is actually queued in the platform schedulers.

- **Cadence (internal only, never posted):** three releases a week at 7:00 AM CT: FREQ Mondays and Fridays, REALMS Wednesdays (see `freq/CALENDAR.md`). The Dreamforge films (021–030) finish their run, and Facebook runs about three weeks behind on Thursdays at 11:00 AM.
- **Last checked against the live schedulers:** 2026-12-01 (Meta planner for Instagram and Facebook, YouTube Studio, TikTok Studio). LinkedIn dates come from the kit and weren't checked against LinkedIn. YouTube Studio shows 030's date but not its time.
- **FREQ 002 VISUAL** goes up Fri Dec 4 at 7:00 AM CT on YouTube, Instagram (as a Trial Reel), TikTok and Facebook, beside the Dec 1 FREQ 002 posts, which stay up untouched (A/B test). Its post kit is `freq/002_master_my_focus_visual/POST_KIT.json`.
