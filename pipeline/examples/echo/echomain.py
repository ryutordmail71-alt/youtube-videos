import sys, math, random, subprocess, wave, json, numpy as np, cv2
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1920,1080,30
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
_f={}
def F(s):
    s=max(8,int(s))
    if s not in _f: _f[s]=ImageFont.truetype(FB,s)
    return _f[s]
GREEN=(140,240,122); BLUE=(170,205,255); RED=(255,90,90)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x,s=1.8): x=max(0,min(1,x)); x-=1; return x*x*((s+1)*x+s)+1
def txt(d,xy,s,sz,fill='white',st=10,anchor='mm'):
    if sz<8: return
    d.text(xy,s,font=F(sz),fill=fill,stroke_width=st,stroke_fill=(0,0,0),anchor=anchor)
V='/home/claude/echo/v/'
class Clip:
    def __init__(s,path,fy=0.5,once=False): s.cap=cv2.VideoCapture(path); s.fps=s.cap.get(cv2.CAP_PROP_FPS) or 30; s.n=int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)); s.last=-1; s.img=None; s.fy=fy; s.once=once; s.t0=None
    def get(s,t):
        if s.once:
            i=min(s.n-1,max(0,int(t*s.fps)))
        else: i=int(t*s.fps)%max(1,s.n-1)   # 素材は行って戻るように作ってある
        if i!=s.last:
            if i!=s.last+1: s.cap.set(cv2.CAP_PROP_POS_FRAMES,i)
            ok,fr=s.cap.read()
            if ok: s.img=fr
            s.last=i
        fr=s.img; hh,ww=fr.shape[:2]; sc=max(W/ww,H/hh); nw,nh=int(ww*sc+0.5),int(hh*sc+0.5); r=cv2.resize(fr,(nw,nh)) if (nw,nh)!=(ww,hh) else fr
        x=(nw-W)//2; y=int((nh-H)*s.fy); r=r[y:y+H,x:x+W]
        return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB))
