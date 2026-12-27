"""Looks through the public Objaverse list for models we could use (free licences only). Writes data/raw/models_found.jsonl"""
import urllib.request, gzip, json, re, os, io, sys
from concurrent.futures import ThreadPoolExecutor
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw'); OUT = RAW + '/models_found.jsonl'; B = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
WORDS = re.compile(r'rickshaw|tuk.?tuk|bajaj|maruti|suzuki|mahindra|tata |ambassador car|hatchback|sedan|scooter|motor.?(bike|cycle)|royal enfield|hawa.?mahal|jaipur|rajasthan|amer fort|amber fort|albert hall|jal mahal|jantar|haveli|jharokha|chhatri|indian|india\b|hindu|temple|sari|saree|turban|kurta|street food|chai|tea stall|market stall|food cart|vendor|fruit cart|cow\b|zebu|street dog|peacock|camel|elephant|goat|pigeon|macaque|langur|monkey|bus\b|truck|tractor|bicycle|street ?light|electric pole|transformer|water tank|dish antenna|bench|dustbin|traffic light|neem|banyan|peepal|acacia|palm|bougainvillea|tree\b|pickup|minivan|van\b|suv\b', re.I)
def one(f):
    for k in range(4):
        try:
            d = json.loads(gzip.decompress(urllib.request.urlopen(urllib.request.Request(B + f, headers={'User-Agent': 'model-search/1.0'}), timeout=120).read())); break
        except Exception as e: d = {}
    r = []
    for u, m in d.items():
        t = m.get('name', '') + ' ' + ' '.join(x['name'] for x in m.get('tags', []))
        if WORDS.search(t) and m.get('license') in ('by', 'cc0', 'by-sa'):
            r.append(dict(uid=u, name=m['name'], lic=m['license'], user=m['user']['username'], faces=m.get('faceCount'), likes=m.get('likeCount'), anim=m.get('animationCount'), url=m['viewerUrl'], tags=[x['name'] for x in m['tags']][:12], thumb=(m['thumbnails']['images'] or [{}])[-1].get('url'), dir=f.split('/')[-1].split('.')[0]))
    return r
files = [x['path'] for x in json.load(urllib.request.urlopen('https://huggingface.co/api/datasets/allenai/objaverse/tree/main/metadata?limit=1000'))]
with open(OUT, 'w') as o, ThreadPoolExecutor(6) as ex:
    for i, r in enumerate(ex.map(one, files)):
        for x in r: o.write(json.dumps(x) + '\n')
        o.flush(); print(i, len(r), flush=True)
print('DONE')
