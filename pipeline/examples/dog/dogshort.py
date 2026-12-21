import sys, math, random, subprocess, wave, numpy as np, cv2
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FB,s)
    return _f[s]
GREEN=(140,240,122); BLUE=(170,205,255)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.8): x=max(0,min(1,x)); x-=1; return x*x*((s+1)*x+s)+1
def txt(d,xy,s,sz,fill='white',st=10,anchor='mm'):
    if sz<8: return
    d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(0,0,0),anchor=anchor)
V='/home/claude/stockv/'
class Clip:
    def __init__(s,path,fx): s.cap=cv2.VideoCapture(path); s.fps=s.cap.get(cv2.CAP_PROP_FPS); s.n=int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)); s.fx=fx; s.last=-1; s.img=None
    def get(s,t,h):
        i=int(t*s.fps)%max(1,s.n-1)
        if i!=s.last:
            if i!=s.last+1: s.cap.set(cv2.CAP_PROP_POS_FRAMES,i)
            ok,fr=s.cap.read()
            if ok: s.img=fr
            s.last=i
        fr=s.img; hh,ww=fr.shape[:2]; sc=h/hh; nw=int(ww*sc); r=cv2.resize(fr,(nw,h))
        x=int((nw-W)*s.fx); r=r[:,x:x+W]; return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB))
CL={'puppy':Clip(V+'puppy.mov',0.78),'sofa':Clip(V+'sofa.mov',0.45),'dog':Clip(V+'dog.mov',0.28)}
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((230,230))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((230,230))
Z,K='Z','K'
S=[dict(w=K,say='犬は、あなたの顔の半分だけで、気持ちがわかる。',sub='犬は、あなたの顔の\n半分だけで気持ちがわかる',clip='puppy',cap='顔の半分で\nわかる'),
   dict(w=Z,say='半分！？ボクなんて全部見ても、わからないのに。',sub='半分！？ボクなんて\n全部見てもわからないのに',clip='sofa'),
   dict(w=K,say='笑顔か、怒った顔か。顔を半分かくして、選ばせた。',sub='笑顔か、怒った顔か\n顔を半分隠して選ばせた',clip='puppy',fx='half'),
   dict(w=Z,say='当たったのは、半分くらいでしょ？',sub='当たったのは\n半分くらいでしょ？',clip='puppy',fx='half',miss=True),
   dict(w=K,say='と思うじゃん？',sub='…と思うじゃん？',clip='puppy',fx='half',gap=0.1),
   dict(w=K,say='初めて見る顔でも、当てた。',sub='初めて見る顔でも、当てた',clip='dog',cap='初めての顔でも\n当てた',pay=True),
   dict(w=K,say='しかも脳は、れいてんに秒もしないうちに、表情で反応が変わる。',sub='しかも脳は0.2秒もしないうちに\n表情で反応が変わる',clip='puppy',cap='0.2秒以内',pay=True),
   dict(w=Z,say='じゃあ、今のボクの顔も…',sub='じゃあ、今のボクの顔も…',clip='sofa'),
   dict(w=K,say='もう、バレてる。',sub='もう、バレてる',clip='sofa'),
   dict(w=Z,say='…で、犬は顔の半分で、気持ちがわかる？',sub='…で、犬は顔の半分で\n気持ちがわかる？',clip='puppy',gap=0.05)]
def build():
    sr=24000; t=0.1; chunks=[]
    for L in S:
        f=f'/tmp/claude-0/ds_{len(chunks)}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.15 if L['w']==K else 1.2)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; chunks.append((t,a)); t+=d+L.get('gap',0.12)
    tot=t+0.2; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/dsh_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    return tot
def cur(t):
    c=S[0]
    for L in S:
        if t>=L['t0']-0.05: c=L
    return c
