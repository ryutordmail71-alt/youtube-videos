"""声の合成。A=青山龍星(13, 1.12)、Z=ずんだもん(3, 1.2：uma_react と同じ設定で長さを測る)
python3 paud.py kana → 読みの確認 / python3 paud.py → 合成"""
import json, os, sys, urllib.request, urllib.parse, wave
import pcont as C
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
op = urllib.request.build_opener(urllib.request.ProxyHandler({})); BASE = 'http://127.0.0.1:50021'
def post(path, data=None, raw=False):
    req = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data is not None else b'', headers={'Content-Type': 'application/json'}, method='POST')
    r = op.open(req, timeout=300).read(); return r if raw else json.loads(r)
def yomi(t):
    for a, b in C.YOMI: t = t.replace(a, b)
    return t
if __name__ == '__main__':
    os.makedirs('voice', exist_ok=True); dur = json.load(open('dur.json')) if os.path.exists('dur.json') else {}
    kana = len(sys.argv) > 1
    for k, lines in C.S.items():
        for i, ln in enumerate(lines):
            if ln[0] == 'A': txt, sp, spd = yomi(ln[1]), 13, 1.12
            else: txt, sp, spd = ln[1], 3, 1.2
            key = f'{k}_{i}'
            q = post('/audio_query?' + urllib.parse.urlencode(dict(text=txt, speaker=sp)))
            if kana: print(key, ln[0], q['kana']); continue
            out = f'voice/{key}.wav'
            if os.path.exists(out) and key in dur and dur.get(key + '_t') == txt: continue
            if ln[0] == 'A': q['speedScale'] = spd; q['prePhonemeLength'] = 0.05; q['postPhonemeLength'] = 0.1
            else: q['speedScale'] = spd; q['prePhonemeLength'] = 0.02; q['postPhonemeLength'] = 0.08; q['intonationScale'] = 1.3
            open(out, 'wb').write(post(f'/synthesis?speaker={sp}', q, raw=True))
            with wave.open(out) as w: dur[key] = w.getnframes() / w.getframerate()
            dur[key + '_t'] = txt
            json.dump(dur, open('dur.json', 'w'), ensure_ascii=False, indent=0)
