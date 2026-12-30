import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'ndch-planter/1.0'}
def J(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
def dl(u,p):
    if os.path.exists(p) and os.path.getsize(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read())
def model(n,r='2k'):
    f=J('https://api.polyhaven.com/files/'+n)['blend'][r]['blend']; dl(f['url'],f'a/m/{n}/{n}.blend')
    for k,v in f.get('include',{}).items(): dl(v['url'],f'a/m/{n}/{k}')
def tex(n,r='2k'):
    f=J('https://api.polyhaven.com/files/'+n)
    for k in f:
        if k.lower() in('diffuse','rough','displacement') and r in f[k]:
            x=f[k][r].get('jpg') or f[k][r].get('png')
            if x: dl(x['url'],f'a/t/{n}/{k.lower()}.'+x['url'].split('.')[-1])
def hdri(n,r='4k'):
    f=J('https://api.polyhaven.com/files/'+n)['hdri'][r]; x=f['hdr']; dl(x['url'],f'a/h/{n}.hdr')
M='rubber_boots cannon_01 Lantern_01 wooden_lantern_01 vintage_oil_lamp wooden_barrels_01 old_military_crate wooden_crate_01'.split()
T='dark_wooden_planks weathered_planks wood_planks_grey wood_table_worn castle_brick_02_red red_brick_03 worn_brick_wall painted_plaster_wall white_planks_clean weathered_plank_siding rough_linen poly_wool_herringbone rusty_metal_04 brown_leather old_wood_floor wood_floor_worn white_plaster_02 jute'.split()
H='qwantani_moon_noon_puresky qwantani_night_puresky qwantani_moonrise_puresky qwantani_dawn_puresky kloofendal_misty_morning_puresky'.split()
def safe(a):
    f,n=a
    try: f(n)
    except Exception as e: return f'FAIL {n} {e}'
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(safe,[(model,n) for n in M]+[(tex,n) for n in T]+[(hdri,n) for n in H]):
        if r: print(r)
