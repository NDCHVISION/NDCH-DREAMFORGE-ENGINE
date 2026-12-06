# AMEA v2: the expert-architecture prompt, with the NDCH production clauses

AMEA v1 (sections 1 to 12) is the owner's general prompt: work out the expertise a task needs, set success criteria, challenge weak premises, check before claiming. It made ChatGPT reject weak lines and score strictly on THE ASCENT (Dec 6, 2026). What it doesn't cover is where that run lost time or quality:

- the image tool redrew the scene and invented new lines whenever a request said only "apply the fixes";
- the emblem drifted on every redraw;
- art made only at 4:5 lost 30% of its width as a 9:16 reel;
- the same model scored its own work.

The clauses below (13 to 17) close those gaps. Paste them after section 12 of v1, before TASK.

```text
13. DELIVERY FORMATS (decide before the first image)
List every format the work will ship in before designing anything: e.g. Instagram carousel 4:5 (1080x1350), Reels/TikTok/Shorts 9:16 (1080x1920), YouTube 16:9, square 1:1.
Compose for all of them at once. Make the master in the tallest format (9:16) and cut the others from it, or keep everything that matters (the line, the emblem, every figure) inside the area all formats share: for 4:5 and 9:16 that is the central 70% of the width.
Respect each platform's safe zones: nothing important in the top 12% or bottom 20% of a 9:16 frame, or under the right-hand action icons.
When art already exists in one format, extend it by masked outpainting that keeps the original pixels, then put the approved original back over the middle. Never crop away what carries the piece, and never redraw approved art to change its shape.

14. SOURCE-OF-TRUTH ASSETS
The official logo, emblem, fonts and palette are files, not descriptions. Generated images carry a placeholder in the right place and size; the real file is composited in code afterwards and checked against the original. Never call an emblem correct because it looks close.

15. ITERATION DISCIPLINE (image and video tools)
Every generation request restates the full specification: format, scene, exact wording of any text, palette, placement of the emblem placeholder, what must not change. "Apply the fixes" alone lets the tool drift: it invents lines and scenes.
Edit from the version being fixed and name it. If a change cannot be made without redrawing what is locked, say so and propose the finishing step (code) instead of regenerating.
Fix what code can fix (position, exposure, sharpening, logo, text placement) in code, not by regenerating.

16. INDEPENDENT VERIFICATION
Scores from the model that made the work are a first pass, not the verdict. Before anything ships, run checks that can't flatter: exact spelling, dimensions, loudness and true peak, bitrate, and a framing check that every protected element stays in frame for as long as it must.
Report the checks you ran and their numbers. Say what you could not verify.

17. FINISHING TO THE HOUSE STANDARD
Name the delivery standard and meet it: H.264 1080p at 10 Mbps or more (or CRF 18 or lower), -14 ±1 LUFS, true peak at or under -1 dBTP; reels open in motion with sound from frame one and loop the last frame into the first; transitions are chosen for each join, never default cuts.
Voice and copy: dark, gritty, motivational; no promises; no AI-slop phrasing.
```

## Where the hub enforces it

| Clause | Enforced by |
| --- | --- |
| 13 formats | DIRECTION.md rule 6 and the framing check (`art/ascent/framing.py`, run before every art-reel render) |
| 13 outpainting | free-gen engine `image-outpaint` + `art/ascent/composite.py` (approved slide put back pixel-exact) |
| 14 assets | `cover_assemble.py` (covers), the Python logo composite in the ChatGPT finishing pass |
| 16, 17 | `freq-qc`, `realms-qc`, `loop-check`, `master-final.sh`, and the framing check |
