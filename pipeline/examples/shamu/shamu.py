# シャム猫は冬に黒くなる？（ショートのみ・E8-N3「結果が見える」、2026-12-27 ユーザー依頼「バズりやすく、アルゴリズムを突破できるショート」）
# 週次ネタ調査 2026-12-27 でいちばん伸びたショート（冬になると丸焦げになる猫 157万回）と同じ題材。素材：Adobe Stock（/home/claude/shamu/v）
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/short_base')
from short import *
O='/home/claude/shamu/'; V=O+'v/'
_P={}
def photo(n,lt,cx=.5,cy=.5,z0=1.,z1=1.08,dur=3.):
    if n not in _P: _P[n]=cv2.cvtColor(cv2.imread(V+n+'.jpg'),cv2.COLOR_BGR2RGB)
    a=_P[n]; h,w=a.shape[:2]; z=z0+(z1-z0)*min(1,lt/dur); ch=h/z; cw=min(w,ch*W/H); ch=cw*H/W
    x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch))
    return cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_AREA)
S=[
 dict(w=K,say='シャム猫は、寒いと黒くなる。',sub='',c=('v','hand',.6,1,.4,.5,1.)),
 dict(w=Z,say='え、日焼け！？',sub='え、日焼け！？',c=('p','portrait',0,0,.5,.42,1.05)),
 dict(w=K,say='冬に日焼けはしない。黒いのは、耳と、足と、しっぽ。共通点は？',sub='黒いのは、耳と足としっぽ。\n共通点は？',c=('v','hand',11.5,1,.42,.5,1.),gap=1.45,count=1,dots=1),
 dict(w=Z,say='わかった！よくよごれるところ！',sub='わかった！\nよく汚れるところ！',c=('v','hand',13.6,1,.47,.5,1.)),
 dict(w=K,say='と思うじゃん？正解は、体の冷たいところ。',sub='',c=('v','hand',2.6,.25,.36,.62,1.15),pay=1.25,hit=1,temp=1),
 dict(w=K,say='色を作る仕組みが、温かいと止まって、冷えると動く。',sub='色を作る仕組みが\n温かいと止まり、冷えると動く',c=('p','walk',0,0,.55,.5,1.),two=1),
 dict(w=Z,say='じゃあ、子猫は？',sub='じゃあ、子猫は？',c=('v','play',2.5,1,.5,.5,1.)),
 dict(w=K,say='おなかの中は温かいから、生まれた日は、ほぼ真っ白。',sub='お腹の中は温かいから\n生まれた日は、ほぼ真っ白',c=('p','kit2',0,0,.5,.45,1.),pay=1.9),
 dict(w=K,say='寒い所で暮らす猫ほど、全体が黒っぽくなりやすい。',sub='寒い所で暮らす猫ほど\n全体が黒っぽくなりやすい',c=('two',),pay=.9,hit=1),
 dict(w=Z,say='じゃあボクも、冬は黒くなる！？',sub='じゃあボクも\n冬は黒くなる！？',c=('v','play',9.5,1,.5,.5,1.),horse=1),
 dict(w=K,say='馬はならない。でも猫は、毛を刈った所が黒く生えることもある。',sub='馬はならない。でも猫は\n刈った所が黒く生えることも',c=('v','hand',15.4,.5,.45,.5,1.),patch=1),
 dict(w=Z,say='服を着せたら？',sub='服を着せたら？',c=('p','kitten',0,0,.5,.5,1.)),
 dict(w=K,say='そこだけ白く生えた記録がある。約百年前の話。',sub='そこだけ白く生えた記録がある\n（約100年前）',c=('v','play',14,1,.5,.5,1.),pay=.4),
 dict(w=K,say='あなたの猫、冬に色、変わった？',sub='あなたの猫\n冬に色、変わった？',c=('v','hand',19.2,1,.44,.5,1.)),
]
def scene(L,lt,t):
    c=L['c']
    if c[0]=='v': _,n,t0,sp,cx,cy,z=c; return clip(V+n+'.mov',t0+lt*sp,cx,cy,z)
    if c[0]=='p': _,n,_a,_b,cx,cy,z=c; return photo(n,lt+(0 if L is S[0] else 0),cx,cy,z,z+.07)
    # 2枚並べ：暖かい所（クリーム色）と寒い所（黒っぽい）
    a=photo('walk',lt,.5,.5,1.25,1.3); b=photo('portrait',lt,.5,.45,1.,1.05); o=np.empty_like(a)
    o[:,:W//2]=a[:,W//4:W//4+W//2]; o[:,W//2:]=b[:,W//4:W//4+W//2]; o[:,W//2-4:W//2+4]=255; return o
# 冷たいところ＝青、温かいところ＝赤（hand.mov 1.8秒〜の構図に合わせた目安の位置。サーモグラフィーではなくイメージ）
COLD=[(120,500,125),(940,460,120),(540,1360,90),(890,1330,90),(1020,1080,70)]
def over(d,L,lt,t,fr):
    if L.get('count'):
        u=t-L['t1']; txt(d,(W/2,480),str(3-min(2,int(u/.45))) if 0<=u<1.4 else '？',190,'white',16,f=FD)
    if L.get('temp'):
        if lt<1.15: txt(d,(W/2,1180),'と思うじゃん？',96*back(lt/.2),'white',13); return
        k=ease((lt-1.1)/.5); P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P)
        q.ellipse((500,720,780,1020),fill=(255,70,40,int(100*k)))
        for x,y,r in COLD: q.ellipse((x-r,y-r,x+r,y+r),fill=(60,150,255,int(120*k)),outline=(200,230,255,int(230*k)),width=5)
        P=P.filter(ImageFilter.GaussianBlur(10)); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
        txt(d,(W/2,1160),'冷たい＝黒',int(140*back((lt-1.1)/.25)),(150,210,255),15,f=FD)
        txt(d,(W/2,330),'正解：体の冷たいところ',62,'white',10); txt(d,(640,870),'温かい',46,(255,200,185),8)
        txt(d,(36,1250),'※温度の色はイメージ',30,'white',5,'la')
    if L.get('two') and lt>.3:
        txt(d,(W/2,420),'体の真ん中：温かい → 白っぽい',58,(255,200,180),10)
        lt>1.6 and txt(d,(W/2,520),'耳・足・しっぽ：冷たい → 黒',58,(160,215,255),10)
    if L['say'].startswith('おなか'):
        big(d,(W/2,430),'ほぼ真っ白',int(150*back((lt-1.8)/.2))) if lt>1.8 else None
        txt(d,(W/2,1150),'色は生後2週間ごろから出はじめる',44,'white',8)
    if L['c'][0]=='two':
        txt(d,(W/4,400),'暖かい所',70,(255,200,180),11); txt(d,(3*W/4,400),'寒い所',70,(160,215,255),11); txt(d,(W/2,1150),'※2匹は別の猫・イメージ',34,'white',6)
    if L.get('patch') and lt>1.0:
        u=ease((lt-1.0)/.4); P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P)
        q.ellipse((420,480,700,720),outline=(255,255,255,int(240*u)),width=8); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
        txt(d,(W/2,420),'刈る → 冷える → 黒く生える',int(66*back((lt-1.0)/.25)),'white',11)
    if L['say'].startswith('そこだけ'): big(d,(W/2,430),'白く生えた',int(140*back((lt-.4)/.2))) if lt>.4 else None
def cover(d,t):
    txt(d,(W/2,250),'シャム猫は',140,st=16); big(d,(W/2,1380),'冬に黒くなる？',int(128*(1+.07*max(0,math.sin((t-.1)*4.2))*(.1<t<1.))))
from PIL import ImageFilter
if __name__=='__main__': run(S,scene,over,'shamu',O,'/home/claude/bgm/Investigations_loop.wav','シャム猫は、冬に黒くなる？',['参考：Wikipedia「Acromelanism」・National Geographic・UC Davis VGL（説明欄）','※個体差があります／映像・写真：Adobe Stock'],cover)
