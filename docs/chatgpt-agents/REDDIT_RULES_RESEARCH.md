# Subreddit rules check (research only, no posting)

`docs/OFFSITE_DISTRIBUTION.md` says its subreddit table is "unchecked candidates; read each sidebar before the
first post." This brief gets that done in one pass.

**Mode:** Perplexity (the owner's research pick), or ChatGPT agent mode / deep research. Astra isn't needed: this is
reading web pages, not watching video.

**Hard limits for the agent:** read only. Don't sign in, comment, post, vote, message moderators or create an
account. The hub's one-account, one-human rule and the no-scrapers rule stand.

## Prompt (paste as is)

```
Research task, read-only. Do not sign in, post, comment, vote or message anyone.

For each subreddit below, read its current rules (sidebar, rules page, wiki or pinned posts) and fill one table row. Use only what the subreddit itself states; if a rule is not written down, write "not stated". Note the date you checked.

Subreddits: r/Scams, r/privacy, r/cybersecurity_help, r/techsupport, r/personalfinance, r/povertyfinance, r/FinancialPlanning, r/Frugal, r/Watches, r/handbags, r/RealEstate, r/whatisthisthing, r/SunoAI, r/aivideo, r/AImusic, r/binauralbeats, r/isochronic, r/aiArt, r/StableDiffusion, r/mythology, r/Stoicism, r/GetMotivated

Columns:
1. Subreddit and approximate member count
2. Self-promotion: allowed / weekly thread only / ratio rule (say the ratio) / banned
3. Links to your own YouTube or Instagram: allowed / profile only / banned
4. AI-generated content: welcome / must be flagged (say the flair) / banned
5. Account limits: minimum account age or karma, if stated
6. Native video upload allowed: yes / no
7. Best fit for: answering questions in comments / posting own work / neither
8. Exact rule text for anything about self-promotion or AI (quote one short line, under 15 words) and the link to it

After the table, list in three groups:
- Safe for posting our own AI-made music and video (native upload, AI welcome).
- Comment-only (help people in threads, no links; the profile does the work).
- Avoid (self-promotion or AI banned, or strict enough that a removal is likely).

Write in plain language. No em dashes.
```

## Where results go

Give the table to Claude. Claude adds it to `docs/OFFSITE_DISTRIBUTION.md` as the checked rules (with the date and
source links), moves "Avoid" subs out of the plan, and leaves posting to the owner's account and the warm-up
schedule already in that file.
