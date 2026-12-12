import json,os
c=json.load(open('credits.json')); m={}
IMG={'storm','heath','dog1','dog2','lab','lab2','marsh','pier'}   # その場所そのものではない写真＝イメージ
for x in c:
    n=os.path.basename(x['file'])[:-4]
    if not os.path.exists('ph/'+n+'.jpg'): continue
    m[n]=dict(artist=x['creator'] or '作者不明',lic=x['license'].strip(),image=n in IMG,title=x['title'],source=x['source'])
json.dump(m,open('ph/meta.json','w'),ensure_ascii=False,indent=1); print(list(m))
