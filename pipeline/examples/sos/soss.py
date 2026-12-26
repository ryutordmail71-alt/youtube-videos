# ワラビーショート（E8-N2「感情が先」）  元：風船ショート（E8-N1「今日使える」：最初のひと吹きがいちばんキツい → 大小つなぐと小さい方がしぼむ 3D）
import sys, math, subprocess, wave, json, urllib.request, urllib.parse, numpy as np, cv2
sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
sys.path.insert(0,'/home/claude/sos'); import creat
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
R='/home/claude/youtube-videos/'; V='/home/claude/sos/p/'; O='/home/claude/sos/'
FT=R+'assets/fonts/MPLUSRounded1c-ExtraBold.ttf'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FT,s)
    return _f[s]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,84,84)
Z,K='Z','K'
# clip=(名前, 開始秒, 速さ, 切り取りの中心x, 中心y, 拡大)  中心は元の映像に対する割合
S=[
 dict(w=Z,say='こわっ！なにこれ、目がよっつある！',sub='こわっ！\nなにこれ、目が4つある！',clip=('fish1',0.0,1.0,.5,.5,1.0),ov=('head',4),big='目が4つ！？'),
 dict(w=K,say='これ、人類の祖先の、魚の仲間。',sub='これ、人類の祖先の\n魚の仲間',clip=('fish2',2.0,1.0,.5,.5,1.0),ov=('haiko4',),big2='人類の祖先'),
 dict(w=K,say='五億千八百万年前の、ハイコウイクチスたち。長さ、およそにてんごセンチ。',sub='5億1800万年前の「ハイコウイクチス」たち\n長さ約2.5cm',clip=('fish1',4.0,1.0,.5,.5,1.0),ov=('haiko4',)),
 dict(w=Z,say='ボクのご先祖さま、見張り番だったの！？',sub='ボクのご先祖様\n見張り番だったの！？',clip=('eye2',0.0,1.0,.5,.5,1.0)),
 dict(w=K,say='大きな目のあいだに、小さな目が、もうふたつ。レンズの形まで、残っていた。',sub='大きな目の間に、小さな目がもう2つ\nレンズの形まで残っていた',clip=('fish2',8.0,1.0,.5,.5,1.0),ov=('head',4),pay=True,big2='小さな目が2つ'),
 dict(w=Z,say='じゃあ、その目、どこ行ったの？',sub='じゃあ、その目\nどこ行ったの？',clip=('eye2',4.0,1.0,.5,.5,1.2)),
 dict(w=K,say='今のきみの、脳の中。松果体と、同じもとから来たらしい。',sub='今のきみの脳の中\n「松果体」と同じもとから来たらしい',clip=('eye1',0.0,1.0,.5,.5,1.0),pay=True,big2='脳の中'),
 dict(w=K,say='夜になると、眠りのホルモンを出すところだ。',sub='夜になると\n眠りのホルモンを出すところだ',clip=('eye1',4.0,1.0,.5,.5,1.2)),
 dict(w=Z,say='ボクが眠いのは、ご先祖さまの目のせい！？',sub='ボクが眠いのは\nご先祖様の目のせい！？',clip=('eye2',10.0,1.0,.5,.5,1.3)),
 dict(w=K,say='さらに前の祖先は、米つぶくらい。にからななミリ。',sub='さらに前の祖先は、米粒くらい\n2〜7mm',clip=('rice1',0.0,1.0,.5,.5,1.0),ov=('ikaria',),pay=True,big2='2〜7mm'),
 dict(w=K,say='きみのご先祖さま、こわい？かわいい？',sub='きみのご先祖様\nこわい？かわいい？',clip=('fish1',10.0,1.0,.5,.5,1.0),ov=('head',4)),
]
class Clip:
    def __init__(s,n): s.c=cv2.VideoCapture(V+n+'.mkv'); s.fps=s.c.get(5); s.n=int(s.c.get(7)); s.i=-1; s.im=None
    def at(s,t):
        i=min(s.n-2,max(0,int(t*s.fps)))
        if i<s.i or i>s.i+90: s.c.set(cv2.CAP_PROP_POS_FRAMES,i); s.i=i-1
        while s.i<i:
            ok=s.c.grab(); s.i+=1
            if ok and s.i==i: ok,s.im=s.c.retrieve()
        return s.im
