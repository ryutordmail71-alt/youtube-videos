# 宇宙の骨の回の図：骨の中（スポンジ状）・比べる棒・17人・まっすぐ歩けない
import numpy as np
_rng=np.random.RandomState(7)
_N=[]
for i in range(70):
    _N.append((_rng.uniform(-1,1),_rng.uniform(-1,1)))
_N=[p for p in _N if p[0]**2+p[1]**2<0.92]
_E=set()
for i,(x,y) in enumerate(_N):
    ds=sorted(((x-a)**2+(y-b)**2,j) for j,(a,b) in enumerate(_N) if j!=i)[:3]
    for _,j in ds: _E.add((min(i,j),max(i,j)))
_E=sorted(_E); _CUT=set(_rng.choice(len(_E),int(len(_E)*0.12),replace=False))
def lattice(d,cx,cy,R,loss,u=1.0):
    d.ellipse((cx-R-14,cy-R-14,cx+R+14,cy+R+14),fill=(70,18,24,235),outline=(240,225,200,255),width=12)
    for k,(i,j) in enumerate(_E):
        if loss>0 and k in _CUT: continue
        (x1,y1),(x2,y2)=_N[i],_N[j]
        w=int((15 if loss==0 else 11)*u)
        if w<1: continue
        d.line((cx+x1*R,cy+y1*R,cx+x2*R,cy+y2*R),fill=(245,232,205,255),width=w)
    for k,(x,y) in enumerate(_N): r=(9 if loss==0 else 6)*u; d.ellipse((cx+x*R-r,cy+y*R-r,cx+x*R+r,cy+y*R+r),fill=(245,232,205,255))
def draw_fx2(fr,Ln,lt,k):
    from PIL import Image, ImageDraw
    fx=Ln['fx']
    fr.alpha_composite(Image.new('RGBA',(W,H),(8,12,24,int(190*k)))); d=ImageDraw.Draw(fr)
    if fx=='bone':
        txt(d,(W//2,150),'骨の中（スポンジのような部分）※イメージ',48,st=7)
        lattice(d,W//2-380,470,230,0); txt(d,(W//2-380,760),'出発の前',50,st=7)
        if Ln.get('after'):
            u=ease((lt-0.2)/0.6); lattice(d,W//2+380,470,230,1,0.6+0.4*(1-u) if u<1 else 0.6+0.0)
            txt(d,(W//2+380,760),'半年後',50,fill=RED,st=7)
            if Ln.get('pct') and lt>0.5: txt(d,(W//2+380,470),'-6〜10%',int(110*min(1.08,back((lt-0.5)/0.3))),fill=RED,st=12)
        else:
            d.ellipse((W//2+380-244,470-244,W//2+380+244,470+244),outline=(255,255,255,200),width=6); txt(d,(W//2+380,470),'？',180,st=10); txt(d,(W//2+380,760),'半年後',50,st=7)
    if fx=='cmp':
        txt(d,(W//2,140),Ln.get('ctitle','骨がへる速さ（腰・背骨）'),54,st=8)
        rows=[('宇宙','1か月で','1〜2%',1.5,RED),('地球のお年寄り','1年で','0.5〜1%',0.75,(200,205,220))]
        for i,(a,b,c,v,col) in enumerate(rows):
            u=ease((lt-0.15-i*0.5)/0.6); y=300+i*200
            txt(d,(500,y+20 if (i==1 or Ln.get('rv')) else y+50),a,50,st=7,anchor='rm')
            if i==0 and not Ln.get('rv'):
                d.rounded_rectangle((540,y+10,1240,y+90),16,outline=(255,255,255,200),width=5); txt(d,(890,y+50),'？',70,st=8); continue
            txt(d,(500,y+80),b,40,fill=(255,230,170),st=6,anchor='rm')
            bw=int(700*v/1.5*u); d.rounded_rectangle((540,y+10,540+max(bw,10),y+90),16,fill=col)
            if u>0.2: txt(d,(560+bw,y+50),c,60,st=8,anchor='lm')
    if fx=='ppl':
        n=Ln.get('pn',0); txt(d,(W//2,140),'宇宙から帰って1年後（17人）',54,st=8)
        for i in range(17):
            cx=W//2-640+i*80; cy=420; red=(i<9 and n>0 and lt>0.3+i*0.08)
            col=RED if red else (220,225,235); d.ellipse((cx-22,cy-110,cx+22,cy-66),fill=col); d.rounded_rectangle((cx-28,cy-58,cx+28,cy+40),14,fill=col)
        if n>0 and lt>1.2: txt(d,(W//2,600),'すねの骨が もどりきらない：9人',62,fill=RED,st=9)
    if fx=='walk':
        txt(d,(W//2,140),'目を閉じて、まっすぐ歩くテスト',54,st=8)
        d.line((300,620,1620,620),fill=(255,255,255,160),width=6)
        import math
        u=min(1,lt/1.6); pts=[(300+1320*s/60, 620-(math.sin(s*0.35)*90+math.sin(s*0.9)*30)*(s/60)) for s in range(int(61*u))]
        if len(pts)>1: d.line(pts,fill=RED,width=14,joint='curve')
        txt(d,(W//2,760),'「ほぼ無理だった」',64,fill=RED,st=9)
_dc2=draw_custom
def draw_custom(fr,Ln,lt,k):
    if Ln['fx'] in ('bone','cmp','ppl','walk'): return draw_fx2(fr,Ln,lt,k)
    return _dc2(fr,Ln,lt,k)
