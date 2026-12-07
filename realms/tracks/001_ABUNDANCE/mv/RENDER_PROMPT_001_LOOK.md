# Paste-ready prompt: REALMS 001 anime look pass, stills and motion test (THE CIRCUIT)

For the Claude session on the computer that renders THE CIRCUIT (the one with /usr/bin/google-chrome and the
/opt/npm-tools playwright, that built PR #400 and the 002B keeper). Paste everything below the line.

---

REALMS 001 ABUNDANCE is being redone in THE CIRCUIT anime style (owner's choice, Dec 7). Your PR #400 build keeps its
story and shot plan; this pass changes the look. Review work only: no full render, no release, no merge, no Runway or
any other paid generation.

1. Get the branch and read the brief:
```
cd <your clone of NDCH-DREAMFORGE-ENGINE>
git fetch origin claude/realms-001-anime && git checkout -B claude/realms-001-anime origin/claude/realms-001-anime
```
   Read `realms/tracks/001_ABUNDANCE/mv/ANIME_LOOK.md` and open `realms/tracks/001_ABUNDANCE/mv/look/REALMS_001_anime_look_board.jpg`.
   The top half of the board is the target, the bottom half is the PR #400 preview. Also look at
   `realms/tracks/001_ABUNDANCE/ai/refs/keeper.png` and `ai/refs/house.png`.

2. The keeper (ANIME_LOOK.md §3): a Mixamo adult woman in practical clothes, recoloured to the design sheet (deep brown
   skin with warm undertones, cream shirt, rust apron, olive trousers, brown boots). Bind the moves the scene loads
   (idle, walk, run, climb, push, carry, pull, sow, look) with `bind.mjs` into `freq/circuit/keeper.glb` and
   `keeper_<move>.glb`, the same way you made Alex for 002B. This needs the owner signed in to Mixamo; if Mixamo isn't
   available, use Alex recoloured as a stand-in for this round and say so. Keep every .glb and .fbx out of git.
   In the scene, draw her in colour with the two-tone toon ramp and a warm specular sheen; keep the ink silhouette with
   a gold rim only for truly backlit shots.

3. Make the fixes in ANIME_LOOK.md §5, in order, in `freq/circuit/realms_001.src.html`, then rebuild with
   `python3 -I realms/tracks/001_ABUNDANCE/mv/run/build_scene.py`. After each fix, render a few stills and compare them
   with the board at phone size before moving on. Don't change shot times, the cut, or the song timing.

4. Serve the folder and render all stills at 1080x1920:
```
cd freq/circuit && ./setup.sh
(python3 -m http.server 8765 >/dev/null 2>&1 &) ; sleep 1.5
rm -rf /tmp/r001 && node render_realms.mjs realms_001.html stills /tmp/r001/stills 1080 1920
```

5. Motion test, song 3:34.0 to 4:00.0 (the doors, the sunrise reveal, the field walk and the field bell), 24 fps:
```
node render_realms.mjs realms_001.html frames /tmp/r001/frames 1080 1920 24 214 240
```
   Note the sec/image line from the log. If the page logs `ERR`, stop and report the error text.

6. Encode with the release audio under it (find the release WAV or FLAC for 001 under `realms/tracks/001_ABUNDANCE/` or
   wherever PR #400's preview took its audio):
```
cd <repo root>
ffmpeg -y -framerate 24 -start_number <first frame number> -i /tmp/r001/frames/f_%05d.jpg \
  -ss 214 -t 26 -i <001 release audio> -map 0:v -map 1:a -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest /tmp/r001/REALMS_001_ABUNDANCE_anime_motion_test_3m34-4m00.mp4
```

7. Check every still and the test against the success criteria in ANIME_LOOK.md §6 before you push. Fix what fails
   and re-render. Then:
```
git add freq/circuit/realms_001.src.html freq/circuit/realms_001.html
git commit -m "REALMS 001: anime look pass (keeper in colour, bar shadows, brick, pots, painted sky, brown linework)"
git push origin claude/realms-001-anime
git checkout -B claude/realms-001-anime-review
mkdir -p realms/tracks/001_ABUNDANCE/review/anime
cp /tmp/r001/stills/*.jpg /tmp/r001/REALMS_001_ABUNDANCE_anime_motion_test_3m34-4m00.mp4 realms/tracks/001_ABUNDANCE/review/anime/
git add realms/tracks/001_ABUNDANCE/review/anime
git commit -m "REALMS 001: anime look review stills + motion test"
git push -u origin claude/realms-001-anime-review
```
   Each review file under 15 MB. Don't commit frames, GLB, FBX or anything over 50 MB. Don't open a PR for the review
   branch and don't merge anything.

8. Reply with: both commit hashes, the still names, the MP4 size, sec/image, which keeper you used, your own pass/fail
   on each §6 criterion, and any `ERR` or warning lines.
