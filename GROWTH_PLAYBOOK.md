# Growth playbook: Instagram, Facebook, TikTok and YouTube

Why NDCH isn't growing yet, what to change, and how to measure it. Built from each account's own insights (Instagram and Facebook read Nov 29, 2026; TikTok and YouTube read Nov 30, 2026), each platform's own guidance and a peer benchmark. `INSTAGRAM_PLAYBOOK.md` holds the per-post routine; this file sets the priorities above it. Where the two disagree, this file wins.

Off-site distribution (Reddit, Pinterest, streaming, Quora) is planned in `docs/OFFSITE_DISTRIBUTION.md`; canonical channel links live in `posts/CHANNEL_LINKS.md`.

X (@ndch_vision) has its own rules in `docs/X_PLAYBOOK.md` (Dec 19, 2026).

Posting rhythm, spacing between cuts of the same piece and the weekly trend check are hard rules in `docs/CADENCE_AND_TREND_RULES.md` (Dec 10, 2026).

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

| | TikTok @ndchvision | YouTube @NDCH-v9b |
| --- | --- | --- |
| Followers or subscribers | 429 (net −1) | 9 (+2) |
| Views | 575 (down 83% on the 28 days before) | 132 (127 from Shorts) |
| Holds attention | 1.7 to 6.3 s average watch; most viewers leave at 0:01 | 35% of Shorts views stayed to watch |
| Where views come from | For You 89.5%, search 0.7% | Shorts feed 51%, search 7% |
| Profile | Name "YNDCH", no keywords, no link | Auto handle, no links, features off-brand channels |

Raw numbers: `posts/instagram/baseline_2026-11-29.json` (Instagram and Facebook) and `posts/instagram/baseline_tiktok_youtube_2026-11-30.json`.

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
- **If the Trial toggle is missing.** Trial Reels usually needs 200 or more followers, and the account has 64. Until the toggle appears, post opening A as a normal reel, then opening B of a different song in the next slot, and compare average watch time as a share of each reel's length. This is a weaker test: the two songs, days and audiences differ, so treat one result as a hint and act only on a pattern that repeats.
- **Check every opening with `.claude/skills/hook-lab`** before posting: its 8 checks on the plan, and `hook_frames.sh` on the render (fails a static first 3 seconds).
- **Research from outliers, not averages**: before a concept, run hook-lab section 8 (`outlier_scan.py`) on the niche and tear down only the videos that beat their own channel's median by 3x or more.
- **Target:** average watch time at least 40% of the reel's length (18 s on a 45 s reel), and a skip rate under 50%.
- **Length is open for testing.** If 45 s keeps holding under 30%, trial a 20 to 25 s cut of the same reel. Variable length is a noted engine change in `docs/EXPRESS.md`.

