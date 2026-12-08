import json, sys, subprocess, time, os
sys.path.insert(0,'.')
import commons as CM
UA=CM.UA
Q={'kes':'Taraxacum seed head','zas':'Tono magariya farmhouse','zas2':'irori Japanese farmhouse interior','jin':'Shiba Inu night','jgy':'Zenpoji Tsuruoka','koi':'Koi pond carp Japan',
'tbb':'Rokko mountain road','tun':'Japan tunnel night road','hnk':'old wooden school corridor Japan','toi':'school toilet Japan','tel':'public telephone Japan',
'gif':'Gifu night street','oit':'Kinshibori park','sumi':'Sumida river night','yag':'Yawata no yabushirazu','toku':'Tokushima night street','kdn':'Kudan yokai',
'cow':'Wagyu cattle Japan','apt':'Japanese apartment room','ymn':'Japanese mountain forest fog','hss':'Japanese rural village summer','ush':'andon lamp','ksr':'Enshu Railway station night','rur':'rural railway station night Japan',
'zas3':'zashiki warashi','mono':'Japanese old house night','zasb':'minka interior Japan','jinb':'Shiba Inu','oitb':'Kinshicho','for2':'Japanese cedar forest','rm2':'Japanese room tatami night','bush':'hedge Japanese countryside','mu1':'unmanned station Japan','mu2':'railway platform night Japan','mu3':'Enshu Railway','tan':'tansu chest Japanese','park':'Japanese park night'}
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
