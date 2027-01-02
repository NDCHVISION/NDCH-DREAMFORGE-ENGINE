# Profile note and reel sends

Two owner rules, Dec 28, 2026. The daily run in Claude follows this page. If the page and the run disagree, this page wins.

## 1. The profile note (the "one liner")

The bubble above the profile picture on Instagram @ndchvision. It is not the bio and not a first comment.

- **Never leave it empty.** Instagram clears a note after about 24 hours.
- **The line changes every 2 days.** On the second day the same line goes back up, so the bubble stays full.
- **The date picks the line.** Lines live in `posts/instagram/notes.json`; `npm run note` prints today's. Nobody has to mark lines as used.
- **If a note is already showing,** leave it when it is today's line. Replace it when it is the previous line. Leave it alone when the owner typed his own.
- **Style:** one plain, true thought about the reader's own life. 45 characters at most, or the bubble cuts it off. No slogans, no riddles.
- **New lines** go through ChatGPT Astra 6.3 first. Refill when fewer than 10 are left.

How: profile page, tap the bubble, type the line, Share. When a note is already up: tap it, Leave a new note. Audience stays on "followers you follow back".

## 2. Sending a new reel to friends

When a numbered reel goes live on Instagram and TikTok, it is sent by DM that evening with a short note.

**What gets sent:** numbered reels. FREQ, REALMS, MOTICLIPS, THE RECALL and art posts only when the owner asks. **Never more than two sends in seven days:** the calendar has posts most days, and a DM for each one would read as spam and can limit the account.

**The note:** `<number> | <TITLE>.`, the reel's own line, one question a person can answer in one line, 💪. It must not repeat the first comment. Astra 6.3 checks it. Notes live in `posts/sends.json`.

**Who gets it**
- **TikTok @ndchvision:** the fixed list of 82 friends, never everyone shown. On Dec 31, 2026 the "Send to friends" box grew from 93 to 334 names, because it now lists accounts we follow.
- **Instagram @ndchvision:** the small list of people and creator pages who already have a chat with us. Not everyone.
- **Skip list, both platforms:** our own accounts, brands, media, celebrities, business pages that never wrote back, and anyone the owner put on hold.
- **Anyone who asks to stop, or objects, comes off for good.** Tell the owner.
- Names and handles stay out of this repo, because it is public. They are kept in the owner's Claude scheduled task.

**Steps**
1. Confirm the reel is live on that platform and the signed-in account is @ndchvision. If it is not live, send nothing and tell the owner.
2. Look in the inbox for `<number> |`. Anyone who has it is skipped. This is also how an interrupted send is picked up.
3. **TikTok:** open the video, Share, the search icon, "Send to friends". The box takes 15 people at a time and may keep the last batch ticked, so clear those first. Pick by handle, type the note, check the count on the Send button, send, wait for "Sent to ...". Repeat.
4. **Instagram:** open the reel, Share. Search each exact handle, because names match several accounts. Check the number of chips, type the note, read the whole note back, then **Send separately** (never a group chat).
5. Check the inbox. Then tell the owner how many got it and who was missed.

**An entry marked `skipped` in `posts/sends.json` is never sent.**

**A send over the weekly limit** needs the owner's own request, recorded as `owner_override` in `posts/sends.json`. If a platform shows a warning, a limit or a "confirm it's you" screen, stop the DMs there and ask him.

**If a click or a page fails, look before trying again.** Never press Send twice on a guess.

**A reel with no note in `posts/sends.json`:** write one with Astra, show the owner, and send after his yes.

## Sent so far

| Reel | When | Instagram | TikTok |
| --- | --- | --- | --- |
| 034 ANECHOIC | Dec 28, 2026 | 28 of 28 | 79 of 82 |
| AXIOM, second version (owner asked) | Dec 29, 2026 | 28 of 28 | 80 of 80 |
| 035 BACKWASH (owner asked, over the weekly limit) | Dec 31, 2026 | 26 of 28 | 82 of 82 |
| STRUCK, art post (owner asked, over the weekly limit) | Jan 1, 2027 | skipped, resting the account | 82 selected, note seen in 75 chats |

Sends before this page: 029 PRESENCE, 030 RECEPTION, 031 SAME IRON and FREQ 002.
