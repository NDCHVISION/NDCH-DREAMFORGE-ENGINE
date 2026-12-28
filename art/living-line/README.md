# LIVING LINE (code-drawn films)

Gold-leaf engraving drawn with canvas code. No images, no libraries: every line is computed from one number, `u`, from 0 to 1, so each piece loops exactly. 28 s, 1080x1920, each one a full story: a problem, a fall, a turn, a way up.

- `eight_pedals.js`: Anansi folds six legs away to ride a two-legged bicycle, falls, then spins his own machine (`posts/artifacts/028`).
- `keel.js`: a great wave rolls the ship over and the keel brings it back (`022`).
- `haul_the_sun.js`: an ox is dragged back down, digs in, and hauls the sun to the summit (`025`).
- `ink.js`: the engraver's tools they share (hatching, limbs, tubes, the mark, captions).

```sh
python3 page.py eight_pedals CG7.ttf > eight_pedals.html          # one self-contained page, open it in any browser
python3 film.py eight_pedals.html still "0,.3,.7" sheet.jpg       # frames
python3 film.py eight_pedals.html film eight_pedals.v.mp4         # silent film
SCORE_T=28 bash ../mechanica/master.sh eight_pedals               # its score
```

`CG7.ttf` is Cormorant Garamond Bold; `art/mechanica/setup.sh` fetches it.
