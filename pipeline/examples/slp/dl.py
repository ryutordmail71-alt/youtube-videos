import json,glob,subprocess,time,sys
UA='YouTubeVideoBot/1.0 (https://github.com/ryutordmail71-alt/youtube-videos)'
want={'ck1':'Classic alarm clock 20180513','ck2':'Mechanical Alarm Clock.jpg','ck3':'Old alarm clock on the bookshelf','rt1':'Lab rat 180202(1)','rt2':'Wistar rat','rt3':'File:Laboratory rat.jpg',
'ct1':'Sleeping cat on her back','ct2':'Supine cat sleeping','yw1':'Macaca fuscata juvenile yawning','yw2':'Panthera leo yawn','yw3':'157 Jaguar yawning','bd1':'empty bed with pillow and side pillow 01',
'sr1':'A sunrise and skyscrapers as seen from Shiodome','sr2':'Tokyo street empty at sunrise','dg1':'A digital alarm clock in Glasgow'}
allr=[]
for f in glob.glob('cand/c_*.json'): allr+=json.load(open(f))
meta={}
for k,s in want.items():
    r=next((x for x in allr if s in x['title']),None)
    if not r: print('miss',k); continue
    for i in range(5):
        c=subprocess.run(['curl','-s','-L','-m','60','-A',UA,'-o',f'ph/{k}.jpg','-w','%{http_code}',r['thumb']],capture_output=True,text=True).stdout
        if c=='200': break
        time.sleep(8)
    print(k,c,r['lic'],r['artist'],r['title'][:60]); meta[k]=r; time.sleep(2)
json.dump(meta,open('ph/meta.json','w'),ensure_ascii=False,indent=0)