### Reels, TikTok and Facebook cuts (REALMS and FREQ)
- **Open on the hook.** No Reels, TikTok or Facebook cut opens on an intro or a full-screen title card. Frame one has movement and the sung hook line on screen; the series tag sits small in a corner. YouTube full versions keep the title card.
- REALMS: `release.cut3m.start` and `release.hook.start` in `realm.json` sit on the start of a sung hook line, and `npm run realms:qc` fails a cut that doesn't. FREQ: give `scripts/freq_captions.py` a `--cut3m` and `--hook-clip` window that starts on a hook line's caption (it refuses one that doesn't, and shows that line from frame one with no fade-in), render the cuts with `scripts/freq_visual_render.py --fade-in 0.05`, and pass them to `npm run freq:qc` as `--cut3m` / `--hook`, which fails a cut that doesn't open on the hook.
- **One hook clip per song.** A 15 to 25 s vertical clip of the strongest hook (`_hook`), captions on, ending on a clean fade back into its first frame. It goes out as its own reel that points to the full video.
- **Frame rate:** 24 or 30 fps only, never 23.976 or 46. Time beats in seconds, not frames per beat.

### Made to be sent
- Each reel is about one situation a viewer could forward to a named person ("the friend who always…"). A line that's only quotable isn't enough.
- The caption may close with an open invitation to send or reflect. It must never ask people to comment a specific word or emoji, which Meta classes as engagement bait and down-ranks.
- **Explain, don't only quote.** The fastest-growing peers explain an idea; pure quote-card accounts are flat or shrinking. Any quote names its source (book and passage), because misattributed stoic quotes are the genre's most common complaint.

### One idea, one post
- Each idea goes out once per platform, as a reel. Drop the same-day symbol photo and second versions. The reel's five-slide carousel follows about 10 days later (`INSTAGRAM_PLAYBOOK.md`, Page rules 3 to 5).
- Share each reel to Stories with a poll or question sticker (already in the Instagram playbook).
- Post 3 to 5 reels a week across NVS films, FREQ and REALMS, and never leave a week empty. Buffer's 2.1M-post study found about 12% more reach per post at 3 to 5 a week than at 1 to 2. This is an internal target only: never promise a schedule in public copy.

### Profile
- **Instagram Name field:** brand plus searchable words, e.g. `NDCH · Stoic Films & Affirmations` (64 characters max; the name can change only twice in 14 days).
- **First link:** the newest film or FREQ track on ndchvision.com, not another platform.
- **Pins:** on Instagram, one per lane (`INSTAGRAM_PLAYBOOK.md`, Page rule 7). Elsewhere, the reel with the best average watch time, the newest FREQ, and the newest film.
- **Highlights:** START HERE (three best reels and one line on what a follower gets), FILMS, FREQ, REALMS.
- **Facebook page:** change the name to "NDCH" (checked Dec 23, 2026: not done yet, the page still shows the old LLC name; Meta locks a name for 60 days). Current plan: `docs/FACEBOOK_SPRINT_2026-12-24.md`.
- **No "LLC" anywhere public.** The Washington LLC was dissolved in Nov 2026, so NDCH currently has no registered entity. Use "NDCH" on every platform, post, cover and caption, and never "The Nkrumah Doctrine Cultural Holdings LLC", until a new entity is formed.

### Hashtags and keywords
- Every post carries hashtags, never more than 5. Instagram enforces 5 per post and reel (Dec 2025); Facebook's guidance is also at most 5. The Week of Dec 1 Facebook captions carry 11 and should drop to 5.
- Hashtags label the topic; Mosseri says they don't add reach. Searchable words in the first caption line and on screen do more, and since July 2025 they also show in Google results.

### FREQ
- Lead with FREQ clips that use the strongest 10 to 15 s of the track. Give each its own reel and point to the full video.
- No health or healing claims (432 Hz, "heals", "rewires"). Meta withholds recommendations from exaggerated health claims. Current FREQ copy is clean; keep it that way.

### Collabs
- Each month, invite 1 or 2 small adjacent creators (philosophy explainers, ambient or affirmation music, under about 50K followers) as Collab on a reel. Emplifi's H1 2026 data: accepted collabs earned about 5x the interactions of normal posts for brands under 10K followers.
- **Their yes first:** every invite, DM and follow.

### Comments on other accounts
- About 10 minutes a day of real comments on the accounts in `docs/COMMENT_ROUTINE.md`. No bots. The owner approves every line.

### Facebook
- Post reels natively in Business Suite. Check that each cross-post plays as a video on the page.
- Ask the page assistant (in the dashboard) one question a week: why did this reel's 3-second views drop?

### TikTok
TikTok is where reach already happened (AXIOM 2.7K views, Forged in the Dark 8.4K), and where it was lost: both held viewers about 2 seconds on a 40 s video, 0.2 to 0.4% watched to the end, and the next posts got 30 to 116 views. TikTok names finishing a video as a strong signal and says follower count and past hits are not direct factors, so each post starts from zero on its own hold.
- **The Hook rules above apply first.** TikTok's retention chart drops at 0:01 on every post read; the first frame decides everything.
- **Target:** average watch time at least 30% of length and "Watched full video" above 5%. Trial a 15 to 25 s cut of the next film before any other change.
- **Name and bio:** display name `NDCH | Stoic Films` (searchable words, not "YNDCH"); bio line with the words people search ("stoic", "affirmations", "discipline"). Search is 0.7% of views today, yet "forged in the dark" already brings 9% of that video's views.
- **Link:** a clickable website link needs 1,000 followers on a personal account (we have 429). A Business account may unlock it sooner but limits trending sounds; NDCH uses its own audio, so the cost is low. Until then, write ndchvision.com as plain text in the bio.
- **Captions:** one or two sentences, the idea first, then at most 5 hashtags. NVS_011 and NVS_012 ran far longer.
- **Pins:** keep AXIOM and Forged in the Dark (they earned the follows); swap the third for the newest post that beats them on average watch.
- **Shares:** TikTok's 91 shares (86 on PRESENCE from 30 views) don't match its views and are likely our own cross-posting. Don't treat them as a signal.

### YouTube
Shorts are the channel: 127 of 132 views. Only 35% of them stayed past the first seconds; creator-reported norms put healthy at about 60 to 70% (no official YouTube benchmark exists). Long-form FREQ 001 got 9 impressions, so YouTube hasn't tested it yet.
- **The Hook rules above apply first.** Target: stayed to watch 60% or more.
- **Titles:** the hook line, in searchable words, before the number and hashtags. Today's "### | WORD 🧭 #philosophy" form gives search nothing to match.
- **Handle:** replace the auto handle `@NDCH-v9b` with a clean one (e.g. `@ndchvision` if free), so it matches the other platforms.
- **Channel page:** add ndchvision.com under Links, and remove the Finance, Luxury and Tech channels from "More from NDCH". They send viewers away from the brand.
- **Long-form:** finish phone verification so custom thumbnails work; then each FREQ video gets a title and thumbnail that match what plays in its first 30 seconds (YouTube's own advice for keeping viewers past the intro).
- **Link each Short to its full video** (FREQ Short to the FREQ track), so Shorts viewers have somewhere to go.

## Measure

Log every reel in `posts/instagram/REEL_STATS.md` at 24 h and 72 h, as now. The four numbers that decide:

1. **Average watch time as % of length:** target 40% or more.
2. **Shares per 100 accounts reached:** target 1 or more; today it's 0.
3. **Profile visits per 100 viewers:** target 2 or more; today it's about 0.3.
4. **Follows per week:** today it's about 0.

Change one variable at a time (hook, length or caption), so each test says something.

For TikTok and YouTube, log the same post at 72 h with:

5. **TikTok average watch time as % of length:** target 30% or more, and "Watched full video" above 5%. AXIOM held about 5% and 0.4%.
6. **TikTok new followers per post:** the last five posts earned 0.
7. **YouTube Shorts stayed to watch:** target 60% or more; today it's 35%.
8. **YouTube subscribers per 100 engaged views:** today about 3.

## Tools

Ranked by usefulness; none installed yet:

1. **A small exporter of our own** that reads per-reel `views`, `reach`, `shares`, `saved`, `ig_reels_avg_watch_time` and `reels_skip_rate` from the official Instagram Graph API into `posts/instagram/`. Needs a Meta app and a token that only the owner sets up; tokens never go in the repo. Reference pattern: IvanBBaev/instagram-mcp (MIT, early). Peer numbers come from the API's Business Discovery, the terms-compliant route.
2. **ffmpeg checks before posting:** `select='gt(scene,0.3)'` for time to first cut and `silencedetect` for dead air at the start. PySceneDetect (BSD-3) if more is needed.
3. **Postiz** (gitroomhq/postiz-app, AGPL-3.0): open-source scheduler on the official APIs. Worth it only once posting is automated; setup is heavy (Docker, Postgres, Redis, Temporal).

**Avoid** scrapers and private-API tools (instaloader, instagrapi, instagram_monitor). They break Instagram's terms and put the brand account at risk of a ban. The same goes for engagement bots (InstaAddict, GramAddict and the like): see `docs/COMMENT_ROUTINE.md`.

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

- TikTok, how it recommends videos (Jun 18, 2020): https://newsroom.tiktok.com/en-us/how-tiktok-recommends-videos-for-you/
- TikTok recommendation system: https://www.tiktok.com/transparency/recommendation-system/?lang=hi
- YouTube, content performance (stayed to watch, engaged views): https://support.google.com/youtube/answer/12220281?hl=en
- YouTube, audience retention and key moments: https://support.google.com/youtube/answer/9314415
- Buffer, TikTok bio link (Dec 9, 2025): https://buffer.com/library/how-to-put-a-link-in-tiktok-bio/
- Stan, TikTok link requirements (Sep 16, 2026): https://stan.store/blog/tiktok-link-bio-requirements-2026-guide/
- Vidpal, Shorts retention norms (Oct 23, 2026): https://www.vidpal.ai/blog/good-retention-rate-for-youtube-shorts-benchmarks-2026

### Low confidence
- TikTok business-account link access: Buffer says it needs proof of business registration under 1,000 followers; Stan says it comes regardless of followers. Check in the app before switching.
- The Shorts 60 to 70% norm is creator-reported, not YouTube's.
- TikTok and YouTube peer numbers weren't measured first-hand; the Dec 2 critique round should add them.
- Mosseri's 2026 order of metrics (sends per reach, then likes per reach, then watch time) comes from a secondary write-up.
- Peer follower counts are third-party estimates.
- Peer hooks and lengths are unverified; the critique round planned for Dec 2 checks them first-hand.
