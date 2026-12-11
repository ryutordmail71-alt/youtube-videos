import json,shutil
from PIL import Image
m=json.load(open('cmeta.json')); m.update(json.load(open('ometa.json')))
PICK={'meg1.jpg':('meg2','復元模型'),'meg5.jpg':('meg10','復元模型'),'art0.jpg':('art3','復元図'),'art1.jpg':('art10','復元模型'),
'arg0.jpg':('arg1','骨格'),'arg1.jpg':('arg0','復元図'),'que3.jpg':('que3','復元図'),'que4.jpg':('que4','骨格の復元'),
'gig0.jpg':('gig0','復元模型'),'gig1.jpg':('gig5','あごの骨の化石'),'smi0.jpg':('smi0','骨格'),'smi1.jpg':('smi1','骨格'),
'arc1.jpg':('arc1','骨格'),'arc0.jpg':('arc0','骨格の図・人との比較'),'dun3.jpg':('dun3','頭の化石（複製）'),'dun2.jpg':('dun2','復元図'),
'tit4.jpg':('tit4','復元模型'),'tit7.jpg':('tit7','背骨の化石'),'sar0.jpg':('sar7','頭の骨'),'sar1.jpg':('sar8','骨格'),}
import sys
PICK.update(json.load(open('pick2.json')) if __import__('os').path.exists('pick2.json') else {})
cap=json.load(open('ph/caps.json')) if __import__('os').path.exists('ph/caps.json') else {}
for out,(k,what) in PICK.items():
    im=Image.open(f'cand/{k}.jpg').convert('RGB'); im.thumbnail((1600,1600)); im.save(f'ph/{out}',quality=88)
    a=m[k]['artist'] or '作者不明'; a=a.replace('\n',' ').split(' (http')[0].split(', Lee')[0][:40]
    cap[out]=f'{what}　写真：{a}（{m[k]["lic"]}）Wikimedia Commons'
old={'w_back.jpg':'写真：シロナガスクジラ Adam J. Searcy（CC BY）','w_pico.jpg':'写真：シロナガスクジラ ポルトガル Vsevolod Rudyi（CC BY）','w_fluke.jpg':'写真：シロナガスクジラの尾びれ メキシコ（iNaturalist・CC0）','w_blow.jpg':'写真：シロナガスクジラの潮ふき（iNaturalist・CC0）',
'jaw_t.jpg':'あごの復元　写真：JJonahJackalope（CC BY-SA）','jaw_b.jpg':'あごの復元　写真：Serge Illaryonov（CC BY）','teeth.jpg':'あごの復元　写真：James St. John（CC BY）','trex.jpg':'骨格　写真：jurvetson（CC BY 2.0）Flickr'}
cap.update(old)
json.dump(cap,open('ph/caps.json','w'),ensure_ascii=False,indent=0)
for k,v in cap.items(): print(k,v)
