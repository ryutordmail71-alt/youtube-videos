import json,sys,subprocess,urllib.parse,os
def s(q,n=8):
    u='https://images-api.nasa.gov/search?'+urllib.parse.urlencode(dict(q=q,media_type='image'))
    r=json.loads(subprocess.run(['curl','-s','-m','40',u],capture_output=True,text=True).stdout)
    for it in r['collection']['items'][:n]:
        d=it['data'][0]; print(d['nasa_id'][:48],'|',d.get('center'),'|',d['title'][:70],'|',(d.get('secondary_creator') or d.get('photographer') or '')[:40])
def get(nid,out):
    for suf in ('~large.jpg','~orig.jpg','~medium.jpg','~large.png','~orig.png'):
        u=f'https://images-assets.nasa.gov/image/{nid}/{nid}{suf}'
        c=subprocess.run(['curl','-s','-m','90','-o','/home/claude/uch/ph/tmp','-w','%{http_code}',u.replace(' ','%20')],capture_output=True,text=True).stdout
        if c=='200':
            subprocess.run(['python3','-c',f"from PIL import Image;im=Image.open('/home/claude/uch/ph/tmp').convert('RGB');s=min(1,2400/max(im.size));im.resize((int(im.width*s),int(im.height*s))).save('/home/claude/uch/ph/{out}',quality=92);print(im.size)"]); 
            m=json.load(open('/home/claude/uch/cand/meta.json')) if os.path.exists('/home/claude/uch/cand/meta.json') else {}
            m[out]=nid; json.dump(m,open('/home/claude/uch/cand/meta.json','w'),indent=0); print('ok',out,suf); return
    print('FAIL',nid)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for q in sys.argv[2:]: print('##',q); s(q)
    else:
        for a in sys.argv[2:]: nid,o=a.split('=>'); get(nid,o)
