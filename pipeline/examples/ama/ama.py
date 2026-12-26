# アマゾン川ショート（2026-12-26・型N3「あなた目線の危険」）：足をつくな → ピラニアと思うじゃん？ → 足の下のエイ → すり足
import sys,math,subprocess,wave,json,random,urllib.request,urllib.parse,numpy as np,cv2
sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
R='/home/claude/youtube-videos/'; O='/home/claude/ama/'; V=O+'v/'
FR=R+'assets/fonts/MPLUSRounded1c-ExtraBold.ttf'; FD=R+'assets/fonts/DelaGothicOne-Regular.ttf'
_f={}
def F(s,p=FR):
    s=max(8,int(s)); _f.setdefault((s,p),ImageFont.truetype(p,s)); return _f[s,p]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,62,62); Z,K='Z','K'
S=[
 dict(w=K,say='アマゾン川に落ちたら、足をつくな。',sub='',sc='open'),
 dict(w=Z,say='ピラニアが来るから！？',sub='ピラニアが来るから！？',sc='jaw'),
 dict(w=K,say='と、思うじゃん？',sub='と、思うじゃん？',sc='pira',a=.3),
 dict(w=K,say='噛み傷は、ほとんど一か所だけ。',sub='噛み傷は\nほとんど1か所だけ',sc='pira',a=3.2,gap=.12),
 dict(w=Z,say='じゃあ、電気ウナギ！？',sub='じゃあ\n電気ウナギ！？',sc='eel',a=1.5),
 dict(w=K,say='八百六十ボルト。でも、違う。',sub='最大860ボルト。\nでも、違う',sc='eel',a=4.2),
 dict(w=K,say='本当に多いのは、ここ。見つけて。',sub='本当に多いのは\nここ。見つけて',sc='find',gap=1.75),
 dict(w=K,say='淡水エイ。水の生き物のけがの、約九割。',sub='淡水エイ。水の生き物の\nけがの、約9割',sc='ray',pay=.05,gap=.12),
 dict(w=Z,say='九割！？ピラニア、ごめん！',sub='9割！？\nピラニア、ごめん！',sc='ray2'),
 dict(w=K,say='踏まれた瞬間、毒のトゲが跳ね上がる。',sub='踏まれた瞬間\n毒のトゲが跳ね上がる',sc='step',pay=1.0,gap=.25),
 dict(w=K,say='激痛が、十時間以上の記録も。',sub='激痛が\n10時間以上の記録も',sc='clock'),
 dict(w=Z,say='じゃあ、どう歩くの！？',sub='じゃあ\nどう歩くの！？',sc='clock2'),
 dict(w=K,say='すり足。エイが、先に逃げる。',sub='すり足。エイが\n先に逃げる',sc='slide',pay=.05,gap=.2),
 dict(w=Z,say='ボク、足が四本あるんだけど。',sub='ボク、足が\n4本あるんだけど',sc='horse'),
 dict(w=K,say='四倍、気をつけろ。あなたの一歩目は？',sub='4倍、気をつけろ。\nあなたの一歩目は？',sc='feet',a=.2),
]
class Clip:
    def __init__(s,n): s.c=cv2.VideoCapture(V+n+'.mov'); s.fps=s.c.get(5); s.n=int(s.c.get(7)); s.i=-1; s.im=None
    def at(s,t):
        i=min(s.n-2,max(0,int(t*s.fps)))
        if i<s.i or i>s.i+90: s.c.set(1,i); s.i=i-1
        while s.i<i:
            ok=s.c.grab(); s.i+=1
            if ok and s.i==i: s.im=s.c.retrieve()[1]
        return s.im
C={}
def clip(n,t,cx=.5,cy=.5,z=1.):
    if n not in C: C[n]=Clip(n)
    f=C[n].at(t); h,w=f.shape[:2]; ch=h/z; cw=min(w,ch*W/H); ch=cw*H/W
    x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch))
    return cv2.cvtColor(cv2.resize(f[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_LINEAR),cv2.COLOR_BGR2RGB)
x_=np.arange(256)/255.
MUD=np.stack([np.interp(x_,[0,.35,.7,1],c) for c in ([26,120,206,246],[20,88,160,224],[8,34,76,160])],-1).astype(np.uint8)   # 濁った川の色
def mud(a,lo=0,hi=255):
    g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY); g=np.clip((g.astype(np.float32)-lo)*255/(hi-lo),0,255).astype(np.uint8); return MUD[g]