C={}
E3=None

def bg(L,lt):
    c=L['clip']
    if L.get('clip2') and lt>(L['t1']-L['t0'])*0.5: c=L['clip2']; lt-= (L['t1']-L['t0'])*0.5
    n,t0,sp,cx,cy,z=c
    if n not in C: C[n]=Clip(n)
    if L.get('cont'):
        j=S.index(L)
        while S[j].get('cont'): j-=1
        lt=lt+L['t0']-S[j]['t0']
    f=C[n].at(t0+lt*sp); h,w=f.shape[:2]
    if n=='e3d':
        m=int(f.shape[1]*0.07); f=f[m:-m,m:-m]; sq=cv2.resize(f,(W,W),interpolation=cv2.INTER_CUBIC); top=(H-W)//2-80
        out=np.zeros((H,W,3),np.uint8); out[:]=sq[6:7].mean(axis=(0,1)); out[top+W:]=sq[-6:].mean(axis=(0,1))
        out[top:top+W]=sq
        for k in range(60):
            a=k/60; out[top+k]=(out[top+k]*a+sq[6].mean(axis=0)*(1-a)); out[top+W-1-k]=(out[top+W-1-k]*a+sq[-6].mean(axis=0)*(1-a))
        return Image.fromarray(cv2.cvtColor(out.astype(np.uint8),cv2.COLOR_BGR2RGB)).convert('RGBA')
    ch=h/z; cw=ch*W/H
    if cw>w: cw=w; ch=cw*H/W
    x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch))
    r=cv2.resize(f[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_CUBIC)
    return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB)).convert('RGBA')
HI={Z:Image.open(R+'assets/branding/horse_cutout.png').convert('RGBA'),K:Image.open(R+'assets/branding/horse_hakase.png').convert('RGBA')}
HS={k:v.resize((int(v.width*250/v.height),250),Image.LANCZOS) for k,v in HI.items()}
HB=HI[Z].resize((int(HI[Z].width*620/HI[Z].height),620),Image.LANCZOS)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.7): x=max(0,min(1,x))-1; return x*x*((s+1)*x+s)+1
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H)
g[...,3]=np.maximum(np.clip((yy-1080)/560,0,1)*165,np.clip((360-yy)/360,0,1)*120)[:,None].astype(np.uint8)
SH=Image.fromarray(g,'RGBA')
def txt(d,xy,s,sz,fill='white',st=12,a='mm'): d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(18,14,20),anchor=a)
def kana(s,spk):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return json.loads(op.open(urllib.request.Request(f'{eng.VV}/audio_query?text={urllib.parse.quote(s)}&speaker={spk}',method='POST')).read())['kana']
def build():
    sr=24000; t=0.05; ch=[]
    for i,L in enumerate(S):
        f=f'/tmp/sosS_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.18 if L['w']==K else 1.22)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',0.1)
    tot=t+0.15; b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/sosS_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    return tot
