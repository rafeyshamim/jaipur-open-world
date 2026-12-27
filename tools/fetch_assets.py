"""Downloads CC0 textures, models and skies from Poly Haven into assets/. Finished files are kept."""
import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); UA = {'User-Agent': 'asset-fetch/1.0'}
TEX = '''asphalt_02 worn_asphalt asphalt_04 dirt_floor park_sand sandy_gravel concrete_pavers_02 pavement_03 red_sandstone_pavement concrete_floor_worn_001 aerial_rocks_02 rocky_terrain_02 aerial_grass_rock painted_plaster_wall plastered_wall_04
worn_plaster_wall white_plaster_rough_01 rough_plaster_brick_04 concrete_wall_008 red_brick_03 red_sandstone_wall sandstone_blocks_05 white_sandstone_blocks_02 marble_01 corrugated_iron_02 weathered_brown_planks painted_concrete old_sandstone_02 brown_mud_dry leafy_grass'''.split()
MOD = '''plastic_monobloc_chair_01 metal_trash_can wicker_basket_01 plastic_crate_01 plastic_crate_02 modular_electricity_poles exterior_aircon_unit street_lamp_01 street_lamp_02 painted_wooden_bench cardboard_box_01 rollershutter_door concrete_road_barrier ceiling_fan
brass_pot_01 brass_pot_02 plastic_jerrycan bananas food_apple_01 food_lime_01 yellow_onion Television_01 boombox jacaranda_tree island_tree_01 island_tree_02 tree_small_02 shrub_01 shrub_02 shrub_03 shrub_04 grass_medium_01 potted_plant_01 planter_pot_clay
namaqualand_boulder_02 utility_box_01 utility_box_02 painted_wooden_stool wooden_stool_01 water_manhole_cover modular_street_seating security_camera_01 metal_stool_01 brass_vase_03 covered_car dead_tree_trunk'''.split()
SKY = {'kloofendal_43d_clear_puresky': '4k', 'qwantani_sunset_puresky': '2k', 'qwantani_night_puresky': '2k', 'kloofendal_48d_partly_cloudy_puresky': '4k'}
def get(u, f):
    if os.path.exists(f) and os.path.getsize(f): return
    os.makedirs(os.path.dirname(f), exist_ok=True)
    for k in range(4):
        try: d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read(); open(f + '.part', 'wb').write(d); os.rename(f + '.part', f); return
        except Exception as e: err = e
    print('FAILED', u, err)
def files(i):
    try: return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/' + i, headers=UA), timeout=60).read())
    except Exception as e: print('no such asset', i, e); return {}
def tex(i):
    d = files(i)
    for k, n in (('Diffuse', 'color'), ('nor_gl', 'normal'), ('arm', 'arm')):
        if k in d: get(d[k]['1k']['jpg']['url'], f'{A}/tex/{i}_{n}.jpg')
def mod(i):
    d = files(i)
    if 'gltf' not in d: return
    g = d['gltf']['1k']['gltf']; get(g['url'], f'{A}/../data/models/{i}/{i}.gltf')
    for p, q in g['include'].items(): get(q['url'], f'{A}/../data/models/{i}/{p}')
def sky(i): get(files(i)['hdri'][SKY[i]]['hdr']['url'], f'{A}/sky/{i}.hdr')
with ThreadPoolExecutor(6) as ex: list(ex.map(lambda t: t[0](t[1]), [(tex, i) for i in TEX] + [(sky, i) for i in SKY] + [(mod, i) for i in MOD]))
print('DONE')
