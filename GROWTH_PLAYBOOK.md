# Growth playbook: Instagram and Facebook

Why NDCH isn't growing yet, what to change, and how to measure it. Built from the account's own insights (read Nov 29, 2026), Meta's own guidance and a peer benchmark. `INSTAGRAM_PLAYBOOK.md` holds the per-post routine; this file sets the priorities above it. Where the two disagree, this file wins.

## Where we are (28 days, Nov 1 to 28, 2026)

| | Instagram @ndchvision | Facebook page |
| --- | --- | --- |
| Followers | 64 | 12 |
| Views | 633 | 534 (97% non-followers) |
| Profile or page visits | 3 | 0 |
| New follows | about 0 (no post logged a follow) | 0 |
| Shares | 0 on every post | 0 |
| Saves | 1 (FREQ 001) | n/a |
| Link clicks | 0 | 0 |

Raw numbers: `posts/instagram/baseline_2026-11-29.json`.

## Diagnosis

1. **Viewers leave in the first seconds.** Reels run 45 s. Average watch time was 1 to 16 s (FRAMES 1 s, AXIOM 3 s, RUN 9 s, BEARING 10 s, PRESENCE 16 s). On Facebook, 110 of 534 views lasted 3 seconds and none lasted a minute. Meta shows every new reel to a small test group of non-followers first; with this hold, no reel earns a second wave.
2. **Nothing gets sent.** Zero shares across both apps. Mosseri names sends per reach as the strongest signal for reaching non-followers (Jan 2025, repeated in his 2026 ranking series). Reach therefore stops at the test burst: 120 to 245 views, then flat.
3. **The profile doesn't convert.** The Instagram Name field is empty, so search can only match "ndchvision". The first bio link sends people to TikTok. About 1,100 views across both apps produced 3 profile visits.
4. **Each idea is split across several posts.** Most ideas go out two or three times within hours (reel, symbol photo, a second reel). The extras get 1 to 9 views and dilute the account's average. Stories get 0 to 1 views.
5. **FREQ holds attention best but is barely distributed.** FREQ 001: 6 views but 1 min 6 s average watch, 10 interactions and the only save. It's the best evidence of a format that holds people.

What isn't the problem: reach to strangers. 71 to 97% of views already come from non-followers, and the Facebook page is "Recommendable".

## Rules

### Hook (first 3 seconds)
- Frame one shows a moving subject and the hook line on screen. No fade from black, no establishing shot (already engine law from NDCH_033; holds for every post).
- The hook line is a situation the viewer has lived, 8 words or fewer, readable with the sound off.
- **Test hooks before posting to followers.** For each new reel, post 2 Trial Reels with different openings (line, image or cut). After 24 hours, share the one with the higher average watch time to followers.
- **Target:** average watch time at least 40% of the reel's length (18 s on a 45 s reel), and a skip rate under 50%.
- **Length is open for testing.** If 45 s keeps holding under 30%, trial a 20 to 25 s cut of the same reel. Variable length is a noted engine change in `docs/EXPRESS.md`.

### Made to be sent
- Each reel is about one situation a viewer could forward to a named person ("the friend who always…"). A line that's only quotable isn't enough.
- The caption may close with an open invitation to send or reflect. It must never ask people to comment a specific word or emoji, which Meta classes as engagement bait and down-ranks.
- **Explain, don't only quote.** The fastest-growing peers explain an idea; pure quote-card accounts are flat or shrinking. Any quote names its source (book and passage), because misattributed stoic quotes are the genre's most common complaint.

### One idea, one post
- Each idea goes out once per platform, as a reel. Drop the same-day symbol photo and second versions. A symbol still can return weeks later as a carousel slide inside a later post.
- Share each reel to Stories with a poll or question sticker (already in the Instagram playbook).
- Post 3 to 5 reels a week across NVS films, FREQ and REALMS, and never leave a week empty. Buffer's 2.1M-post study found about 12% more reach per post at 3 to 5 a week than at 1 to 2. This is an internal target only: never promise a schedule in public copy.

### Profile
- **Instagram Name field:** brand plus searchable words, e.g. `NDCH · Stoic Films & Affirmations` (64 characters max; the name can change only twice in 14 days).
- **First link:** the newest film or FREQ track on ndchvision.com, not another platform.
- **Pins:** the reel with the best average watch time, the newest FREQ, and the newest film.
- **START HERE highlight:** three best reels and one line on what a follower gets.
- **Facebook page:** the public name is the legal name, "The Nkrumah Doctrine Cultural Holdings LLC". A short brand name with a keyword is easier to find and remember. Name changes are reviewed by Meta.

