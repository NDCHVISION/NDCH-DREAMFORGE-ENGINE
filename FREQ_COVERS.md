# FREQ covers

**One look for every FREQ cover (owner, Jan 1, 2027).** A figure from the film, the affirmation in large type, AFFIRMATIONS on a gold bar, the FREQ number, the NDCH emblem. It is the 005 idea toned down: ivory and NDCH gold instead of white and neon yellow. It replaces the black marble, which showed no person and did not say at a glance what the song is.

- **Make one:** `python3 scripts/freq_scene_cover.py NNN "LINE 1|LINE 2" horizontal|vertical SCENE.png OUT.jpg` (`--sun X,Y` and `--down` are explained in the script). Two lines, five words or fewer.
- **Only the scene, the two lines and the number change.** Same boxes, same colors, same emblem spot.
- **The scene:** one strong, grounded figure in the episode's landmark, light behind him. Try one facing the camera on 007: faces are common on covers that do well, and ours have all been from behind.
- **Checked by machine:** `npm run freq:qc` fails a release, and `npm test` fails any scheduled or posted kit from 005 on, whose emblem, FREQ or AFFIRMATIONS is off the approved pair (`assets/covers/templates/freq_look_*.jpg`). The title, the number and the figure still need a person's eye.
- **007 to 011:** their kits still hold the old marble covers. Each gets a new pair once its film has a scene to use; the check blocks release until then.
- **001 to 004** stay marble, as posted, unless the owner asks.
- Check every horizontal at 168 px wide. Keep the bottom right clear for the duration stamp.
- **Why this style (Jan 1, 2027):** Alpha Affirmations, the closest channel (affirmations over binaural beats), uses a figure, a bold short phrase and muted color. vidIQ's look at 500 breakout videos found a face on 69% and a median of five words. That shows what they share, not what causes views.

# Retired: the black marble covers

Kept for 001 to 004 only.

## Make a track's covers

Edit `freq/cover-request.txt` on main:

```
002
I AM ENOUGH
I AM|ENOUGH        ← optional; blank puts the last word on the gold line
any note           ← change it to request again
```

The **FREQ Cover** workflow then:
1. Sends the template, a mask over the two areas and a locked style prompt to the image model.
2. Pastes only the masked areas back onto the template.
3. Reads the result with OCR to confirm the track number and the title. It tries up to 3 times per format and keeps the best attempt.
4. Exports a 1920×1080 JPEG under 2 MB (YouTube) and a 1080×1920 JPEG (Reels, Shorts, TikTok).
5. Uploads both covers, every attempt and a report to the release `freq-cover-NNN`.

Nothing is posted or adopted automatically. Look at the covers, then copy the chosen pair into `assets/covers/` and point the track's post kit file at them. `npm run freq:qc` checks them with the rest of the release.

Locally: `python3 scripts/freq_cover.py 002 "I AM ENOUGH"` (needs `OPENAI_API_KEY`). Add `--dry-run` to see the edit areas and prompt with no API call and no cost.

## Setup (once)

- Add the repository secret `OPENAI_API_KEY` in GitHub → Settings → Secrets and variables → Actions.
- The model is `gpt-image-2`, which OpenAI gates behind organization verification in the API console. Set `FREQ_COVER_MODEL` to use another model.

## Changing the look

Replace the template images and update the edit areas in `assets/covers/templates/freq.json`. Every later track then follows the new design.

# Dreamforge reel covers

The reel covers follow the **Master Cover Architecture V2.0** (`docs/covers/COVER_ARCHITECTURE_V2.md`, with the original .docx and the RUN 028 reference image). Its geometry is in `assets/covers/templates/dreamforge.json`:
- canvas 1080×1920
- plaque 750×1306 at X 165–915 and Y 307–1613
- the whole plaque inside the 1080×1440 grid-safe area

Check any cover against it:

```sh
python3 scripts/cover_geometry.py assets/covers/030_RECEPTION_vertical.png
```
