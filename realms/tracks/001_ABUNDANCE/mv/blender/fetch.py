import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'abundance-film/1.0'}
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
M='grass_medium_01 grass_medium_02 grass_bermuda_01 rubber_boots Lantern_01 vintage_oil_lamp seeding_tray_01 watering_can_metal_01 painted_wooden_bench wooden_table_02 wooden_ladder_02 combination_wrench adjustable_wrench rusted_spade_01 wooden_crate_01 wooden_bucket_01 planter_pot_clay weed_plant_02 nettle_plant dead_quiver shrub_01 shrub_02 shrub_04 jacaranda_tree island_tree_02 celandine_01 book_encyclopedia_set_01 fern_02 namaqualand_boulder_05 industrial_storage_cart lantern_chandelier_01 periwinkle_plant'.replace(' dead_quiver','').split()
T='rectangular_paving rocks_ground_02 brown_mud_03 brown_mud_leaves_01 farm_soil farm_furrows muddy_tracks aerial_grass_rock withered_grass leafy_grass sparse_grass granite_wall granite_tile slab_tiles rusty_painted_metal green_metal_rust rusty_metal_04 metal_plate_02 wood_table_worn oak_wood_planks poly_wool_herringbone brown_leather rock_path castle_brick_02_white stony_dirt_path dark_wooden_planks'.split()
H='overcast_soil_puresky qwantani_dawn_puresky qwantani_sunrise_puresky qwantani_mid_morning_puresky qwantani_late_afternoon_puresky qwantani_night_puresky qwantani_dusk_2_puresky kloppenheim_02_puresky'.split()
def safe(f,n):
    try: return f(n)
    except Exception as e: return f'FAIL {n} {e}'
with ThreadPoolExecutor(6) as ex:
    for r in list(ex.map(lambda n:safe(model,n),M))+list(ex.map(lambda n:safe(tex,n),T))+list(ex.map(lambda n:safe(hdri,n),H)):
        if 'FAIL' in r: print(r)
