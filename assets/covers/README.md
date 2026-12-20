# NDCH covers

Final published covers, two per reel:

- `<posting>_<TITLE>_vertical.png`: the vertical cover (LinkedIn / Reels / Shorts). This is the one actually used.
- `<posting>_<TITLE>_horizontal.png`: the wide YouTube-style version.

Some reels also have `_vertical_alt.png` / `_horizontal_alt.png` (and `_alt2`, ...): an earlier
design kept for the record (e.g. the black-and-gold covers of 016 and 017
before the velvet style). The plain `_vertical` / `_horizontal` file is the
one in use.

The posting number is the public number printed on the cover (PARALLAX posts
as 025), not the engine file ID (NDCH_031) and not the Drive file label.
`index.json` lists every cover with its size.

001–024 were imported from the Drive folders NDCH_COVER_LI_SIZE,
NDCH_COVER_YT_SIZE, NDCH_VELCOVER_LI_SIZE and NDCH_VELCOVER_YT_SIZE, as
received (no resizing or recompression).

House style, for any future automated covers: an "NDCH · DREAMFORGE" header,
a thin gold frame with diamond corner ornaments, black stone with gold veining,
the NDCH arch-and-Y emblem, the title in spaced gold capitals, the posting
number between gold rules, and a deep black velvet surround with a faint gold sheen in the folds
(locked Dec 1, 2026: `templates/dreamforge_velvet_plate_black.png`; earlier covers used blue or red).

Not read by the engine. The style references for generation live in
`../cover_references/`.


## REALMS covers

Owner decision (2026-12-12): every realm keeps the REALMS cover template, horizontal 1920x1080 and vertical 1080x1920: the NDCH logo, `NDCH REALMS · NNN`, the song title, the realm word, the binaural line, and a frame of that realm's own video behind. The ChatGPT 9.3+ loop is not used for REALMS covers, so the series stays one visual set. A re-release (e.g. the photoreal 001) keeps the layout and type and swaps the background for a frame from the new render.
