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
V='/home/claude/w147/v/H_'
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
NAMES=['alaska','dive','shake','cubs','fox1','fox2','rabbit']
CL={n:Clip(V+n+'.mp4') for n in NAMES}
import os
_e=Clip(V+'e3d.mp4',once=True) if os.path.exists(V+'e3d.mp4') else CL['dive']
_s=Clip(V+'e3s.mp4',once=True)
CL['e3a']=_s; CL['e3d']=_s; CL['e3d2']=_s; CL['e3r']=_s
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
NG='出典：National Geographic（2018年5月24日）'
CBC='出典：CBC Radio「As It Happens」・PetaPixel（2018年）'
ADW='出典：Animal Diversity Web（ミシガン大学）'
AAB='出典：All About Birds（コーネル大学鳥類学研究所）'
NGF='出典：National Geographic（ハクトウワシの解説）'
FX='映像：アカギツネ'; KIT='映像：アカギツネの親子（イメージ）'; EG='映像：ハクトウワシ'; DV='映像：飛び立つワシ（イメージ）'
CG='※3DCGのイメージ：実データをもとにした、単純化した空想のシミュレーションです'
E3OFF={'e3a':5.0,'e3d':3.4,'e3d2':8.6,'e3r':4.0}
S=[
 L(K,'ハクトウワシ対アカギツネ。勝つのはどっち？','ハクトウワシ vs アカギツネ\n勝つのはどっち？',clip='alaska',note=EG),
 L(Z,'空の王でしょ。ワシ！','空の王でしょ。ワシ！',clip='alaska',note=EG),
 L(K,'じゃあ、3秒で決めて。','じゃあ、3秒で決めて',clip='fox2',note=FX),
 L(K,'さん、に、いち。','3、2、1',clip='fox2',fx='count',note=FX),
 L(Z,'うーん、やっぱりキツネ！地面なら強そう！','うーん、やっぱりキツネ！\n地面なら強そう！',clip='fox1',miss=True,note=FX),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='fox1',gap=0.1,reach=2,note=FX),
 L(K,'かったのは、ワシ。キツネごと、空へ持ち上げた。','勝ったのはワシ\nキツネごと、空へ持ち上げた',clip='e3a',cap='キツネごと\n空へ',pay=True,note=CG,src=NG),
 L(Z,'え、キツネが飛んだの！？','え、キツネが飛んだの！？',clip='e3a',note=CG,src=NG),
 L(K,'2018年、アメリカの島で、本当に撮影された。','2018年、アメリカの島で\n本当に撮影された',clip='cubs',note=KIT,src=NG),
 L(K,'場所は、ワシントン州の島。国立の歴史公園の、草原だ。','場所はワシントン州の島\n国立の歴史公園の草原',clip='cubs',note=KIT,src=NG),
 L(K,'今日は、その空中の8秒を、見ていこう。','今日は、その「空中の8秒」を\n見ていこう',clip='alaska',note=EG,src=CBC),
 # 選手紹介
 L(K,'まず選手紹介。赤コーナー、アカギツネ。','まず選手紹介\n赤コーナー、アカギツネ',clip='fox1',ch='選手紹介',note=FX),
 L(K,'大人の体重は、3から14キロ。','大人の体重は、3〜14kg',clip='fox1',cap='3〜14kg',note=FX,src=ADW),
 L(Z,'ニンジン何本分？','ニンジン何本分？',clip='fox2',note=FX,src=ADW),
 L(K,'数えなくていい。','数えなくていい',clip='fox2',note=FX,src=ADW),
 L(K,'走れば、時速約48キロ。2メートルの高さも、跳びこえる。','走れば、時速約48km\n2mの高さも跳びこえる',clip='fox1',cap='時速48km',note=FX,src=ADW),
 L(K,'好物は、ネズミや、ウサギ。','好物は、ネズミやウサギ',clip='rabbit',note='映像：ウサギ（イメージ）',src=ADW),
 L(Z,'うさぎさん、逃げて〜！','ウサギさん、逃げて〜！',clip='rabbit',note='映像：ウサギ（イメージ）'),
 L(K,'青コーナー、ハクトウワシ。','青コーナー、ハクトウワシ',clip='shake',note=EG),
 L(K,'体重は、約3から6キロ。','体重は、約3〜6kg',clip='shake',cap='約3〜6kg',note=EG,src=AAB),
 L(Z,'あれ？キツネより軽いじゃん。','あれ？キツネより軽いじゃん',clip='shake',note=EG,src=AAB),
 L(K,'比べると、こう。','比べると、こう',clip='shake',fx='bars',bars=('体重（大人）',[('アカギツネ',14,'3〜14kg'),('ハクトウワシ',6.3,'約3〜6kg')]),note=EG,src=ADW+'・'+AAB[3:]),
 L(K,'でも、翼を広げると、約2メートル。','でも、翼を広げると約2m',clip='alaska',cap='翼 約2m',pay=True,note=EG,src=AAB),
 L(Z,'ボクより、横に長い…','ボクより、横に長い…',clip='alaska',note=EG,src=AAB),
 L(K,'目もすごい。約1.6キロ先の獲物も、見つける。','目もすごい\n約1.6km先の獲物も見つける',clip='alaska',cap='1.6km先',note=EG,src=NGF),
 L(Z,'重さはキツネ、空はワシ。いい勝負じゃん！','重さはキツネ、空はワシ\nいい勝負じゃん！',clip='fox1',note=FX),
 # その日
 L(K,'その日、子ギツネが、ウサギをくわえて走っていた。','その日、子ギツネが\nウサギをくわえて走っていた',clip='cubs',ch='空中の8秒',note=KIT,src=NG),
 L(K,'生まれて、数か月の子だ。','生まれて数か月の子だ',clip='cubs',note=KIT,src=CBC),
 L(K,'キツネは、1日に、0.5から1キロのえさを食べる。','キツネは、1日に0.5〜1kgのえさを食べる',clip='cubs',note=KIT,src=ADW),
 L(Z,'じゃあ、ウサギ1匹は、大ごちそうだ…','じゃあ、ウサギ1匹は\n大ごちそうだ…',clip='cubs',note=KIT),
 L(Z,'ごはん、ゲット！やったね！','ごはんゲット！やったね！',clip='cubs',note=KIT),
 L(K,'そこへ、上から、ワシが来た。','そこへ、上からワシが来た',clip='dive',reach=1,note=DV,src=NG),
 L(K,'撮った人も、キツネが獲物を落として、逃げるだけだと思った。','撮った人も、キツネが獲物を落として\n逃げるだけだと思った',clip='dive',note=DV,src=CBC),
 L(Z,'でも、ちがったんだ…','でも、ちがったんだ…',clip='dive',note=DV),
 L(K,'急降下して、ウサギをつかむ。','急降下して、ウサギをつかむ',clip='e3d',note=CG,src=NG),
 L(K,'でも、キツネは、口をはなさない。','でもキツネは、口をはなさない',clip='e3d',note=CG,src=NG),
 L(K,'そのまま、キツネごと、空へ。高さは、約6メートル。','そのまま、キツネごと空へ\n高さは約6m',clip='e3d',cap='約6m',pay=True,note=CG,src=CBC),
 L(Z,'ひぃ…','ひぃ…',clip='e3d',note=CG),
 L(Z,'6メートルって、どれくらい？','6mって、どれくらい？',clip='alaska',note=EG),
 L(K,'2階建ての家の、屋根くらいだ。','2階建ての家の屋根くらい（目安）',clip='alaska',note=EG),
 L(Z,'どれくらい、つかまってたの？','どれくらい、つかまってたの？',clip='fox2',note=FX),
 L(K,'空中で、もみ合ったのは、約8秒。','もみ合ったのは、約8秒',clip='fox2',cap='約8秒',pay=True,note=FX,src=CBC),
 L(Z,'8秒…ボクなら、1秒で泣く。','8秒…ボクなら1秒で泣く',clip='fox2',note=FX),
 # なぜ持ち上がった
 L(Z,'ワシって、キツネを持ち上げるほど、ちからもちなんだ！','ワシって、キツネを\n持ち上げるほど力持ちなんだ！',clip='shake',ch='なぜ持ち上がった？',miss=True,note=EG),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='shake',gap=0.1,reach=2,note=EG),
 L(K,'撮った人は、急降下の勢いだ、と話している。','撮った人は\n「急降下の勢いだ」と話している',clip='dive',cap='勢い',pay=True,note=DV,src=CBC),
 L(K,'力で持ち上げたというより、スピードのおまけ。','力で持ち上げたというより\nスピードのおまけ',clip='dive',note=DV,src=CBC),
 L(Z,'ジェットコースターみたい…','ジェットコースターみたい…',clip='alaska',note=EG),
 L(Z,'もう1回、見たい！','もう1回、見たい！',clip='alaska',note=EG),
 L(K,'じゃあ、もう1回。ここで、ウサギをつかむ。','じゃあ、もう1回\nここで、ウサギをつかむ',clip='e3r',note=CG,src=NG),
 L(K,'キツネが、ぶら下がったまま、ついてくる。','キツネが、ぶら下がったまま\nついてくる',clip='e3r',note=CG,src=NG),
 # 決着
 L(K,'最後に、ワシは、キツネをふり落とした。','最後に、ワシはキツネをふり落とした',clip='e3d2',ch='決着',note=CG,src=CBC),
 L(K,'地面まで、あと少しの高さだった。','地面まで、あと少しの高さだった',clip='e3d2',note=CG,src=CBC),
 L(K,'ウサギは、ワシのもの。','ウサギは、ワシのもの',clip='alaska',note=EG,src=NG),
 L(Z,'じゃあ、キツネは…？','じゃあ、キツネは…？',clip='fox2',note=FX),
 L(K,'けがは、見当たらなかった。巣穴へ、走って帰った。','けがは見当たらなかった\n巣穴へ走って帰った',clip='cubs',note=KIT,src=NG+'・CBC'),
 L(Z,'よかった〜。','よかった〜',clip='cubs',note=KIT),
 # ワシの正体
 L(Z,'でもさ、ワシって、正々堂々と狩りをするんでしょ？','でもさ、ワシって\n正々堂々と狩りをするんでしょ？',clip='alaska',ch='ワシの正体',miss=True,note=EG),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='alaska',gap=0.1,reach=2,note=EG),
 L(K,'ハクトウワシは、横取りの名人。','ハクトウワシは、横取りの名人',clip='shake',cap='横取りの\n名人',pay=True,big=True,note=EG,src=AAB),
 L(K,'ほかの鳥を追い回して、えさを落とさせる。','ほかの鳥を追い回して\nえさを落とさせる',clip='alaska',note=EG,src=AAB),
 L(K,'ミサゴという鳥の足から、魚を直接うばうこともある。','ミサゴという鳥の足から\n魚を直接うばうこともある',clip='alaska',note=EG,src=AAB),
 L(Z,'ずるい！空の王じゃなくて、空のどろぼう！','ずるい！空の王じゃなくて\n空のどろぼう！',clip='shake',note=EG),
 L(K,'自分でも狩りは上手だ。でも、楽に取れるなら、取る。','自分でも狩りは上手\nでも、楽に取れるなら取る',clip='dive',note=DV,src=NGF),
 L(K,'こういう横取りは、ほかの動物にもある。ワシだけの技じゃない。','こういう横取りは、ほかの動物にもある\nワシだけの技じゃない',clip='fox1',note=FX,src=NG),
 L(K,'この横取りには、名前がある。労働寄生。','この横取りには名前がある\n「労働寄生」',clip='alaska',cap='労働寄生',note=EG,src=NG),
 L(Z,'ろうどう…きせい？','ろうどう…きせい？',clip='alaska',note=EG),
 L(K,'ほかの動物のえさで、楽をすること。海賊、と呼ぶこともある。','ほかの動物のえさで楽をすること\n「海賊」と呼ぶこともある',clip='shake',note=EG,src=NG),
 L(Z,'キツネも、やるの？','キツネも、やるの？',clip='fox2',note=FX),
 L(K,'キツネは、死んだ動物も食べる。むだにしない派だ。','キツネは、死んだ動物も食べる\nむだにしない派だ',clip='fox2',note=FX,src=ADW),
 # まとめ
 L(K,'まとめ。獲物を取ったのは、ワシ。','まとめ。獲物を取ったのは、ワシ',clip='alaska',ch='まとめ',cap='勝者\nワシ',note=EG),
 L(K,'でも、キツネも無事。8秒、あきらめなかった。','でもキツネも無事\n8秒、あきらめなかった',clip='cubs',note=KIT),
 L(Z,'ボク、キツネを応援する！ニンジンは、ぜったい、はなさない！','ボク、キツネを応援する！\nニンジンは絶対はなさない！',clip='fox1',note=FX),
 L(K,'ワシは、ニンジンは、いらないと思う。','ワシは、ニンジンは\nいらないと思う',clip='fox1',gap=0.6,note=FX),
 L(Z,'あなたは、どっちの味方？コメントで教えて！','あなたは、どっちの味方？\nコメントで教えて！',clip='alaska',note=EG),
 L(K,'次は、一撃必殺の生き物ランキング。1位は、たった1回で決まる。','次は、一撃必殺の生き物ランキング\n1位は、たった1回で決まる',clip='dive',note=DV),
]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        import hashlib; spk=13 if Ln['w']==K else 3; sp=1.06 if Ln['w']==K else 1.15
        f='/tmp/claude-0/egc_'+hashlib.md5(f"{Ln['say']}|{spk}|{sp}".encode()).hexdigest()+'.wav'
        if os.path.exists(f):
            with wave.open(f) as w: d=w.getnframes()/w.getframerate()
        else: d=eng.tts(Ln['say'],spk,f,sp)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/eg_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/egn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/eg_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/eg_times.json'))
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
    if Ln['clip'] in E3OFF:
        t3=min(x['t0'] for x in S if x['clip']==Ln['clip']); fr=CL[Ln['clip']].get(t-t3+E3OFF[Ln['clip']]).convert('RGBA')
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
        ENDBG=CL['cubs'].get(1.0).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/egn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('egn',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/claude-0/egn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/eg_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
