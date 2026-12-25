# 日本だけの動物ショート（クイズ型：この3匹、日本にしかいないのは？→ 全部）
import sys, math, subprocess, wave, json, numpy as np
R='/home/claude/youtube-videos/'; O='/home/claude/jpn/'
sys.path.insert(0,R+'pipeline/examples/s1/jack'); sys.path.insert(0,O)
import eng, lib_clip as LC
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
FT=R+'assets/fonts/MPLUSRounded1c-ExtraBold.ttf'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FT,s)
    return _f[s]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,84,84); Z,K='Z','K'
def C(n,st=0,cx=.5,cy=.5,z=1.0,sp=1.0): return (n,st,cx,cy,z,sp)
def pick(v,p): return v if LC.have(v[0]) else p
def KU(st,cx=.5,z=1.0): return pick(C('kuinav',st,cx,.5,z),C('@kuina_5',cx=.55,cy=.45))
def SE(st): return pick(C('serowv',st),C('@serow_9',cx=.38,cy=.55))
S=[
 dict(w=K,say='この3匹、日本にしかいないのは、どれ？',sub='この3匹\n日本にしかいないのは？',tri=1),
 dict(w=K,say='1番、雪をかぶるサル。',sub='雪をかぶる\nサル',clip=C('snow1',15.2,cx=.40),no='1'),
 dict(w=K,say='2番、木の上の、ムササビ。',sub='木の上の\nムササビ',clip=C('@musasabi_1',cx=.6,cy=.5),no='2'),
 dict(w=K,say='3番、飛べない鳥、ヤンバルクイナ。',sub='飛べない鳥\nヤンバルクイナ',clip=KU(24),no='3'),
 dict(w=Z,say='わかった！3番！沖縄っぽい！',sub='わかった！3番！\n沖縄っぽい！',clip=C('@kuina_14',cx=.78,cy=.45)),
 dict(w=K,say='と思うじゃん？',sub='…と思うじゃん？',clip=C('snow1',14.6,cx=.40,cy=.4,z=1.25),gap=.25),
 dict(w=K,say='答えは、全部。',sub='答えは、全部',tri=2,pay=True,gap=.3),
 dict(w=Z,say='え、サルも日本だけなの！？',sub='え、サルも\n日本だけなの！？',clip=C('snow2',.5,cx=.45,cy=.36,z=1.5)),
 dict(w=K,say='ニホンザルは、世界一北にすむサル。',sub='ニホンザルは\n世界一、北にすむサル',clip=C('snow1',2.0,cx=.40),big='世界一 北'),
 dict(w=K,say='ムササビは、160メートル飛んだ記録がある。',sub='ムササビは\n160m飛んだ記録がある',clip=C('musasabi',8.0),fit=1.45,big='160m'),
 dict(w=K,say='ヤンバルクイナは、沖縄島の北だけ。',sub='ヤンバルクイナは\n沖縄島の北だけ',clip=C('@kuina_12',cx=.75,cy=.45)),
 dict(w=K,say='しかも日本は、陸の哺乳類の約4割が、日本だけ。',sub='しかも、陸の哺乳類の\n約4割が、日本だけ',clip=SE(1.0),big='約4割',pay=True),
 dict(w=Z,say='じゃあ同じ島国の、イギリスは？',sub='じゃあ同じ島国の\nイギリスは？',clip=C('uk',0,cx=.4)),
 dict(w=K,say='ゼロ。',sub='ゼロ',clip=C('uk',5,cx=.4),big='0種',pay=True,gap=.35),
 dict(w=Z,say='日本、すごっ！ボクも日本だけ？',sub='日本、すごっ！\nボクも日本だけ？',clip=C('forest',4,cx=.6),horse=True),
 dict(w=K,say='きみは、世界に1頭だけ。',sub='きみは\n世界に1頭だけ',clip=C('snow1',0.2,cx=.38,cy=.42,z=1.15)),
 dict(w=K,say='で、見たことあるのは、どれ？',sub='で、見たことあるのは\nどれ？',tri=1),
]
HI={Z:Image.open(R+'assets/branding/horse_cutout.png').convert('RGBA'),K:Image.open(R+'assets/branding/horse_hakase.png').convert('RGBA')}
HS={k:v.resize((int(v.width*250/v.height),250),Image.LANCZOS) for k,v in HI.items()}
HB=HI[Z].resize((int(HI[Z].width*620/HI[Z].height),620),Image.LANCZOS)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.7): x=max(0,min(1,x))-1; return x*x*((s+1)*x+s)+1
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H)
g[...,3]=np.maximum(np.clip((yy-1080)/560,0,1)*170,np.clip((360-yy)/360,0,1)*120)[:,None].astype(np.uint8)
SH=Image.fromarray(g,'RGBA')
def txt(d,xy,s,sz,fill='white',st=12,a='mm'): d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(18,14,20),anchor=a)
def build():
    sr=24000; t=0.05; ch=[]
    for i,L in enumerate(S):
        f=f'/tmp/js_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.16 if L['w']==K else 1.2)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',0.1)
    tot=t+0.1; b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/js_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    return tot