def frame(t):
    L=S[0]
    for M in S:
        if t>=M['t0']-0.04: L=M
    lt=max(0,t-L['t0']+0.04); fr=bg(L,lt); fr.alpha_composite(SH); d=ImageDraw.Draw(fr)
    # 上の見出し（途中から見た人にもわかる）
    txt(d,(W//2,215),'人類の祖先の魚',62,fill='white',st=9)
    if L.get('ov'):
        ov=L['ov']; fr.alpha_composite(Image.new('RGBA',(W,H),(10,12,22,140)))
        if ov[0]=='head':
            im=creat.head_top(920,eyes=ov[1],glow=1.0 if ov[1]==4 else 0)
            if ov[1]==4 and L.get('pay') and lt<1.2:
                P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P); A=int(220*(1-lt/1.2))
                for x in (0.43,0.57): cx=W//2-460+int(920*x); q.ellipse((cx-100,540,cx+100,760),fill=(255,220,120,A))
                from PIL import ImageFilter as IF; fr.alpha_composite(P.filter(IF.GaussianBlur(30)))
            fr.alpha_composite(im,(W//2-460,480))
        elif ov[0]=='haiko4':
            im=creat.haiko(1000,eyes=4,glow=1.0,t=round((lt*3)%6.28,1)); fr.alpha_composite(im,(W//2-500,560))
        elif ov[0]=='ikaria':
            im=creat.ikaria(900,t=round((lt*4)%6.28,1)); fr.alpha_composite(im,(W//2-450,640))
        d=ImageDraw.Draw(fr); txt(d,(W//2,1075 if ov[0]=='head' else 960),'※生き物の絵はイメージ',30,fill=(235,235,240),st=5)
    if False:
        pz=L['pz']; a,b=pz[1],pz[2]; prog=a+(b-a)*ease(min(1,lt/max(0.6,(L['t1']-L['t0'])*0.85)))
        fr.alpha_composite(Image.new('RGBA',(W,H),(10,12,22,150))); fr.alpha_composite(pieces(prog,pz[0]=='cross',len(pz)>3)); d=ImageDraw.Draw(fr)
    if L.get('big'):
        txt(d,(W//2,340),L['big'],92,fill=RED,st=14)
    if L.get('big2'):
        u=back((lt-0.05)/0.3); txt(d,(W//2,360),L['big2'],int(150*min(1.1,u)),fill=RED,st=16)
    if L['clip'][0]=='e3d':
        txt(d,(190,600),'小',80,fill=(255,120,120),st=10); txt(d,(720,560),'大',80,fill=(130,180,255),st=10)
        txt(d,(W-40,90),'※3DCGのイメージ',28,fill=(235,235,240),st=4,a='ra')
        txt(d,(W//2,1840),'※実データをもとにした、単純化した空想のシミュレーションです',26,fill=(235,235,240),st=4)
    if False:
        u=ease((lt-0.95)/0.35) if L.get('mark') else 1
        if u>0:
            X,Y=MK; r=150*(1.7-.7*u); P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P)
            q.ellipse((X-r,Y-r,X+r,Y+r),outline=RED+(int(255*u),),width=16); q.ellipse((X-r-12,Y-r-12,X+r+12,Y+r+12),outline=(255,255,255,int(230*u)),width=6)
            fr.alpha_composite(P); d=ImageDraw.Draw(fr); txt(d,(max(X,330),Y-r-70),'しっぽの付け根',int(72*u),fill=RED,st=11)
    if L.get('no'):
        u=back(lt/0.28); r=int(74*u); d.ellipse((90-0,300,90+2*r,300+2*r),fill=RED,outline='white',width=8)
        if r>40: d.text((90+r,300+r),L['no'],font=F(96*u),fill='white',anchor='mm')
    ls=L['sub'].split('\n'); col=GREEN if L['w']==Z else 'white'
    sz=min(92,int(940/max(sum(1 if ord(c)>255 else .6 for c in x) for x in ls))); k=.86+.14*back(lt/0.18)
    y0=440 if L.get('top') else 1265
    if len(ls)>2: y0-=70
    if not L.get('horse'):
        for j,x in enumerate(ls): txt(d,(W//2,y0+j*int(sz*1.22)),x,sz*k,fill=col)
    # 馬：話している方だけ跳ねる
    if L.get('horse'):
        u=back(lt/0.4); fr.alpha_composite(HB.rotate(math.sin(lt*7)*5,resample=Image.BICUBIC),(W//2-HB.width//2-20,int(H-120-HB.height*u) if u<1.3 else H-740))
        for j,x in enumerate(ls): txt(ImageDraw.Draw(fr),(W//2,1000+j*int(sz*1.22)),x,sz*k,fill=col)
    else:
        for w,x in ((Z,60),(K,700)):
            im=HS[w]; sp=L['w']==w and t<L['t1']
            dy=-abs(math.sin(lt*9))*26 if sp else 0
            fr.alpha_composite(im,(x,int(1480+dy)))
        d=ImageDraw.Draw(fr); txt(d,(60+HS[Z].width//2,1752),'ちゃるめら',30,fill=GREEN,st=6); txt(d,(700+HS[K].width//2,1752),'博士',30,fill=BLUE,st=6)
    d=ImageDraw.Draw(fr)
    txt(d,(40,40),'研究：Lei ほか（Nature 2026）・Evans ほか（PNAS 2020）／映像：Adobe Stock',22,fill=(235,235,240),st=3,a='la'); txt(d,(W//2,1840),'※実データをもとにした、単純化した空想のシミュレーションです',24,fill=(235,235,240),st=4)
    return fr.convert('RGB')
MK=(460,690)
PW,PH=440,600; SC=1.1
def make_page():
    FB=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',48)
    def FF(z): return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',z)
    p=Image.new('RGB',(PW,PH),(248,246,238)); d=ImageDraw.Draw(p)
    for y in range(100,PH-40,36): d.line((40,y,PW-40,y),fill=(205,215,230),width=2)
    d.text((PW//2,58),'秘密のメモ',font=FF(48),fill=(200,40,40),anchor='mm')
    for i,x in enumerate(['ニンジンの','隠し場所は','冷蔵庫の','2段目','博士には','内緒！']): d.text((50,150+i*72),x,font=FF(56),fill=(30,30,45),anchor='lm')
    d.text((PW-50,PH-50),'ちゃるめら',font=FF(34),fill=(60,120,60),anchor='rm')
    return p.resize((int(PW*SC),int(PH*SC)),Image.LANCZOS).convert('RGBA')
PAGE=make_page(); PW,PH=PAGE.size
import random
def pieces(prog,cross=False,glow=False,seed=3):
    rr=random.Random(seed); Cv=Image.new('RGBA',(W,H),(0,0,0,0))
    if not cross: n=14; sw=PW/n; ps=[(int(i*sw),0,int((i+1)*sw),PH) for i in range(n)]
    else: nx,ny=14,18; sw=PW/nx; sh=PH/ny; ps=[(int(i*sw),int(j*sh),int((i+1)*sw),int((j+1)*sh)) for i in range(nx) for j in range(ny)]
    X0,Y0=W//2-PW//2,480
    for (a,b,c,e) in ps:
        im=PAGE.crop((a,b,c,e))
        sx=rr.uniform(60,W-120); sy=rr.uniform(470,560) if not cross else rr.uniform(460,1100); ang=rr.uniform(-80,80) if cross else rr.uniform(-18,18)
        u=ease(min(1,max(0,prog*1.25-rr.uniform(0,0.25))))
        x=sx+(X0+a-sx)*u; y=sy+(Y0+b-sy)*u
        r=im.rotate(ang*(1-u),expand=True,resample=Image.BICUBIC); Cv.alpha_composite(r,(int(x),int(y)))
    if glow and prog>=0.999 and not cross:
        P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P)
        for k in (5,6,7): xx=X0+int(k*PW/14); q.line((xx,Y0,xx,Y0+PH),fill=(255,80,80,255),width=7)
        from PIL import ImageFilter
        Cv.alpha_composite(P.filter(ImageFilter.GaussianBlur(6))); Cv.alpha_composite(P)
    return Cv
def sfx(tot):
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09):
        x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*15)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L.get('pay'): o=.05; tone(L['t0']+o,523); tone(L['t0']+o+.12,784)
        elif L.get('no'): tone(L['t0'],587)
    with wave.open('/tmp/sosS_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    tot=build(); print('tot',round(tot,1),[round(L['t0'],1) for L in S])
    if sys.argv[1:]==['kana']: [print(kana(L['say'],13)) for L in S]; sys.exit()
    if sys.argv[1:]==['sheet']:
        sh=Image.new('RGB',(7*270,3*480))
        for i,L in enumerate(S): sh.paste(frame(L['t0']+(L['t1']-L['t0'])*.75).resize((270,480)),(i%7*270,i//7*480))
        sh.save(O+'sheet2.jpg',quality=88); sys.exit()
    sfx(tot); eng.mix('sosS',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/sosS_mix.m4a')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/sosS_mix.m4a','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','-shortest',O+'sos_short_raw.mp4'],stdin=subprocess.PIPE)
    for i in range(int(tot*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
