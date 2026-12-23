# 猫のなで方ショート（2026-12-22 改善版の型：話す内容＝映る内容・画面いっぱいの実写・見た人が今日使える）
import sys, math, subprocess, wave, json, urllib.request, urllib.parse, numpy as np, cv2
sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
R='/home/claude/youtube-videos/'; V='/home/claude/w147/v/'; O='/home/claude/w147/'
FT=R+'assets/fonts/MPLUSRounded1c-ExtraBold.ttf'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FT,s)
    return _f[s]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,84,84)
Z,K='Z','K'
# clip=(名前, 開始秒, 速さ, 切り取りの中心x, 中心y, 拡大)  中心は元の映像に対する割合
CG='※3DCGのイメージ：実データをもとにした、単純化した空想のシミュレーションです'
S=[
 dict(w=K,say='ハクトウワシ対アカギツネ。勝つのは、どっち？',sub='ハクトウワシ vs アカギツネ\n勝つのは、どっち？',clip=('V_alaska',0.0,1.0,.5,.5,1.0),big='勝つのは？'),
 dict(w=Z,say='キツネでしょ！地面なら、負けない！',sub='キツネでしょ！\n地面なら負けない！',clip=('V_fox1',0.5,1.0,.5,.5,1.0)),
 dict(w=K,say='子ギツネが、ウサギをくわえて、走っていた。',sub='子ギツネが、ウサギを\nくわえて走っていた',clip=('V_cubs',0.5,1.0,.5,.5,1.0)),
 dict(w=K,say='そこへ、ワシが急降下。',sub='そこへ、ワシが急降下',clip=('H_e3s',4.9,0.55,.45,.5,1.0),cg=True),
 dict(w=K,say='つかんだのは、ウサギ。でもキツネは、はなさない。',sub='つかんだのはウサギ\nでもキツネは、はなさない',clip=('H_e3s',5.5,0.9,.58,.5,1.0),cg=True),
 dict(w=K,say='キツネごと、空へ。高さ、約6メートル。',sub='キツネごと、空へ\n高さ約6m',clip=('H_e3s',7.4,0.5,.56,.45,1.0),cg=True,pay=True,cap='約6m'),
 dict(w=Z,say='ひぃ、落ちる！',sub='ひぃ、落ちる！',clip=('V_fox2',1.0,1.0,.5,.5,1.0)),
 dict(w=K,say='空中で、約8秒。最後は、ふり落とされた。',sub='空中で約8秒\n最後は、ふり落とされた',clip=('H_e3s',8.3,0.55,.52,.55,1.0),cg=True),
 dict(w=K,say='ウサギは、ワシのもの。',sub='ウサギは、ワシのもの',clip=('V_shake',1.0,1.0,.5,.45,1.0),pay=True),
 dict(w=Z,say='キツネは…？',sub='キツネは…？',clip=('V_fox2',5.0,1.0,.5,.5,1.0)),
 dict(w=K,say='けがは見当たらず、巣穴へ走って帰った。',sub='けがは見当たらず\n巣穴へ走って帰った',clip=('V_cubs',4.0,1.0,.5,.5,1.0)),
 dict(w=Z,say='ワシ、空のどろぼうじゃん！',sub='ワシ、空のどろぼうじゃん！',clip=('V_alaska',4.0,1.0,.5,.5,1.0)),
 dict(w=K,say='実際、ハクトウワシは、横取りの名人だ。',sub='実際ハクトウワシは\n横取りの名人',clip=('V_shake',5.0,1.0,.5,.45,1.0),pay=True,cap='横取りの名人'),
 dict(w=Z,say='あなたなら、どっちを応援する？',sub='あなたなら\nどっちを応援する？',clip=('V_fox1',4.0,1.0,.5,.5,1.0)),
]
class Clip:
    def __init__(s,n): s.c=cv2.VideoCapture(V+n+'.mp4'); s.fps=s.c.get(5); s.n=int(s.c.get(7)); s.i=-1; s.im=None
    def at(s,t):
        i=min(s.n-2,max(0,int(t*s.fps)))
        if i<s.i or i>s.i+90: s.c.set(cv2.CAP_PROP_POS_FRAMES,i); s.i=i-1
        while s.i<i:
            ok=s.c.grab(); s.i+=1
            if ok and s.i==i: ok,s.im=s.c.retrieve()
        return s.im
