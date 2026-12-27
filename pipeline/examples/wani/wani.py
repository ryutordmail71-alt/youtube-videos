import sys; sys.path.insert(0,'/home/claude')
from short import *
import random
O='/home/claude/wani/'; V=O+'v/'
# ワニの部品：上あごだけ別の層にして、付け根を中心に回す
B=Image.open(V+'p458.jpg').convert('RGB').resize((1530,1019),Image.LANCZOS); B=np.array(B); k9=1.7
def msk(P,bl=3):
    m=np.zeros(B.shape[:2],np.uint8); cv2.fillPoly(m,[(np.array(P)*k9).astype(np.int32)],255,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),bl) if bl else m
UP=[(88,122),(100,70),(118,46),(165,42),(208,52),(232,88),(300,142),(378,190),(432,186),(474,202),(508,214),(520,262),(552,300),(560,322),(520,322),(470,296),(445,286),(400,300),(300,302),(280,262),(222,232),(150,218),(134,150)]
LO=[(48,440),(52,395),(72,352),(92,390),(140,385),(172,355),(210,365),(250,368),(275,392),(320,404),(390,400),(440,378),(470,345),(520,330),(600,320),(640,610),(-10,610),(120,470)]
gr=cv2.cvtColor(B,cv2.COLOR_RGB2BGR); s=cv2.resize(gr,None,fx=.25,fy=.25); hm=cv2.resize(cv2.dilate(msk(UP,0),np.ones((25,25),np.uint8)),(s.shape[1],s.shape[0])); s=cv2.inpaint(s,(hm>60).astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
fill=cv2.cvtColor(cv2.GaussianBlur(cv2.resize(s,(B.shape[1],B.shape[0])),(0,0),5),cv2.COLOR_BGR2RGB); a=msk(UP,4)[...,None]/255.; a=np.maximum(a,cv2.dilate(msk(UP,0),np.ones((13,13),np.uint8))[...,None]/255.); BASE=(B*(1-a)+fill*a).astype(np.uint8)
# 上あごの切り抜き：水の色を外す（輪かくの内側だけ grabCut）
gm=np.where(cv2.erode(msk(UP,0),np.ones((3,3),np.uint8),iterations=16)>0,1,np.where(msk(UP,0)>0,3,0)).astype(np.uint8); cv2.grabCut(gr,gm,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
um=((gm==1)|(gm==3)).astype(np.uint8)*255; um=cv2.GaussianBlur(cv2.morphologyEx(um,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),(0,0),1.2); UPL=np.dstack([B,um]); LOL=np.dstack([B,msk(LO,1.5)])
HG=(548*k9,328*k9); OY=330   # 付け根・画面の中の高さ
CLOSED=38.
def croc(ang,t,dx=0,band=None,tape=0,dy=0):
    """ang=0で全開、CLOSEDで閉じる"""
    M=cv2.getRotationMatrix2D(HG,ang,1); u=aff(UPL,M,B.shape[1],B.shape[0]); c=BASE.copy()
    k=u[...,3:]/255.; c=(c*(1-k)+u[...,:3]*k).astype(np.uint8); k=LOL[...,3:]/255.
    if ang>8: c=(c*(1-k)+LOL[...,:3]*k).astype(np.uint8)
    p=lambda x,y:(M@np.array([x*k9,y*k9,1.]))
    if band is not None:   # 輪ゴム：口先をひとまわり
        a1,a2=p(196,52),p(150,216) if ang<8 else p(170,190); w=band
        q=lambda x,y:(x*k9,y*k9); b1,b2=q(150,396),q(168,468)
        def ln(A,Bq,col,wd): cv2.line(c,tuple(int(v) for v in A),tuple(int(v) for v in Bq),col,wd,cv2.LINE_AA)
        off=math.sin(t*46)*w
        for sx in (0,34):
            A=(a1[0]-20+sx,a1[1]+4+sx*.35); Z2=(b2[0]-20+sx,b2[1]); mid=((A[0]+Z2[0])/2+off,(A[1]+Z2[1])/2)
            for col,wd in (((90,6,10),20),((226,40,44),14),((255,150,140),4)): ln(A,mid,col,wd); ln(mid,Z2,col,wd)
        ln((a1[0]-22,a1[1]+4),(a1[0]+16,a1[1]+16),(226,40,44),14); ln((b2[0]-22,b2[1]),(b2[0]+16,b2[1]),(226,40,44),14)
    if tape:   # 口をひと巻きしたテープ
        for i in range(tape):
            x=150+i*66; A=p(x+22,40+i*46-6); q=(x*k9,468*k9); w=58; P=np.array([(A[0]-w/2,A[1]),(A[0]+w/2,A[1]+18),(q[0]+w/2,q[1]),(q[0]-w/2,q[1]-4)],np.int32)
            ov=c.copy(); cv2.fillPoly(ov,[P],(42,44,52),cv2.LINE_AA); cv2.polylines(ov,[P],True,(120,124,136),3,cv2.LINE_AA); c=cv2.addWeighted(ov,.93,c,.07,0)
    f=np.zeros((H,W,3),np.uint8); x0=int(20-dx); y0=OY+int(dy); im=c[:,x0:x0+W]
    top=cv2.GaussianBlur(cv2.resize(BASE[:60,x0:x0+W],(W//8,H//8)),(0,0),16); f[:]=cv2.resize(top,(W,H)); bot=cv2.resize(cv2.GaussianBlur(cv2.resize(BASE[-160:,x0:x0+W],(W//8,H//8)),(0,0),10),(W,H)); f[y0+500:]=(bot[y0+500:]*.55).astype(np.uint8)
    al=np.ones((im.shape[0],1,1),np.float32); al[:120,0,0]=np.linspace(0,1,120); al[-140:,0,0]=np.linspace(1,0,140)
    r=f[y0:y0+im.shape[0]]; r[:]=(r*(1-al)+im*al).astype(np.uint8); return f
def jaw(lt,snaps,hold=0.):   # 開→バクッ→ゆっくり開く
    a=hold
    for s0 in snaps:
        u=lt-s0
        if -.05<=u<.06: a=CLOSED*min(1,(u+.05)/.09)
        elif .06<=u: a=CLOSED*(1-ease((u-.22)/.5)) if s0!=snaps[-1] or hold==0 else CLOSED
    return a
S=[
 dict(w=K,say='ワニの口、輪ゴム一本で止まる？',sub='',sc='open'),
 dict(w=Z,say='ムリムリ！食べられる！',sub='ムリムリ！\n食べられる！',sc='snap',snap=[.35,1.05]),
 dict(w=K,say='噛む力は、約一・七トン。測った動物で最強。',sub='噛む力は、約1.7トン。\n測った動物で最強',sc='teeth',snap=[.72],pay=.75,two=1),
 dict(w=Z,say='ニンジン何本分！？',sub='ニンジン何本分！？',sc='carrot'),
 dict(w=K,say='約一万一千本。数えなくていい。',sub='約1万1千本。\n数えなくていい',sc='carrot2',gap=.12),
 dict(w=K,say='でも、開ける力は、',sub='でも\n開ける力は…',sc='eye',gap=.3),
 dict(w=K,say='輪ゴムでも止まる、と言われるほど弱い。',sub='輪ゴムでも止まる\nと言われるほど弱い',sc='held',pay=.1,hit=1,py=900,two=1,gap=.15),
 dict(w=Z,say='えっ、開かないの！？',sub='えっ\n開かないの！？',sc='held2'),
 dict(w=K,say='閉じる筋肉は、山もり。開ける筋肉は、ちょっとだけ。',sub='閉じる筋肉は、山もり。\n開ける筋肉は、ちょっと',sc='arrow',two=1),
 dict(w=K,say='だから専門家は、テープで口を止めて運ぶ。',sub='だから専門家は\nテープで口を止める',sc='tape',pay=.9,py=880,two=1),
 dict(w=Z,say='ボク、輪ゴム持って行ってくる！',sub='ボク、輪ゴム\n持って行ってくる！',sc='float',horse=1),
 dict(w=K,say='巻く前に、食べられるよ。',sub='巻く前に\n食べられるよ',sc='snap2',snap=[.55]),
 dict(w=K,say='あなたなら、巻きに行く？',sub='あなたなら\n巻きに行く？',sc='end'),
]
rn=random.Random(3); CAR=[(rn.uniform(40,1040),rn.uniform(0,1.1),rn.uniform(0,6.3),rn.uniform(-4,4),rn.uniform(.7,1.25)) for _ in range(60)]
def carrot(sz):
    im=Image.new('RGBA',(300,120),(0,0,0,0)); d=ImageDraw.Draw(im)
    for q in (-24,0,24): d.line((70,60,14,60+q),fill=(60,150,50,255),width=13)
    d.polygon([(62,28),(90,22),(285,56),(288,64),(90,98),(62,92)],fill=(244,120,28,255)); d.ellipse((46,24,104,96),fill=(244,120,28,255))
    for x in (110,150,195): d.line((x,34+x*.06,x+6,60),fill=(204,88,14,255),width=5)
    return im.resize((int(300*sz),int(120*sz)),Image.LANCZOS)
CI=[carrot(1.),carrot(.8)]
def scene(L,lt,t):
    s=L['sc']
    if s=='open': return croc(1.5+1.5*math.sin(t*5),t,band=5)
    if s=='snap': return croc(jaw(lt,L['snap']),t)
    if s=='teeth':   # 歯が上下から閉じる（写真を上下に分けて動かす）
        u=lt-.75; g=0 if u<-.12 else 300*min(1,(u+.12)/.14) if u<.02 else 300-200*ease((u-.3)/1.2); g=int(g); x0=int(700+lt*30); m=1273; e=940+g
        b=np.empty((H,W,3),np.uint8); b[:]=np.median(TE[m-40:m,700:2300].reshape(-1,3),0); b[:e]=TE[m-e:m,x0:x0+W]
        lo=TE[m:,x0:x0+W]; y=940-g; lo=lo[:H-y]; hs=cv2.cvtColor(lo,cv2.COLOR_RGB2HSV); sky=((hs[...,0]>85)&(hs[...,0]<125)&(hs[...,2]>120)).astype(np.uint8)*255; al=1-cv2.GaussianBlur(sky,(0,0),2)[...,None]/255.
        rr=b[y:y+len(lo)]; rr[:]=(rr*(1-al)+lo*al).astype(np.uint8); return cv2.convertScaleAbs(b,alpha=.95)
    if s in('carrot','carrot2'): return cv2.convertScaleAbs(clip(V+'alli.mov',2+lt+(1.4 if s=='carrot2' else 0),.62,.55,1.35),alpha=.95)
    if s=='eye': return clip(V+'eye.mov',3+lt,.62,.45,1.)
    if s=='held': return croc(CLOSED-1.6*abs(math.sin(lt*9)),t,band=4)
    if s=='held2': return croc(CLOSED-2.4*abs(math.sin(lt*12)),t,band=7)
    if s=='arrow': return croc(CLOSED*(1-ease((lt-1.9)/.6)*.12) if lt>1.9 else CLOSED*ease(lt/.35),t)
    if s=='tape': return croc(CLOSED,t,tape=1+(lt>.45)+(lt>.9))
    if s=='float': return clip(V+'float.mov',1+lt,.42,.5,1.)
    if s=='snap2': return croc(jaw(lt,L['snap']),t)
    return clip(V+'alli.mov',8+lt,.60,.5,1.)
_t=Image.open(V+'p212.jpg').convert('RGB'); TE=np.array(_t.resize((int(_t.width*2600/_t.height),2600),Image.LANCZOS))
def arrow(d,x,y0,y1,w,col):
    s=1 if y1>y0 else -1; hd=w*1.1; P=[(x-w/2,y0),(x+w/2,y0),(x+w/2,y1-s*hd),(x+w,y1-s*hd),(x,y1),(x-w,y1-s*hd),(x-w/2,y1-s*hd)]; d.polygon(P,fill=col,outline='white',width=6)
def over(d,L,lt,t,fr):
    s=L['sc']
    if s=='teeth' and lt>.7: big(d,(W/2,430),'1.7トン',int(200*back((lt-.7)/.2)))
    if s in('carrot','carrot2'):
        g=lt if s=='carrot' else lt+L0
        for i,(x,t0,r,v,z) in enumerate(CAR):
            u=g-t0
            if u<=0: continue
            y=-150+1500*u*u*.9+300*u; fl=1080-(i%6)*62
            if y>fl: y=fl; an=math.degrees(r)
            else: an=math.degrees(r+v*(u-1))
            if s=='carrot2' and lt>1.5: y+=2600*(lt-1.5)**2
            im=CI[i%2].rotate(an,expand=True); 
            y=int(y)
            if y+im.height<=0 or y>=H: continue
            if y<0: im=im.crop((0,-y,im.width,im.height)); y=0
            fr.alpha_composite(im,(max(0,int(min(W-im.width,x-im.width/2))),y))
        if s=='carrot2' and lt<1.6: txt(ImageDraw.Draw(fr),(W/2,430),'約1万1千本',130*back(lt/.2),'white',15,f=FD)
    if s=='held': big(d,(W/2,440),'開かない',int(170*back(lt/.2)))
    if s=='arrow':
        u=back(lt/.3); arrow(d,770,470,470+330*u,150,(226,40,44)); txt(d,(770,415),'閉じる力',70,'white',10)
        if lt>1.7: u=back((lt-1.7)/.3); arrow(d,250,760,760-90*u,34,(90,170,255)); txt(d,(270,600),'開ける力',46,'white',8)
    if s=='tape': txt(d,(W/2,400),'※専門家だけの作業。絶対にまねしないで',46,(255,235,140),9)
L0=1.25
def cover(d,t):
    txt(d,(W/2,250),'ワニの口',110,st=14); big(d,(W/2,1330),'輪ゴムで止まる？',int(120*(1+.06*max(0,math.sin((t-.1)*4.2))*(.1<t<1.))))
if __name__=='__main__': run(S,scene,over,'wani',O,'/home/claude/bgm/Volatile_Reaction_loop.wav','ワニの口、輪ゴムで止まる？',['資料：Erickson ほか 2012（PLoS ONE）・米空軍 2013','※写真を動かしたイメージ／映像：Adobe Stock'],cover)
