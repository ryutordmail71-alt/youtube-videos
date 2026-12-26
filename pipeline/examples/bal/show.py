import sys, math, subprocess, wave, json, os, urllib.request, urllib.parse, time
sys.path.insert(0,'/home/claude/yvq/pipeline/examples/s1/jack'); import eng
from world import *; from script import *; from PIL import ImageDraw, ImageFont, ImageFilter
MODE=sys.argv[1]; V_=MODE=='short'; S=SHORT if V_ else MAIN; W,H=(1080,1920) if V_ else (1920,1080); FPS=30; T_=f'/tmp/bal_{MODE}'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype('/home/claude/yvq/assets/fonts/MPLUSRounded1c-ExtraBold.ttf',s)
    return _f[s]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,70,70); YEL=(255,226,80)
def cl(x): return max(0.,min(1.,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def eo(x): x=cl(x); return 1-(1-x)**3
def back(x,s=1.7): x=cl(x)-1; return x*x*((s+1)*x+s)+1
def build():
    sr=24000; t=.05; ch=[]
    for i,L in enumerate(S):
        f=f'{T_}_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.17 if L['w']==K else 1.2)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',.10 if V_ else .16)
    tot=t+(.1 if V_ else .2); b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open(f'{T_}_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    # 場面の始まりと、風船の数の動き
    st=0;n=10
    for i,L in enumerate(S):
        L['i']=i; L['e']=S[i+1]['t0']-.04 if i+1<len(S) else tot
        if L.get('cut') or i==0 or S[i-1]['sh']!=L['sh']: st=L['t0']-.04; n=L.get('n0',L.get('n',10))
        L['st']=st; L['na']=n; n=L.get('n',n); L['nb']=n; L['s0']=max(0,L['t0']-.04)
        L['lt0']=S[i-1]['lt0'] if i and L.get('lift') and S[i-1].get('lift') and not L.get('cut') else L['s0']+(L.get('grow',.8) if L['na']!=L['nb'] else 0)*.95
    for L in S:
        L['se']=max(M['e'] for M in S if M['st']==L['st'])
    json.dump(S,open(f'{T_}.json','w')); return tot
def nat(L,t):
    a,b=max(L['na'],1),max(L['nb'],1)
    if a==b: return b
    d=L.get('grow',min(.8,L['e']-L['s0'])) if L['sh']!='pump' or L.get('grow') else L['e']-L['s0']
    return math.exp(math.log(a)+(math.log(b)-math.log(a))*ease((t-L['s0'])/d))
def cam_fit(bot,top,Rw,az=0.,fov=38,ex=0):
    hf=.42 if V_ else .66; h=top-bot; d=h/(2*hf*math.tan(math.radians(fov)/2)); 
    d=max(d,(Rw*2)/(2*(.86 if V_ else .6)*math.tan(math.radians(fov)/2)*W/H),2.0)
    c=(top+bot)/2; vis=2*d*math.tan(math.radians(fov)/2); c2=c-vis*(.085 if V_ else .06)
    ey=max(c2*.35+.6,.5) if bot<3 else c2-2
    return (ex+d*math.sin(az),ey,d*math.cos(az)),(ex,c2,0),fov
def carrot(x,y,z,s,ang,bite=0):
    o=[];ca,sa=math.cos(ang),math.sin(ang)
    for i in range(26):
        u=i/25
        if u<bite: continue
        r=(.012+.026*u**.7)*s; q=(u-.5)*.24*s; o.append((x+q*ca,y+q*sa,z,r,.95,.27+.03*(i%3),.02,2))
    if bite<1:
        for k in range(5):
            for j in range(5):
                a=ang+(k-2)*.28; q=.12*s+j*.018*s; o.append((x+.10*s*ca+(q-.10*s)*math.cos(a),y+.10*s*sa+(q-.10*s)*math.sin(a),z+(k%2)*.01,.011*s,.10,.45,.08,3))
    return o
def coin():
    im=Image.new('RGBA',(225,225),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((3,3,221,221),fill=(150,154,162)); d.ellipse((9,9,215,215),fill=(214,217,223)); d.ellipse((24,24,200,200),fill=(192,196,204)); d.ellipse((30,30,194,194),fill=(224,227,232)); d.text((112,110),'1',font=F(130),fill=(140,145,155),anchor='mm')
    return {225:np.ascontiguousarray(np.asarray(im.convert('RGBa'))),112:np.ascontiguousarray(np.asarray(im.convert('RGBa').resize((112,112),Image.LANCZOS)))}
def qmark():
    im=Image.new('RGBA',(450,450),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((6,6,444,444),fill=(255,255,255)); d.ellipse((26,26,424,424),fill=(236,52,60)); d.text((225,220),'？',font=F(300),fill='white',anchor='mm'); a=im.convert('RGBa'); return {450:np.ascontiguousarray(np.asarray(a)),225:np.ascontiguousarray(np.asarray(a.resize((225,225),Image.LANCZOS)))}
CO=coin(); QM=qmark(); RR=None
def scene(L,t):
    """3Dの絵を1枚描く"""
    global RR
    if RR is None: RR=R(W,H,2)
    sh=L['sh']; ts=t-L['st']; du=max(.1,L['se']-L['st']); u=ts/du; talk=L['w']==Z and t<L['t1']; hb=abs(math.sin(ts*9))*.05 if talk else 0
    kw=dict(haze=.0011)
    if sh in('fly','end'):
        by=62+.35*math.sin(t*.9); g=rig(50000,by,t,tilt=.05*math.sin(t*1.3),hy=hb,hrot=.05*math.sin(t*2.2)); az=.35-.5*u if L['i']<3 else -.45+.5*u
        if V_: e,q,f=(30*math.sin(az),by+1.0,33*math.cos(az)),(0,by+3.4,0),44
        else: e,q,f=(24*math.sin(az),by+4.5,24*math.cos(az)),(0,by+4.6,0),42
        kw.update(haze=.0008,shc=(0,by+7,0),shr=9)
    elif sh in('horse','pump','you'):
        n=nat(L,t); y=0; hop=0
        if L.get('hop'): hop=max(0,math.sin(ts*8.5))**2*.10
        if L.get('lift'): x=max(0,t-L['lt0']); y=(1.6 if V_ else .9)*x**2.1 if sh=='horse' else .55*(1-math.exp(-x*1.2))*1.5+.05*math.sin(x*2)
        tl=.06*math.sin(ts*8.5) if L.get('hop') else (.03*math.sin(t*1.5) if y>.05 else 0)
        g=rig(n,y+hop,t,tilt=tl,fresh=(n*.05+1 if L['na']!=L['nb'] else 0),hy=hb,hs=(1-.12*hop*4,1+.12*hop*4) if hop else (1,1),basket=True)
        if sh=='you': g['boards']=[(QM,0,y+1.32,-.05,1.05,.06*math.sin(t*2),1,1)]
        top=g['c'][1]+g['R']; az=(.10 if n>3000 else .22)-.18*u
        yc=min(y*.72,24); e,q,f=cam_fit(yc*.5-.15,top-(y-yc),g['R']+.3,az,ex=(-1.6 if not V_ else -.6)*cl((g['R']-3)/3))
        if y>0 and sh=='horse': q=(q[0],q[1]+y*.12,q[2])
        kw.update(shc=(0,3.,0),shr=max(6,min(18,g['R']*2.2+4))); kw['sph']=[]
        if L.get('drop'):
            x=t-min(M['s0'] for M in S if M.get('drop') and M['st']==L['st']); r=np.random.default_rng(8); b=[]
            for i in range(170):
                a=r.random()*6.28; rr=g['R']*(.55+.75*r.random()); p=r.random()*2.6; w=x-p*.9
                if w<0: continue
                yy=g['c'][1]-g['R']*.5-1.1*w**1.4*(.8+.5*r.random()); yy=max(yy,.07); b.append((math.cos(a)*rr+.12*math.sin(w*3+i)*(yy>.1),yy,math.sin(a)*rr,.62,*(PC[i]*.75),.5*math.sin(i+w*2*(yy>.1)),.5*math.cos(i)))
            if b: g['bal']=np.concatenate([g['bal'],A(b)])
        if sh=='horse' and y>.1:
            pass
    elif sh=='one':
        g=rig(1,0,t,basket=False); y=1.6+.03*math.sin(ts*2.4); b=g['bal'][:1].copy(); b[0,:3]=(0,y+.33,0); b[0,4:7]=(.86,.05,.07); b[0,7:9]=(.06*math.sin(ts*1.7),0); g.update(bal=b,lines=[(0,y+.12,0,0,y-.30,0,.0016,.95,.95,.92)],boxes=[],boards=[],clus=(0,0,0,0))
        for i in range(10):
            k=back((ts-.25-i*.10)/.25)
            if k>.02: g['boards'].append((CO,.004*math.sin(ts*2+i),y+.075-i*.0385,.004,.036*k,.05*math.sin(ts*2+i),1,1))
        e,q,f=(.25-.2*u,y+.10,2.35 if V_ else 1.75),(0,y+(-.06 if V_ else .0),0),30; kw.update(shc=(0,y,0),shr=1.2)
    elif sh=='item':
        n=nat(L,t); k=L['kind']; hh={'carrot':.05,'suika':.14,'rice':.24,'fridge':.90}[k]; y=0
        if L.get('lift'): x=max(0,t-L['lt0']); y=(.5 if k!='carrot' else .34)*(1-math.exp(-x*1.6))*(1+x*.55)
        top_=y+2*hh; tie=top_+(.28 if hh<.5 else .6); g=rig(n,tie-2.75,t,rope=.35+rad(n)*.18,basket=False,fresh=(n*.06+1 if L['na']!=L['nb'] else 0)); T=(0,tie,0); sp=[];bx=[]
        if k=='carrot': sp=carrot(0,y+.05,0,1.15,.08*math.sin(t*1.5)+(-.1),0); g['lines'].append((*T,.0,y+.06,0,.004,.8,.65,.4))
        if k=='suika': sp=[(0,y+hh,0,hh,1,1,1,4)]; g['lines']+= [(*T,s*.09,y+hh*1.75,.03,.006,.8,.65,.4) for s in(-1,1)]
        if k=='rice': bx=[(0,y+hh,0,.17,hh,.07,.25,.02*math.sin(t*2),6,0,0,0)]; g['lines']+= [(*T,s*.15,y+hh*2,0,.007,.75,.55,.3) for s in(-1,1)]
        if k=='fridge': bx=[(0,y+hh,0,.34,hh,.33,.3,.015*math.sin(t*2),5,0,0,0)]; g['lines']+= [(*T,s*.3,y+hh*2,q*.25,.012,.75,.55,.3) for s in(-1,1) for q in(-1,1)]
        g['boxes']=bx; kw['sph']=sp; e,q,f=cam_fit(-.05+y*.5,g['c'][1]+g['R']-y*.25,g['R']+.15,.3-.25*u); kw.update(shc=(0,max(.5,g['R']),0),shr=max(1.6,min(14,g['R']*2.4+1)))
    elif sh=='sky':
        by=62+.12*math.sin(t*1.1); ea=L.get('eat',0); g=rig(50000,by,t,tilt=.03*math.sin(t*1.4),hy=hb*1.2,hrot=.05*math.sin(t*2.4)); sp=[]
        if ea:
            x=t-L['s0']; k=eo(ts/.5); p={.5:0,1:.12 if x>.2 else 0,2:cl(.15+.9*x/max(.5,(L['e']-L['s0'])))}[ea] if not V_ else (cl((ts-1.0)/1.5)*.9 if ea==1 else 1)
            p=math.floor(p*6)/6; mx,my=-.27,by+1.32-.42; cx=mx-.30-(1-k)*1.2+p*.30
            if p<1: sp=carrot(cx+.0,my+.02*math.sin(t*18)*(p>0),.62,1.9,math.pi+.12,p)
            if p>0:
                for i in range(7): a=(t*2.2+i*.37)%1; sp.append((mx-.05-.25*a*math.cos(i),my-.05-.5*a*a+.12*a,.66,.013*(1-a)+.002,.95,.35,.05,2))
        e,q,f=(1.1-.6*u,by+1.35,7.0 if V_ else 5.4),(-.05 if V_ else 0,by+.55 if V_ else by+.95,0),36; kw.update(haze=.0008,shc=(0,by+2,0),shr=5,sph=sp)
    elif sh in('fall','land'):
        if sh=='fall':
            en=L['se']-.62; x=cl((t-L['st'])/(en-L['st'])); by=62*(1-x**1.7); ld=t-en
        else: by=0; ld=9
        sq=math.exp(-max(0,ld)*7)*math.cos(ld*22)*.16 if ld>0 else 0; wob=.10*math.sin(t*7) if by>.5 else 0
        g=rig(50000,max(0,by),t,tilt=wob*.6,hy=hb+(.03*math.sin(t*23) if by>.5 else 0),hrot=wob,hs=(1+sq,1-sq)); sp=[]
        if 0<ld<1.6:
            k=eo(ld/1.0)
            for i in range(110): a=i*2.399; q_=.6+.4*math.sin(i*1.7); sp.append((math.cos(a)*(.8+k*2.3*q_),max(.02,3.4*q_*ld*(1-ld*1.5)),math.sin(a)*(.7+k*1.9*q_),.045*(1-k*.8),.16+.06*(i%3),.40,.07,0))
        if sh=='land': e,q,f=(1.0-.6*u,1.55,8.0 if V_ else 6.4),(-.1,.85 if V_ else 1.05,0),38
        else: e,q,f=(3.0-1.5*u,max(1.5,by+4.5*cl(by/12)),11.5 if V_ else 10.5),(0,max(1.0,by+1.0) if V_ else max(1.5,by+1.5),0),46
        kw.update(haze=.0009,shc=(0,by+2,0),shr=9,sph=sp)
    elif sh=='tank':
        g=rig(10,0,t,dx=0); ln=[];sp=[]; m=int(100*eo(ts/1.5))
        for i in range(m):
            c,r=i%20,i//20; x=(c-9.5)*.42; z=-1.6-r*.55; a=eo((ts*66-i)/8); y=(1-a)*1.2; ln.append((x,y+.02,z,x,y+1.28,z,.125,.45,.47,.50)); sp+= [(x,y+1.30,z,.125,.20,.50,.32,2),(x,y+1.46,z,.045,.75,.70,.45,2)]
        g['lines']+=ln; kw['sph']=sp; e,q,f=(2.2-2.6*u,2.7,9.4),(0,1.35,-1.2),34; kw.update(shc=(0,1,-1.5),shr=6)
    elif sh=='house':
        bs=8.57; x=max(0,t-min([M['s0'] for M in S if M.get('up') and M['st']==L['st']])); y=0 if x<=0 else (150 if x>1.7 else 3.2*x**2.2)
        n=300; R_=rad(n)*bs; hx=2.3; tie=np.array((0,y+9.2,0)); c=tie+np.array((math.sin(t*.8)*.3,7.0+R_,0)); p=PK[:n]*bs; b=np.zeros((n,9),np.float32); b[:,:3]=c+p; b[:,3]=bs; b[:,4:7]=PC[:n]; dv=b[:,:3]-tie; dv/=np.linalg.norm(dv,axis=1)[:,None]; b[:,7]=dv[:,0]*.8;b[:,8]=dv[:,2]*.8
        ln=[(*tie,*(b[i,:3]-dv[i]*.2*bs),.02,.93,.93,.9) for i in range(0,n,2) if p[i,1]<R_*.2]
        bx=[(0,y+1.7,0,hx,1.7,hx,0,0,7,0,0,0)]
        for j in range(9): bx.append((0,y+3.4+.2*j+.1,0,hx*(1-(j+.6)/9),.10,hx*.98,0,0,0,.98,.80,.40))
        an=math.atan2(1.8,hx); l=math.hypot(1.8,hx)/2+.18
        for s in(-1,1): bx.append((s*(hx/2+.05),y+3.4+.92,0,l,.07,hx+.3,0,-s*an,0,.62,.14,.12))
        bx.append((1.2,y+5.0,-.8,.22,.55,.22,0,0,0,.65,.32,.25))
        for s in(-1,1):
            for q in(-1,1): ln.append((s*hx,y+3.45,q*hx,*tie,.035,.60,.40,.20))
        g=dict(bal=b,lines=ln,boxes=bx,boards=[],clus=(0,0,0,0)); d=52 if not V_ else 60; e,q,f=(d*math.sin(.3-.3*u)-4,y*1.0+(5 if y<100 else 9),d*math.cos(.3-.3*u)),(-3,y+11.5,0),44
        kw.update(shc=(0,y+10,0),shr=20,haze=.0011 if y<100 else .0007); 
        if y>=100: kw['clouds']=sum([cloud(-26+i*17,y-6+(i*7%11),-34-(i*13%20),6,500+i) for i in range(5)],[])
    o=RR.draw(e,q,f,bal=g['bal'],clus=g['clus'],lines=g['lines'],boxes=g['boxes'],boards=g['boards'],**kw)
    return Image.fromarray(o)
HI={Z:Image.open(B+'horse_cutout.png').convert('RGBA'),K:Image.open(B+'horse_hakase.png').convert('RGBA')}
hz=250 if V_ else 205; HS={k:v.resize((int(v.width*hz/v.height),hz),Image.LANCZOS) for k,v in HI.items()}
ys=np.arange(H); gg=np.zeros((H,W,4),np.uint8); gg[...,3]=np.maximum(np.clip((ys-H*.60)/(H*.34),0,1)*150,np.clip((H*.17-ys)/(H*.17),0,1)*95)[:,None]; SH=Image.fromarray(gg,'RGBA')
def txt(d,xy,s,sz,fill='white',st=12,a='mm'): d.text(xy,s,font=F(sz),fill=fill,stroke_width=int(st),stroke_fill=(18,14,20),anchor=a)
def wid(s): return sum(1 if ord(c)>255 else .58 for c in s)
def overlay(fr,L,t):
    fr=fr.convert('RGBA'); lt=t-L['s0']; sh=L['sh']
    if sh=='end':
        fr=fr.filter(ImageFilter.GaussianBlur(9)); fr.alpha_composite(Image.new('RGBA',(W,H),(10,14,34,120)))
    fr.alpha_composite(SH); d=ImageDraw.Draw(fr); cx=W//2
    # 見出し
    hd=None
    for M in S[:L['i']+1]: hd=M.get('head',hd)
    if V_: txt(d,(cx,205),'風船でちゃるめらを飛ばす',58,st=9)
    elif sh!='end': d.rounded_rectangle((44,40,44+int(wid(hd)*46)+60,116),20,fill=(196,28,38)); d.text((74,78),hd,font=F(46),fill='white',anchor='lm')
    n=nat(L,t) if 'n' in L else None
    if n and sh in('horse','item','pump','you') and not (L.get('cap') and lt>L.get('grow',.8)*.92):
        s=f'{int(round(n)):,}個'; xy=(cx,335) if V_ else (W-70,96); txt(d,xy,s,104 if V_ else 92,fill=YEL,st=13,a='mm' if V_ else 'rm')
    if L.get('cap'):
        dl=L.get('grow',.8)*.92 if L['na']!=L['nb'] and sh!='pump' else (L['t1']-L['t0'])*.45; u=back((lt-dl)/.28)
        if lt>dl:
            b=150 if L.get('pay')==2 else 120
            if V_: b=min(b,900/wid(L['cap']))
            txt(d,(cx,335) if V_ else (W-70,110),L['cap'],b*max(.3,u),fill=RED if L.get('pay') else YEL,st=15,a='mm' if V_ else 'rm')
    if L.get('big'): txt(d,(cx,345) if V_ else (W-90,150),L['big'],(190 if V_ else 170)*max(.7,back(lt/.3)),fill=RED,st=18,a='mm' if V_ else 'rm')
    if L.get('scale'):
        a=eo(lt/.4)
        if V_: txt(d,(cx,450),'高さ 約12m',84*max(.4,a),fill=YEL,st=12)
    if L.get('count'):
        r=t-(L['t1']-.05)
        if r>0:
            st=(L['e']-L['t1'])/3; k=int(r/st)
            if k<3:
                v=(r%st)/st; x,y=(cx,560) if V_ else (W-300,430); rr=135
                d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(18,14,20,150)); d.arc((x-rr,y-rr,x+rr,y+rr),-90,-90+360*(1-v),fill=YEL,width=18); txt(d,(x,y-6),str(3-k),170*(1.15-.15*eo(v*4)),st=10)
    # 字幕
    ls=L['sub'].split('\n'); col=GREEN if L['w']==Z else 'white'; mx=max(wid(x) for x in ls); k=.88+.12*back(lt/.16)
    if V_: sz=min(90,960/mx); y0=1310-(len(ls)-1)*sz*.6
    else: sz=min(76,1330/mx); y0=(958 if len(ls)==1 else 916)
    for j,x in enumerate(ls): txt(d,(cx,y0+j*sz*1.22),x,sz*k,fill=col,st=11)
    zin=sh in('sky','land') or (sh in('horse','tank') and (n or 10)<1500) or (sh=='fall') or (sh=='pump' and n<400)
    for w in (Z,K):
        if w==Z and zin and L['w']!=Z: continue
        if w==Z and zin and sh!='tank': continue
        im=HS[w]; x=(60 if w==Z else W-60-im.width); y=(1490 if V_ else H-im.height-52); sp=L['w']==w and t<L['t1']; dy=-abs(math.sin(lt*9))*(26 if V_ else 18) if sp else 0
        fr.alpha_composite(im,(x,int(y+dy))); d=ImageDraw.Draw(fr); txt(d,(x+im.width//2,y+im.height+(22 if V_ else 20)),'ちゃるめら' if w==Z else '博士',30 if V_ else 28,fill=GREEN if w==Z else BLUE,st=6)
    d=ImageDraw.Draw(fr); src='※計算をもとにした3DCGのイメージ（かご・ひもの重さは除く）。まねしないで'
    if sh=='house': src='出典：Guinness World Records・National Geographic（2011年）／3DCGのイメージ'
    if sh=='pump' and L['i']: src='浮いている時間：Qualatex社の表（28cmのゴム風船）／1個10秒は仮定／3DCGのイメージ'
    if sh=='one': src='28cmのゴム風船・ヘリウム（Qualatex社の表）／3DCGのイメージ'
    if V_: txt(d,(40,40),src,23,fill=(238,238,242),st=3,a='la')
    else: txt(d,(46,134) if sh!='end' else (46,40),src,22,fill=(238,238,242),st=3,a='la')
    if sh=='end':
        d.rounded_rectangle((110,190,110+860,190+484),18,outline='white',width=6,fill=(38,48,84)); txt(d,(540,150),'次に見るならコレ',50,fill=YEL,st=9); d.ellipse((1290,250,1290+300,550),outline='white',width=6,fill=(38,48,84)); txt(d,(1440,205),'チャンネル登録',50,fill=YEL,st=9)
    return fr.convert('RGB')
def at(t):
    L=S[0]
    for M in S:
        if t>=M['s0']: L=M
    return L
def frame(t): L=at(t); return overlay(scene(L,t),L,t)
def sfx(tot):
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32); r=np.random.default_rng(2)
    def add(t0,s): i=int(t0*sr); s=s[:max(0,len(b)-i)]; b[i:i+len(s)]+=s
    def tone(t0,fq,a=.09,de=15,l=.3): x=np.arange(int(l*sr))/sr; add(t0,(np.sin(2*np.pi*fq*x)*np.exp(-x*de)*np.minimum(1,x/.004)*a).astype(np.float32))
    def pop(t0,a,f): x=np.arange(int(.05*sr))/sr; add(t0,(np.sin(2*np.pi*(f*x+f*2.2*x*x))*np.exp(-x*85)*np.minimum(1,x/.0015)*a).astype(np.float32))
    for L in S:
        s0=L['s0']
        if L.get('n') and L['na']!=L['nb']:
            d=L.get('grow',min(.8,L['e']-s0)) if L['sh']!='pump' or L.get('grow') else L['e']-s0; m=int(min(26*d,abs(L['nb']-L['na'])))
            for k in range(m): pop(s0+d*(k+.6*r.random())/m,.05+.03*r.random(),300+260*r.random())
        if L['sh']=='one' and s0==L['st']:
            for k in range(10): tone(s0+.27+k*.10,1046,.035,30,.12)
        if L.get('pay'):
            dl=L.get('grow',.8)*.92 if L['na']!=L['nb'] and L['sh']!='pump' else (L['t1']-L['t0'])*.45 if L.get('cap') else .05
            q=[523,784,1046] if L['pay']==2 else [523,784]; [tone(s0+dl+.11*j,f,.10) for j,f in enumerate(q)]
        if L.get('count'):
            st=(L['e']-L['t1'])/3; [tone(L['t1']-.05+st*j,660,.08,18) for j in range(3)]
        if L['sh']=='fall' and L['e']==L['se']: tone(L['se']-.62,130,.35,14,.35); tone(L['se']-.62,196,.12,18,.3)
        if L['sh']=='tank' and s0==L['st']: [tone(s0+1.3*j/18,392+(j%3)*40,.03,28,.12) for j in range(18)]
    with wave.open(f'{T_}_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
def load():
    global S; S=json.load(open(f'{T_}.json')); return S[-1]['e']
if __name__=='__main__':
    c=sys.argv[2]
    if c=='build': tot=build(); print(MODE,'tot',round(tot,1)); sfx(tot); eng.mix(f'bal_{MODE}',tot,'/home/claude/bgm/Investigations.mp3',f'{T_}_mix.m4a')
    if c=='kana':
        op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for L in S: print(L['say'],'→',json.loads(op.open(urllib.request.Request(f'{eng.VV}/audio_query?text={urllib.parse.quote(L["say"])}&speaker=13',method='POST')).read())['kana'])
    if c=='sheet':
        load(); a,b=int(sys.argv[3]),int(sys.argv[4]); X=S[a:b]; tw,th=(300,533) if V_ else (640,360); cc=6 if V_ else 4; o=Image.new('RGB',(cc*tw,-(-len(X)//cc)*th))
        for i,L in enumerate(X): o.paste(frame(L['s0']+(L['e']-L['s0'])*.8).resize((tw,th),Image.LANCZOS),(i%cc*tw,i//cc*th))
        o.save(f'{T_}_sheet{a}.jpg',quality=90)
    if c=='seg':
        tot=load(); k,m=int(sys.argv[3]),int(sys.argv[4]); N_=int(tot*FPS); a,b=N_*k//m,N_*(k+1)//m; out=f'{T_}_seg{k}.mp4'
        if os.path.exists(out): sys.exit()
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0: os.rename(out+'.tmp.mp4',out)