NAMES=['cane1','cane2','bat1','corridor','dolphin','ear']
CL={n:Clip(V+n+'.mp4') for n in NAMES}
import os
CL['e3d']=Clip(V+'e3d.mp4',once=True) if os.path.exists(V+'e3d.mp4') else CL['corridor']
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
CANE='映像：白い杖で歩く人（イメージ）'
TH11='研究：Thaler ほか 2011（PLoS ONE）'
TE12='研究：Teng ほか 2012（Exp Brain Res）'
TH17='研究：Thaler ほか 2017（PLoS Comput Biol）'
NO21='研究：Norman ほか 2021（PLoS ONE）'
PHY='音の速さ：約340m/秒（20℃）から計算'
S=[
 L(K,'舌打ちの音だけで、壁がどこにあるか、わかる人がいる。','舌打ちの音だけで\n壁がどこにあるか、わかる人がいる',clip='cane2',cap='音で\n見る',pay=True,note=CANE),
 L(Z,'え、コウモリじゃん。','え、コウモリじゃん',clip='bat1',note='映像：キクガシラコウモリ'),
 L(K,'そう。コウモリと同じ、エコーロケーション。','そう。コウモリと同じ\nエコーロケーション',clip='bat1',note='映像：キクガシラコウモリ'),
 L(K,'目が見えない人の中に、これを使いこなす人がいる。','目が見えない人の中に\nこれを使いこなす人がいる',clip='cane1',note=CANE),
 # しくみ
 L(K,'チッと鳴らす。音が壁ではね返って、耳に戻ってくる。','チッと鳴らす\n音が壁ではね返って、耳に戻ってくる',clip='ear',ch='音が戻るまで何秒？',src=PHY),
 L(K,'いちめーとる先の壁なら、戻るまで何秒？3秒で予想。','1m先の壁なら、戻るまで何秒？\n3秒で予想',clip='ear',src=PHY),
 L(K,'さん、に、いち。','3、2、1',clip='ear',fx='count',src=PHY),
 L(Z,'うーん、いちびょう！','うーん、1秒！',clip='ear',miss=True,src=PHY),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='ear',gap=0.1,reach=2,src=PHY),
 L(K,'約、せんぶんの、ろくびょう。','約1000分の6秒',clip='ear',cap='0.006\n秒',pay=True,src=PHY),
 L(Z,'はや！まばたきより速いじゃん。','はや！まばたきより速いじゃん',clip='ear',src=PHY),
 L(K,'音は1秒で、約340メートル進む。行って帰って、2メートル。だから一瞬。','音は1秒で約340m進む\n行って帰って2m。だから一瞬',clip='ear',src=PHY),
 L(K,'これを、暗い部屋で見てみよう。','これを、暗い部屋で見てみよう',clip='e3d',note='※3DCGのイメージ（音の広がりは遅くしてある）',reach=1,src=PHY),
 L(K,'近い柱の音は、先に戻る。','近い柱の音は、先に戻る',clip='e3d',note='※3DCGのイメージ（音の広がりは遅くしてある）',src=PHY),
 L(K,'遠い壁の音は、あとから戻る。この差で、距離がわかる。','遠い壁の音は、あとから戻る\nこの差で、距離がわかる',clip='e3d',note='※3DCGのイメージ（音の広がりは遅くしてある）',cap='時間の差＝\n距離',pay=True,src=PHY),
 L(Z,'耳で、ものさしを使ってる…','耳で、ものさしを使ってる…',clip='e3d',note='※3DCGのイメージ（音の広がりは遅くしてある）',src=PHY),
 # 舌打ちの音
 L(K,'しかも、鳴らす音は、すごく短い。','しかも、鳴らす音はすごく短い',clip='cane2',ch='舌打ちの長さは？',src=TH17,note=CANE),
 L(Z,'どれくらい？ニンジン何本分？','どれくらい？ニンジン何本分？',clip='cane2',src=TH17,note=CANE),
 L(K,'時間だ。ニンジンで測るな。','時間だ。ニンジンで測るな',clip='cane2',src=TH17,note=CANE),
 L(K,'名人の舌打ちは、1回が、約せんぶんのさんびょう。','名人の舌打ちは\n1回が約1000分の3秒',clip='ear',cap='0.003\n秒',pay=True,src=TH17),
 L(K,'しかも、声より前に、まっすぐ飛ぶ。口の前、60度くらいは、ほぼ同じ強さで届く。','しかも、声より前にまっすぐ飛ぶ\n口の前60度くらいは、ほぼ同じ強さ',clip='ear',src=TH17),
 L(Z,'懐中電灯みたいに、前を照らしてるんだ。','懐中電灯みたいに\n前を照らしてるんだ',clip='corridor',src=TH17,note='映像：暗い廊下（イメージ）'),
 L(K,'いいたとえだ。','いいたとえだ',clip='corridor',src=TH17,note='映像：暗い廊下（イメージ）'),
 # どこまで細かい
 L(Z,'でも、どうせぼんやりでしょ？壁があるな、くらい。','でも、どうせぼんやりでしょ？\n壁があるな、くらい',clip='cane1',ch='どこまで細かくわかる？',miss=True,src=TE12,note=CANE),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='cane1',gap=0.1,reach=2,src=TE12,note=CANE),
 L(K,'ある実験で、いちばん上手な人は、約いってんに度のずれを、聞き分けた。','ある実験で、いちばん上手な人は\n約1.2度のずれを聞き分けた',clip='cane1',cap='1.2度',pay=True,src=TE12,note=CANE),
 L(Z,'いってんに度って、どれくらい？','1.2度って、どれくらい？',clip='cane1',src=TE12,note=CANE),
 L(K,'いちめーとる先なら、約2センチのずれだ。','1m先なら、約2cmのずれ（計算）',clip='cane2',cap='1m先で\n約2cm',src=TE12+'から計算',note=CANE),
 L(Z,'ニンジン1本の太さより細い！','ニンジン1本の太さより細い！',clip='cane2',src=TE12+'から計算',note=CANE),
 L(K,'それは、ちょっとわかりやすい。','それは、ちょっとわかりやすい',clip='cane2',src=TE12+'から計算',note=CANE),
 L(K,'これは、似た実験をしたコウモリと、同じくらいだった。','これは、似た実験をした\nコウモリと同じくらい',clip='bat1',cap='コウモリ\n並み',pay=True,src=TE12,note='映像：キクガシラコウモリ'),
 L(Z,'人間、コウモリに並んだ！','人間、コウモリに並んだ！',clip='bat1',src=TE12,note='映像：キクガシラコウモリ'),
 L(K,'ただし、調べたのは6人。小さいころから見えない人ほど、上手だった。','ただし、調べたのは6人\n小さいころから見えない人ほど上手だった',clip='bat1',src=TE12,note='映像：キクガシラコウモリ'),
 # 脳
 L(K,'ここからが、いちばんすごい。','ここからが、いちばんすごい',clip='corridor',ch='脳では何が起きてる？',reach=1,src=TH11,note='映像：暗い廊下（イメージ）'),
 L(K,'はね返った音を聞くとき、脳のどこが働くと思う？','はね返った音を聞くとき\n脳のどこが働くと思う？',clip='corridor',src=TH11,note='映像：暗い廊下（イメージ）'),
 L(Z,'耳で聞くんだから、音の場所でしょ。','耳で聞くんだから、音の場所でしょ',clip='ear',miss=True,src=TH11),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='ear',gap=0.1,reach=2,src=TH11),
 L(K,'目で見るための場所が、働いていた。','目で見るための場所が、働いていた',clip='corridor',cap='目の場所が\n働く',pay=True,big=True,src=TH11,note='映像：暗い廊下（イメージ）'),
 L(Z,'え、耳で聞いてるのに？すご…','え、耳で聞いてるのに？すご…',clip='corridor',src=TH11,note='映像：暗い廊下（イメージ）'),
 L(K,'2011年の研究。目が見えない、エコーの名人2人の脳を調べた。','2011年の研究\n目が見えないエコーの名人2人の脳を調べた',clip='cane1',src=TH11,note=CANE),
 L(K,'はね返りの音が入っていると、目の場所が働いた。音を聞く場所では、差が出なかった。','はね返りの音が入ると、目の場所が働いた\n音を聞く場所では、差が出なかった',clip='cane1',src=TH11,note=CANE),
 L(K,'目が見える2人では、そうならなかった。','目が見える2人では、そうならなかった',clip='cane1',src=TH11,note=CANE),
 L(Z,'脳が、音を、絵にしてるってこと？','脳が、音を絵にしてるってこと？',clip='corridor',src=TH11,note='映像：暗い廊下（イメージ）'),
 L(K,'そう考える研究者もいる。でも、人数が少なくて、全部はわかっていない。','そう考える研究者もいる\nでも人数が少なく、全部はわかっていない',clip='corridor',src=TH11,note='映像：暗い廊下（イメージ）'),
 # あなたも
 L(Z,'ねえ、ボクもできる？','ねえ、ボクもできる？',clip='corridor',ch='あなたもできる？',src=NO21,note='映像：暗い廊下（イメージ）'),
 L(K,'2021年の研究。エコーを使ったことがない26人が、練習した。','2021年の研究\nエコーを使ったことがない26人が練習した',clip='corridor',src=NO21,note='映像：暗い廊下（イメージ）'),
 L(K,'目が見える人14人、見えない人12人。21歳から79歳まで。','目が見える人14人、見えない人12人\n21歳〜79歳',clip='cane2',src=NO21,note=CANE),
 L(K,'何週間で、上達したと思う？','何週間で上達したと思う？',clip='cane2',src=NO21,note=CANE),
 L(Z,'10年！','10年！',clip='cane2',miss=True,src=NO21,note=CANE),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='cane2',gap=0.1,reach=2,src=NO21,note=CANE),
 L(K,'10週間。20回の練習で、どちらも、ぐんと上達した。','10週間・20回の練習で\nどちらも、ぐんと上達した',clip='cane1',cap='10週間',pay=True,src=NO21,note=CANE),
 L(K,'最後には、名人に近い成績の人もいた。','最後には、名人に近い成績の人もいた',clip='cane1',src=NO21,note=CANE),
 L(K,'見えない人は全員、3か月後に、歩きやすくなった、と答えた。','見えない人は全員、3か月後に\n「歩きやすくなった」と答えた',clip='cane1',cap='全員',pay=True,src=NO21,note=CANE),
 L(Z,'音が、道具になるんだ。','音が、道具になるんだ',clip='cane1',src=NO21,note=CANE),
 L(K,'練習するなら、ぶつからない安全な場所で、だれかと一緒に。','練習するなら、ぶつからない\n安全な場所で、だれかと一緒に',clip='corridor',note='映像：暗い廊下（イメージ）'),
 # ほかの動物
 L(Z,'ちなみに、コウモリの声って、聞こえるの？','ちなみに、コウモリの声って聞こえるの？',clip='bat1',ch='コウモリの声は？',src='研究：Jones・Holderied 2007（Proc R Soc B）',note='映像：キクガシラコウモリ'),
 L(K,'ほとんど聞こえない。多くは、2万から6万ヘルツ。人が聞けるのは、2万ヘルツくらいまで。','ほとんど聞こえない。多くは2万〜6万ヘルツ\n人が聞けるのは2万ヘルツくらいまで',clip='bat1',cap='高すぎて\n聞こえない',src='研究：Jones・Holderied 2007（Proc R Soc B）',note='映像：キクガシラコウモリ'),
 L(K,'イルカも、音のはね返りで、まわりを知る。','イルカも、音のはね返りで\nまわりを知る',clip='dolphin',note='映像：イルカの群れ'),
 L(Z,'コウモリ、イルカ、人間。チーム・エコーだ。','コウモリ、イルカ、人間\nチーム・エコーだ',clip='dolphin',note='映像：イルカの群れ'),
 # まとめ
 L(K,'まとめ。チッと鳴らして、戻る音で、まわりがわかる。','チッと鳴らして\n戻る音で、まわりがわかる',clip='cane2',ch='まとめ',cap='音で\n見る',note=CANE),
 L(K,'しかも脳では、目で見る場所が、働いている。','しかも脳では\n目で見る場所が働いている',clip='corridor',src=TH11,note='映像：暗い廊下（イメージ）'),
 L(Z,'じゃあボクも、今日から練習する。チッ、チッ。','じゃあボクも今日から練習する\nチッ、チッ',clip='corridor',note='映像：暗い廊下（イメージ）'),
 L(K,'人前でやると、怒ってると思われるぞ。','人前でやると\n怒ってると思われるぞ',clip='corridor',gap=0.6,note='映像：暗い廊下（イメージ）'),
 L(K,'次は、ハクトウワシ対アカギツネ。空中で、獲物をうばい合う。勝つのはどっち？','次は、ハクトウワシ vs アカギツネ\n空中で獲物をうばい合う。勝つのはどっち？',clip='dolphin',note='映像：イルカの群れ'),
]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        import hashlib; spk=13 if Ln['w']==K else 3; sp=1.06 if Ln['w']==K else 1.15
        f='/tmp/claude-0/emc_'+hashlib.md5(f"{Ln['say']}|{spk}|{sp}".encode()).hexdigest()+'.wav'
        if os.path.exists(f):
            with wave.open(f) as w: d=w.getnframes()/w.getframerate()
        else: d=eng.tts(Ln['say'],spk,f,sp)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/em_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/emn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/em_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/em_times.json'))
    for x,a,b in zip(S,j['t0'],j['t1']): x['t0']=a; x['t1']=b
    return j['body'],j['tot']
