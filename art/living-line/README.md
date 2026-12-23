# LIVING LINE (code-drawn loops)

Gold-leaf engraving drawn with canvas code. No images, no libraries: every line is computed from one number, `u`, from 0 to 1, so each piece loops exactly. 14 s, 1080x1920.

- `eight_pedals.js`: Anansi on a bicycle built for eight legs (`posts/artifacts/024`).
- `keel.js`: a ship rigged with the NDCH mark, and the keel that rights it (`018`).
- `haul_the_sun.js`: an ox hauling the sun uphill (`021`).
- `ink.js`: the engraver's tools they share (hatching, limbs, tubes, the mark, captions).

```sh
python3 page.py eight_pedals CG7.ttf > eight_pedals.html          # one self-contained page, open it in any browser
python3 film.py eight_pedals.html still "0,.3,.7" sheet.jpg       # frames
python3 film.py eight_pedals.html film eight_pedals.v.mp4         # silent film
SCORE_T=14 bash ../mechanica/master.sh eight_pedals               # its score
```

`CG7.ttf` is Cormorant Garamond Bold; `art/mechanica/setup.sh` fetches it.