VH=1340
def frame(t):
    L=cur(t); lt=t-L['t0']
    fr=Image.new('RGBA',(W,H),(14,12,20,255))
    v=CL[L['clip']].get(t,VH).convert('RGBA'); fr.alpha_composite(v,(0,0))
    # 下へのなじみ
    g=np.zeros((VH,W,4),np.uint8); a=np.clip((np.arange(VH)-(VH-260))/260,0,1)*255; g[...,3]=a[:,None].astype(np.uint8); g[...,:3]=(14,12,20)
    fr.alpha_composite(Image.fromarray(g,'RGBA'))
    d=ImageDraw.Draw(fr)
    if L.get('fx')=='half':
        k=ease(lt/0.35); dm=Image.new('RGBA',(W,VH),(10,10,18,int(190*k))); fr.alpha_composite(dm); d=ImageDraw.Draw(fr)
        txt(d,(W//2,240),'人の顔写真の',64,st=8); txt(d,(W//2,330),'半分だけを見せた',64,st=8)
        for i,(lab,top) in enumerate((('上半分だけ',True),('下半分だけ',False))):
            cx=W//2-230+i*460; cy=700; u=ease((lt-0.2-i*0.15)/0.35); R=150
            if u<=0: continue
            d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(245,215,185),outline='white',width=6)
            d.ellipse((cx-70,cy-50,cx-40,cy-20),fill=(40,30,30)); d.ellipse((cx+40,cy-50,cx+70,cy-20),fill=(40,30,30))
            d.arc((cx-70,cy-10,cx+70,cy+90),20,160,fill=(120,40,40),width=10)
            if top: d.rectangle((cx-R-6,cy,cx+R+6,cy+R+6),fill=(10,10,18))
            else: d.rectangle((cx-R-6,cy-R-6,cx+R+6,cy),fill=(10,10,18))
            txt(d,(cx,cy+R+60),lab,46,st=6)
        if L.get('miss'):
            u=min(1,lt/1.5); P=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(P).arc((W//2-160,1020-160,W//2+160,1020+160),-90,-90+330*u,fill=(120,190,255,255),width=14)
            fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
            txt(d,(W//2,1020),'正解率は？',56,st=6)
    if L.get('flashl') and lt<0.1: pass
    if 'cap' in L:
        s=back((lt-0.05)/0.3) if L is not S[0] else 1
        ls=L['cap'].split('\n')
        for j,ln in enumerate(ls):
            sz=int((150 if len(ln)<=5 else 120)*min(1.15,s)); txt(d,(W//2,int(VH*0.42+(j-(len(ls)-1)/2)*170)),ln,sz,fill=(255,90,90) if j==len(ls)-1 else 'white',st=14)
        if L.get('pay') and 0<lt<0.9:
            P=Image.new('RGBA',(W,H),(0,0,0,0)); dp=ImageDraw.Draw(P); k=ease(lt/0.9); R=80+k*520; A=int(255*(1-lt/0.9))
            dp.ellipse((W//2-R,VH*0.42-R,W//2+R,VH*0.42+R),outline=(255,255,255,A),width=max(2,int(16*(1-k))))
            rr=random.Random(7)
            for _ in range(36):
                an=rr.uniform(0,6.28); sp=rr.uniform(300,700); x=W//2+math.cos(an)*sp*k; y=VH*0.42+math.sin(an)*sp*k+300*k*k; sz=rr.uniform(4,9)*(1-k)+1
                dp.ellipse((x-sz,y-sz,x+sz,y+sz),fill=(255,235,200,A))
            g2=P.filter(ImageFilter.GaussianBlur(8)); fr.alpha_composite(g2); fr.alpha_composite(P)
            d=ImageDraw.Draw(fr)
    # 最初の1.2秒は映像と問いだけ。そのあと馬と字幕
    if t>1.2:
        a=ease((t-1.2)/0.4)
        for i,(im,w) in enumerate(((HZ,Z),(HK,K))):
            dy=-int(abs(math.sin(lt*10))*16) if (L['w']==w and lt<L['t1']-L['t0']) else 0
            if w==Z and L is S[5] and 0.2<lt<0.8: dy=-int(math.sin(math.pi*(lt-0.2)/0.6)*70)
            x=50 if w==Z else W-50-im.width
            fr.alpha_composite(im,(x,int(H-60-im.height+dy+(1-a)*200)))
        d=ImageDraw.Draw(fr)
        d.text((50+HZ.width//2,H-52),'ちゃるめら',font=F(30),fill=GREEN,anchor='mt'); d.text((W-50-HK.width//2,H-52),'博士',font=F(32),fill=BLUE,anchor='mt')
    ls=L['sub'].split('\n'); col=GREEN if L['w']==Z else BLUE; sz=min(68,int(980/max(len(x) for x in ls)))
    for j,ln in enumerate(ls): txt(d,(W//2,1440+j*int(sz*1.3)),ln,sz,fill=col,st=9)
    # メーター（右上）
    paid=sum(1 for M in S if M.get('pay') and t>=M['t0']+0.05)+ (1 if t>0.2 else 0)
    for i in range(3):
        y=60+i*52; d.ellipse((W-80,y,W-44,y+36),fill=(255,255,255) if i<paid else (0,0,0,120),outline=(255,255,255),width=4)
    d.text((W-62,40),'へぇ',font=F(26),fill='white',anchor='mb',stroke_width=4,stroke_fill='black')
    d.text((24,24),'研究：Müller ほか 2015（合格した犬11頭・知らない人の顔）\nKujala ほか 2020（脳波・犬8頭）\n映像：Adobe Stock',font=F(22),fill=(225,225,232),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
if __name__=='__main__':
    tot=build()
    s2=48000; b=np.zeros(int((tot+1)*s2),np.float32)
    def tone(t0,fq,a=0.11,du=0.3,dec=14):
        x=np.arange(int(du*s2))/s2; s=np.sin(2*np.pi*fq*x)*np.exp(-x*dec)*np.minimum(1,x/0.004)*a; i=int(t0*s2); b[i:i+len(s)]+=s
    tone(0.02,523)
    for L in S:
        if L.get('pay'): tone(L['t0']+0.05,523); tone(L['t0']+0.17,784)
        if L.get('miss'): tone(L['t1'],392); tone(L['t1']+0.12,330)
    with wave.open('/tmp/dsh_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
    eng.mix('dsh',tot,'/home/claude/bgm/Investigations.mp3','/tmp/claude-0/dsh_mix.m4a')
    if len(sys.argv)>1:
        for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/claude-0/ds_{tt}.jpg')
        print('tot',tot,[round(L['t0'],1) for L in S])
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/claude-0/dsh_mix.m4a','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',V+'dog_short_v2.mp4'],stdin=subprocess.PIPE)
        for i in range(int(tot*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait(); print('ok',tot)
