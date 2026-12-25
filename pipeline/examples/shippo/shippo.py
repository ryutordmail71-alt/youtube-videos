# 猫のしっぽショート（E8-N1「今日使える」・nekoshort.py の型）: 1セリフ＝その動きが映っているカット＋「きもちメーター」
import sys, math, subprocess, wave, json, urllib.request, urllib.parse, numpy as np, cv2
sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
R='/home/claude/youtube-videos/'; O='/home/claude/shippo/'; V=O+'v/'
FT=R+'assets/fonts/MPLUSRounded1c-ExtraBold.ttf'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FT,s)
    return _f[s]
GREEN=(150,245,130); BLUE=(178,212,255); RED=(255,84,84); PINK=(255,150,190)
Z,K='Z','K'
# clip=(名前, 開始秒, 速さ, 中心x, 中心y, 拡大)  lift=映像を上へずらすpx（低い位置の猫を見せる）  mood=0 やめて 〜 1 大好き
S=[
 dict(w=K,say='この猫、うれしい？怒ってる？',sub='この猫、うれしい？\n怒ってる？',clip=('dog',1.02,1.25,.21,.5,1.0),lift=330,big='どっち？',mood=.5),
 dict(w=Z,say='しっぽ振ってる！うれしいんだよ！',sub='しっぽ振ってる！\nうれしいんだよ！',clip=('dog',4.6,1.6,.21,.5,1.0),lift=330,mood=.9),
 dict(w=K,say='それ、犬の話。',sub='それ、犬の話',clip=('dog',14.0,1.2,.72,.5,1.0),mood=.9,gap=.2),
 dict(w=K,say='猫がブンブン、速く振ったら。',sub='猫がブンブン\n速く振ったら…',clip=('bite',6.7,1.0,.30,.86,2.0),lift=170,mood=.5),
 dict(w=K,say='イライラの合図。',sub='イライラの合図',clip=('wow',5.0,.9,.62,.5,1.0),pay=True,mood=.04,hot=True,gap=.2),
 dict(w=Z,say='えっ、今まで怒ってたの！？',sub='えっ、今まで\n怒ってたの！？',clip=('wow',2.0,1.0,.42,.5,1.0),mood=.04),
 dict(w=K,say='なでてる時に振り出したら、手を止める。',sub='なでてる時に\n振り出したら\n手を止める',clip=('bite',8.7,1.0,.36,.95,1.55),lift=430,mood=.12),
 dict(w=K,say='床をパタパタも、そっとしての合図。',sub='床をパタパタも\n「そっとして」の合図',clip=('floor',10.6,.95,.4,.5,1.0),lift=60,mood=.18),
 dict(w=Z,say='じゃあ、うれしい時は？',sub='じゃあ\nうれしい時は？',clip=('grass',13.4,1.0,.5,.5,1.0),mood=.5),
 dict(w=K,say='答えは、ピンと立てる！',sub='答えは\nピンと立てる！',clip=('ball',3.15,.32,.385,.46,.78),pay=True,mood=.95,gap=.25),
 dict(w=K,say='立てて近づいてきたら、会えてうれしい！',sub='立てて近づいたら\n「会えてうれしい」',clip=('out',1.5,.95,.5,.5,1.0),mood=1.0),
 dict(w=K,say='研究でも、人に近づく時は、これが多かった。',sub='研究でも、人に近づく時は\nこれが多かった',clip=('grey',1.3,.8,.5,.5,1.0),mood=1.0),
 dict(w=Z,say='先っぽが、ハテナの形！',sub='先っぽが\n「？」の形！',clip=('toy',18.1,.8,.42,.30,1.55),mood=.9,hatena=True),
 dict(w=K,say='それも、こんにちは。',sub='それも\n「こんにちは」',clip=('hall',5.35,.6,.44,.5,1.0),lift=-190,mood=.95,bright=2.0),
 dict(w=K,say='ゆっくり揺らすのは、狙ってる時かも。',sub='ゆっくり揺らすのは\n狙ってる時かも',clip=('laser',1.7,.75,.42,.5,1.0),lift=-270,mood=.5),
 dict(w=K,say='ピンは、会えてうれしい。ブンブンは、やめて。',sub='',clip=('tower',13.05,.32,.60,.5,1.0),card=True,mood=.5,gap=.75),
 dict(w=Z,say='ボクのしっぽは、ハエたたき！',sub='ボクのしっぽは\nハエたたき！',clip=('wheel',13.2,1.0,.55,.5,1.0),horse=True),
 dict(w=K,say='聞いてない。あなたの猫は、今どのしっぽ？',sub='聞いてない。\nあなたの猫は\n今どのしっぽ？',clip=('yard',12.55,.36,.52,.5,1.0)),
]
class Clip:
    def __init__(s,n): s.c=cv2.VideoCapture(V+n+'.mov'); s.fps=s.c.get(5); s.n=int(s.c.get(7)); s.i=-99; s.im=None
    def at(s,t):
        i=min(s.n-2,max(0,int(t*s.fps)))
        if i<s.i or i>s.i+90: s.c.set(cv2.CAP_PROP_POS_FRAMES,i); s.i=i-1
        while s.i<i:
            ok=s.c.grab(); s.i+=1
            if ok and s.i==i: ok,s.im=s.c.retrieve()
        return s.im
