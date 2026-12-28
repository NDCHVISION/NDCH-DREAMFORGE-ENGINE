# FREQ 006 · upload prompt

Written Dec 24, 2026. It replaces the Dec 23 prompt, which put the 3-minute cut on Instagram and TikTok. Paste the block into Claude desktop on the PC that holds the render, once the final render has finished.

```text
Get NDCH FREQ 006, I WAKE UP WITH PURPOSE AND FINISH WITH PRIDE, ready for Fri Jan 1, 2027 (Central time) unless I give you a new date. This replaces the Dec 23 prompt: Instagram and TikTok get the Short, not the 3-minute cut.

STOP and tell me if any of these is missing. Never use the rough preview.
- The four files below, cut from the final render over the 16 Hz binaural mix, with a passing FREQ QC and Gemini review.
- The large-text covers, vertical and horizontal, with the NDCH logo. The hub only has the older marble ones.
- A clear slot: ARTIFACT 014 STRUCK is set for Jan 1, 11:00 AM on every account and stays there. If anything else is set within two hours of a FREQ 006 post, ask me before you schedule.

FILES (keep these exact names, never an id or "final_v2"):
- FREQ_006_I_WAKE_UP_WITH_PURPOSE_AND_FINISH_WITH_PRIDE_youtube.mp4: full song, 16:9
- FREQ_006_I_WAKE_UP_WITH_PURPOSE_AND_FINISH_WITH_PRIDE_short.mp4: 9:16, 60 s or less
- FREQ_006_I_WAKE_UP_WITH_PURPOSE_AND_FINISH_WITH_PRIDE_cut3m.mp4: 9:16, under 3:00
- FREQ_006_I_WAKE_UP_WITH_PURPOSE_AND_FINISH_WITH_PRIDE_hook.mp4: 9:16, 15 to 25 s, kept for a later YouTube slot

THE SHORT
- It opens on the sung line from frame one: voice, picture and caption all there, no fade-in, no title card, no quiet intro. The caption code in edit.py can leave the very first frame blank, so force the first caption on.
- The last frame runs into the first, so it loops.
- Suggested cut, a starting point to check by ear: start at 1:55.125 (frame 2763), 1392 frames, 58.0 s, ending at 2:53.125. That is 29 full bars. It opens inside the gold kaleidoscope, goes through the night sprint and the finish line, and both ends land just before a bar. If the first word is clipped or the line isn't sung there, move the start by whole bars (48 frames).
- freq:qc does not test the Short's opening or loop. Check both yourself: pull the first and last frames, look at them, and listen to the join.
- 1080x1920, H.264, 10 Mbps or more, -14 LUFS (within 1), true peak -1 dBTP or lower.

COPY: posts/freq/006_I_WAKE_UP_WITH_PURPOSE_AND_FINISH_WITH_PRIDE.json in NDCHVISION/NDCH-DREAMFORGE-ENGINE. Use it word for word, first comments included.

SCHEDULE, in this order (YouTube first, so its link exists):
1. YouTube full song, 7:00 AM: the _youtube file, horizontal cover, playlist NDCH FREQ, video location Panathenaic Stadium. Save its link.
2. YouTube Short, 12:00 PM: the _short file, vertical cover, playlist NDCH FREQ, Related video = the full song, video location Panathenaic Stadium.
   Title: FREQ 006 | I WAKE UP WITH PURPOSE 🌅 #affirmations #morning
   Description: the full song's description, with "Full track: <link>" after "Say it back."
3. Instagram, 7:15 AM: the _short file, vertical cover.
4. TikTok, 7:15 AM: the _short file, vertical cover. Check the account is @ndchvision first. A scheduled TikTok can't be edited, so get the caption right before you confirm.
5. Facebook, 7:15 AM: the _cut3m file, vertical cover.
6. X (@ndch_vision), 7:15 AM: the _short file.

On 3 to 6:
- Where the caption says "search NDCH FREQ 006", use the full song's exact YouTube link instead. If the link doesn't exist yet, leave the search line and add the link once it does. On X, keep the search line in the post and put the link in a reply.
- Location tag: Panathenaic Stadium. If it isn't listed, Kallimarmaro. If neither shows, leave it blank and tell me. Check Instagram's tag on the live post, because Meta dropped it on 005.
- Within a minute of going live, post the first comment, then a second one with the full song's link.

Leave the _cut3m and _hook files off YouTube for now. One song gets at most 2 YouTube uploads in 7 days, so the next one waits until after Fri Jan 8, on a day with no other YouTube upload. Ask me for the date.

Show me each post for my OK before you confirm it, then list the exact times and links.
```
