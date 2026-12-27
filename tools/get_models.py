"""Downloads chosen Objaverse models by the start of their id: python tools/get_models.py id [id ...]. Keeps the author and licence for CREDITS."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); L = {}
for l in open(D + '/raw/models_found.jsonl'): m = json.loads(l); L[m['uid'][:8]] = m
os.makedirs(D + '/objaverse', exist_ok=True); C = D + '/objaverse/used.json'; used = json.load(open(C)) if os.path.exists(C) else {}
def get(k):
    m = L[k]; f = f'{D}/objaverse/{k}.glb'
    for u, p in ((f"https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/{m['dir']}/{m['uid']}.glb", f), (m['thumb'], f'{D}/objaverse/{k}.jpg')):
        if os.path.exists(p): continue
        try: open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'model-fetch/1.0'}), timeout=100).read())
        except Exception as e: print(k, m['name'], str(e)[:60], u[:60])
    used[k] = {q: m[q] for q in ('name', 'user', 'lic', 'url')}
with ThreadPoolExecutor(8) as ex: list(ex.map(get, sys.argv[1:]))
json.dump(used, open(C, 'w'), indent=1); print('ok', len(used))
