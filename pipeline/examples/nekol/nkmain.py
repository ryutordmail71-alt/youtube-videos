import sys, math, random, subprocess, wave, json, numpy as np
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack'); sys.path.insert(0,'/home/claude/nekol')
import eng
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import lib_clip as LC
from nklines import S, Z, K, N
W,H,FPS=1920,1080,30
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
WD='/home/claude/nekol/w/'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FB,s)
    return _f[s]
GREEN=(140,240,122); BLUE=(170,205,255); RED=(255,90,90); GOLD=(255,214,120)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.8): x=max(0,min(1,x)); x-=1; return x*x*((s+1)*x+s)+1
def txt(d,xy,s,sz,fill='white',st=10,anchor='mm'):
    if sz<8: return
    d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(0,0,0),anchor=anchor)
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((200,200))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((200,200))
END=12.0
# 順位：その行以降の rk を引き継ぐ
cur_rk=None
for x in S:
    if 'rk' in x: cur_rk=x['rk']
    x['rank']=cur_rk
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        f=f'{WD}v_{i}.wav'; d=eng.tts(Ln['say'],13 if Ln['w']==K else 3,f,1.08 if Ln['w']==K else 1.15)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        pre=0.35 if 'rk' in Ln else 0
        t+=pre; Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.16)
    body=t+0.3
    f=f'{WD}v_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/nekol_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open(WD+'times.json','w'))
    return body,tot
def load_times():
    j=json.load(open(WD+'times.json'))
    for x,a,b in zip(S,j['t0'],j['t1']): x['t0']=a; x['t1']=b
    return j['body'],j['tot']
def cur(t):
    c=S[0]; idx=0
    for i,x in enumerate(S):
        if t>=x['t0']-0.05-(0.35 if 'rk' in x else 0): c=x; idx=i
    return c,idx
GRAD=None
def grad():
    global GRAD
    if GRAD is None:
        g=np.zeros((H,W,4),np.uint8); a=np.clip((np.arange(H)-(H-380))/380,0,1)**1.2*235; g[...,3]=a[:,None].astype(np.uint8); g[...,:3]=(12,10,18)
        top=np.clip(1-np.arange(H)/150,0,1)*130; g[...,3]=np.maximum(g[...,3],top[:,None].astype(np.uint8)); GRAD=Image.fromarray(g,'RGBA')
    return GRAD
def ring(fr,cx,cy,R,frac,col,width=12):
    P=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(P).arc((cx-R,cy-R,cx+R,cy+R),-90,-90+360*frac,fill=col,width=width)
    fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(7))); fr.alpha_composite(P)
