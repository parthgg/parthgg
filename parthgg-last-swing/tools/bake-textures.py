# Fetches the CC0 scans from polyhaven.com and packs each into two files:
#   NAME_a.webp = colour, NAME_n.webp = normal x, normal y, roughness
import io, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
LAYERS = ['brick_wall_09', 'red_brick_03', 'marble_01', 'concrete_wall_008', 'asphalt_02', 'tarred_gravel', 'leafy_grass', 'metal_plate_02', 'bark_platanus', 'denim_fabric_05', 'sandstone_blocks_05']
def get(n, m):
    u = f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{m}_1k.jpg'
    return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'texture-fetch/1.0'}), timeout=60).read())).resize((1024, 1024), Image.LANCZOS)
def one(n):
    for d in ('diff', 'diffuse', 'col_01'):
        try: a = get(n, d).convert('RGB'); break
        except Exception: a = None
    if a is None: return n, 'no colour map'
    nr = get(n, 'nor_gl').convert('RGB').split(); r = get(n, 'rough').convert('L')
    a.save(f'tex/{n}_a.webp', quality=80, method=6); Image.merge('RGB', (nr[0], nr[1], r)).save(f'tex/{n}_n.webp', quality=84, method=6)
    lin = [sum(((v / 255) ** 2.2) * c for v, c in enumerate(ch.histogram())) / 1024 ** 2 for ch in a.split()]
    return n, 'vec3(%s)' % ','.join('%.3f' % v for v in lin)
with ThreadPoolExecutor(6) as ex:
    for n, m in ex.map(one, LAYERS): print(n, m)
