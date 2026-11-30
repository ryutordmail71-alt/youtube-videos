import json, shutil
from PIL import Image
M = json.load(open('cand/meta.json'))
MAP = {'paddy_wide.jpg': 'rice_field_0.jpg', 'paddy_mtn.jpg': 'rice_paddy_0.jpg', 'paddy_close.jpg': 'rice_field_2.jpg', 'paddy_hill.jpg': 'rice_field_3.jpg',
       'paddy_rows.jpg': 'rice_paddy_4.jpg', 'scarecrow.jpg': 'scarecrow_rice_1.jpg', 'flags.jpg': 'scarecrow_rice_2.jpg', 'haze.jpg': 'heat_haze_0.jpg', 'road.jpg': 'heat_haze_1.jpg',
       'sea.jpg': 'sea_0.jpg'}
NAME = {'paddy_wide.jpg': '夏の田んぼ', 'paddy_mtn.jpg': '山あいの田んぼ', 'paddy_close.jpg': '稲', 'paddy_hill.jpg': '田んぼ', 'paddy_rows.jpg': '稲の列',
        'scarecrow.jpg': 'かかしの立つ田んぼ', 'flags.jpg': '鳥よけの旗が立つ田んぼ', 'haze.jpg': '陽炎でゆらぐ線路', 'road.jpg': '夏の道路', 'sea.jpg': '海'}
caps = {}; cred = []
for k, v in MAP.items():
    if v not in M: print('missing', v); continue
    m = M[v]; Image.open('cand/' + v).convert('RGB').save('ph/' + k, quality=90)
    caps[k] = f"写真（イメージ）：{NAME[k]} {m['creator']}"
    lic = {'by': 'CC BY', 'by-sa': 'CC BY-SA', 'cc0': 'CC0', 'pdm': 'Public Domain'}.get(m['license'], m['license'])
    cred.append({'file': k, 'title': m['title'], 'creator': m['creator'], 'license': lic, 'id': m['id']})
json.dump(caps, open('ph/caps.json', 'w'), ensure_ascii=False, indent=0); json.dump(cred, open('ph/cred.json', 'w'), ensure_ascii=False, indent=0)
print(caps)
