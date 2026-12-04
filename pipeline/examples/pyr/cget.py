import json, sys, subprocess, time, os
sys.path.insert(0,'.'); import commons as C
Q={'asama':('Mount Asama volcano',4),'showa':('Showa-shinzan',4)}
meta=json.load(open('ph/meta.json')) if os.path.exists('ph/meta.json') else {}
for k,(q,n) in Q.items():
    print('##',k,q,flush=True)
    try: r=C.search(q,20)
    except SystemExit as e: print(e); continue
    r=[x for x in r if x['thumb'] and any(l in x['lic'] for l in ('CC BY','CC0','Public domain','PD')) and 'NC' not in x['lic'] and 'ND' not in x['lic']][:n]
    for i,x in enumerate(r):
        fn=f'{k}{i}.jpg'
        if fn in meta: continue
        for a in range(4):
            subprocess.run(['curl','-s','-m','60','-A',C.UA,'-o','ph/'+fn,x['thumb']])
            ok=subprocess.run(['file','ph/'+fn],capture_output=True,text=True).stdout
            if 'JPEG' in ok or 'PNG' in ok: break
            time.sleep(8)
        else: print('fail',fn); continue
        meta[fn]=x; json.dump(meta,open('ph/meta.json','w'),ensure_ascii=False,indent=0); time.sleep(2)
print('done')