def cur(t):
    c=S[0]; idx=0
    for i,x in enumerate(S):
        if t>=x['t0']-0.05: c=x; idx=i
    return c,idx
GRAD=None
def grad():
    global GRAD
    if GRAD is None:
        g=np.zeros((H,W,4),np.uint8); a=np.clip((np.arange(H)-(H-380))/380,0,1)**1.2*235; g[...,3]=a[:,None].astype(np.uint8); g[...,:3]=(12,10,18)
        top=np.clip(1-np.arange(H)/150,0,1)*120; g[...,3]=np.maximum(g[...,3],top[:,None].astype(np.uint8)); GRAD=Image.fromarray(g,'RGBA')
    return GRAD
def ring(fr,cx,cy,R,frac,col,width=12):
    P=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(P).arc((cx-R,cy-R,cx+R,cy+R),-90,-90+360*frac,fill=col,width=width)
    fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(7))); fr.alpha_composite(P)
def face(d,cx,cy,R,mood,hide=None):
    d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(245,215,185),outline='white',width=5)
    ey=cy-R*0.3; d.ellipse((cx-R*0.48,ey-R*0.1,cx-R*0.28,ey+R*0.1),fill=(40,30,30)); d.ellipse((cx+R*0.28,ey-R*0.1,cx+R*0.48,ey+R*0.1),fill=(40,30,30))
    if mood=='smile': d.arc((cx-R*0.45,cy-R*0.05,cx+R*0.45,cy+R*0.6),20,160,fill=(120,40,40),width=max(4,int(R*0.07)))
    elif mood=='angry':
        d.line((cx-R*0.55,ey-R*0.28,cx-R*0.22,ey-R*0.12),fill=(60,30,30),width=max(4,int(R*0.07))); d.line((cx+R*0.55,ey-R*0.28,cx+R*0.22,ey-R*0.12),fill=(60,30,30),width=max(4,int(R*0.07)))
        d.arc((cx-R*0.4,cy+R*0.3,cx+R*0.4,cy+R*0.8),200,340,fill=(120,40,40),width=max(4,int(R*0.07)))
    else: d.line((cx-R*0.3,cy+R*0.4,cx+R*0.3,cy+R*0.4),fill=(120,40,40),width=max(4,int(R*0.07)))
    if hide=='bottom': d.rectangle((cx-R-5,cy,cx+R+5,cy+R+5),fill=(10,10,18))
    if hide=='top': d.rectangle((cx-R-5,cy-R-5,cx+R+5,cy),fill=(10,10,18))