def dark(a,k): return cv2.convertScaleAbs(a,alpha=k)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.7): x=max(0,min(1,x))-1; return x*x*((s+1)*x+s)+1
def ld(n,h,tint=(1,.86,.62),fog=.12,flip=False):
    im=Image.open(O+n).convert('RGBA'); im=im.crop(im.getbbox()); im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    if flip: im=im.transpose(0)
    a=np.array(im).astype(np.float32); a[...,:3]=a[...,:3]*tint*(1-fog)+np.array([120,84,30])*fog
    return np.dstack([np.clip(a[...,:3],0,255),a[...,3]]).astype(np.uint8)
OPX,OPY,OFX,OFY=190,600,150,-440
PIR=ld('k_pira.png',1000,(1,.93,.8),.04); FOOT=ld('k_foot.png',1150,(1,.9,.72),.10); R10=ld('k_ray10.png',640); PUP=rot0=None
# 尾を別の部品にする
_r=Image.open(O+'k_ray0.png').convert('RGBA'); sc=.72; _r=_r.resize((int(_r.width*sc),int(_r.height*sc)),Image.LANCZOS)
_a=np.array(_r); _m=np.zeros(_a.shape[:2],np.uint8); cv2.fillPoly(_m,[(np.array([(0,0),(330,0),(330,300),(352,540),(338,598),(0,598)])*sc).astype(np.int32)],1)
TAIL=_a.copy(); TAIL[...,3]=TAIL[...,3]*_m; BODY=_a.copy(); BODY[...,3]=BODY[...,3]*(1-_m); TB=(344*sc,565*sc)
for q in (TAIL,BODY): q[...,:3]=np.clip(q[...,:3].astype(np.float32)*(1,.88,.66)*.95,0,255).astype(np.uint8)
def put(bg,im,x,y,a=1.):
    x,y=int(round(x)),int(round(y)); h,w=im.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; k=(s[...,3:].astype(np.float32)/255*a); r=bg[y0:y1,x0:x1]; r[:]=(r*(1-k)+s[...,:3]*k).astype(np.uint8)
def aff(im,M,w,h): 
    p=im.copy().astype(np.float32); p[...,:3]*=p[...,3:]/255; p=cv2.warpAffine(p,M,(w,h),flags=cv2.INTER_LINEAR); p[...,:3]/=np.maximum(p[...,3:],1)/255; return np.clip(p,0,255).astype(np.uint8)
def rot(im,deg,s=1.): 
    h,w=im.shape[:2]; D=int(math.hypot(h,w)*s)+4; M=cv2.getRotationMatrix2D((w/2,h/2),deg,s); M[:,2]+=(D/2-w/2,D/2-h/2); return aff(im,M,D,D)
