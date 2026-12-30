# ショート共通の土台（実写いっぱい＋2頭の掛け合い＋字幕）。台本側は S と scene(L,lt,t) と over(d,L,lt,t) を渡す
import sys,math,subprocess,wave,json,urllib.request,urllib.parse,os,numpy as np,cv2
sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30; R='/home/claude/youtube-videos/'
FR=R+'assets/fonts/MPLUSRounded1c-ExtraBold.ttf'; FD=R+'assets/fonts/DelaGothicOne-Regular.ttf'
_f={}
def F(s,p=FR):
    s=max(8,int(s)); _f.setdefault((s,p),ImageFont.truetype(p,s)); return _f[s,p]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,62,62); Z,K='Z','K'
class Clip:
    def __init__(s,f): s.c=cv2.VideoCapture(f); s.fps=s.c.get(5); s.n=int(s.c.get(7)); s.i=-1; s.im=None
    def at(s,t):
        i=min(s.n-3,max(0,int(t*s.fps)))
        if i<s.i or i>s.i+90: s.c.set(1,i); s.i=i-1
        while s.i<i:
            ok=s.c.grab(); s.i+=1
            if ok and s.i==i: s.im=s.c.retrieve()[1]
        return s.im
C={}
def clip(f,t,cx=.5,cy=.5,z=1.):
    if f not in C: C[f]=Clip(f)
    a=C[f].at(t); h,w=a.shape[:2]; ch=h/z; cw=min(w,ch*W/H); ch=cw*H/W
    x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch))
    return cv2.cvtColor(cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_LINEAR),cv2.COLOR_BGR2RGB)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.7): x=max(0,min(1,x))-1; return x*x*((s+1)*x+s)+1
def put(bg,im,x,y,a=1.):
    x,y=int(round(x)),int(round(y)); h,w=im.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; k=(s[...,3:].astype(np.float32)/255*a); r=bg[y0:y1,x0:x1]; r[:]=(r*(1-k)+s[...,:3]*k).astype(np.uint8)
def aff(im,M,w,h):
    p=im.astype(np.float32); p[...,:3]*=p[...,3:]/255; p=cv2.warpAffine(p,M,(w,h),flags=cv2.INTER_LINEAR); p[...,:3]/=np.maximum(p[...,3:],1)/255; return np.clip(p,0,255).astype(np.uint8)
def ring(d,x,y,u,n=2):
    if 0<=u<1:
        for i in range(n): r=70+(330+90*i)*ease(u); d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255,int(230*(1-u))),width=max(2,int(14*(1-u))))
HI={Z:Image.open(R+'assets/branding/horse_cutout.png').convert('RGBA'),K:Image.open(R+'assets/branding/horse_hakase.png').convert('RGBA')}
HS={k:v.resize((int(v.width*250/v.height),250),Image.LANCZOS) for k,v in HI.items()}; HB=HI[Z].resize((int(HI[Z].width*760/HI[Z].height),760),Image.LANCZOS)
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H); g[...,3]=np.maximum(np.clip((yy-1080)/560,0,1)*150,np.clip((360-yy)/360,0,1)*120)[:,None].astype(np.uint8); SH=Image.fromarray(g,'RGBA')
tb=np.zeros((H,W,4),np.uint8); tb[...,3]=(np.clip((400-yy)/400,0,1)**.7*150)[:,None].astype(np.uint8); TB=Image.fromarray(tb,'RGBA')
def txt(d,xy,s,sz,fill='white',st=12,a='mm',f=FR,sf=(18,14,20)): d.text(xy,s,font=F(sz,f),fill=fill,stroke_width=int(st),stroke_fill=sf,anchor=a)
def big(d,xy,s,sz,fill=RED):
    for k in range(10,0,-2): d.text((xy[0]+k,xy[1]+k),s,font=F(sz,FD),fill=(30,0,4),stroke_width=20,stroke_fill=(30,0,4),anchor='mm')
    txt(d,xy,s,sz,fill,20,'mm',FD,(12,4,6)); txt(d,xy,s,sz,fill,5,'mm',FD,'white'); d.text(xy,s,font=F(sz,FD),fill=fill,anchor='mm')
def kana(s,spk):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({})); return json.loads(op.open(urllib.request.Request(f'{eng.VV}/audio_query?text={urllib.parse.quote(s)}&speaker={spk}',method='POST')).read())['kana']
def title_band(fr,t,title):
    # 上に常に出す題名（2026-12-28 調べ：伸びたショート12本中8本が、問いの題名を最初から最後まで上に出していた。途中から見た人にも何の話かすぐわかる）
    l1,l2=title; d=ImageDraw.Draw(fr)
    txt(d,(W/2,168),l1,86,'white',13,f=FD)
    k=1+.06*max(0,math.sin((t-.1)*4.2))*(.1<t<1.)
    sz=min(112,int(980/max(1,sum(1 if ord(c)>255 else .6 for c in l2))))
    big(d,(W/2,282),l2,int(sz*k))
