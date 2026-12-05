import json, urllib.request, urllib.parse, sys, wave
sys.path.insert(0,'.'); from nar import NAR
H='http://127.0.0.1:50021'; op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def post(p,data=None,ct=None):
    r=urllib.request.Request(H+p,data=data,method='POST'); 
    if ct: r.add_header('Content-Type',ct)
    return op.open(r,timeout=300).read()
dur={}
import os
ONLY=set(sys.argv[1:])
for k,_,y in NAR:
    if ONLY and k not in ONLY and os.path.exists(f'voice/{k}.wav'):
        with wave.open(f'voice/{k}.wav') as f: dur[k]=f.getnframes()/f.getframerate()
        continue
    q=json.loads(post('/audio_query?'+urllib.parse.urlencode({'text':y,'speaker':13})))
    q['speedScale']=1.12; q['prePhonemeLength']=0.05; q['postPhonemeLength']=0.12
    if k=='end': pass
    w=post('/synthesis?speaker=13',json.dumps(q).encode(),'application/json')
    open(f'voice/{k}.wav','wb').write(w)
    with wave.open(f'voice/{k}.wav') as f: dur[k]=f.getnframes()/f.getframerate()
    kana=''.join(m['text'] for ph in q['accent_phrases'] for m in ph['moras'])
    print(k, round(dur[k],2), kana)
json.dump(dur,open('dur.json','w')); print('total',round(sum(dur.values()),1))
