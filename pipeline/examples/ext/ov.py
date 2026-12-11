import json,subprocess,time,urllib.parse,sys,re,os
UA='ChrumeraVideoBot/1.0 (https://github.com/ryutordmail71-alt/youtube-videos; noreply@anthropic.com)'
def get(url,out=None):
    a=['curl','-s','-L','-m','60','-A',UA]
    if out: a+=['-o',out,'-w','%{http_code}']
    return subprocess.run(a+[url],capture_output=True,text=True).stdout
meta=json.load(open('ometa.json')) if os.path.exists('ometa.json') else {}
for line in open(sys.argv[1]).read().strip().split('\n'):
    key,q=line.split('|')
    for _ in range(8):
        r=get('https://api.openverse.org/v1/images/?'+urllib.parse.urlencode({'q':q,'license_type':'commercial,modification','mature':'false','page_size':20,'source':'wikimedia'}))
        m=re.search(r'available in (\d+) second',r)
        if not m: break
        print('wait',m.group(1),flush=True); time.sleep(min(int(m.group(1))+2,200))
    try: d=json.loads(r)
    except Exception: print('bad',key,r[:100]); continue
    k=0
    for x in d.get('results',[]):
        if (x.get('width') or 0)<900: continue
        u=x['url']; mm=re.match(r'https://upload.wikimedia.org/wikipedia/commons/(\w)/(\w\w)/(.+)$',u.split('?')[0])
        if not mm: continue
        fn=mm.group(3); th=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{mm.group(1)}/{mm.group(2)}/{fn}/1280px-{fn}'
        if fn.lower().endswith(('.png','.svg','.tif','.tiff')): th+='.png' if fn.lower().endswith('.svg') else ''
        out=f'cand/{key}{k}.jpg'
        for _ in range(4):
            c=get(th,out)
            if c=='200': break
            time.sleep(8)
        if c!='200': print('fail',key,k,c,flush=True); continue
        meta[f'{key}{k}']=dict(title=x['title'],lic=('CC '+x['license'].upper()+' '+(x.get('license_version') or '')).replace('CC CC0','CC0').replace('CC PDM','Public Domain').strip(),artist=x.get('creator') or '',url=x.get('foreign_landing_url'))
        k+=1; time.sleep(2)
        if k>=10: break
    print(key,k,flush=True); json.dump(meta,open('ometa.json','w'),ensure_ascii=False,indent=0)
