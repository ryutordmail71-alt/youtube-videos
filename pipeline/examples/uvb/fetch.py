import json, sys, subprocess, time, os
sys.path.insert(0,'.')
import commons as CM
UA=CM.UA
Q={'uvb':'UVB-76','pov':'Povarovo','sw':'shortwave radio receiver','mast':'radio mast fog','ant':'shortwave antenna array','for':'Moscow Oblast forest winter','nf':'Naro-Fominsk','mil':'abandoned soviet military building','tow':'radio tower night','tun':'radio receiver dial','swl':'Swan Lake ballet'}
keys=sys.argv[1:] or list(Q)
for k in keys:
    if os.path.exists(f'cand/s_{k}.json'): continue
    try: r=CM.search(Q[k],12)
    except SystemExit as e: print(k,e); continue
    for i,x in enumerate(r[:8]):
        if not x.get('thumb'): continue
        for j in range(4):
            c=subprocess.run(['curl','-s','-m','60','-A',UA,'-o',f'cand/{k}_{i}.jpg','-w','%{http_code}',x['thumb']],capture_output=True,text=True).stdout
            if c=='200': break
            time.sleep(6)
        x['file']=f'{k}_{i}.jpg'; time.sleep(1)
    json.dump(r,open(f'cand/s_{k}.json','w'),ensure_ascii=False,indent=0)
    print('##',k,len(r),flush=True); time.sleep(2)