CH=[]
def frame(t,body,tot):
    if t>=body: return endscreen(t-body,body)
    Ln,idx=cur(t); lt=t-Ln['t0']
    if Ln['clip']=='e3d':
        t3=min(x['t0'] for x in S if x['clip']=='e3d'); fr=CL['e3d'].get(t-t3+1.5).convert('RGBA')
    else: fr=CL[Ln['clip']].get(t).convert('RGBA')
    # 切り替わりの短い白み（場面が変わったとき）
    prev=S[idx-1]['clip'] if idx>0 else None
    if prev and prev!=Ln['clip'] and lt<0.18: fr.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(90*(1-lt/0.18)))))
    fr.alpha_composite(grad()); d=ImageDraw.Draw(fr)
    fx=Ln.get('fx')
    if fx=='count':
        n=3-min(2,int(lt/max(0.4,(Ln['t1']-Ln['t0'])/3))); fr.alpha_composite(Image.new('RGBA',(W,H),(10,10,18,120))); d=ImageDraw.Draw(fr)
        k2=(lt%max(0.4,(Ln['t1']-Ln['t0'])/3))/max(0.4,(Ln['t1']-Ln['t0'])/3); txt(d,(W//2,430),str(n),int(300*(1.25-0.25*ease(k2*3))),fill=RED,st=16)
    if fx in ('half','faces','pair','bars'):
        k=ease(lt/0.35) if (idx==0 or S[idx-1].get('fx')!=fx) else 1
        fr.alpha_composite(Image.new('RGBA',(W,H),(10,10,18,int(185*k)))); d=ImageDraw.Draw(fr)
        if fx=='half':
            txt(d,(W//2,150),'人の顔写真の、半分だけを見せた',58,st=8)
            for i,(lab,hide) in enumerate((('上半分だけ（目）','bottom'),('下半分だけ（口）','top'))):
                u=ease((lt-0.15-i*0.15)/0.35) if k<1 else 1
                if u<=0: continue
                cx=W//2-300+i*600; face(d,cx,470,170,'smile' if i==0 else 'angry',hide); txt(d,(cx,700),lab,44,st=6)
        if fx=='faces':
            txt(d,(W//2,150),'見せた写真（イメージ）',52,st=8)
            for i,(lab,m) in enumerate((('笑った顔','smile'),('怒った顔','angry'),('ふつうの顔','neutral'))):
                u=ease((lt-i*0.2)/0.35) if k<1 else 1
                if u<=0: continue
                cx=W//2-450+i*450; face(d,cx,460,int(140*u),m); txt(d,(cx,660),lab,44,st=6)
        if fx=='pair':
            txt(d,(W//2,150),'うれしい声　→　どっちの顔を見る？',52,st=8)
            for i,(lab,m) in enumerate((('うれしい顔','smile'),('怒った顔','angry'))):
                cx=W//2-320+i*640; face(d,cx,460,160,m); txt(d,(cx,680),lab,44,st=6)
        if fx=='bars':
            title,rows=Ln['bars']; txt(d,(W//2,140),title,52,st=8); mx=max(v for _,v,_ in rows)
            for i,(lab,v,vl) in enumerate(rows):
                u=ease((lt-i*0.35)/0.6); y=290+i*140; d.text((560,y+40),lab,font=F(46),fill='white',anchor='rm',stroke_width=6,stroke_fill='black')
                bw=int(900*v/mx*u); d.rounded_rectangle((600,y+8,600+max(bw,8),y+72),12,fill=RED if i==0 else (200,200,210))
                d.text((620+bw,y+40),vl,font=F(46),fill='white',anchor='lm',stroke_width=6,stroke_fill='black')
    # リーチ（ハズレ・発展）
    if Ln.get('miss'):
        dur=Ln['t1']-Ln['t0']; u=min(1,lt/max(0.6,dur))
        ring(fr,W//2,430,190,0.92*u,(120,190,255,255)); d=ImageDraw.Draw(fr)
        if lt>dur: fr.alpha_composite(Image.new('RGBA',(W,H),(60,60,70,70))); d=ImageDraw.Draw(fr)
    if Ln.get('reach'):
        dur=max(0.5,Ln['t1']-Ln['t0']); u=min(1,lt/dur)
        if Ln['reach']==2:
            ring(fr,W//2,430,200,u,(255,40,60,255),14);
            P=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(P).arc((W//2-235,430-235,W//2+235,430+235),90,90-360*u,fill=(255,90,90,255),width=8); fr.alpha_composite(P)
        else: ring(fr,W//2,430,200,u,(255,255,255,230),10)
        d=ImageDraw.Draw(fr)
    if Ln.get('ch') and lt<2.2:
        a=ease(lt/0.3)*(1-ease((lt-1.8)/0.4)); x=int(-500+540*ease(lt/0.35))
        d.rounded_rectangle((x,170,x+520,240),14,fill=(20,20,30,int(220*a)),outline=(255,255,255,int(200*a)),width=3)
        d.text((x+26,205),Ln['ch'],font=F(40),fill=(255,255,255,int(255*a)),anchor='lm')
    if 'cap' in Ln:
        s=back((lt-0.05)/0.3)
        ls=Ln['cap'].split('\n')
        for j,ln in enumerate(ls):
            base=170 if len(ln)<=6 else (130 if len(ln)<=9 else 110)
            sz=int(base*min(1.12,s)); txt(d,(W//2,int(430+(j-(len(ls)-1)/2)*(base*1.15))),ln,sz,fill=RED if j==len(ls)-1 else 'white',st=14)
        if Ln.get('pay') and 0<lt<1.0:
            P=Image.new('RGBA',(W,H),(0,0,0,0)); dp=ImageDraw.Draw(P); kk=ease(lt/1.0); A=int(255*(1-lt/1.0))
            for rr0 in ((0,0.12,0.24) if Ln.get('big') else (0,)):
                k2=ease(max(0,lt-rr0)/1.0); R=100+k2*760; dp.ellipse((W//2-R,430-R,W//2+R,430+R),outline=(255,255,255,A),width=max(2,int(16*(1-k2))))
            rr=random.Random(idx)
            for _ in range(70 if Ln.get('big') else 40):
                an=rr.uniform(0,6.28); sp=rr.uniform(400,900); x=W//2+math.cos(an)*sp*kk; y=430+math.sin(an)*sp*kk+260*kk*kk; sz=rr.uniform(4,10)*(1-kk)+1
                dp.ellipse((x-sz,y-sz,x+sz,y+sz),fill=(255,235,200,A))
            fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(8))); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    # 馬
    for im,w in ((HZ,Z),(HK,K)):
        talking=(Ln['w']==w and lt<Ln['t1']-Ln['t0'])
        dy=-int(abs(math.sin(lt*10))*14) if talking else 0
        if Ln.get('pay') and w==Z and 0.15<lt<0.75: dy=-int(math.sin(math.pi*(lt-0.15)/0.6)*60)
        x=40 if w==Z else W-40-im.width
        fr.alpha_composite(im,(x,H-50-im.height+dy))
    d=ImageDraw.Draw(fr)
    d.text((40+HZ.width//2,H-44),'ちゃるめら',font=F(28),fill=GREEN,anchor='mt'); d.text((W-40-HK.width//2,H-44),'博士',font=F(30),fill=BLUE,anchor='mt')
    ls=Ln['sub'].split('\n'); col=GREEN if Ln['w']==Z else BLUE; sz=min(64,int(1300/max(len(x) for x in ls)))
    for j,ln in enumerate(ls): txt(d,(W//2,H-150-(len(ls)-1-j)*int(sz*1.28)),ln,sz,fill=col,st=9)
    # へぇメーター
    NP=sum(1 for x in S if x.get('pay')); paid=sum(1 for x in S if x.get('pay') and t>=x['t0']+0.05)
    for i in range(NP):
        y=70+i*40; fill=(255,255,255) if i<paid else (0,0,0)
        d.ellipse((W-66,y,W-40,y+26),fill=fill,outline=(255,255,255),width=3)
    d.text((W-53,58),'へぇ',font=F(24),fill='white',anchor='mb',stroke_width=4,stroke_fill='black')
    if Ln.get('src'): d.text((28,22),Ln['src'],font=F(24),fill=(230,230,236),anchor='la',stroke_width=3,stroke_fill='black')
    nt=Ln.get('note','映像：Adobe Stock'); nt=('映像：Adobe Stock（'+nt[3:]+'）') if nt.startswith('映像：') and 'Adobe' not in nt else nt
    d.text((28,58),nt,font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=CL['corridor'].get(1.0).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
            if x.get('ch'): tone(x['t0'],587,0.06,0.25,16)
        with wave.open('/tmp/emn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('emn',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/claude-0/emn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/em_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
