import json,subprocess,time,sys
sys.path.insert(0,'.')
import commons as CM
UA=CM.UA
Q={'cedar':'cryptomeria forest','mpath':'moss stone path forest Japan','dfor':'dark forest night','boulder':'large boulder forest moss','torch':'paper lantern night Japan','sea':'Sea of Japan coast Shimane','cave2':'sea cave Japan'}
for k,q in Q.items():
    try: r=CM.search(q,10)
    except SystemExit as e: print(k,e); continue
    for i,x in enumerate(r[:6]):
        if not x.get('thumb'): continue
        for j in range(4):
            c=subprocess.run(['curl','-s','-m','60','-A',UA,'-o',f'cand/{k}_{i}.jpg','-w','%{http_code}',x['thumb']],capture_output=True,text=True).stdout
            if c=='200': break
            time.sleep(10)
        x['file']=f'{k}_{i}.jpg'; time.sleep(3)
    json.dump(r,open(f'cand/s2_{k}.json','w'),ensure_ascii=False,indent=0)
    print('##',k,len(r),flush=True); time.sleep(4)
