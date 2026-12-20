# Off-site distribution: Reddit and other high-traffic sites

Plan for sending outside traffic to the NDCH channels (links: `posts/CHANNEL_LINKS.md`). Written Dec 14, 2026. Sits under `GROWTH_PLAYBOOK.md`; where they disagree, the playbook wins.

## Ground truth before any posting

- **The problem is still hold, not reach.** The playbook baseline: most viewers leave at 0:01 on TikTok, 71 to 97% of views already come from strangers. Outside traffic sent to a video that loses people in one second is wasted. Off-site work pays most on the pieces that already hold (FREQ, the best REALMS, Tech explainers).
- **Reddit punishes link-droppers.** Subreddits set their own rules and many filter new or low-karma accounts that post links. Common guidance is 90/10: at most one post in ten about your own work. r/Stoicism's rules forbid posting your own YouTube videos outright.
- **AI content is the dividing line.** General communities (philosophy, music, animation) are often hostile to AI-made work and will remove or bury it. AI-native communities welcome it. Route accordingly, and disclose AI use everywhere ("made with AI tools, then edited by hand").
- **One account, one human.** No second accounts, no upvote swaps, no scheduled link blasts, no scrapers (hub rule). Reddit links alt accounts by device and network and bans all of them.
- **Brand safety.** NDCH stays separate from the MD identity. The Reddit account should not be the personal one, and posts never mention medicine.

## Where each channel fits

| Channel | Best-fit communities (check each sidebar before posting) | How to show up |
| --- | --- | --- |
| NDCH Tech (scams, privacy, security) | r/Scams, r/privacy, r/cybersecurity_help, r/techsupport | Answer live "is this a scam?" threads in plain English, fully, in the comment. No link. The profile carries the channel. This is the highest-yield Reddit fit NDCH has: questions arrive daily and an answer that saves someone money gets upvoted. |
| NDCH Finance (math of money) | r/personalfinance, r/povertyfinance, r/FinancialPlanning, r/Frugal | Same method: work the math in the comment (a loan, a car payment, a tax bracket). Mostly no-promo subs. Profile link only. |
| NDCH Luxury (cost and value) | r/Watches, r/handbags, r/RealEstate, r/whatisthisthing (resale value threads) | Resale and depreciation numbers in comments. Weekly self-promo threads where they exist. |
| FREQ / REALMS (AI music, binaural) | r/SunoAI, r/aivideo, r/binauralbeats, r/isochronic, r/AImusic | Native video upload (not a YouTube link) with the protocol in the post: base Hz, beat Hz, intended use. AI-native subs accept the work as what it is. |
| NVS reels, MOTICLIPS, THE RECALL | r/aivideo, r/aiArt, r/StableDiffusion (process posts), folklore and mythology subs (e.g. r/mythology) for Anansi | The anime and photoreal in-house renders are competitive inside AI-video communities. THE RECALL gives Akan folklore a home outside AI subs, as a story post, disclosed as AI-made. |

## Creative formats that earn the click

1. **The question is the post.** Lift the hook line into a discussion title, put the full idea in the text, and the video in a comment only where allowed. Example for r/GetMotivated-type subs: "What do you keep carrying alone that you could set down?" (THE RECALL S2 closing line). The thread does the work; the profile collects the curious.
2. **Process breakdowns in AI communities.** "Code-only anime music video, no paid video model: how it was built" on r/aivideo, with a before/after (the 3-day engine-v2 render vs the code-only one). Decision needed first: this reveals part of the pipeline, which the site rule ("no one needs to know how it works") was written to avoid. Breakdowns can stay at the level of look and craft without showing the repo.
3. **Protocol cards for binaural tracks.** One clean image per FREQ track: base frequency, beat frequency, session length, best use. Utility gets saved and shared where a plain song post would not.
4. **Scam-of-the-week from real threads.** Tech turns the most common scam pattern seen in r/Scams that week into a Short, then answers the next thread with the explanation (link only if the sub permits). Content and community feed each other.
5. **The numbers people argue about.** Luxury and Finance post one hard number as a discussion ("A $90k truck at 9% for 84 months costs this much"), shown fully in text, with the video as optional depth.

## Beyond Reddit, by yield

1. **Pinterest.** Search-driven and long-lived: a pin can bring traffic for months, every pin can carry an outbound link, and AI art is ordinary there. The 1:1 symbols, RECALL slides, MOTICLIPS stills and Luxury visuals all fit. Lowest effort per click of anything here. Start with one board per series.
2. **Streaming for FREQ / REALMS.** "Binaural beats", "focus music" and "sleep frequency" are heavy search terms on Spotify, Apple Music and YouTube Music. Distribution (e.g. DistroKid) costs a yearly fee; confirm the Suno plan's commercial terms for each track before release.
3. **Quora.** Long-tail Google traffic for Finance and Tech answers. Same rule as Reddit: the full answer in the post, the link as a source.
4. **Threads and X.** Already open. Threads: use the reel's single line as a text post, reply to larger accounts in the niche with a substantive point, and let the profile link work. X: native video and the rules in `docs/X_PLAYBOOK.md` (Dec 19, 2026), which replace the text-only approach there.
5. **Facebook groups.** Scam-awareness and personal-finance groups, with the same answer-first method.

Skipped as low yield for now: Medium and Substack (no audience to start from), Product Hunt (not a product), Hacker News (only for a code-tool release, and that reveals the pipeline).

## Account warm-up (Reddit)

- One account, brand-neutral name, created now so it ages.
- Weeks 1 to 2: comments only, in the Tech and Finance subs, no links. Goal: real answers and a few hundred comment karma.
- Week 3 on: first native posts in AI-native subs (r/SunoAI, r/aivideo), where self-made work is the point.
- Keep promo at 10% or less of total activity. Track it in `posts/offsite/log.json` (date, sub, type, link or not, result).
- If removals start, stop and read the removal reason. Check visibility in r/ShadowBan if posts get zero engagement.

## Measure

Off-site is judged on what it sends, not what it gets on Reddit: YouTube Analytics traffic source "External" and Pinterest outbound clicks, weekly. Pass bar after 6 weeks: external traffic is a steady line in YouTube's sources for at least one channel. Drop any site that sends nothing after 4 weeks of honest effort.

## Sources (checked Dec 14, 2026)

- Redship, Reddit self-promotion rules 2026: https://redship.io/blog/reddit-self-promotion-rules
- r/Stoicism rules (own YouTube videos not allowed), via redlib mirror: https://redlib.hackliberty.org/r/stoicism
- Postiz, why Reddit removes posts: https://postiz.com/blog/why-reddit-removes-posts-and-how-to-prevent-it

Subreddit rules in the table above are unchecked candidates; read each sidebar before the first post.