def wave_(im,t,amp=10,f=2.2):   # ひれの波
    h,w=im.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); e=np.abs(X/w-.5)*2
    return cv2.remap(im,X,(Y+amp*e**2*np.sin(X/w*9-t*f*2*math.pi)).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
PUP=rot(PIR,-78,1.05)
_X,_Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def ripple(im,t,a=5): return cv2.remap(im,(_X+a*np.sin(_Y/70+t*3.1)).astype(np.float32),(_Y+a*.8*np.sin(_X/95+t*2.6)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def photo(n,box):
    im=Image.open(O+'p/'+n).convert('RGB').crop(box).resize((W,H),Image.LANCZOS); return np.array(im)
P6=photo('L06.jpg',(270,0,1422,2048)); P4=photo('L04.jpg',(560,0,1424,1536))
rn=random.Random(4); DOT=[(rn.random()*W,rn.random()*H,rn.uniform(2,7),rn.uniform(12,60),rn.uniform(.15,.5)) for _ in range(70)]
def silt(a,t,k=1.):
    o=np.zeros((H//2,W//2),np.uint8)
    for x,y,r,v,b in DOT: cv2.circle(o,(int((x+v*t+9*math.sin(t+y))%W)//2,int((y-v*.4*t)%H)//2),int(max(1,r/2)),int(255*b*k),-1,cv2.LINE_AA)
    o=cv2.resize(cv2.GaussianBlur(o,(0,0),1.6),(W,H)); return cv2.add(a,cv2.merge([o,(o*.8).astype(np.uint8),(o*.5).astype(np.uint8)]))
def cloud(a,x,y,r,k):   # 舞い上がる泥
    if k<=0: return a
    o=np.zeros((H//4,W//4),np.float32)
    for i in range(9): q=i*2.4; cv2.circle(o,(int((x+math.cos(q)*r*.7)/4),int((y+math.sin(q)*r*.35)/4)),max(1,int(r*.4/4)),1.,-1)
    o=cv2.resize(cv2.GaussianBlur(o,(0,0),max(2,r/16)),(W,H))[...,None]*k; return (a*(1-o)+np.array([150,108,48])*o).astype(np.uint8)
def ring(d,x,y,u,n=1,col=(255,255,255)):
    if 0<=u<1:
        for i in range(n): r=70+(330+90*i)*ease(u); d.ellipse((x-r,y-r,x+r,y+r),outline=col+(int(230*(1-u)),),width=max(2,int(14*(1-u))))
murk=lambda t,k=1.,z=1.: dark(mud(clip('murk',2+t,.5,.6,z),10,185),k)
def scene(L,lt,t):
    s=L['sc']; T_=[]  # T_: あとから描く文字など
    if s=='open':   # 1コマ目＝サムネの絵：降りてくる足と、下から開く口
        a=silt(murk(t,.95),t); u=ease(t/1.1); b_=abs(math.sin(t*6))*14
        put(a,PUP,W/2-PUP.shape[1]/2+OPX,OPY-90*u+b_); put(a,FOOT,OFX+math.sin(t*2.5)*8,OFY+70*u); a=cloud(a,700,1890,520,1.)
    elif s=='jaw':
        a=silt(mud(clip('jump',2.25+lt*.8),40,235),t,.8); u=back(lt/.22,1.2); w=PIR.shape[1]; ch=abs(math.sin(lt*7))*16
        put(a,rot(PIR,math.sin(lt*7)*3),W-(w-70)*u+ch,190)
    elif s=='pira': a=clip('pira',L['a']+lt,.60 if L['a']<1 else .80,.5 if L['a']<1 else .46,1.25 if L['a']<1 else 1.7)
    elif s=='eel': a=clip('eel',L['a']+lt*1.1,.5,.5,1.)
    elif s=='find': a=ripple(P6,t,4)
    elif s=='ray': a=silt(ripple(P4,t,6),t,.8)
    elif s=='ray2': a=silt(murk(t,.95),t); im=wave_(R10,t,14); put(a,im,W/2-im.shape[1]/2+math.sin(lt*2)*30,620+math.sin(lt*3)*18)
    elif s=='step':
        a=silt(murk(t,.9),t); hit=1.0; X,Y=20,580; u=ease(lt/hit)**2 if lt<hit else 1
        ang=70 if lt<hit else 70-112*back((lt-hit)/.18,1.6); q=lt-hit
        M=cv2.getRotationMatrix2D(TB,ang,1.75); M[:,2]+=(400,500); tl=aff(TAIL,M,TAIL.shape[1]+800,TAIL.shape[0]+900)
        sq=10*max(0,1-abs(q)/.15); fx=190; fy=-1260+(1150+0)*u-(ease(q/.35)*170 if q>.10 else 0)
        put(a,BODY,X,Y+sq); put(a,FOOT,fx,fy); put(a,tl,X-400,Y-500+sq)
        a=cloud(a,560,1000,180+500*ease(q/1.2),.55*ease(q/.2)*(1-ease((q-.4)/1.8))) if q>0 else a
        T_.append(('ring',400,640,q/.55,2))
    elif s in('clock','clock2'): a=silt(murk(t,.5),t)
    elif s=='slide':
        a=silt(murk(t,.9),t); im=wave_(R10,t,18,3.2); go=ease(max(0,lt-.9)/1.3); put(a,im,330+900*go,700-150*go)
        st=lt*1.05; fx=-330+300*(math.floor(st*2)+ease((st*2)%1))/2; put(a,FOOT,fx,-90+0)
        a=cloud(a,fx+240,1060,240,.6)
    elif s=='horse': a=silt(murk(t,.75),t)
    elif s=='feet': a=clip('feet',L['a']+lt*.75)
    return a,T_
HI={Z:Image.open(R+'assets/branding/horse_cutout.png').convert('RGBA'),K:Image.open(R+'assets/branding/horse_hakase.png').convert('RGBA')}
HS={k:v.resize((int(v.width*250/v.height),250),Image.LANCZOS) for k,v in HI.items()}; HB=HI[Z].resize((int(HI[Z].width*760/HI[Z].height),760),Image.LANCZOS)
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H); g[...,3]=np.maximum(np.clip((yy-1080)/560,0,1)*170,np.clip((360-yy)/360,0,1)*120)[:,None].astype(np.uint8); SH=Image.fromarray(g,'RGBA')
def txt(d,xy,s,sz,fill='white',st=12,a='mm',f=FR,sf=(18,14,20)): d.text(xy,s,font=F(sz,f),fill=fill,stroke_width=int(st),stroke_fill=sf,anchor=a)
def big(d,xy,s,sz,fill=RED):   # 決めの大文字：赤＋黒の太ふち
    for k in range(10,0,-2): d.text((xy[0]+k,xy[1]+k),s,font=F(sz,FD),fill=(30,0,4),stroke_width=20,stroke_fill=(30,0,4),anchor='mm')
    txt(d,xy,s,sz,fill,20,'mm',FD,(12,4,6)); txt(d,xy,s,sz,fill,5,'mm',FD,'white'); d.text(xy,s,font=F(sz,FD),fill=fill,anchor='mm')
def kana(s,spk):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({})); return json.loads(op.open(urllib.request.Request(f'{eng.VV}/audio_query?text={urllib.parse.quote(s)}&speaker={spk}',method='POST')).read())['kana']
def build():
    sr=24000; t=.05; ch=[]
    for i,L in enumerate(S):
        f=f'/tmp/am_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.27 if L['w']==K else 1.3)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',.07)
    tot=t+.12; b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/am_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    return tot
def frame(t):
    L=S[0]
    for M in S:
        if t>=M['t0']-.04: L=M
    lt=max(0,t-L['t0']+.04) if L is not S[0] else t; a,T_=scene(L,lt,t); fr=Image.fromarray(np.ascontiguousarray(a)).convert('RGBA'); fr.alpha_composite(SH)
    P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P); s=L['sc']; d=ImageDraw.Draw(fr)
    if L.get('pay') and s!='step': ring(q,W/2,820,(lt-L['pay'])/.6,3 if s=='ray' else 2)
    for z in T_: ring(q,*z[1:])
    if s=='find':
        e=L['t1']-L['t0']; u=lt-e
        if u>1.35: v=ease((u-1.35)/.2); q.ellipse((545-330*v,1075-235*v,545+330*v,1075+235*v),outline=(255,62,62,255),width=16); q.ellipse((545-346*v,1075-251*v,545+346*v,1075+251*v),outline=(255,255,255,230),width=6)
    fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    # 上の見出し（途中から見た人にもわかる）
    if s=='open':
        txt(d,(W/2,300),'アマゾン川に落ちたら',86,st=13); k=1 if t<.1 else 1+.10*max(0,math.sin((t-.1)*4.2))*(t<1.0)
        big(d,(W/2,1330),'足をつくな',int(182*k))
    else:
        txt(d,(W/2,215),'アマゾン川に落ちたら、足をつくな',56,st=9)
    if s=='eel' and L['a']>4: k=back(lt/.25); txt(d,(W/2,370),'860V',150*k,(255,244,170),14,f=FD)
    if s=='pira' and L['a']>1: k=back((lt-1.0)/.25) if lt>1 else 0; k and txt(d,(W/2,370),'噛み傷：1か所',104*k,'white',13)
    if s=='find':
        e=L['t1']-L['t0']; u=lt-e
        if 0<=u<1.35: n=3-int(u/.45); v=back((u%.45)/.15); txt(d,(W/2,680),str(n),190*v,'white',16,f=FD)
    if s=='ray': k=back(lt/.22); big(d,(W/2,390),'淡水エイ',int(150*k)); 
    if s=='ray2': k=back(lt/.2); big(d,(W/2,400),'約9割',int(190*k)); txt(d,(W/2,555),'アマゾン地域の報告：88.4%',46,'white',8)
    if s in('clock','clock2'):
        cx,cy,r=W//2,680,270; h=10*ease(lt/1.7) if s=='clock' else 10; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(24,16,8),outline='white',width=12)
        d.pieslice((cx-r+22,cy-r+22,cx+r-22,cy+r-22),-90,-90+h*30,fill=(214,40,44))
        for i in range(12): an=i*math.pi/6; d.line((cx+math.sin(an)*(r-46),cy-math.cos(an)*(r-46),cx+math.sin(an)*(r-22),cy-math.cos(an)*(r-22)),fill='white',width=8)
        for an,l,wd in ((h*math.pi/6,150,18),(h*2*math.pi,215,10)): d.line((cx,cy,cx+math.sin(an)*l,cy-math.cos(an)*l),fill='white',width=wd)
        d.ellipse((cx-18,cy-18,cx+18,cy+18),fill='white'); txt(d,(cx,1040),f'{int(h+.01)}時間',130,'white',14,f=FD)
    if s=='step' and lt>1.12: k=back((lt-1.12)/.2); txt(d,(730,470),'毒のトゲ',96*k,RED,13,f=FD)
    if s=='slide': k=back(lt/.22); txt(d,(W/2,370),'正解：すり足',118*k,(255,255,255),14,f=FD)
    ls=L['sub'].split('\n') if L['sub'] else []; col=GREEN if L['w']==Z else 'white'; sz=min(90,int(960/max([sum(1 if ord(c)>255 else .6 for c in x) for x in ls] or [1]))); k=.86+.14*back(lt/.18)
    if s=='horse':
        u=back(lt/.4); im=HB.rotate(math.sin(lt*7)*5,resample=Image.BICUBIC); fr.alpha_composite(im,(W//2-im.width//2,int(1780-im.height*min(u,1.05))))
        for j,x in enumerate(ls): txt(ImageDraw.Draw(fr),(W/2,520+j*125),x,104*k,fill=col)
    else:
        for j,x in enumerate(ls): txt(d,(W/2,(360 if s=='find' else 1265+(50 if len(ls)<2 else 0))+j*int(sz*1.22)),x,sz*k,fill=col)
        for w,x in ((Z,60),(K,700)):
            sp=L['w']==w and L['t0']<=t<L['t1']; fr.alpha_composite(HS[w],(x,int(1480-abs(math.sin(lt*9))*26*sp)))
        d=ImageDraw.Draw(fr); txt(d,(60+HS[Z].width//2,1752),'ちゃるめら',30,GREEN,6); txt(d,(700+HS[K].width//2,1752),'博士',30,BLUE,6)
    d=ImageDraw.Draw(fr); txt(d,(36,40),'資料：Sachett 2018・Haddad 2003/2013・de Santana 2019',21,(235,235,240),3,'la'); txt(d,(36,70),'※映像と合成はイメージ／写真：iNaturalist（説明欄）',21,(235,235,240),3,'la')
    return fr.convert('RGB')
def sfx(tot):
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09,k=15):
        x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*k)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L['sc']=='find': [tone(L['t1']+.45*i,587) for i in range(3)]; tone(L['t1']+1.35,784)
        if L.get('pay'): o=L['t0']+L['pay']; tone(o,523); tone(o+.12,784); L['sc'] in('ray','step') and tone(o+.24,1046,.07)
    with wave.open('/tmp/am_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    m=sys.argv[1] if sys.argv[1:] else ''; tot=build(); print('tot',round(tot,1),[round(L['t0'],1) for L in S])
    if m=='kana': [print(kana(L['say'],13)) for L in S]; sys.exit()
    if m=='sheet':
        sh=Image.new('RGB',(8*270,2*480)); fr=[(0,.0)]+[(i,.72) for i in range(len(S))]
        for j,(i,k) in enumerate(fr): L=S[i]; sh.paste(frame(L['t0']*(k>0)+(L['t1']-L['t0'])*k).resize((270,480)),(j%8*270,j//8*480))
        sh.save(O+'sheet.jpg',quality=88); sys.exit()
    if m=='at': [frame(float(x)).save(f'{O}at_{x}.jpg') for x in sys.argv[2:]]; sys.exit()
    sfx(tot); eng.mix('am',tot,'/home/claude/bgm/Volatile_Reaction_loop.wav','/tmp/am_mix.m4a')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/am_mix.m4a','-af','volume=-1.6dB,alimiter=limit=0.8:level=disabled','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',O+'part.mp4'],stdin=subprocess.PIPE)
    for i in range(int(tot*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()==0 and __import__('os').replace(O+'part.mp4',O+'amazon_short.mp4')
