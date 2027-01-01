import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'sovereign-film/1.0'}
def J(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
def dl(u,p):
    if os.path.exists(p) and os.path.getsize(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read())
def model(n,r='2k'):
    f=J('https://api.polyhaven.com/files/'+n)['blend'][r]['blend']
    dl(f['url'],f'a/m/{n}/{n}.blend')
    for k,v in f.get('include',{}).items(): dl(v['url'],f'a/m/{n}/{k}')
    return n
def tex(n,r='2k'):
    f=J('https://api.polyhaven.com/files/'+n)
    for k in f:
        if k.lower() in('diffuse','rough','nor_gl','displacement','ao','arm') and r in f[k]:
            x=f[k][r].get('jpg') or f[k][r].get('png'); 
            if x: dl(x['url'],f'a/t/{n}/{k.lower()}.'+x['url'].split('.')[-1])
    return n
def hdri(n,r='4k'):
    f=J('https://api.polyhaven.com/files/'+n)['hdri'][r]; x=f.get('exr') or f['hdr']; dl(x['url'],f'a/h/{n}.'+x['url'].split('.')[-1]); return n
M='coastal_cliff_01 coastal_cliff_02 coastal_cliff_04 coast_rocks_02 coast_rocks_03 coast_rocks_05 coast_land_rocks_02 coast_land_rocks_04 rock_face_01 dutch_ship_medium ship_pinnace fishermans_hat rubber_boots Lantern_01 wooden_lantern_01 brass_diya_lantern vintage_oil_lamp grass_medium_01 grass_medium_02 seadogs_compass vintage_pocket_watch namaqualand_boulder_05'.split()
T='white_plaster_rough_01 worn_plaster_wall rocky_terrain_02 aerial_grass_rock withered_grass gravelly_sand coast_sand_rocks_02 metal_plate_02 rusty_metal_04 dark_wooden_planks old_wood_floor granite_wall whitewashed_brick rock_face_03 roof_planks painted_worn_brick poly_wool_herringbone castle_brick_02_white rock_path brown_leather slab_tiles oak_wood_planks'.split()
H='qwantani_moon_noon_puresky qwantani_night_puresky kloppenheim_02_puresky rogland_moonlit_night qwantani_moonrise_puresky'.split()
def safe(f,n):
    try: return f(n)
    except Exception as e: return f'FAIL {n} {e}'
with ThreadPoolExecutor(6) as ex:
    for r in list(ex.map(lambda n:safe(model,n),M))+list(ex.map(lambda n:safe(tex,n),T))+list(ex.map(lambda n:safe(hdri,n),H)):
        if 'FAIL' in r: print(r)
