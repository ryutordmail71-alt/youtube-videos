"""iNaturalist（CC BY / CC0 / CC BY-SA の写真）: python3 inat.py <taxon名> <prefix> <n> [extra query]"""
import json, sys, subprocess, urllib.parse, os
def get(url, out=None):
    a = ['curl', '-s', '-L', '-m', '60', url]
    if out: a[1:1] = ['-o', out, '-w', '%{http_code}']
    return subprocess.run(a, capture_output=True, text=True).stdout
name, pre, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); extra = sys.argv[4] if len(sys.argv) > 4 else ''
tx = int(os.environ['TID']) if os.environ.get('TID') else json.loads(get('https://api.inaturalist.org/v1/taxa?' + urllib.parse.urlencode(dict(q=name, per_page=1))))['results'][0]['id']
q = f'https://api.inaturalist.org/v1/observations?taxon_id={tx}&photo_license=cc-by,cc0,cc-by-sa&quality_grade='+os.environ.get('QG','research')+'&per_page=60&order_by=votes&photos=true' + extra
d = json.loads(get(q)); os.makedirs('cand', exist_ok=True)
idx = json.load(open('cand/inat.json')) if os.path.exists('cand/inat.json') else {}
k = 0
for o in d['results']:
    for p in o['photos'][:1]:
        if p.get('license_code') not in ('cc-by', 'cc0', 'cc-by-sa'): continue
        w = p.get('original_dimensions') or {}
        if w and w.get('width', 0) < 1000: continue
        url = p['url'].replace('square', 'large'); out = f'cand/{pre}{k}.jpg'
        c = get(url, out)
        idx[f'{pre}{k}'] = dict(photo_id=p['id'], url=p['url'].replace('square', 'original'), large=p['url'].replace('square', 'large'), lic=p['license_code'], attr=p.get('attribution'),
                               obs=f"https://www.inaturalist.org/observations/{o['id']}", place=o.get('place_guess'), captive=o.get('captive'), dims=w)
        print(c, out, p['license_code'], (o.get('place_guess') or '')[:40], o.get('captive'), w); k += 1
    if k >= n: break
json.dump(idx, open('cand/inat.json', 'w'), ensure_ascii=False, indent=0)
