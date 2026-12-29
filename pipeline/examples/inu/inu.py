# 犬が反省した顔をしても、信じるな（2026-12-29）：言い切り → ハズレ2回 → 3・2・1 → 正解 → 2つ目の疑問 → 使える答え → オチ
import sys,random; sys.path.insert(0,'/home/claude')
import short
from short import *
O='/home/claude/inu/'; V=O+'v/'
def ph(f,w): im=Image.open(V+f).convert('RGB'); return np.array(im.resize((w,int(im.height*w/im.width)),Image.LANCZOS))
def cut(a,cx,cy=.5,z=1.):
    h,w=a.shape[:2]; ch=h/z; cw=ch*W/H; x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch))
    return cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_LINEAR)
PIL_=cut(ph('pil.jpg',3000),.36,.5,1.); DAC=cut(ph('dach.jpg',3000),.47,.5,1.)
# 叱る手と犬：白い背景の写真を、手と犬に分けて動かす（かけ算で背景色になじませる）
FG=ph('fing.jpg',3421); hh,ww=FG.shape[:2]
def dogl(s):
    d=FG[:,int(.435*ww):]; return cv2.resize(d,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
hd=FG[:int(.47*hh),:int(.415*ww)]
g=np.linspace(0,1,H)[:,None,None]; BG=(np.array([255,205,120])*(1-g)+np.array([240,140,80])*g)/255.
BG=np.repeat(BG,W,1).astype(np.float32)
D1=dogl(.67); D2=dogl(.80)
def scold(lt,close=0):
    c=np.full((H,W,3),255,np.uint8); D=D2 if close else D1; x0,y0=((190,150) if close else (255,392))
    y0+=int(18*ease(lt/.5)); a=D[:H-y0,:W-x0]; c[y0:y0+a.shape[0],x0:x0+a.shape[1]]=a
    e=y0+a.shape[0]
    if e<H: c[e:]=c[e-3:e-2]
    s=.36; im=cv2.resize(hd,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); an=7*math.sin(lt*13); u=1-ease(lt/.25) if close else 0
    M=cv2.getRotationMatrix2D((0,60),an,1); M[:,2]+=[-190-300*u,(330 if close else 455)]
    h=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(255,255,255)); c=np.minimum(c,h)
    lm=c.min(2,keepdims=True)/255.; return np.clip(c*(1-lm*(1-BG))*(1+.25*(1-lm)),0,255).astype(np.uint8)
rn=random.Random(5); FL=[(rn.uniform(0,W),rn.uniform(-900,1000),rn.uniform(260,520),rn.uniform(14,34),rn.uniform(0,6)) for _ in range(34)]
def fluff(a,lt):
    c=a.copy(); o=np.zeros((H,W),np.uint8)
    for x,y,v,r,p in FL: cv2.circle(o,(int(x+30*math.sin(p+lt*3)),int(y+v*lt+200)),int(r),235,-1,cv2.LINE_AA)
    k=cv2.GaussianBlur(o,(0,0),7)[...,None]/255.; return (c*(1-k)+252*k).astype(np.uint8)
S=[
 dict(w=K,say='犬が反省した顔をしても、信じるな。',sub='',sc='open'),
 dict(w=Z,say='悪いって、わかってる顔でしょ！',sub='悪いって\nわかってる顔でしょ！',sc='pil'),
 dict(w=K,say='ハズレ。おやつを盗んでも、盗まなくても、差はなし。',sub='ハズレ。',sub2=(.75,'盗んでも\n盗まなくても'),sc='bisc',two=1),
 dict(w=Z,say='じゃあ、眠いだけ！',sub='じゃあ\n眠いだけ！',sc='pug'),
 dict(w=K,say='それもハズレ。',sub='それもハズレ。',sc='pug2'),
 dict(w=K,say='あの顔の、犯人は？',sub='あの顔の\n犯人は？',sc='find',count=1,gap=1.35),
 dict(w=K,say='正解は、あなた。',sub='',sc='you',pay=.72,hit=1,py=760,gap=.12),
 dict(w=K,say='叱られた時に、あの顔が増えた。',sub='叱られた時に\nあの顔が増えた',sc='scold',gap=.1),
 dict(w=Z,say='じゃあ、無実の犬を叱ったら？',sub='じゃあ、無実の犬を\n叱ったら？',sc='inno'),
 dict(w=K,say='それが一番、反省顔だった。',sub='それが一番\n反省顔だった',sc='most',pay=.15,py=700,gap=.15),
 dict(w=Z,say='えー、どうすればいいの？',sub='えー\nどうすればいいの？',sc='how'),
 dict(w=K,say='後から叱らず、片付けて、次を防ぐ。',sub='後から叱らず',sub2=(1.0,'片付けて、次を防ぐ'),sc='clean',two=1,gap=.12),
 dict(w=Z,say='ボクも、ニンジン食べてないよ？',sub='ボクも、ニンジン\n食べてないよ？',sc='horse',horse=1),
 dict(w=K,say='君は、有罪。',sub='',sc='guilty',horse=1),
 dict(w=K,say='あなたの犬は、反省がおする？しない？',sub='あなたの犬は\n反省顔する？しない？',sc='end'),
]
def carrot(sz):
    im=Image.new('RGBA',(300,120),(0,0,0,0)); d=ImageDraw.Draw(im)
    for q in (-24,0,24): d.line((70,60,14,60+q),fill=(60,150,50,255),width=13)
    d.polygon([(62,28),(90,22),(285,56),(288,64),(90,98),(62,92)],fill=(244,120,28,255)); d.ellipse((46,24,104,96),fill=(244,120,28,255))
    for x in (110,150,195): d.line((x,34+x*.06,x+6,60),fill=(204,88,14,255),width=5)
    return im.resize((int(300*sz),int(120*sz)),Image.LANCZOS)
