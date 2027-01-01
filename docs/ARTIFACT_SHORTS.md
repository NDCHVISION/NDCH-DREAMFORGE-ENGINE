# Artifact shorts

Very short films (about 5 to 8 seconds) built on one object and two lines. The first is TOLL (`art/anechoic-flip/`, TikTok, Jan 7, 2027).

Started Dec 31, 2026: the owner wants brief versions of our artifacts to share one cover look if they become a series.

## The cover

It follows the direction the owner kept for MECHANICA (`docs/MECHANICA_SERIES.md`): a cover that only shows a handsome object goes back.

1. **One act, caught as it happens.** The clapper on the rim, the blade in the wood, the rope giving way.
2. **Shot for the cover** from the film's own 3D scene. Not a frame lifted from the film.
3. **Close and off balance.** The object fills most of the width, tilted, and runs out of the frame on one side.
4. **Near black behind it,** and one light.
5. **The title:** Cormorant Garamond Bold, capitals, bone `#F2E8D4`, the same face as the lines in the film. 936 px wide, baseline y 1600, as big as it fits. One word where possible. No shadow, outline or gradient.
6. **The emblem** is part of the object: cast, carved or stamped into it, and clear at full size. No separate logo.
7. **Nothing else.** No series name, number, tagline or border.
8. **The test:** crop to the 3:4 grid, shrink to 120 by 160 px, look for one second. What is it? What does the title say? Is something happening?

MECHANICA covers carry Barlow Condensed and a small emblem top left. These carry neither, so the two never get mixed up.

Title type: `python3 -I art/anechoic-flip/make_cover.py PLATE.png TITLE OUT.jpg`. Example shot: `art/anechoic-flip/blender/cover.py`. Wording goes through Astra 6.3 like everything else.

| Short | Cover | Title score |
| --- | --- | --- |
| TOLL | `assets/covers/TOLL_cover_vertical.jpg` | Astra 6.3, Dec 31, 2026: 9.4. It put THE TOLL at 9.6; kept TOLL, since one word runs twice the size |
