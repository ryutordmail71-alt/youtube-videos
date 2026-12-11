import json,subprocess,sys,time,urllib.parse,os,re,html
UA='ChrumeraVideoBot/1.0 (https://github.com/ryutordmail71-alt/youtube-videos; noreply@anthropic.com)'
def get(url,out=None):
    a=['curl','-s','-L','-m','60','-A',UA]
    if out: a+=['-o',out,'-w','%{http_code}']
    return subprocess.run(a+[url],capture_output=True,text=True).stdout
def clean(s): return html.unescape(re.sub('<[^>]+>','',s or '')).strip()
meta=json.load(open('cmeta.json')) if os.path.exists('cmeta.json') else {}
for line in open(sys.argv[1]).read().strip().split('\n'):
    key,q=line.split('|')
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=14,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=1280,format='json'))
    d=None
    for _ in range(5):
        r=get(u)
        try: d=json.loads(r); break
        except Exception: print('retry',key,flush=True); time.sleep(20)
    if d is None: continue
    pages=sorted(d.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',0))
    k=0
    for p in pages:
        ii=p['imageinfo'][0]; em=ii.get('extmetadata',{})
        lic=clean(em.get('LicenseShortName',{}).get('value',''))
        if re.search(r'NC|ND|fair|Copyrighted',lic,re.I) or not re.search(r'CC|Public|PD',lic,re.I): continue
        if ii.get('width',0)<900: continue
        name=f'{key}{k}'; out=f'cand/{name}.jpg'
        for _ in range(4):
            c=get(ii['thumburl'],out)
            if c=='200': break
            time.sleep(8)
        if c!='200': print('fail',name,c); continue
        meta[name]=dict(title=p['title'],lic=lic,artist=clean(em.get('Artist',{}).get('value','')),url=ii['descriptionurl'],desc=clean(em.get('ImageDescription',{}).get('value',''))[:150])
        k+=1
        time.sleep(2)
    print(key,k,flush=True); json.dump(meta,open('cmeta.json','w'),ensure_ascii=False,indent=0); time.sleep(4)
