"""Render the FREQ 002 // Visual look-test stills (9:16) with captions."""
import os
import sys

from PIL import Image

from paper import Cam, Frame
import scenes
from text import caption, corner, hook_lines, up_lines

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920


def shot(name, world, cam, cap, **kw):
    fr = Frame(W, H, cam)
    world(fr, 0.0, **kw)
    fr.vignette(0.35)
    fr.grade()
    img = fr.to_image()
    if cap is not None:
        img = caption(img, cap, 540, 1440)
    img = corner(img)
    img.save(os.path.join(OUT, name + '.png'))
    print(name)


which = sys.argv[2:] or ['a', 'b', 'c', 'd', 'e']
if 'a' in which:
    shot('1_0m12_climb', scenes.world_climb, Cam(560, 1180, 1.0), hook_lines(), fig_at=25, fig_step=0.25)
if 'b' in which:
    shot('2_0m16_up', scenes.world_climb, Cam(540, 1240, 3.2), up_lines(4.4), fig_at=25, fig_step=0.25, lit_from=26, lit_n=4, lit_glow=1.0, rocks=False)
if 'c' in which:
    shot('3_1m40_the-wall', scenes.world_wall, Cam(540, 1100, 1.05), hook_lines(), crack=0.0)
if 'd' in which:
    shot('4_1m48_break-through', scenes.world_wall, Cam(540, 1000, 1.0), hook_lines(), crack=1.0, burst=0.55, pose='rise')
if 'e' in which:
    shot('5_2m45_the-ridge', scenes.world_ridge, Cam(540, 1100, 1.0), hook_lines())