def bg(L,lt):
    if L.get('tri'):
        fr=Image.new('RGBA',(W,H),(12,10,18,255)); hh=400
        for i,c in enumerate((C('snow1',12.2+0,cx=.40,cy=.30,z=1.3),C('@musasabi_1',cx=.6,cy=.52,z=1.25),pick(C('kuinav',24,.5,.45,1.15),C('@kuina_14',cx=.6,cy=.42,z=1.1)))):
            u=1 if L['t0']<1 else ease((lt-i*.07)/.25); im=LC.get(c,lt,W-60,hh).convert('RGBA'); x=int(30+(1-u)*(W if i%2 else -W)); fr.alpha_composite(im,(max(0,x),150+i*(hh+14)),(max(0,-x),0)) if -(W-61)<x<W else None
            d=ImageDraw.Draw(fr); y=150+i*(hh+14); d.rounded_rectangle((30,y,W-30,y+hh),18,outline='white',width=6)
            d.ellipse((48,y+18,138,y+108),fill=RED,outline='white',width=5); d.text((93,y+63),str(i+1),font=F(62),fill='white',anchor='mm')
            if L['tri']==2:
                q=back((lt-.12-i*.22)/.25)
                if lt>.12+i*.22: txt(d,(W-260,y+hh//2),'日本だけ',84*q,fill=RED,st=14)
        return fr
    if L.get('fit'):
        b=LC.get(L['clip'],lt,W//4,H//4).filter(ImageFilter.GaussianBlur(9)).resize((W,H)).convert('RGBA'); hh=int(W/L['fit']); n,st,cx,cy,z,sp=L['clip']
        b.alpha_composite(LC.get((n,st,cx,cy,1.0,sp),lt,W,hh).convert('RGBA'),(0,430)); return b
    return LC.get(L['clip'],lt,W,H).convert('RGBA')
def frame(t):
    L=S[0]; idx=0
    for i,M in enumerate(S):
        if t>=M['t0']-0.04: L=M; idx=i
    lt=max(0,t-L['t0']+0.04); fr=bg(L,lt)
    if not L.get('tri'): fr.alpha_composite(SH)
    d=ImageDraw.Draw(fr)
    if not L.get('tri'): txt(d,(W//2,215),'日本にしか いない動物' if idx>=6 else '日本だけは どれ？',62,st=9)
    if L.get('big'): 
        u=back((lt-.1)/.25); txt(d,(W//2,350),L['big'],150*u,fill=RED,st=18) if lt>.1 else None
    if L.get('no'):
        u=back(lt/.28); r=int(74*u); d.ellipse((90,300,90+2*r,300+2*r),fill=RED,outline='white',width=8)
        if r>40: d.text((90+r,300+r),L['no'],font=F(96*u),fill='white',anchor='mm')
    if L.get('pay') and lt<.8 and not L.get('tri'):
        P=Image.new('RGBA',(W,H),(0,0,0,0)); k=ease(lt/.8); rr=120+k*520; ImageDraw.Draw(P).ellipse((W//2-rr,350-rr,W//2+rr,350+rr),outline=(255,255,255,int(220*(1-lt/.8))),width=10); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    ls=L['sub'].split('\n'); col=GREEN if L['w']==Z else 'white'
    sz=min(92,int(940/max(sum(1 if ord(c)>255 else .6 for c in x) for x in ls))); k=.86+.14*back(lt/.18); y0=1450 if L.get('tri') else 1265
    if L.get('horse'):
        u=back(lt/.4); fr.alpha_composite(HB.rotate(math.sin(lt*7)*5,resample=Image.BICUBIC),(W//2-HB.width//2-20,int(H-120-HB.height*min(1.2,u)))); d=ImageDraw.Draw(fr)
        for j,x in enumerate(ls): txt(d,(W//2,900+j*int(sz*1.22)),x,sz*k,fill=col)
    else:
        for j,x in enumerate(ls): txt(d,(W//2,y0+j*int(sz*1.18)),x,sz*k,fill=col)
        yh=1610 if L.get('tri') else 1480
        for w,x in ((Z,60),(K,700)):
            im=HS[w]; sp=L['w']==w and t<L['t1']; 
            if L.get('tri'): im=im.resize((int(im.width*.72),int(im.height*.72))); 
            dy=-abs(math.sin(lt*9))*(16 if L.get('tri') else 26) if sp else 0; fr.alpha_composite(im,(x+(0 if not L.get('tri') else (0 if w==Z else 90)),int(yh+dy)))
        d=ImageDraw.Draw(fr); yn=yh+(272 if not L.get('tri') else 196)
        txt(d,(60+HS[Z].width//2-(0 if not L.get('tri') else 20),yn),'ちゃるめら',30,fill=GREEN,st=6); txt(d,(700+HS[K].width//2+(0 if not L.get('tri') else 60),yn),'博士',30,fill=BLUE,st=6)
    txt(d,(40,40),'資料：環境省・政府広報・愛知県ほか',22,fill=(235,235,240),st=3,a='la'); txt(d,(40,74),'映像：Adobe Stock・Wikimedia Commons／写真：iNaturalist',20,fill=(225,225,232),st=3,a='la')
    return fr.convert('RGB')
def sfx(tot):
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09):
        x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*15)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L.get('tri')==2: tone(L['t0']+.12,523); tone(L['t0']+.34,659); tone(L['t0']+.56,784)
        elif L.get('pay'): tone(L['t0']+.1,523); tone(L['t0']+.22,784)
        elif L.get('no'): tone(L['t0'],587)
    with wave.open('/tmp/js_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    tot=build(); print('tot',round(tot,1),[round(L['t0'],1) for L in S])
    if sys.argv[1:]==['sheet']:
        sh=Image.new('RGB',(9*216,2*384))
        for i,L in enumerate(S): sh.paste(frame(L['t0']+(L['t1']-L['t0'])*.75).resize((216,384)),(i%9*216,i//9*384))
        sh.save(O+'short_sheet.jpg',quality=88); sys.exit()
    sfx(tot); eng.mix('js',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/js_mix.m4a')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/js_mix.m4a','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-af','volume=-2.4dB,alimiter=limit=0.80:level=disabled','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',O+'jp_short.mp4'],stdin=subprocess.PIPE)
    for i in range(int(tot*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
