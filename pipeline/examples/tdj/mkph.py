import json, os
from PIL import Image
A='/home/claude/youtube-videos/assets/photos'
def cm(k,i):
    x=json.load(open(f'cand/s_{k}.json'))[i]; return dict(src_file=f'cand/{k}_{i}.jpg', title=x['title'].replace('File:',''), artist=x['artist'].strip().split('\n')[0], lic=x['lic'], page=x['page'])
M={}
def put(name, d, img=True, where=''):
    d=dict(d); d['img']=img; d['where']=where; M[name]=d
S=[('kes1','kes',3,True,''),('kes2','kes',6,True,''),('zas1','zasb',2,True,''),('zas2','zasb',3,True,''),('jin1','jinb',5,True,''),('jin2','tun',5,True,''),
('jgy1','jgy',1,False,'山形県鶴岡市 善宝寺'),('koi1','koi',7,True,''),('tbb1','tbb',0,True,'兵庫県の県道'),('tbb2','tun',1,True,''),('tun1','tun',1,True,''),
('hnk1','hnk',0,True,''),('hnk2','toi',6,True,''),('tel1','tel',0,True,''),('tel2','tel',2,True,''),('gif1','gif',1,True,'岐阜県（岐阜羽島駅）'),('gif2','gif',0,True,''),
('oit1','sumi',3,False,'1881年の版画「隅田川の夜」'),('oit2','sumi',5,True,'隅田川'),('yak1','toku',5,True,'徳島県'),('yak2','toku',6,True,'徳島県'),
('yag1','yag',1,False,'千葉県市川市 八幡の藪知らず'),('yag2','yag',5,False,'千葉県市川市 八幡の藪知らず（夜）'),('kdn1','kdn',0,False,'1836年のかわら版'),('cow1','cow',2,True,''),
('skm1','apt',0,True,''),('ymn1','ymn',1,True,''),('ush1','ush',5,True,''),('ush2','apt',1,True,''),('ksr1','mu1',0,True,''),('ksr2','mu2',6,True,''),('oji2','apt',1,True,'')]
for n,k,i,img,w in S: put(n+'.jpg',cm(k,i),img,w)
F={'black-eyed-kids/fogstreet.jpg':('jik1',"Streetlights illuminating fog on a residential street at night",'Spritegrape','CC BY 4.0','https://commons.wikimedia.org/wiki/File:Streetlights_illuminating_fog_on_a_residential_street_at_night.jpg'),
 'jikuu-ossan/maru_night.jpg':('jik2','Night of Marunouchi20211021','Nryate','CC BY-SA 4.0','https://commons.wikimedia.org/wiki/File:Night_of_Marunouchi20211021.jpg'),
 'kunekune/paddy_wide.jpg':('knk1','Sakura Rice Fields','Follow Your Nose','CC BY 2.0','https://www.flickr.com/photos/31816015@N02/4845499708'),
 'kunekune/scarecrow.jpg':('knk2','scarecrow','oezguerc','CC BY 2.0','https://www.flickr.com/photos/134691288@N02/23490755656'),
 'kunekune/road.jpg':('hss1','ribbon','davedehetre','CC BY 2.0','https://www.flickr.com/photos/22433418@N04/4880371507'),
 'kunekune/paddy_mtn.jpg':('hss2','Field of Gold','rumpleteaser','CC BY 2.0','https://www.flickr.com/photos/45958245@N00/6045033001')}
for f,(n,t,a,l,p) in F.items():
    M[n+'.jpg']=dict(src_file=f'{A}/{f}',title=t,artist=a,lic=l,page=p,img=True,where='',src='Flickr' if 'flickr' in p else 'Wikimedia Commons')
import sys
for extra in sys.argv[1:]:   # name=key:i[:where]
    n,r=extra.split('='); k,i=r.split(':')[:2]; put(n+'.jpg',cm(k,int(i)),True,'')
for n,d in M.items():
    im=Image.open(d['src_file']).convert('RGB'); im.thumbnail((1600,1600))
    if n=='ksr1.jpg':
        from PIL import ImageFilter; im=im.filter(ImageFilter.GaussianBlur(3))
    im.save('ph/'+n,quality=90)
json.dump(M,open('ph/meta.json','w'),ensure_ascii=False,indent=0)
print(len(M))