MX,MY=.36,.78   # ちゃるめらの口もと（画像の割合）
_c=carrot(.95).rotate(20,expand=True,resample=Image.BICUBIC); short.HB=short.HB.copy(); short.HB.alpha_composite(_c,(max(0,int(short.HB.width*MX-_c.width/2)),int(short.HB.height*MY-_c.height/2)))
dim=lambda a,k: cv2.convertScaleAbs(a,alpha=k)
def scene(L,lt,t):
    s=L['sc']
    if L.get('sub2'):
        L.setdefault('s0',L['sub']); L['sub']=L['sub2'][1] if lt>=L['sub2'][0] else L['s0']
    if s=='open': return scold(lt)
    if s=='pil': return fluff(PIL_,lt)
    if s=='bisc': return clip(V+'bisc.mov',4+lt,.62,.5,1.)
    if s=='pug': return dim(clip(V+'pug.mov',1+lt,.33,.95,1.3),.93)
    if s=='pug2': return dim(clip(V+'pug.mov',4+lt,.33,.95,1.3),.93)
    if s=='find': return clip(V+'corgi.mov',.5+lt*1.3,.53,.5,1.)
    if s=='you': return clip(V+'angry.mov',1+lt,.40,.45,1.12)
    if s=='scold': return scold(lt,1)
    if s=='inno': return clip(V+'collie.mov',4+lt,.47,.5,1.)
    if s=='most': return clip(V+'corgi.mov',12.+lt,.50,.5,1.)
    if s=='how': return fluff(DAC,lt)
    if s=='clean': return clip(V+'angry.mov',(2 if lt<.95 else 9)+lt,.40 if lt<.95 else .60,.5,1.)
    if s in('horse','guilty'): return dim(cv2.GaussianBlur(clip(V+'collie.mov',9+lt+(2 if s=='guilty' else 0),.45,.5,1.),(0,0),14),.7)
    return clip(V+'boxer.mov',2+lt,.5,.5,1.)
def over(d,L,lt,t,fr):
    s=L['sc']
    if s=='bisc' and lt>.75: big(d,(W/2,540),'差はなし',int(170*back((lt-.75)/.2)))
    if s=='pug2': big(d,(W/2,520),'ハズレ',int(190*back(lt/.2)),(70,130,255))
    if s=='find':
        n=lt-(L['t1']-L['t0'])
        if n>0: big(d,(W/2,1000),str(max(1,3-int(n/.45))),int(260*(1+.15*max(0,1-(n%.45)/.15))))
    if s=='you' and lt>.68: big(d,(W/2,1200),'あなた',int(260*back((lt-.68)/.2)))
    if s=='inno': txt(d,(W/2,520),'無実',150*back(lt/.2),(150,245,130),18,f=FD)
    if s=='most': big(d,(W/2,540),'一番！',int(190*back(lt/.2)))
    if s=='guilty':
        k=back(lt/.2); st=Image.new('RGBA',(700,330),(0,0,0,0)); q=ImageDraw.Draw(st); q.rounded_rectangle((12,12,688,318),30,outline=RED+(255,),width=18,fill=(255,255,255,225)); q.text((350,165),'有罪',font=F(210,FD),fill=RED,anchor='mm')
        st=st.rotate(-10,expand=True,resample=Image.BICUBIC); w=max(1,int(st.width*(1.5-.5*min(1,k)))); st=st.resize((w,int(st.height*w/st.width))); fr.alpha_composite(st,(max(0,W//2-st.width//2),470))
def cover(d,t): pass
SRC=['資料：Horowitz 2009（犬14頭の実験）','※映像はイメージ：Adobe Stock']
if __name__=='__main__': run(S,scene,over,'inu',O,'/home/claude/bgm/Volatile_Reaction_loop.wav','',SRC,cover,title=('犬が反省した顔をしても','信じるな'))
