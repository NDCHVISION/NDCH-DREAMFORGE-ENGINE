# THE MAN WHO STOLE HIMSELF: review, six rounds

Gemini 4 Neon in the app (Roman Banks), Dec 30, 2026, on a 576 px copy of each cut. Rounds 2 and 3 were fresh chats, so it judged each cut cold. Machine gates passed on the final file (sha256 `0a1c6f19537e7835…`, `art/collab-planter/gate_report.json`).

| | Round 1 | Round 2 | Round 3 |
| --- | --- | --- | --- |
| Whole film | 7.7 | 8.1 | **8.2** |
| Hook | 8.2 | 8.5 | 8.8 |
| Story clarity | 7.8 | 8.8 | 8.5 |
| Picture | 7.4 | 7.6 | 7.8 |
| Captions | 8.4 | 7.5 | 8.5 |
| Voice | 7.3 | 8.2 | 8.4 |
| Music and sound | 8.1 | 8.6 | 8.8 |
| Pacing | 8.0 | 8.5 | 8.3 |
| Ending and loop | 7.0 | 7.4 | 8.0 |

Hook verdict every round: stops the scroll. Status: **round cap reached below 9**, so the owner decides (gemini-review skill, step 6).

## Triage

| Finding | Round | Result |
| --- | --- | --- |
| Clipped word endings | 1 | Fixed. Real, up to 0.22 s: takes now end where the sound dies |
| Who sinks the ship, whose ship, which owner | 1, 2 | Fixed, lines cleared by Astra 6.3 |
| House and Capitol too clean | 1 | Fixed: streaks, haze, heavier shadow |
| Fold in the sheet reads as a pattern | 1 | Fixed: more light through the cloth |
| Sentry's arm | 1 | Fixed: weight shift, eased lift, lantern swing. Kepi shape kept, it is right for 1862 |
| Two captions on screen for one frame | 2 | Fixed in `edit.py`, one-frame gap |
| Captions held over a cut | 2 | Fixed |
| Hand reads pale and segmented | 2 | Fixed: darker, rougher skin |
| Jump in the last second | 2 | Fixed: two second pull-back, hat lands at the same width and place |
| 13 coins on the table, not 16 | 3 | **Rejected.** Checked the frame at 6.6 s: 15 in the grid, 1 in front |
| Deck figures stiff | 1, 2, 3 | Partly fixed: they breathe, turn and sit in shadow. Open |
| Coat reads smooth, like clay | 3 | Open |
| "All right" in the narrator's tone | 3 | Open |
| Capitol dome simple | 3 | Open |
| Loop is face-on hat to side-on hat | 3 | Rejected as a fault: position and width match, the change of angle is the cut |

## What makes it a 9 (round 3, most valuable first)

1. A woven coat with real folds, and a rim light that separates the arms from the chest (0:00 and 0:48).
2. "All right" treated as the fort's voice.
3. Finer detail on the Capitol dome.
4. More life in the deck figures.

## Round 4 (owner approved a fourth, Dec 30, 2026)

Changed: tailored navy wool coat with folds, "All right" as the fort's voice, stonework on the Capitol dome. File sha256 `d54988bcd8059814…`. Release gate passed.

Alone in a fresh chat it scored **7.8**: hook 8.5, clarity 8.0, picture 7.0, captions 8.5, voice 8.0, music and sound 8.5, pacing 8.0, ending 7.0. Scores from separate chats can't be compared (rule 45), so neither this drop nor the earlier climb from 7.7 to 8.2 proves anything.

Side by side with round 3, both ways round: old 7.5 / new 7.8, then new 7.8 / old 7.8. **A tie.** In the second run it called the files identical; they are not. Chosen on the frames: the coat and the dome are better in the new cut and nothing is worse, so round 4 was kept.

| Finding | Result |
| --- | --- |
| Coat and hand still read as clay (0:00, 0:48) | Open. Better, not solved |
| Boarding shot muddy and stiff, hatch grate unclear (0:35) | Open |
| Loop breaks on brightness (last 0.5 s) | Open |
| "All right" sounds like a voice filter (0:58) | Open. The side-by-side run preferred it to the old one |
| Doorway glows like a portal (1:09) | Open |
| Coins read as sand dollars; $100 tray too quick | Open |
| "The ship's owner" may read as Smalls' enslaver | Open. New wording needs Astra first |
| Dome lacks the Statue of Freedom | **Rejected.** It is in the frame |

What makes it a 9, most valuable first: rebuild the boarding shot so the hidden families read at a glance; push Smalls further into silhouette; darken the wall over the last half second so the loop closes.

## Rounds 5 and 6 (owner approved the last pass, Dec 30, 2026)

**Round 5:** the boarding rebuilt as two shots (families at the rail in moonlight, then together below deck round one lantern), Smalls darker, and the light leaving the wall over the last second while the hat stays lit.

**Round 6, the current cut:** round 5 with the round 4 captain lighting back and far less processing on "All right". File sha256 `8d36431e3f36657e…`. Release gate passed, one waiver (the whistle pause).

| Compared side by side | Old first | New first | Result |
| --- | --- | --- | --- |
| Round 4 vs 5, Gemini 4 Neon | 6.8 / **7.3** | 7.1 / **7.6** | Tie: it picked the second clip both times |
| Round 4 vs 5, Astra 6.3 | 8.3 / **8.6** | **8.7** / 8.4 | Round 5, by 0.3 both ways |
| Round 5 vs 6, Astra 6.3 | 8.3 / **8.5** | **8.6** / 8.4 | Round 6 both ways, but 0.2 is under the 0.3 bar, so a tie on paper |

Closed: boarding shot, hatch grate, loop brightness, "All right" processing (better, not perfect).

**Error found while rebuilding:** at the rail, the woman and child stood inside a deck gun in rounds 1 to 4. The dark hid it from every review. The guns are out of that shot now.

What makes it a 9, from Astra both ways: one small human movement among the families (a child gripping a parent), a real second voice for "All right", more body movement in the captain, and fewer transition whooshes.
