import sys, hashlib, shutil, os
src, tag = sys.argv[1], sys.argv[2]
s = open(src).read().split("if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'count'")[0]
s = s.split("total = build_voice")[0]
g = {'__name__': 'seed'}; exec(s, g)
os.makedirs('/tmp/ttscache', exist_ok=True)
for i, L in enumerate(g['lines']):
    sp = L.get('speed', 1.12 if L['spk'] == 13 else 1.15)
    ck = '/tmp/ttscache/' + hashlib.md5(f"{L['say']}|{L['spk']}|{sp}".encode()).hexdigest() + '.wav'
    if os.path.exists(f'/tmp/{tag}_{i}.wav') and not os.path.exists(ck): shutil.copy(f'/tmp/{tag}_{i}.wav', ck)
print('ok')
