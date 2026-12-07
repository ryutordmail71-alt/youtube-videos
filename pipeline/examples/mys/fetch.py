import json, sys, subprocess, time, os
sys.path.insert(0,'.')
import commons as CM
UA=CM.UA
Q={'dod':'Roman dodecahedron','ind':'Indus seal unicorn','pha':'Phaistos disc','ron':'Rongorongo tablet','ant':'Antikythera mechanism fragment',
 'dog':'Shakoki dogu','iwa':'Masuda no Iwafune','sph':'Stone spheres Costa Rica','gob':'Gobekli Tepe pillar','sto':'Stonehenge',
 'naz':'Nazca lines hummingbird','nzm':'Nazca lines monkey','eel':'Anguilla anguilla','sar':'Sargasso Sea','wow':'Wow signal','bigear':'Big Ear radio telescope',
 'lep':'Leptocephalus','strom':'Stromatolites Shark Bay','vent':'hydrothermal vent black smoker','gobs':'Gobekli Tepe','stos':'Stonehenge sunset','dogt':'dogu Jomon Tokyo National Museum','dodr':'dodecahedron Gallo-Roman bronze museum','dodt':'Roman dodecahedron Tongeren','eelg':'European eel glass eel','arec':'Big Ear Radio Observatory'}
keys=sys.argv[1:] or list(Q)
for k in keys:
    if os.path.exists(f'cand/s_{k}.json'): continue
    try: r=CM.search(Q[k],12)
    except SystemExit as e: print(k,e); continue
    json.dump(r,open(f'cand/s_{k}.json','w'),ensure_ascii=False,indent=0)
    for i,x in enumerate(r[:8]):
        if not x.get('thumb'): continue
        tu=x['thumb']
        for j in range(4):
            c=subprocess.run(['curl','-s','-m','60','-A',UA,'-o',f'cand/{k}_{i}.jpg','-w','%{http_code}',tu],capture_output=True,text=True).stdout
            if c=='200': break
            time.sleep(6)
        x['file']=f'{k}_{i}.jpg'
        time.sleep(1)
    json.dump(r,open(f'cand/s_{k}.json','w'),ensure_ascii=False,indent=0)
    print('##',k,len(r),flush=True); time.sleep(2)
