# シュレッダーの回の図：紙が細長く／細かく切れて、元に戻る（イメージ）
PW,PH=440,600
def make_page():
    p=Image.new('RGB',(PW,PH),(248,246,238)); d=ImageDraw.Draw(p)
    for y in range(100,PH-40,36): d.line((40,y,PW-40,y),fill=(205,215,230),width=2)
    d.text((PW//2,58),'秘密のメモ',font=F(48),fill=(200,40,40),anchor='mm')
    rows=['ニンジンの','隠し場所は','冷蔵庫の','2段目','博士には','内緒！']
    for i,s in enumerate(rows): d.text((50,150+i*72),s,font=F(56),fill=(30,30,45),anchor='lm')
    d.text((PW-50,PH-50),'ちゃるめら',font=F(34),fill=(60,120,60),anchor='rm')
    return p
PAGE=make_page().convert('RGBA')
NS=14
def strips_img(prog,seed=3,glow=False,cross=False):
    """prog 0=ばらばら 1=元どおり。PW×PH を中心に、まわりに散らばる"""
    rr=random.Random(seed); C=Image.new('RGBA',(W,H),(0,0,0,0))
    if not cross:
        sw=PW/NS; pieces=[(i,0,int(i*sw),0,int((i+1)*sw),PH) for i in range(NS)]
    else:
        nx,ny=14,18; sw=PW/nx; sh=PH/ny
        pieces=[(i,j,int(i*sw),int(j*sh),int((i+1)*sw),int((j+1)*sh)) for i in range(nx) for j in range(ny)]
    X0,Y0=W//2-PW//2,165
    for (i,j,a,b,c,e) in pieces:
        im=PAGE.crop((a,b,c,e))
        sx=rr.uniform(160,W-260) if not cross else rr.uniform(200,W-260); sy=rr.uniform(150,200) if not cross else rr.uniform(120,640); ang=rr.uniform(-80,80) if cross else rr.uniform(-22,22)
        u=ease(min(1,max(0,(prog*1.25-rr.uniform(0,0.25)))))
        x=sx+(X0+a-sx)*u; y=sy+(Y0+b-sy)*u; an=ang*(1-u)
        r=im.rotate(an,expand=True,resample=Image.BICUBIC)
        sh_=Image.new('RGBA',r.size,(0,0,0,90)); sh_.putalpha(r.split()[3].point(lambda v:v*0.35))
        C.alpha_composite(sh_,(int(x+6),int(y+8))); C.alpha_composite(r,(int(x),int(y)))
    if glow and prog>=0.999 and not cross:
        P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P)
        for k in (5,6,7):
            xx=X0+int(k*PW/NS); q.line((xx,Y0,xx,Y0+PH),fill=(255,80,80,255),width=6)
        C.alpha_composite(P.filter(ImageFilter.GaussianBlur(6))); C.alpha_composite(P)
    return C
_cache={}
def draw_custom(fr,Ln,lt,k):
    fx=Ln['fx']; fr.alpha_composite(Image.new('RGBA',(W,H),(10,12,22,int(170*k))))
    dur=max(0.5,Ln['t1']-Ln['t0'])
    if fx in ('strips','cross'):
        a,b=Ln.get('sp',(0,1)); prog=a+(b-a)*ease(min(1,lt/max(0.6,dur*0.85)))
        key=(fx,round(prog,3),Ln.get('glow',False))
        C=strips_img(prog,glow=Ln.get('glow',False),cross=(fx=='cross'))
        fr.alpha_composite(C); d=ImageDraw.Draw(fr)
        lab=Ln.get('flab')
        if lab: txt(d,(W//2,128),lab,50,st=8)
        d.text((28,112),'※パズルの図はイメージ',font=F(24),fill=(230,230,236),anchor='la',stroke_width=4,stroke_fill='black')
    if fx=='levels':
        d=ImageDraw.Draw(fr); txt(d,(W//2,130),'シュレッダーの細かさ（ISO/IEC 21964 の区分）',48,st=8)
        items=[('P-1・P-2','細長く切る','幅6〜12mm',(70,330,0)),('P-4','十字に切る','1片160mm²以下',(0,0,1)),('P-7','とても細かい','1片5mm²以下',(0,0,2))]
        for i,(lv,kind,size,_) in enumerate(items):
            u=1 if Ln.get('cont') else ease((lt-0.2-i*0.6)/0.4)
            if u<=0: continue
            cx=W//2-520+i*520; cy=470
            d.rounded_rectangle((cx-200,cy-190,cx+200,cy+190),20,fill=(245,244,238,int(255*u)))
            rr=random.Random(i)
            if i==0:
                for s in range(6): d.rectangle((cx-150+s*52,cy-160,cx-150+s*52+34,cy+160),fill=(200,205,215))
            elif i==1:
                for s in range(40): x=rr.uniform(cx-170,cx+150); y=rr.uniform(cy-170,cy+150); d.rectangle((x,y,x+26,y+16),fill=(195,200,212))
            else:
                for s in range(500): x=rr.uniform(cx-180,cx+176); y=rr.uniform(cy-180,cy+176); d.rectangle((x,y,x+4,y+3),fill=(170,175,190))
            txt(d,(cx,cy-235),lv,52,fill=RED if i==2 else 'white',st=8)
            txt(d,(cx,cy+232),kind,44,st=7); txt(d,(cx,cy+290),size,38,fill=(255,220,120),st=6)