C={}
def bg(L,lt):
    n,t0,sp,cx,cy,z=L['clip']
    if n not in C: C[n]=Clip(n)
    f=C[n].at(t0+lt*sp); h,w=f.shape[:2]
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
        f=f'/tmp/egs_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.18 if L['w']==K else 1.22)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',0.1)
    tot=t+0.15; b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/egs_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    return tot
def frame(t):
    L=S[0]
    for M in S:
        if t>=M['t0']-0.04: L=M
    lt=max(0,t-L['t0']+0.04); fr=bg(L,lt); fr.alpha_composite(SH); d=ImageDraw.Draw(fr)
    txt(d,(W//2,215),'ハクトウワシ vs アカギツネ',58,st=9)
    if L.get('big'): txt(d,(W//2,330),L['big'],96,fill=RED,st=14)
    if L.get('cap'):
        u=back((lt-0.05)/0.3); txt(d,(W//2,560),L['cap'],int((150 if len(L['cap'])<=4 else 110)*min(1.12,u)),fill=RED,st=14)
        if L.get('pay') and lt<0.9:
            P=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(P); k2=ease(lt/0.9); r=80+k2*520; A=int(255*(1-lt/0.9))
            q.ellipse((W//2-r,560-r,W//2+r,560+r),outline=(255,255,255,A),width=max(2,int(16*(1-k2)))); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    ls=L['sub'].split('\n'); col=GREEN if L['w']==Z else 'white'
    sz=min(92,int(940/max(sum(1 if ord(c)>255 else .6 for c in x) for x in ls))); k=.86+.14*back(lt/0.18)
    y0=440 if L.get('top') else 1265
    if len(ls)>2: y0-=70
    if not L.get('horse'):
        for j,x in enumerate(ls): txt(d,(W//2,y0+j*int(sz*1.22)),x,sz*k,fill=col)
    # 馬：話している方だけ跳ねる
    if False:
        u=back(lt/0.4); fr.alpha_composite(HB.rotate(math.sin(lt*7)*5,resample=Image.BICUBIC),(W//2-HB.width//2-20,int(H-120-HB.height*u) if u<1.3 else H-740))
        for j,x in enumerate(ls): txt(ImageDraw.Draw(fr),(W//2,1000+j*int(sz*1.22)),x,sz*k,fill=col)
    else:
        for w,x in ((Z,60),(K,700)):
            im=HS[w]; sp=L['w']==w and t<L['t1']
            dy=-abs(math.sin(lt*9))*26 if sp else 0
            fr.alpha_composite(im,(x,int(1480+dy)))
        d=ImageDraw.Draw(fr); txt(d,(60+HS[Z].width//2,1752),'ちゃるめら',30,fill=GREEN,st=6); txt(d,(700+HS[K].width//2,1752),'博士',30,fill=BLUE,st=6)
    d=ImageDraw.Draw(fr)
    txt(d,(40,40),'出典：National Geographic・CBC（2018年の記録）\n映像：Adobe Stock'+('\n'+CG if L.get('cg') else '（子ギツネはイメージ）' if 'cubs' in L['clip'][0] else ''),22,fill=(235,235,240),st=3,a='la')
    return fr.convert('RGB')
MK=(460,690)
def sfx(tot):
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09):
        x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*15)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L.get('pay'): o=.05; tone(L['t0']+o,523); tone(L['t0']+o+.12,784)
        elif L.get('no'): tone(L['t0'],587)
    with wave.open('/tmp/egs_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    tot=build(); print('tot',round(tot,1),[round(L['t0'],1) for L in S])
    if sys.argv[1:]==['kana']: [print(kana(L['say'],13)) for L in S]; sys.exit()
    if sys.argv[1:]==['sheet']:
        sh=Image.new('RGB',(7*270,3*480))
        for i,L in enumerate(S): sh.paste(frame(L['t0']+(L['t1']-L['t0'])*.75).resize((270,480)),(i%7*270,i//7*480))
        sh.save(O+'short_sheet.jpg',quality=88); sys.exit()
    sfx(tot); eng.mix('egs',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/egs_mix.m4a')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/egs_mix.m4a','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','-shortest',O+'eagle_short_raw.mp4'],stdin=subprocess.PIPE)
    for i in range(int(tot*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
