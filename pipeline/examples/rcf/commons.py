"""Commons search: python3 commons.py "<query>" <prefix> <n>"""
import json,sys,subprocess,urllib.parse,os,re
def get(u,out=None):
    a=['curl','-s','-L','-m','60','-A','YouTubeVideoBot/1.0 (https://github.com/ryutordmail71-alt/youtube-videos)',u]
    if out: a[1:1]=['-o',out,'-w','%{http_code}']
    return subprocess.run(a,capture_output=True,text=True).stdout
q,pre,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=30,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=1280))
import time
for _ in range(6):
    r=get(u)
    if r.startswith("{"): break
    time.sleep(15)
d=json.loads(r); idx=json.load(open('cand/commons.json')) if os.path.exists('cand/commons.json') else {}
k=0
for p in sorted(d.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',0)):
    ii=p['imageinfo'][0]; m=ii.get('extmetadata',{}); lic=m.get('LicenseShortName',{}).get('value','')
    if not re.search(r'CC BY|CC0|Public domain|PD',lic,re.I) or re.search(r'NC|ND',lic): continue
    if ii['width']<1000: continue
    art=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:60].strip()
    out=f'cand/{pre}{k}.jpg'; c=get(ii.get('thumburl',ii['url']),out)
    idx[f'{pre}{k}']=dict(title=p['title'],lic=lic,artist=art,page=ii.get('descriptionurl'))
    print(c,out,lic,art[:30],p['title'][:70]); k+=1
    if k>=n: break
json.dump(idx,open('cand/commons.json','w'),ensure_ascii=False,indent=0)
