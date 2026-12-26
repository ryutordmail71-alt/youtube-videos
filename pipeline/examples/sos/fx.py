
# 小さすぎる祖先の回の図：大きさくらべ（scale）・生き物の絵（creature）・上から見た頭（head）・ならべる（ladder）
sys.path.insert(0,'/home/claude/sos')
import creat
_cr={}
def CR(kind,w,**k):
    key=(kind,w,tuple(sorted(k.items())))
    if key not in _cr:
        if kind=='sacco': _cr[key]=creat.sacco(w)
        elif kind=='ikaria': _cr[key]=creat.ikaria(w,**k)
        elif kind=='haiko': _cr[key]=creat.haiko(w,**k)
        elif kind=='rice': _cr[key]=creat.rice(w)
        elif kind=='head': _cr[key]=creat.head_top(w,**k)
    return _cr[key]
def note_img(d): d.text((28,112),'※生き物の絵はイメージ（論文の説明をもとに単純化）',font=F(24),fill=(230,230,236),anchor='la',stroke_width=4,stroke_fill='black')
def draw_custom(fr,Ln,lt,k):
    fx=Ln['fx']; fr.alpha_composite(Image.new('RGBA',(W,H),(10,14,26,int(175*k))))
    d=ImageDraw.Draw(fr); dur=max(0.5,Ln['t1']-Ln['t0'])
    if fx=='creature':
        kind=Ln['cr']; u=ease(lt/0.5) if not Ln.get('cont') else 1
        if kind=='sacco': im=CR('sacco',520)
        elif kind=='ikaria': im=CR('ikaria',900,t=round((lt*4)%6.28,1))
        elif kind=='haiko': im=CR('haiko',1100,eyes=2,t=round((lt*3)%6.28,1))
        else: im=CR('haiko',1100,eyes=4,glow=1.0,t=round((lt*3)%6.28,1))
        s=0.85+0.15*u; im2=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
        y=430-im2.height//2+int(math.sin(lt*2)*8)
        fr.alpha_composite(im2,(W//2-im2.width//2,y)); d=ImageDraw.Draw(fr)
        if Ln.get('flab'): txt(d,(W//2,150),Ln['flab'],52,st=8)
        note_img(d)
    if fx=='head':
        e=Ln.get('eyes',2); g=1.0 if e==4 else 0.0
        im=CR('head',760,eyes=e,glow=g)
        if e==4 and lt<1.2:
            P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P); A=int(200*(1-lt/1.2))
            for x in (0.43,0.57): cx=W//2-380+int(760*x); q.ellipse((cx-90,260,cx+90,440),fill=(255,220,120,A))
            fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(30)))
        fr.alpha_composite(im,(W//2-380,200)); d=ImageDraw.Draw(fr)
        txt(d,(W//2,150),Ln.get('flab','上から見た頭（イメージ）'),50,st=8); note_img(d)
    if fx=='scale':
        items=Ln['sc']; mx=max(m for _,m,_ in items); ppm=min(720/mx, 160)
        txt(d,(W//2,150),Ln.get('stitle','ほぼ実物の比率で並べると'),50,st=8)
        n=len(items); xs=[W//2+int((i-(n-1)/2)*(min(900,1500/n))) for i in range(n)]
        for i,(kind,mm,lab) in enumerate(items):
            u=1 if Ln.get('cont') else ease((lt-0.15-i*0.45)/0.4)
            if u<=0: continue
            w=max(30,int(mm*ppm))
            im=CR(kind,w) if kind!='haiko' else CR('haiko',w,eyes=2)
            if kind=='ikaria': im=CR('ikaria',w)
            im=im.copy(); im.putalpha(im.split()[3].point(lambda v:int(v*u)))
            fr.alpha_composite(im,(xs[i]-im.width//2,440-im.height//2)); d=ImageDraw.Draw(fr)
            txt(d,(xs[i],560),lab,46,fill=(255,230,150) if i==n-1 else 'white',st=7)
        # ものさし（1mmきざみ・10mmごとに長い線）
        L=int(10*ppm); x0=W//2-L//2 if mx<=12 else W//2-int(5*ppm); y0=650
        if mx<=12:
            d.line((x0,y0,x0+L,y0),fill='white',width=4)
            for j in range(11): h=24 if j in (0,5,10) else 12; d.line((x0+j*ppm,y0,x0+j*ppm,y0-h),fill='white',width=3)
            txt(d,(x0+L//2,y0+40),'10mm（1cm）',34,st=5)
        else:
            L=int(10*ppm); d.line((x0,y0,x0+L,y0),fill='white',width=4); d.line((x0,y0,x0,y0-24),fill='white',width=3); d.line((x0+L,y0,x0+L,y0-24),fill='white',width=3)
            txt(d,(x0+L//2,y0+40),'1cm',34,st=5)
        note_img(d)
    if fx=='ladder':
        txt(d,(W//2,150),'ご先祖様の大きさ（目安）',52,st=8)
        cards=[('ikaria','2〜7mm','5億5500万年前'),('haiko','約2.5cm','5億1800万年前'),('tarsier','約100g','6500万年前'),('you','きみ','いま')]
        for i,(kind,big,yr) in enumerate(cards):
            u=1 if Ln.get('cont') else ease((lt-0.1-i*0.5)/0.35)
            if u<=0: continue
            cx=W//2-660+i*440; cy=430; bw,bh=190,200
            d.rounded_rectangle((cx-bw,cy-bh,cx+bw,cy+bh),22,fill=(25,30,48,int(235*u)),outline=(255,255,255,int(200*u)),width=3)
            if kind in ('ikaria','haiko'):
                im=CR(kind,int(56*(1+i*2.2))) if kind=='ikaria' else CR('haiko',300,eyes=2)
                fr.alpha_composite(im,(cx-im.width//2,cy-60-im.height//2))
            elif kind=='tarsier':
                ph=LC.get(('tarsier',2.0,.5,.45,1.6,1.0),0,320,200); fr.paste(ph,(cx-160,cy-160))
            else:
                ph=LC.get(('eye1',2.0,.5,.5,1.3,1.0),0,320,200); fr.paste(ph,(cx-160,cy-160))
            d=ImageDraw.Draw(fr)
            txt(d,(cx,cy+90),big,58,fill=RED if i==3 else 'white',st=7); txt(d,(cx,cy+160),yr,30,fill=(255,225,150),st=5)
            if i<3: txt(d,(cx+220,cy),'▶',40,st=5)
        note_img(d)