CAR=None
def carrot(sz):
    im=Image.new('RGBA',(sz,sz*3),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.polygon([(sz*0.1,sz*0.7),(sz*0.9,sz*0.7),(sz*0.5,sz*2.9)],fill=(255,140,30),outline=(120,50,0));
    for k in range(3): d.line((sz*0.3,sz*(1.1+k*0.5),sz*0.6,sz*(1.15+k*0.5)),fill=(190,90,10),width=3)
    d.polygon([(sz*0.5,sz*0.75),(sz*0.2,0),(sz*0.45,sz*0.3),(sz*0.55,0),(sz*0.8,sz*0.1)],fill=(70,180,70))
    return im
def frame(t,body,tot):
    if t>=body: return endscreen(t-body,body)
    Ln,idx=cur(t); lt=t-Ln['t0']
    fr=LC.get(Ln['clip'],max(0,lt+0.4),W,H).convert('RGBA')
    prev=S[idx-1]['clip'] if idx>0 else None
    if prev and prev[0]!=Ln['clip'][0] and -0.4<lt<-0.2: pass
    fr.alpha_composite(grad()); d=ImageDraw.Draw(fr)
    fx=Ln.get('fx')
    if fx=='count':
        dur=max(1.2,Ln['t1']-Ln['t0']); n=3-min(2,int(max(0,lt)/(dur/3))); fr.alpha_composite(Image.new('RGBA',(W,H),(10,10,18,120))); d=ImageDraw.Draw(fr)
        k2=(max(0,lt)%(dur/3))/(dur/3); txt(d,(W//2,430),str(n),int(300*(1.25-0.25*ease(k2*3))),fill=RED,st=16)
    # ニンジンの天丼
    if Ln.get('carrot') or Ln.get('carrot_drop'):
        rr=random.Random(7); c=carrot(46)
        for j in range(18):
            x=rr.uniform(300,1620); y0=rr.uniform(-200,500);
            if Ln.get('carrot'): y=min(y0+120, -150+ (lt*500-j*60)) if lt*500-j*60>0 else -300
            else: y=y0+120+ (lt*1.6)**2*900
            if -200<y<H: fr.alpha_composite(c.rotate(rr.uniform(-40,40),expand=True),(int(x),int(y)))
        d=ImageDraw.Draw(fr)
    if Ln.get('miss'):
        dur=Ln['t1']-Ln['t0']; u=min(1,max(0,lt)/max(0.6,dur))
        ring(fr,W//2,430,190,0.92*u,(120,190,255,255)); d=ImageDraw.Draw(fr)
    if Ln.get('reach'):
        dur=max(0.5,Ln['t1']-Ln['t0']); u=min(1,max(0,lt)/dur)
        fr.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(90*u))))
        if Ln['reach']==2:
            ring(fr,W//2,430,200,u,(255,40,60,255),14)
            P=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(P).arc((W//2-235,430-235,W//2+235,430+235),90,90-360*u,fill=(255,90,90,255),width=8); fr.alpha_composite(P)
        else: ring(fr,W//2,430,200,u,(255,255,255,230),10)
        d=ImageDraw.Draw(fr)
    # 順位の見出し
    if Ln.get('ch') and -0.35<lt<2.6:
        if 'rk' in Ln:
            a=ease((lt+0.35)/0.3)*(1-ease((lt-2.2)/0.4)); s=back((lt+0.35)/0.4)
            num=f"{Ln['rk']}位"; sz=int(150*min(1.1,s))
            d.rounded_rectangle((60,150,60+int(sz*1.9)+30+len(Ln['ch'])*62,330),24,fill=(10,10,20,int(200*a)))
            d.text((90,240),num,font=F(sz),fill=(255,90,90,int(255*a)),anchor='lm',stroke_width=10,stroke_fill=(0,0,0,int(255*a)))
            d.text((90+int(sz*1.9),240),Ln['ch'],font=F(62),fill=(255,255,255,int(255*a)),anchor='lm',stroke_width=7,stroke_fill=(0,0,0,int(255*a)))
        else:
            a=ease(lt/0.3)*(1-ease((lt-2.2)/0.4)); x=int(-500+540*ease(lt/0.35))
            d.rounded_rectangle((x,170,x+420,240),14,fill=(20,20,30,int(220*a)),outline=(255,255,255,int(200*a)),width=3)
            d.text((x+26,205),Ln['ch'],font=F(40),fill=(255,255,255,int(255*a)),anchor='lm')
    CX=Ln.get('capx',W//2)
    if 'cap' in Ln and lt>0:
        s=back((lt-0.05)/0.3); ls=Ln['cap'].split('\n')
        for j,ln in enumerate(ls):
            base=170 if len(ln)<=5 else (130 if len(ln)<=7 else 105)
            if Ln.get('big') and len(ls)==1: base=230
            sz=int(base*min(1.12,s)); txt(d,(CX,int(450+(j-(len(ls)-1)/2)*(base*1.15))),ln,sz,fill=RED if j==len(ls)-1 else 'white',st=14)
    if Ln.get('pay') and 0<lt<1.0:
        P=Image.new('RGBA',(W,H),(0,0,0,0)); dp=ImageDraw.Draw(P); kk=ease(lt/1.0); A=int(255*(1-lt/1.0))
        for rr0 in ((0,0.12,0.24) if Ln.get('big') else (0,)):
            k2=ease(max(0,lt-rr0)/1.0); R=100+k2*760; dp.ellipse((CX-R,450-R,CX+R,450+R),outline=(255,255,255,A),width=max(2,int(16*(1-k2))))
        rr=random.Random(idx)
        for _ in range(70 if Ln.get('big') else 40):
            an=rr.uniform(0,6.28); sp=rr.uniform(400,900); x=CX+math.cos(an)*sp*kk; y=450+math.sin(an)*sp*kk+260*kk*kk; sz=rr.uniform(4,10)*(1-kk)+1
            dp.ellipse((x-sz,y-sz,x+sz,y+sz),fill=(255,235,200,A))
        fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    # 馬
    for im,w in ((HZ,Z),(HK,K)):
        talking=(Ln['w']==w and 0<lt<Ln['t1']-Ln['t0'])
        dy=-int(abs(math.sin(lt*10))*12) if talking else 0
        if Ln.get('pay') and w==Z and 0.15<lt<0.75: dy=-int(math.sin(math.pi*(lt-0.15)/0.6)*55)
        x=40 if w==Z else W-40-im.width
        fr.alpha_composite(im,(x,H-50-im.height+dy))
    d=ImageDraw.Draw(fr)
    d.text((40+HZ.width//2,H-44),'ちゃるめら',font=F(28),fill=GREEN,anchor='mt'); d.text((W-40-HK.width//2,H-44),'博士',font=F(30),fill=BLUE,anchor='mt')
    ls=Ln['sub'].split('\n'); col=GREEN if Ln['w']==Z else BLUE; sz=min(62,int(1350/max(len(x) for x in ls)))
    for j,ln in enumerate(ls): txt(d,(W//2,H-150-(len(ls)-1-j)*int(sz*1.28)),ln,sz,fill=col,st=9)
    # 進み具合（20→1）
    rk=Ln['rank']
    if rk:
        x0=W-700+22*(20-N); y0=26; done=N+1-rk
        for i in range(N):
            on=i<done; d.rounded_rectangle((x0+i*22,y0,x0+i*22+16,y0+20),4,fill=RED if on else (60,60,70),outline=(255,255,255) if i==done-1 else None)
        d.text((x0+446,y0+10),'1位' ,font=F(22),fill=GOLD,anchor='lm',stroke_width=3,stroke_fill='black')
        d.text((x0+492,y0+10),f'あと{rk-1}位' if rk>1 else 'ついに1位',font=F(22),fill='white',anchor='lm',stroke_width=3,stroke_fill='black')
    # へぇカウンター
    paid=sum(1 for x in S if x.get('pay') and t>=x['t0']+0.05)
    pop=any(x.get('pay') and 0<=t-x['t0']<0.3 for x in S)
    d.text((W-40,62),f'へぇ×{paid}',font=F(40 if pop else 32),fill=GOLD if pop else 'white',anchor='ra',stroke_width=5,stroke_fill='black')
    if Ln.get('src'): d.text((28,22),Ln['src'],font=F(24),fill=(230,230,236),anchor='la',stroke_width=3,stroke_fill='black')
    d.text((28,58),Ln.get('note','映像：Adobe Stock'),font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    d.text((28,86),'※研究・獣医の資料をもとにした紹介です（個体差があります）',font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=LC.get(('two',6.0,.5,.5,1.0,1.0),0,W,H).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
    fr=ENDBG.copy().convert('RGBA'); d=ImageDraw.Draw(fr)
    bw=int(W*0.45); bh=bw*9//16; x0=int(W*0.08); y0=(H-bh)//2
    d.rounded_rectangle((x0,y0,x0+bw,y0+bh),16,outline=(255,255,255),width=4)
    d.text((x0+bw//2,y0-50),'次に見るならコレ ▶',font=F(52),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
    R=int(H*0.25/2); cx=int(W*0.75); cy=H//2
    d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=(255,255,255),width=4)
    d.text((cx,cy-R-50),'チャンネル登録',font=F(48),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
    b=-int(abs(math.sin(lt*3))*10)
    fr.alpha_composite(HZ,(cx-HZ.width-20,H-60-HZ.height+b)); fr.alpha_composite(HK,(cx+20,H-60-HK.height))
    return fr.convert('RGB')
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='build':
        body,tot=build()
        s2=48000; b=np.zeros(int((tot+1)*s2),np.float32)
        def tone(t0,fq,a=0.11,du=0.3,dec=14):
            x=np.arange(int(du*s2))/s2; s=np.sin(2*np.pi*fq*x)*np.exp(-x*dec)*np.minimum(1,x/0.004)*a; i=int(t0*s2); b[i:i+len(s)]+=s
        tone(0.02,523)
        for x in S:
            if x.get('pay'):
                tone(x['t0']+0.05,523); tone(x['t0']+0.17,784)
                if x.get('big'): tone(x['t0']+0.29,1047)
            if x.get('miss'): tone(x['t1'],392); tone(x['t1']+0.12,330)
            if x.get('reach'):
                dur=max(0.5,x['t1']-x['t0']); n=int(dur*8)
                for j in range(n): tone(x['t0']+dur*(1-(1-j/n)**1.6),880 if x['reach']==2 else 660,0.035,0.08,40)
            if x.get('ch'): tone(x['t0']-0.3,587,0.06,0.25,16)
        with wave.open('/tmp/nekol_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('nekol',tot,'/home/claude/bgm/Investigations_loop.wav',WD+'mix.m4a')
        print('body',body,'tot',tot)
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'{WD}s_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
