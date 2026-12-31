# 餅がのどに詰まったら、お茶で流すな（N4・お正月）。土台：tanpin11/eng11.py
import sys, os; sys.path.insert(0, '/home/claude/tan'); sys.path.insert(0, '/home/claude')
import eng11
from eng11 import *
O = '/home/claude/mochi/out/'; os.makedirs(O, exist_ok=True)
def H(z,k,bg,zs=None,ks=None): return [(Z,z,zs or z,bg+'~',dict(horse=1)),(K,k,ks or k,bg+'~',dict(horse=1,hold=1,gap=.15))]
G=(60,200,90); R=(255,62,62)
AD = '※映像はイメージ：Adobe Stock'
TITLE = ('餅がのどに詰まったら', 'お茶で流すな')
S = [
 (K, '餅が、のどに詰まったら、お茶で流すな。', '', 'choke:.50,.42,1.25', dict(tg=(640,1130,0,.62,R), inset=1)),
 (Z, 'えっ！流し込めば、いいでしょ！', 'えっ！流し込めば\nいいでしょ！', 'water@2.6:.6,.5,1.1'),
 (K, 'ハズレ。無理に、流し込むのは、危険。', '無理に\n流し込むのは危険', 'water@5:.62,.42,1.4'),
 (Z, 'じゃあ、指で、かき出す！', 'じゃあ\n指でかき出す！', 'water@.1:.6,.42,1.7'),
 (K, 'それもハズレ。見えないなら、指を入れない。', '見えないなら\n指を入れない', 'choke:.50,.36,2.0'),
 (K, 'じゃあ、どうする？', 'じゃあ\nどうする？', 'granny@.3:.6,.5,1', dict(count=1)),
 (K, '正解は、背中を、強く叩く。', '', 'granny@7.2:.62,.5,1', dict(big=[('背中を叩く', .7, 860, 180, G)], pay=.7, hit=1, gap=.12)),
 (K, 'けんこうこつの間を、手のひらの付け根で、何度も。', '肩甲骨の間を\n手のひらの付け根で', 'back:.49,.5,1.15', dict(tg=(560,900,.3,.55,R), snap=[.3,.85,1.4,1.95,2.5])),
 (K, '声が出ないなら、まわりの人が、いちいちきゅうばん。', '声が出ないなら\n周りの人が119番', 'eat@13.2:.6,.5,1.05'),
 (Z, 'でも、ひとりだったら？', 'でも\n一人だったら？', 'eat@1:.55,.45,1.1'),
 (K, 'いちいちきゅうばんして、椅子の背に、おなかを、強く押しつける。', '119番して\n椅子の背にお腹を', 'chair@1:.62,.55,1.25', dict(big=[('強く押しつける', 2.7, 560, 140, G)], pay=2.7, tg=(755,830,2.7,.7,G), gap=.15)),
] + H('ボク、ニンジン派だから、大丈夫！', 'ニンジンも、詰まります。', 'mochi:.5,.45,1', zs='ニンジン派だから\n大丈夫！', ks='ニンジンも\n詰まります') + [
 (K, 'お正月、誰と、お餅を食べる？', 'お正月\n誰とお餅を食べる？', 'family@2:.45,.5,1.1', dict(end='その人に送ってあげて')),
]
_mi=None
def inset(fr,t):
    # 1コマ目から「餅」が見えるように、焼き餅の丸窓
    global _mi
    if _mi is None:
        im=Image.open(V+'mochi.jpg').convert('RGB'); w,h=im.size; c=(int(w*.515),int(h*.40)); r=int(h*.33)
        im=im.crop((c[0]-r,c[1]-r,c[0]+r,c[1]+r)).resize((800,800),Image.LANCZOS); m=Image.new('L',(800,800),0); ImageDraw.Draw(m).ellipse((4,4,796,796),fill=255); im.putalpha(m); ImageDraw.Draw(im).ellipse((8,8,792,792),outline='white',width=26); _mi=im
    s=int(400*(1+.05*math.sin(t*5))); im=_mi.resize((s,s),Image.LANCZOS); fr.alpha_composite(im,(235-s//2+15,1230-s//2))
def over2(d,L,lt,t,fr):
    if L.get('inset'): inset(fr,t)
    if 'tg' in L:
        x,y,t0,per,c=L['tg']; u=lt-t0
        if u>=0:
            p=(u%per)/per; a=ImageDraw.Draw(fr,'RGBA')
            for k in (0,.35):
                q=p-k
                if 0<=q<1: r=60+190*ease(q); a.ellipse((x-r,y-r,x+r,y+r),outline=c+(int(235*(1-q)),),width=max(3,int(18*(1-q))))
            r=58+10*(1-p); a.ellipse((x-r,y-r,x+r,y+r),fill=c+(70,),outline=(255,255,255,235),width=6)
    over(d,L,lt,t,fr)
def lines2(S):
    X=lines(S)
    for L in X:
        if 'snap' in L: L['snap']=[o for o in L['snap']]
    return X
if __name__ == '__main__':
    run(lines2(S), scene, over2, 'mochi', O, BGM['s'], '', ['資料：政府広報オンライン・東京消防庁・Mayo Clinic', AD], cover, title=TITLE)
