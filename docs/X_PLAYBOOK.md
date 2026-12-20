# X playbook: @ndch_vision

How NDCH posts on X. Written Dec 19, 2026, from Max Levoshin's X Article "How to grow on X when nobody knows you exist" (https://x.com/maximlevoshin/status/2134111191274328459, Dec 2026), filtered through NDCH's own rules. It sits under `GROWTH_PLAYBOOK.md` and `docs/CADENCE_AND_TREND_RULES.md`; where they disagree, those files win. This file replaces the X line in `docs/OFFSITE_DISTRIBUTION.md` ("text post, no video").

Source caveat: the article is one creator's account (a dad-and-founder voice, chart memes, about 1,700 posts in nine weeks). His numbers are his own and are picked from what worked. His readings of X's open-source ranking code (the values below) change week to week; treat them as directions, not constants. Nothing here is verified first-hand on our account yet.

## What X's feed does (per the article, as of Dec 18, 2026)

- **48 hours, then gone.** For You drops posts older than 48 hours before scoring them.
- **A door for small accounts.** Accounts at 50,000 followers or fewer get an early push on **original posts** only. Replies and reposts don't get it. The first couple of hundred views are that push.
- **Posting close together dilutes.** In one person's feed, a second post from the same account in a short window scores about 63% of the first, and less after that.
- **Shares beat likes.** A copied link or a send weighs far more than a like (the article puts one copied link at about 28 likes). The post that wins is the one a few people send, not the one many people nod at.
- **Replies between people who follow each other weigh about 4x an ordinary reply.**

## Rules for @ndch_vision

1. **Upload video natively.** NVS reels, MOTICLIPS, FREQ and REALMS hook clips go up as X video, never as a YouTube or TikTok link. Native original posts are the only ones that get the small-account push. The full-version YouTube link goes in **the first reply** under the post (same as the first-comment rule), never in the post itself. The article found no link penalty in the code, but none of the author's posts with a link passed 100K.
2. **One post, then space.** At most 2 original posts a day on X, at least 4 hours apart, so the second isn't scored down against the first. Hard rules 1 to 4 in the cadence file still apply.
3. **The first 2 hours are by hand.** The comment-reply automation stays on Instagram and TikTok. On X, replies are written by a person in the first 2 hours after a post goes live, even if that's 10 minutes. Ask a question back ("which line hit?", "who's this for?") rather than "thanks". Bot replies get spotted on X, and one caught reply makes every real one look suspect.
4. **Send test before scheduling.** Each X caption finishes the sentence: *someone sends this to ___ because ___.* If it can't be finished, rewrite the line (see hook-lab section 11).
5. **Quote climbing posts, not dead ones.** Once a day, quote one post in the NDCH lane (stoicism, discipline, music, AI video) that is under about 2 hours old and still climbing. Add one plain sentence that stands alone, takes a side, and fits only that post. Never "interesting perspective". Stay to answer the first replies. Same voice rules as every caption: copy lint passes (`npm run copy:lint`), and 💪 never a heart.
6. **Pinned post: the brand in four lines.** Not a personal intro: NDCH never reads as the creator's story and stays apart from the MD identity. Four lines: a fact with a number, what NDCH is in two words, what it makes with the odd detail left in, who it's for. Repost it with one line changed if it dies; the article's same four lines got 1.9K views one day and 177K nine days later.
7. **Hashtag test (owner decides after).** The article says no hashtags on X; the house rule is hashtags wherever the platform allows. Run a test instead of switching: alternate 0 and 2 hashtags across the next 20 X posts, then compare 7-day views and profile visits. Until the owner rules on the result, the house rule stands for every other post.
8. **Premium.** X's creator payouts need Premium and count only Premium viewers' impressions of original posts in the home timeline (replies don't count). NDCH is nowhere near the entry bar. Check status in Creator Studio once, then forget it; never plan around the money.

## Pinned post drafts (owner picks or rewrites; none is posted yet)

All four pass copy lint (no em dashes, no promises, no banned phrases).

A
```
36 films. Zero faces you'd know.
Stoic visuals.
Made for the hour nobody sees you train.
If you're still up at 5am, this is yours.
```

B
```
Every song carries a frequency underneath it.
Affirmations and stoicism.
Built from code, sound and long nights.
For the ones who move before they feel ready.
```

C
```
One frame at a time since 2026.
Visual philosophy.
Films about holding the line when no one claps.
For anyone carrying something heavy alone.
```

(The film count in A is the current NVS number; update it before posting.)

## Measure

Log X posts in the weekly trend check (`docs/trend_checks/`) once @ndch_vision has 10 posts: 7-day views, profile visits and follows per post, and the hashtag test split. Same thresholds as the other accounts.
