# 本編「生き残りクイズ 全10問」（2026-12-31・横1920x1080）
import sys,re,json,os,subprocess,wave,math; sys.path.insert(0,'/home/claude')
import short; short.W,short.H=1920,1080
from short import *
import eng
W,H=1920,1080; O='/home/claude/honpen/'; HV='/home/claude/hebi/v/'; KV='/home/claude/kurage/v/'; V=O+'v/'
_i=Image.open(HV+'viper.jpg').convert('RGB'); VP=np.array(_i)
g_=cv2.cvtColor(VP,cv2.COLOR_RGB2GRAY); m=np.zeros((g_.shape[0]+2,g_.shape[1]+2),np.uint8); a_=cv2.GaussianBlur(VP,(0,0),1.5)
for p in ((5,5),(1560,5),(1560,2300),(1560,1200),(5,900)): cv2.floodFill(a_,m,p,(0,0,0),(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE)
A=255-m[1:-1,1:-1]; A=cv2.morphologyEx(cv2.morphologyEx(A,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((25,25))); A=cv2.GaussianBlur(cv2.erode(A,np.ones((9,9))),(0,0),1.6); VR=np.dstack([VP,A])
dim=lambda a,k: cv2.convertScaleAbs(a,alpha=k)
def viper(lt,t0=.12,x1=-60,y1=200,s1=.60):
    bg=dim(clip(V+'trail.mov',3+lt*.5,.42,.62,1.35),.85); u=back((lt-t0)/.3,1.2) if lt>t0 else 0; s=s1*(.86+.14*u)+.012*max(0,lt-.5)
    sp=cv2.warpAffine(VR.astype(np.float32),np.float32([[s,0,x1-420*(1-u)],[0,s,y1+260*(1-u)]]),(W,H)); put(bg,np.clip(sp,0,255).astype(np.uint8),0,0); return bg
def cutv(cx,cy,z):
    a=VP; h,w=a.shape[:2]; cw=w/z; ch=cw*H/W; x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch)); return cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_CUBIC)

DIRS=[V,HV,KV,'/home/claude/v/']; _P={}
def find(n):
    for d in DIRS:
        for e in ('.mov','.jpg'):
            if os.path.exists(d+n+e): return d+n+e
    raise SystemExit('ない '+n)
def shot(s,lt):
    m=re.match(r'(\w+?)([\^!]?)(?:@([\d.]+))?(?::([\d.,]+))?(~?)$',s); n,fl,t0,c,bl=m.groups(); c=[float(x) for x in (c or '.5,.5,1').split(',')]; cx,cy=c[0],c[1]; z=c[2] if len(c)>2 else 1.; dk=c[3] if len(c)>3 else 1.
    if n=='viper': return viper(lt)
    if n=='vface': return cutv(cx,cy,z+.05*lt)
    f=find(n)
    if f.endswith('.jpg'):
        if n not in _P: _P[n]=np.array(Image.open(f).convert('RGB'))
        a=_P[n]; h,w=a.shape[:2]; zz=z*(1+.05*lt); cw=min(w,h*W/H)/zz; ch=cw*H/W; x=int(min(max((cx+.008*lt)*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch)); a=cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_LINEAR)
    else: a=clip(f,float(t0 or 0)+lt,cx,cy,z)
    if fl: a=(a[::-1] if fl=='^' else a[:,::-1]).copy()
    if bl: a=dim(cv2.resize(cv2.GaussianBlur(cv2.resize(a,(480,270)),(0,0),5),(W,H),interpolation=cv2.INTER_CUBIC),.7)
    return a if dk==1 else dim(a,dk)
from full_script import SEC,HEAD,TAIL
S=[]
def add(r,n=0,q=None,src=''):
    w,say,sub,sc=r[:4]; o=dict(r[4]) if len(r)>4 else {}
    L=dict(w=K if w=='K' else Z,say=say,sub=sub,sc=sc,n=n,q=q,src=src); c=o.pop('c',None)
    if c is not None:
        L['show']=3; m=re.search(r'p(\d)',c); m and L.update(pick=int(m[1])); m=re.search(r'x(\d+)',c); L['ng']=[int(k) for k in m[1]] if m else []; L['ng0']=[k for k in L['ng'] if S and k in S[-1].get('ng',[])]; L['good']='g' in c
        if L['good'] and S and S[-1].get('good'): L['held']=1
    L.update(o); S.append(L)