C={}
yy=np.arange(H)
SHm=cv2.merge([np.repeat((255-np.maximum(np.clip((yy-1080)/560,0,1)*165,np.clip((520-yy)/520,0,1)*120))[:,None].astype(np.uint8),W,1)]*3)
def bg(L,lt):
    n,t0,sp,cx,cy,z=L['clip']
    if n not in C: C[n]=Clip(n)
    f=C[n].at(t0+lt*sp); h,w=f.shape[:2]
    ch=h/z; cw=ch*W/H
    if cw>w: cw=w; ch=cw*H/W
    x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch); s=W/cw; up=L.get('lift',0)
    r=cv2.warpAffine(f,np.float32([[s,0,-x*s],[0,s,-y*s-up]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if up>0:  # 下の足りない所は、映像の下端を折り返してぼかす（黒くしない）
        a=H-up; m=cv2.flip(r[a-up:a],0); q=cv2.resize(m,(W//8,up//8),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),7); q=cv2.resize(q,(W,up),interpolation=cv2.INTER_LINEAR)
        r[a:]=q; k=60; al=np.linspace(0,1,k,dtype=np.float32)[:,None,None]
        r[a-k:a]=(r[a-k:a]*(1-al)+q[:1]*al).astype(np.uint8)
    if L.get('bright'):
        g=L['bright']; r=cv2.LUT(r,np.uint8([255*(i/255)**(1/g) for i in range(256)]))
    r=cv2.multiply(r,SHm,scale=1/255)
    return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB))
HI={Z:Image.open(R+'assets/branding/horse_cutout.png').convert('RGBA'),K:Image.open(R+'assets/branding/horse_hakase.png').convert('RGBA')}
HS={k:v.resize((int(v.width*250/v.height),250),Image.LANCZOS) for k,v in HI.items()}
HB=HI[Z].resize((int(HI[Z].width*620/HI[Z].height),620),Image.LANCZOS)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.7): x=max(0,min(1,x))-1; return x*x*((s+1)*x+s)+1
def txt(d,xy,s,sz,fill='white',st=12,a='mm'): d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(18,14,20),anchor=a)
def paste(fr,im,xy): fr.paste(im,(int(xy[0]),int(xy[1])),im)
def kana(s,spk):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return json.loads(op.open(urllib.request.Request(f'{eng.VV}/audio_query?text={urllib.parse.quote(s)}&speaker={spk}',method='POST')).read())['kana']
def build():
    sr=24000; t=0.05; ch=[]
    for i,L in enumerate(S):
        f=f'/tmp/sp_{i}.wav'; d=eng.tts(L['say'],13 if L['w']==K else 3,f,1.18 if L['w']==K else 1.22)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+d; ch.append((t,a)); t+=d+L.get('gap',0.1)
    tot=t+0.15; b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/sp_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    return tot
# きもちメーター（左＝やめて、右＝大好き）
VOL=0.0  # 仕上げの音量の微調整
MX,MY,MW=170,335,740
bar=np.zeros((34,MW,3),np.uint8); c0,c1,c2=np.array([255,70,70.]),np.array([255,205,120.]),np.array([255,120,175.])
for x in range(MW):
    u=x/(MW-1); bar[:,x]=(c0+(c1-c0)*u*2) if u<.5 else (c1+(c2-c1)*(u*2-1))
BAR=Image.fromarray(bar); BM=Image.new('L',(MW*4,136),0); ImageDraw.Draw(BM).rounded_rectangle((0,0,MW*4-1,135),68,fill=255); BM=BM.resize((MW,34),Image.LANCZOS)
def meter(fr,d,m,wob):
    d.rounded_rectangle((MX-8,MY-8,MX+MW+8,MY+42),25,fill=(18,14,20)); fr.paste(BAR,(MX,MY),BM)
    x=MX+m*MW+wob; d.ellipse((x-33,MY+17-33,x+33,MY+17+33),fill='white',outline=(18,14,20),width=7)
    txt(d,(MX-8,MY+82),'やめて',42,fill=(255,130,130),st=7,a='lm'); txt(d,(MX+MW+8,MY+82),'ごきげん',42,fill=PINK,st=7,a='rm')
def tail_icon(d,x,y,kind,t):  # 早見表のしっぽの線
    pts=[]
    for i in range(25):
        u=i/24
        if kind==0: px,py=x,y+62-u*124
        elif kind==1:
            if u<.5: px,py=x-20,y+64-u*2*78
            else: q=math.pi*(1-(u-.5)*2*1.2); px,py=x+10+30*math.cos(q),y-14-30*math.sin(q)
        else: px,py=x-40+u*92,y+40-u*30+math.sin(t*17)*46*u**1.6-20*u
        pts.append((px,py))
    d.line(pts,fill='white',width=20,joint='curve')
    for p in (pts[0],pts[-1]): d.ellipse((p[0]-10,p[1]-10,p[0]+10,p[1]+10),fill='white')
def card(fr,lt,t):
    o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
    rows=[(0,'ピンと立てる','会えてうれしい',PINK),(1,'先が「？」の形','こんにちは',PINK),(2,'ブンブン速い','イライラ・やめて',RED)]
    for k,(kd,a,b,c) in enumerate(rows):
        u=back((lt-.12*k)/.3)
        if lt<.12*k: continue
        y=560+k*245; X=int(-900*(1-min(1,u)))
        d.rounded_rectangle((70+X,y,1010+X,y+220),44,fill=(24,18,28,225),outline=c+(255,),width=7)
        tail_icon(d,180+X,y+110,kd,t); d.text((300+X,y+66),a,font=F(56),fill='white',anchor='lm'); d.text((300+X,y+152),b,font=F(74),fill=c,anchor='lm')
    fr.paste(o,(0,0),o)
def frame(t):
    i=0
    for j,M in enumerate(S):
        if t>=M['t0']-0.04: i=j
    L=S[i]; lt=max(0,t-L['t0']+0.04); fr=bg(L,lt); d=ImageDraw.Draw(fr)
    txt(d,(W//2,160),'猫のしっぽ',104 if L.get('big') else 80,fill='white',st=12)
    if L.get('big'): txt(d,(W//2,270),L['big'],96,fill=RED,st=13)
    if 'mood' in L and not L.get('big'):
        p=S[i-1].get('mood',.5); u=ease((lt-(.05))/.45); m=p+(L['mood']-p)*u
        meter(fr,d,m,math.sin(t*38)*5 if L.get('hot') else math.sin(t*3)*3)
    if L.get('hatena'):
        u=back((lt-.35)/.35)
        if lt>.35: txt(d,(800,700),'？',int(330*u),fill=PINK,st=18)
    ls=L['sub'].split('\n'); col=GREEN if L['w']==Z else 'white'
    sz=min(100,int(960/max(sum(1 if ord(c)>255 else .6 for c in x) for x in ls))) if L['sub'] else 0; k=.86+.14*back(lt/0.18)
    y0=1290 if len(ls)==2 else 1350 if len(ls)==1 else 1190
    if L.get('card'): card(fr,lt,t); d=ImageDraw.Draw(fr)
    elif not L.get('horse'):
        for j,x in enumerate(ls): txt(d,(W//2,y0+j*int(sz*1.2)),x,sz*k,fill=RED if L.get('hot') else col,st=13)
    if L.get('horse'):
        u=back(lt/0.4); im=HB.rotate(math.sin(lt*9)*6,resample=Image.BICUBIC); paste(fr,im,(W//2-HB.width//2-20,min(H,H-120-HB.height*u)))
        d=ImageDraw.Draw(fr)
        for j,x in enumerate(ls): txt(d,(W//2,930+j*int(sz*1.2)),x,sz*k,fill=col)
    else:
        for w,x in ((Z,60),(K,700)):
            sp=L['w']==w and t<L['t1']; paste(fr,HS[w],(x,1480+(-abs(math.sin(lt*9))*26 if sp else 0)))
        d=ImageDraw.Draw(fr); txt(d,(60+HS[Z].width//2,1752),'ちゃるめら',30,fill=GREEN,st=6); txt(d,(700+HS[K].width//2,1752),'博士',30,fill=BLUE,st=6)
    txt(d,(40,40),'参考：Cats Protection・Blue Cross／研究：Deputte 2021／映像：Adobe Stock（イメージ）',21,fill=(235,235,240),st=3,a='la')
    return fr
def sfx(tot):
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09):
        x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*15)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L.get('pay'): tone(L['t0']+.05,523); tone(L['t0']+.17,784)
        elif L.get('hatena'): tone(L['t0']+.35,587)
        elif L.get('card'): [tone(L['t0']+.12*k,587) for k in range(3)]
    with wave.open('/tmp/sp_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
def seg(a,b,out):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','1','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[1:]==['kana']: [print(kana(L['say'],13)) for L in S]; sys.exit()
    tot=build(); print('tot',round(tot,1),[round(L['t0'],1) for L in S])
    if sys.argv[1:2]==['sheet']:
        q=float(sys.argv[2]) if len(sys.argv)>2 else .7
        sh=Image.new('RGB',(6*320,3*569))
        for i,L in enumerate(S): sh.paste(frame(L['t0']+(L['t1']-L['t0'])*q).resize((320,569)),(i%6*320,i//6*569))
        sh.save(O+'sheet.jpg',quality=88); sys.exit()
    import multiprocessing as mp
    sfx(tot); eng.mix('sp',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/sp_mix.m4a')
    N=int(tot*FPS); cut=[0,N//2,N]; ps=[mp.Process(target=seg,args=(cut[k],cut[k+1],f'/tmp/sp_{k}.mp4')) for k in range(2)]
    [p.start() for p in ps]; [p.join() for p in ps]
    open('/tmp/sp.txt','w').write("file '/tmp/sp_0.mp4'\nfile '/tmp/sp_1.mp4'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/sp.txt','-i','/tmp/sp_mix.m4a','-c:v','copy','-af',f'volume={VOL}dB,alimiter=limit=0.82:level=disabled','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',O+'neko_shippo_short.mp4'],check=True)
