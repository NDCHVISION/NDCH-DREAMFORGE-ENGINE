"""Stamp the velvet R on every re-release cover. Run: python3 all.py  (writes <cover>_R and <cover>_R_grid here)

_R       the R sits all the way in the top right corner: YouTube, Facebook, anywhere the whole cover shows
_R_grid  Instagram and TikTok: their profile grid shows only the middle 3:4, and Instagram lays its reel
         icon over the top right of that crop, so the R sits below the icon, at the right edge
"""
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from stamp import stamp
import cv2
P='../'
# cover -> (centre x, centre y, height) of the grid version, on a 1080x1920 cover
V={'024_II_FRAMES_vertical.png':(992,500,112),'032_FREE_FALL_vertical.png':(992,500,112),'033_HEARTWOOD_vertical.png':(992,500,112),'023_AXIOM_SECOND_VERSION_vertical.png':(992,500,112),'031_SAME_IRON_tiktok.png':(998,500,112),
'ASCENT_MOTION_cover_vertical.jpg':(1004,500,112),'REALMS_002_II_SOVEREIGN_lamp_vertical.jpg':(992,780,112),'REALMS_001_ABUNDANCE_photoreal_vertical.jpg':(992,500,112),'FREQ_001_I_LOVE_MYSELF_vertical.jpg':(992,500,112)}
HZ=['REALMS_002_II_SOVEREIGN_lamp_horizontal.jpg','REALMS_001_ABUNDANCE_photoreal_horizontal.jpg','FREQ_001_I_LOVE_MYSELF_horizontal.jpg']
def out(f,t):n,e=f.rsplit('.',1);return f'{n}_{t}.{e}'
for f,g in V.items():
    assert cv2.imread(P+f).shape[:2]==(1920,1080),f
    stamp(P+f,out(f,'R'),1006 if 'ASCENT' in f else 992,118 if 'ASCENT' in f else 96,112 if 'ASCENT' in f else 120);stamp(P+f,out(f,'R_grid'),*g)
for f in HZ:
    H,W=cv2.imread(P+f).shape[:2];h=H*.14;stamp(P+f,out(f,'R'),W-h*.53-H*.035,h*.5+H*.035,h)
f='FREQ_001_I_LOVE_MYSELF_instagram.png';stamp(P+f,out(f,'R_grid'),841,468,95)