for r in HEAD: add(r)
CH=[]
for s_ in SEC:
    q=dict(opt=s_['opt'],ok=s_['ok']); n=s_['n']; i0=len(S)
    for r in s_['intro']: add(r,n,q,s_['src'])
    add(('K',s_['ask'][0],s_['ask'][1],s_['bg']),n,q,s_['src'])
    for i,o in enumerate(s_['opt']): add(('K','ABC'[i]+'、'+o+'。','',s_['bg'],dict(show=i+1,new=1)),n,q,s_['src'])
    add(('K','3秒で、決めて。','3秒で決めて！',s_['bg'],dict(show=3,count=1,gap=3.05)),n,q,s_['src'])
    for r in s_['body']: add(r,n,q,s_['src'])
    CH.append((i0,s_['name']))
i_end=len(S)
for r in TAIL: add(r)
def scene(L,lt,t): return shot(L['sc'],lt+(L['t0']-L.get('g0',L['t0'])))
def heart(sz,on=True):
    im=Image.new('RGBA',(sz*2,sz*2),(0,0,0,0)); d=ImageDraw.Draw(im); T=np.linspace(0,2*math.pi,80); x=16*np.sin(T)**3; y=-(13*np.cos(T)-5*np.cos(2*T)-2*np.cos(3*T)-np.cos(4*T)); k=sz*.048
    d.polygon([(sz+a*k,sz+b*k) for a,b in zip(x,y)],fill=(255,62,72,255) if on else (60,60,68,220),outline='white',width=max(3,sz//14)); return im
HO,HX=heart(46),heart(46,False)
def panel(d,b,fill,ol=None,r=26,w=6): d.rounded_rectangle(b,r,fill=fill,outline=ol,width=w)
def hud(fr,t,n,ev):
    d=ImageDraw.Draw(fr)
    if n: panel(d,(44,34,364,122),(14,16,24,215),'white',22,4); txt(d,(204,78),'最終問題' if n==10 else f'第{n}問 / 10',46,(255,120,120) if n==10 else 'white',0)
    panel(d,(1500,34,1876,122),(14,16,24,215),'white',22,4); fr.alpha_composite(HI_S,(1514,40)); lv=3; last=None
    for x,dv in ev:
        if t>=x: last=(x,dv,lv); lv+=dv
    for i in range(3): fr.alpha_composite(HO if i<lv else HX,(1578+i*88,32))
    if last and t-last[0]<.7:
        u=(t-last[0])/.7; j=last[2]-1 if last[1]<0 else last[2]; q=heart(int(46+90*(ease(u) if last[1]<0 else 1-ease(u)))); q.putalpha(q.getchannel('A').point(lambda v:int(v*((1-u) if last[1]<0 else .9)))); fr.alpha_composite(q,(max(0,min(W-q.width,1624+j*88-q.width//2)),max(0,78-q.height//2)))
HI_S=HI[Z].resize((int(HI[Z].width*76/HI[Z].height),76),Image.LANCZOS)
def cards(fr,L,lt):
    q=L['q']; d=ImageDraw.Draw(fr); X0,X1=1090,1870; ng=L.get('ng',[]) if lt>=L.get('ngt',.25) else L.get('ng0',[])
    for i in range(L['show']):
        new=i==L['show']-1 and L.get('new')
        u=back(lt/.25) if new else 1
        x=int(X0+(1-u)*860); y=190+i*172; sz_o=min(64,int(590/max(1,len(q['opt'][i].replace('、',''))))); bad=i in ng; good=L.get('good') and i==q['ok'] and (lt>.45 or L.get('held')); pick=L.get('pick')==i
        col=(22,120,60,240) if good else ((52,52,58,215) if bad else (18,22,38,228)); ol=(120,255,150,255) if good else ((255,214,90,255) if pick and not bad else (255,255,255,235))
        panel(d,(x,y,x+X1-X0,y+148),col,ol,28,10 if good or pick else 5)
        d.ellipse((x+22,y+22,x+126,y+126),fill=(255,255,255,255) if not bad else (120,120,126,255)); d.text((x+74,y+74),'ABC'[i],font=F(70,FD),fill=(20,22,36),anchor='mm')
        d.text((x+156,y+76),q['opt'][i].replace('、','') if len(q['opt'][i])>8 else q['opt'][i],font=F(sz_o),fill='white' if not bad else (165,165,170),anchor='lm')
        if bad: d.line((x+34,y+34,x+114,y+114),fill=RED+(255,),width=18); d.line((x+114,y+34,x+34,y+114),fill=RED+(255,),width=18)
_y=np.arange(H); _g=np.zeros((H,W,4),np.uint8); _g[...,3]=np.maximum(np.clip((_y-640)/380,0,1)*175,np.clip((170-_y)/170,0,1)*110)[:,None].astype(np.uint8); SHD=Image.fromarray(_g,'RGBA')
HM={k:v.resize((int(v.width*215/v.height),215),Image.LANCZOS) for k,v in HI.items()}; HG=HI[Z].resize((int(HI[Z].width*690/HI[Z].height),690),Image.LANCZOS)


def frame(t):
    L=S[0]
    for M in S:
        if t>=M['t0']-.04: L=M
    lt=t if L is S[0] else max(0,t-L['t0']+.04)
    if L.get('endcard'): return endcard(L,lt,t)
    fr=Image.fromarray(np.ascontiguousarray(scene(L,lt,t))).convert('RGBA'); fr.alpha_composite(SHD); d=ImageDraw.Draw(fr); sh=L.get('show',0)
    if 'pay' in L:
        P=Image.new('RGBA',(W,H),(0,0,0,0)); ring(ImageDraw.Draw(P),L.get('px',1480 if sh else 960),L.get('py',430),(lt-L['pay'])/.6,3 if L.get('hit') else 2); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    if L.get('hearts'):
        for i in range(3):
            u=back((lt-.15*i)/.25) if L['hearts']==1 else 1; b=heart(max(8,int(135*u)),not(L['hearts']==1 and i==2 and lt>2.0)); fr.alpha_composite(b,(960-360+i*360-b.width//2,400-b.height//2))
        d=ImageDraw.Draw(fr)
    if sh: cards(fr,L,lt); d=ImageDraw.Draw(fr)
    if L['n']: hud(fr,t,L['n'],EV); d=ImageDraw.Draw(fr)
    elif L.get('hudpre'): hud(fr,t,0,PRE); d=ImageDraw.Draw(fr)
    if L.get('count'):
        n=lt-(L['t1']-L['t0'])
        if n>0: big(d,(545,470),str(max(1,3-int(n))),int(330*(1+.15*max(0,1-(n%1)/.15)))); d.rectangle((0,H-14,int(W*max(0,1-n/3)),H),fill=RED+(255,))
    for tx,t0,sz,col in L.get('big',[]):
        mw=1000 if sh else 1500; sz=min(sz,int(sz*mw/max(1,F(sz,FD).getlength(tx))))
        if lt>=t0: big(d,(545 if sh else 960,440),tx,int(sz*back((lt-t0)/.2)),col)
    sub=L['sub']
    if L.get('sub2') and lt>=L['sub2'][0]: sub=L['sub2'][1]
    ls=sub.split('\n') if sub else []; col=GREEN if L['w']==Z else 'white'; k=.86+.14*back(lt/.18); sz=min(88,int(1180/max([sum(1 if ord(c)>255 else .6 for c in x) for x in ls] or [1])))
    if L.get('horse'):
        u=back(lt/.4) if not L.get('hold') else 1; im=HG.rotate(math.sin(lt*7)*5*(L['w']==Z),resample=Image.BICUBIC); fr.alpha_composite(im,(230,int(1090-im.height*min(u,1.04)))); d=ImageDraw.Draw(fr)
        for j,x in enumerate(ls): txt(d,(1270,560+(j-(len(ls)-1)/2)*130),x,min(104,int(1040/max(1,len(x))))*k,fill=col)
    else:
        for j,x in enumerate(ls): txt(d,(960,(900 if len(ls)<2 else 850)+j*108),x,sz*k,fill=col)
        for w,x in ((Z,50),(K,W-50-HM[K].width)):
            sp=L['w']==w and L['t0']<=t<L['t1']; fr.alpha_composite(HM[w],(x,int(812-abs(math.sin(lt*9))*24*sp)))
        d=ImageDraw.Draw(fr); txt(d,(50+HM[Z].width//2,1042),'ちゃるめら',27,GREEN,6); txt(d,(W-50-HM[K].width//2,1042),'博士',27,BLUE,6)
    txt(d,(W/2,1062),'※映像はイメージ・合成あり：Adobe Stock'+('　資料：'+L['src'] if L['src'] else ''),19,(225,225,232),3,'mm'); return fr.convert('RGB')
def endcard(L,lt,t):
    fr=Image.fromarray(np.ascontiguousarray(shot(L['sc'],lt))).convert('RGBA'); d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=None)
    ov=Image.new('RGBA',(W,H),(6,10,22,150)); fr.alpha_composite(ov); d=ImageDraw.Draw(fr)
    d.rounded_rectangle((110,300,974,786),14,fill=(20,26,44,255),outline='white',width=6); txt(d,(542,220),'次に見るならコレ ▶',62)
    d.ellipse((1275,340,1545,610),fill=(20,26,44,255),outline='white',width=6); txt(d,(1410,700),'チャンネル登録',58)
    a=abs(math.sin(lt*3))*14
    for w,x in ((Z,1130),(K,W-120-HM[K].width)): fr.alpha_composite(HM[w],(x,int(800-a)))
    return fr.convert('RGB')
def build():
    sr=24000; t=.05; ch=[]
    for i,L in enumerate(S):
        f=f'/tmp/hf_{i}.wav'; dd=eng.tts(L['say'],13 if L['w']==K else 3,f,1.2 if L['w']==K else 1.25)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+dd; ch.append((t,a)); t+=dd+L.get('gap',.1)
        if i and S[i-1]['sc']==L['sc']: L['g0']=S[i-1].get('g0',S[i-1]['t0'])
    b=np.zeros(int(t*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/hf_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    json.dump([(L['t0'],L['t1'],L.get('g0')) for L in S]+[t],open('/tmp/hf_t.json','w')); return t
mo=sys.argv[1] if sys.argv[1:] else ''
if mo in('part','sheet','at'):
    J=json.load(open('/tmp/hf_t.json')); tot=J.pop()
    for L,(a,b,g) in zip(S,J):
        L['t0'],L['t1']=a,b
        if g is not None: L['g0']=g
else: tot=build()
EV=[(L['t0']+L.get('lose',L.get('gain')),-1 if 'lose' in L else 1) for L in S if L['n'] and ('lose' in L or 'gain' in L)]
PRE=[(L['t0']+L['lose'],-1) for L in S if not L['n'] and 'lose' in L]
def sfx():
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09,k=15): x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*k)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L.get('count'): [tone(L['t1']+i,587) for i in range(3)]
        for o in L.get('snap',[]): tone(L['t0']+o,150,.32,24); tone(L['t0']+o,220,.2,30)
        if 'lose' in L: tone(L['t0']+L['lose'],392); tone(L['t0']+L['lose']+.14,294)
        if 'gain' in L: [tone(L['t0']+L['gain']+.12*i,f) for i,f in enumerate((523,659,784,1046))]
        if L.get('new'): tone(L['t0'],587,.06)
        if 'pay' in L: o=L['t0']+L['pay']; tone(o,523); tone(o+.12,784); L.get('hit') and tone(o+.24,1046,.07)
    with wave.open('/tmp/hf_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
mm=lambda x:f'{int(x)//60}:{int(x)%60:02d}'
if mo!='part': print('tot',mm(tot),[(mm(S[i]['t0']),n) for i,n in CH],'end',mm(S[i_end]['t0']),mm(S[-1]['t0']))
if mo=='kana': [print(kana(L['say'],13)) for L in S]
elif mo=='sheet':
    P=int(sys.argv[2]) if sys.argv[2:] else 0; X=S[P*60:P*60+60]; sh=Image.new('RGB',(6*340,((len(X)+5)//6)*191))
    for i,L in enumerate(X): sh.paste(frame(L['t0']+(L['t1']-L['t0'])*.85+(1.2 if L.get('count') else 0)).resize((340,191)),(i%6*340,i//6*191))
    sh.save(O+f'fs{P}.jpg',quality=88)
elif mo=='at': [frame(float(x)).save(f'{O}at_{x}.jpg') for x in sys.argv[2:]]
elif mo in('part','sheet','at'):
    a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-b:v','1700k','-maxrate','3000k','-bufsize','6000k','-g','60','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/30).tobytes())
    p.stdin.close(); p.wait()
elif mo=='go':
    sfx(); eng.mix('hf',tot,'/home/claude/honpen/bgm_long.wav','/tmp/hf_mix.m4a'); N=int(tot*30); h=N//2
    ps=[subprocess.Popen([sys.executable,O+'full.py','part',str(a),str(b),f'/tmp/hf_p{i}.mp4']) for i,(a,b) in enumerate(((0,h),(h,N)))]; [p.wait() for p in ps]
    open('/tmp/hf_l.txt','w').write("file '/tmp/hf_p0.mp4'\nfile '/tmp/hf_p1.mp4'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/hf_l.txt','-i','/tmp/hf_mix.m4a','-map','0:v','-map','1:a','-af','volume=-1.4dB,alimiter=limit=0.8:level=disabled','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',O+'ikinokori_quiz_honpen.mp4'],check=True)