### Hashtags and keywords
- Every post carries hashtags, never more than 5. Instagram enforces 5 per post and reel (Dec 2025); Facebook's guidance is also at most 5. The Week of Dec 1 Facebook captions carry 11 and should drop to 5.
- Hashtags label the topic; Mosseri says they don't add reach. Searchable words in the first caption line and on screen do more, and since July 2025 they also show in Google results.

### FREQ
- Lead with FREQ clips that use the strongest 10 to 15 s of the track. Give each its own reel and point to the full video.
- No health or healing claims (432 Hz, "heals", "rewires"). Meta withholds recommendations from exaggerated health claims. Current FREQ copy is clean; keep it that way.

### Collabs
- Each month, invite 1 or 2 small adjacent creators (philosophy explainers, ambient or affirmation music, under about 50K followers) as Collab on a reel. Emplifi's H1 2026 data: accepted collabs earned about 5x the interactions of normal posts for brands under 10K followers.
- **Their yes first:** every invite, DM and follow.

### Facebook
- Post reels natively in Business Suite. Check that each cross-post plays as a video on the page.
- Ask the page assistant (in the dashboard) one question a week: why did this reel's 3-second views drop?

## Measure

Log every reel in `posts/instagram/REEL_STATS.md` at 24 h and 72 h, as now. The four numbers that decide:

1. **Average watch time as % of length:** target 40% or more.
2. **Shares per 100 accounts reached:** target 1 or more; today it's 0.
3. **Profile visits per 100 viewers:** target 2 or more; today it's about 0.3.
4. **Follows per week:** today it's about 0.

Change one variable at a time (hook, length or caption), so each test says something.

## Tools

Ranked by usefulness; none installed yet:

1. **A small exporter of our own** that reads per-reel `views`, `reach`, `shares`, `saved`, `ig_reels_avg_watch_time` and `reels_skip_rate` from the official Instagram Graph API into `posts/instagram/`. Needs a Meta app and a token that only the owner sets up; tokens never go in the repo. Reference pattern: IvanBBaev/instagram-mcp (MIT, early). Peer numbers come from the API's Business Discovery, the terms-compliant route.
2. **ffmpeg checks before posting:** `select='gt(scene,0.3)'` for time to first cut and `silencedetect` for dead air at the start. PySceneDetect (BSD-3) if more is needed.
3. **Postiz** (gitroomhq/postiz-app, AGPL-3.0): open-source scheduler on the official APIs. Worth it only once posting is automated; setup is heavy (Docker, Postgres, Redis, Temporal).

**Avoid** scrapers and private-API tools (instaloader, instagrapi, instagram_monitor). They break Instagram's terms and put the brand account at risk of a ban.

## Sources (checked Nov 29 to 30, 2026)

- Instagram, breaking through at any size (Feb 26, 2025): https://creators.instagram.com/blog/helping-creators-of-all-sizes-break-through
- Instagram Trial Reels (Dec 10, 2024): https://creators.instagram.com/blog/instagram-trial-reels
- Instagram originality (Apr 30, 2026): https://creators.instagram.com/blog/rewarding-original-creators-on-instagram
- Instagram recommendation guidelines: https://creators.instagram.com/recommendations-and-originality
- Mosseri on ranking signals (Jan 22, 2025): https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/
- Single-word comment CTAs (Jun 5, 2024): https://www.socialmediatoday.com/news/instagram-clarifies-advice-on-single-word-ctas-and-longer-reels/718151/
- 5-hashtag limit (Dec 2025): https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/
- Facebook unoriginal content (Jul 14, 2025): https://creators.facebook.com/blog/combating-unoriginal-content
- Buffer, posting frequency (Aug 13, 2025): https://buffer.com/library/how-often-to-post-on-instagram/
- Buffer, reel length (Nov 12, 2026): https://buffer.com/library/instagram-reels-length
- Emplifi, collabs (Sep 15, 2026): https://emplifi.io/resources/instagram-collaborations-boost-organic-engagement/
- Meta Instagram API changelog: https://developers.facebook.com/docs/instagram-platform/changelog

### Low confidence
- Mosseri's 2026 order of metrics (sends per reach, then likes per reach, then watch time) comes from a secondary write-up.
- Peer follower counts are third-party estimates.
- Peer hooks and lengths are unverified; the critique round planned for Dec 2 checks them first-hand.