def run(S,scene,over,name,O,bgm,head,src,cover,sk=1.27,sz_=1.3,title=None):
    def build():
        sr=24000; t=.05; ch=[]
        for i,L in enumerate(S):
            f=f'/tmp/{name}_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,sk if L['w']==K else sz_)
            with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
            L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',.07)
        tot=t+.12; b=np.zeros(int(tot*sr)+sr,np.int32)
        for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
        with wave.open(f'/tmp/{name}_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
        return tot
    def frame(t):
        L=S[0]
        for M in S:
            if t>=M['t0']-.04: L=M
        lt=t if L is S[0] else max(0,t-L['t0']+.04); fr=Image.fromarray(np.ascontiguousarray(scene(L,lt,t))).convert('RGBA'); fr.alpha_composite(SH)
        P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P)
        if 'pay' in L: ring(q,L.get('px',W/2),L.get('py',820),(lt-L['pay'])/.6,3 if L.get('hit') else 2)
        fr.alpha_composite(P); d=ImageDraw.Draw(fr)
        if title: fr.alpha_composite(TB); title_band(fr,t,title); d=ImageDraw.Draw(fr); L is S[0] and cover(d,t)
        elif L is S[0]: cover(d,t)
        else: txt(d,(W/2,215),head,56,st=9)
        over(d,L,lt,t,fr); d=ImageDraw.Draw(fr)
        ls=L['sub'].split('\n') if L['sub'] else []; col=GREEN if L['w']==Z else 'white'; sz=min(90,int(960/max([sum(1 if ord(c)>255 else .6 for c in x) for x in ls] or [1]))); k=.86+.14*back(lt/.18)
        if L.get('horse'):
            u=1 if L.get('hold') else back(lt/.4); im=HB.rotate(math.sin(lt*7)*5,resample=Image.BICUBIC); fr.alpha_composite(im,(W//2-im.width//2,int(1780-im.height*min(u,1.05)))); d=ImageDraw.Draw(fr)
            for j,x in enumerate(ls): txt(d,(W/2,520+j*125),x,104*k,fill=col)
        else:
            for j,x in enumerate(ls): txt(d,(W/2,1265+(50 if len(ls)<2 else 0)+j*int(sz*1.22)),x,sz*k,fill=col)
            for w,x in ((Z,60),(K,700)):
                sp=L['w']==w and L['t0']<=t<L['t1']; fr.alpha_composite(HS[w],(x,int(1480-abs(math.sin(lt*9))*26*sp)))
            d=ImageDraw.Draw(fr); txt(d,(60+HS[Z].width//2,1752),'ちゃるめら',30,GREEN,6); txt(d,(700+HS[K].width//2,1752),'博士',30,BLUE,6)
        for j,x in enumerate(src): txt(d,(36,40+30*j),x,21,(235,235,240),3,'la')
        return fr.convert('RGB')
    def sfx(tot):
        sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
        def tone(t0,fq,a=.09,k=15):
            x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*k)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
        tone(.02,523)
        for L in S:
            if L.get('count'): [tone(L['t1']+.45*i,587) for i in range(3)]
            for o in L.get('snap',[]): tone(L['t0']+o,150,.32,24); tone(L['t0']+o,220,.2,30)   # あごが閉じる「ドン」
            if 'pay' in L: o=L['t0']+L['pay']; tone(o,523); tone(o+.12,784); L.get('hit') and tone(o+.24,1046,.07)
        with wave.open(f'/tmp/{name}_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
    m=sys.argv[1] if sys.argv[1:] else ''; tot=build(); print('tot',round(tot,1),[round(L['t0'],1) for L in S])
    if m=='kana': [print(kana(L['say'],13)) for L in S]; return
    if m=='sheet':
        X=[(0,0.)]+[(i,k) for i in range(len(S)) for k in ((.3,.5,.85) if S[i].get('snap') or S[i].get('two') else (.7,))]; n=(len(X)+8)//9
        sh=Image.new('RGB',(9*240,n*427))
        for j,(i,k) in enumerate(X): L=S[i]; sh.paste(frame(L['t0']*(k>0)+(L['t1']-L['t0'])*k).resize((240,427)),(j%9*240,j//9*427))
        sh.save(O+'sheet.jpg',quality=88); return
    if m=='at': [frame(float(x)).save(f'{O}at_{x}.jpg') for x in sys.argv[2:]]; return
    sfx(tot); eng.mix(name,tot,bgm,f'/tmp/{name}_mix.m4a')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',f'/tmp/{name}_mix.m4a','-af','volume=-1.6dB,alimiter=limit=0.8:level=disabled','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',O+'part.mp4'],stdin=subprocess.PIPE)
    for i in range(int(tot*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()==0 and os.replace(O+'part.mp4',O+name+'_short.mp4')
