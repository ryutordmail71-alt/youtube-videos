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
V='/home/claude/hippo/'
class Clip:
    def __init__(s,path,fy=0.5): s.cap=cv2.VideoCapture(path); s.fps=s.cap.get(cv2.CAP_PROP_FPS) or 30; s.n=int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)); s.last=-1; s.img=None; s.fy=fy
    def get(s,t):
        n=max(2,s.n-2); i=int(t*s.fps)%(2*n); i=i if i<n else 2*n-i   # 行って戻る（ループの切れ目を出さない）
        if i!=s.last:
            if i!=s.last+1: s.cap.set(cv2.CAP_PROP_POS_FRAMES,i)
            ok,fr=s.cap.read()
            if ok: s.img=fr
            s.last=i
        fr=s.img; hh,ww=fr.shape[:2]; sc=max(W/ww,H/hh); nw,nh=int(ww*sc+0.5),int(hh*sc+0.5); r=cv2.resize(fr,(nw,nh))
        x=(nw-W)//2; y=int((nh-H)*s.fy); r=r[y:y+H,x:x+W]
        return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB))
NAMES=['river','pyg1','pyg2','pyg3','pyg4','under','savanna','orca']
CL={n:Clip(V+n+'.mov') for n in NAMES}
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
SDZ='資料：サンディエゴ動物園・ブリタニカ'
PYG='映像：コビトカバ（イメージ）'
S=[
 L(K,'カバは、泳げない。','カバは、泳げない',clip='river',cap='カバは\n泳げない',src=SDZ),
 L(Z,'え、あんなに水にいるのに？','え、あんなに水にいるのに？',clip='river',src=SDZ),
 L(K,'浮くこともできない。体が重くて、沈んじゃう。','浮くこともできない\n体が重くて沈んじゃう',clip='river',src=SDZ),
 L(K,'じゃあ水の中で、どうしてると思う？3秒で予想して。','じゃあ水の中でどうしてると思う？\n3秒で予想して',clip='river',src=SDZ),
 L(K,'さん、に、いち。','3、2、1',clip='river',fx='count',src=SDZ),
 L(Z,'わかった。溺れちゃう。','わかった。溺れちゃう',clip='under',note='映像：川の底（イメージ）',miss=True,src=SDZ),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='under',note='映像：川の底（イメージ）',gap=0.1,reach=2,src=SDZ),
 L(K,'水の底を、歩いてる。','水の底を、歩いてる',clip='under',note='映像：川の底（イメージ）',cap='水の底を\n歩く',pay=True,src=SDZ),
 L(Z,'歩いてるの！？','歩いてるの！？',clip='under',note='映像：川の底（イメージ）',src=SDZ),
 L(K,'川の底をけって、つま先でちょんちょん。ゆっくり走るみたいに進む。','川の底をけって、つま先でちょんちょん\nゆっくり走るみたいに進む',clip='under',note='映像：川の底（イメージ）',src=SDZ),
 # 息
 L(Z,'でも、息はどうするの？','でも、息はどうするの？',clip='river',ch='息は何分もつ？',src=SDZ),
 L(K,'鼻と耳を、ぴったり閉じる。','鼻と耳を、ぴったり閉じる',clip='river',src=SDZ),
 L(Z,'で、何分もつの？30秒くらい？','で、何分もつの？\n30秒くらい？',clip='river',miss=True,src=SDZ),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='river',gap=0.1,reach=2,src=SDZ),
 L(K,'大人は、5分くらい。','大人は、5分くらい',clip='river',cap='5分',pay=True,src=SDZ),
 L(Z,'ボク、5秒でギブ。','ボク、5秒でギブ',clip='river',src=SDZ),
 L(K,'生まれたばかりの赤ちゃんは、約40秒。','生まれたばかりの赤ちゃんは\n約40秒',clip='pyg1',src=SDZ,note=PYG),
 L(K,'しかも、寝たままでも、息ができる。','しかも、寝たままでも息ができる',clip='pyg1',src=SDZ,note=PYG),
 L(Z,'寝たまま！？','寝たまま！？',clip='pyg1',src=SDZ,note=PYG),
 L(K,'体が勝手に浮いて、息をして、また沈む。目は覚まさない。','体が勝手に浮いて、息をして、また沈む\n目は覚まさない',clip='river',cap='寝たまま\n息つぎ',pay=True,src=SDZ),
 L(Z,'いいなあ。ボクも寝ながら、ニンジン食べたい。','いいなあ。ボクも寝ながら\nニンジン食べたい',clip='river',src=SDZ),
 # 重さ
 L(K,'なんで沈むか。とにかく重くて、体がつまっている。','なんで沈むか\nとにかく重くて、体がつまっている',clip='river',ch='どれだけ重い？',src=SDZ),
 L(K,'オスは、最大4500キロ。','オスは、最大4500kg',clip='river',fx='bars',bars=('体重（最大）',[('カバのオス',4500,'4500kg'),('コビトカバ',270,'270kg'),('人',70,'70kg（目安）')]),cap=None,src='資料：サンディエゴ動物園'),
 L(Z,'ニンジン何本分？','ニンジン何本分？',clip='river',src='資料：サンディエゴ動物園'),
 L(K,'数えなくていい。','数えなくていい',clip='river',src='資料：サンディエゴ動物園'),
 # 皮ふ
 L(Z,'じゃあ、ずっと陸にいればいいじゃん。','じゃあ、ずっと陸にいればいいじゃん',clip='pyg2',ch='なぜ水から出られない？',src='研究：Luck・Wright 1964',note=PYG),
 L(K,'それが、できない。','それが、できない',clip='pyg2',src='研究：Luck・Wright 1964',note=PYG),
 L(K,'カバの皮ふは、比べられた、ほかのどの動物より、水が逃げやすい。','カバの皮ふは、比べられたほかの\nどの動物より水が逃げやすい',clip='pyg2',cap='水が逃げる\n皮ふ',pay=True,src='研究：Luck・Wright 1964',note=PYG),
 L(Z,'え、カバの皮ふって、分厚そうなのに。','え、カバの皮ふって\n分厚そうなのに',clip='pyg2',miss=True,src='資料：ブリタニカ',note=PYG),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='pyg2',gap=0.1,reach=2,src='資料：ブリタニカ',note=PYG),
 L(K,'厚さは5センチもある。でも、いちばん外の層が、うすい。','厚さは5cmもある\nでも、いちばん外の層がうすい',clip='river',cap='厚さ5cm\n外はうすい',pay=True,src='資料：ブリタニカ／研究：Luck・Wright 1964'),
 L(K,'だから乾くと、すぐ脱水になる。しかも、汗をかけない。','だから乾くと、すぐ脱水になる\nしかも、汗をかけない',clip='river',src='資料：ブリタニカ'),
 L(Z,'じゃあ暑いとき、どうするの？','じゃあ暑いとき、どうするの？',clip='river',src='資料：ブリタニカ'),
 L(K,'水に入る。昼間は、ほとんどずっと水の中だ。','水に入る\n昼間は、ほとんどずっと水の中',clip='river',src=SDZ),
 # 赤い汗
 L(Z,'でも、日焼けとかしないの？','でも、日焼けとかしないの？',clip='pyg4',ch='赤い汗の正体は？',src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 L(K,'そこで、赤い汗の出番だ。','そこで、赤い汗の出番',clip='pyg4',reach=1,src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 L(K,'出てくるときは透明。数分で、赤くなる。','出てくるときは透明\n数分で赤くなる',clip='pyg4',cap='数分で\n赤くなる',pay=True,src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 L(Z,'血！？こわ！','血！？こわ！',clip='pyg4',src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 L(K,'血じゃない。日焼け止めのように働いて、ばい菌もおさえる。','血じゃない。日焼け止めのように働いて\nばい菌もおさえる',clip='pyg4',src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 L(K,'これを調べたのは、日本の、けいおう大学と、上野動物園のチーム。','調べたのは、日本の慶應大学と\n上野動物園のチーム',clip='pyg2',cap='日本のチームが\n調べた',pay=True,src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 L(Z,'日本、やるじゃん。','日本、やるじゃん',clip='pyg2',src='研究：Saikawa ほか 2004（Nature）',note=PYG),
 # 夜
 L(K,'じゃあ、ごはんは？','じゃあ、ごはんは？',clip='savanna',ch='夜は何をしてる？',src=SDZ),
 L(K,'夜になると陸に上がって、草を食べに行く。','夜になると陸に上がって\n草を食べに行く',clip='savanna',src=SDZ),
 L(K,'一晩で、約40キロの草。歩くのは、最大10キロ。','一晩で約40kgの草\n歩くのは最大10km',clip='pyg3',cap='一晩で\n40kg',pay=True,src=SDZ,note=PYG),
 L(Z,'夜中に、ジョギングしてる。','夜中に、ジョギングしてる',clip='pyg3',src=SDZ,note=PYG),
 L(K,'走ると、時速20から30キロくらい。','走ると、時速20〜30kmくらい',clip='river',src=SDZ),
 L(Z,'ボクのほうが、速いけどね。','ボクのほうが、速いけどね',clip='river',src=SDZ),
 L(K,'それは、馬だからな。','それは、馬だからな',clip='river',src=SDZ),
 L(K,'しかも2024年の研究で、いちばん速いとき、一瞬だけ4本の足が全部浮く、とわかった。','2024年の研究で、いちばん速いとき\n一瞬だけ4本の足が全部浮くとわかった',clip='river',cap='4本足が\n全部浮く',pay=True,src='研究：Hutchinson・Pringle 2024（PeerJ）・32頭'),
 L(Z,'カバが、飛んでる！','カバが、飛んでる！',clip='river',src='研究：Hutchinson・Pringle 2024（PeerJ）・32頭'),
 # コビトカバ
 L(Z,'ねえ、さっきから映ってる、小さいカバは？','ねえ、さっきから映ってる\n小さいカバは？',clip='pyg2',ch='コビトカバって？',src='資料：サンディエゴ動物園・ブリタニカ'),
 L(K,'あれは、コビトカバ。カバとは、別の種類だ。','あれはコビトカバ\nカバとは別の種類',clip='pyg2',src='資料：サンディエゴ動物園・ブリタニカ'),
 L(K,'体重は、160から270キロ。ブタくらいの大きさだ。','体重は160〜270kg\nブタくらいの大きさ',clip='pyg3',cap='ブタ\nくらい',pay=True,src='資料：サンディエゴ動物園・ブリタニカ'),
 L(Z,'ブタくらいのカバ…かわいい。','ブタくらいのカバ…かわいい',clip='pyg3',src='資料：サンディエゴ動物園・ブリタニカ'),
 L(K,'でも野生では、2500頭より少ないかもしれない。','でも野生では\n2500頭より少ないかもしれない',clip='pyg1',src='資料：サンディエゴ動物園'),
 L(Z,'え、そんなに少ないの？','え、そんなに少ないの？',clip='pyg1',src='資料：サンディエゴ動物園'),
 L(K,'森にすむから、水の中にいる時間は、カバより短い。','森にすむから、水の中にいる時間は\nカバより短い',clip='pyg4',src='資料：サンディエゴ動物園'),
 L(K,'でも皮ふがうすくて、やっぱり乾きに弱い。','でも皮ふがうすくて\nやっぱり乾きに弱い',clip='pyg4',src='資料：サンディエゴ動物園'),
 L(Z,'カバ一家、みんな乾燥肌なんだ。','カバ一家、みんな乾燥肌なんだ',clip='pyg4',src='資料：サンディエゴ動物園'),
 L(K,'そういうこと。','そういうこと',clip='pyg4',src='資料：サンディエゴ動物園'),
 # 親せき
 L(K,'最後。カバにいちばん近い親せき、だれだと思う？','最後。カバにいちばん近い親せき\nだれだと思う？',clip='river',ch='カバの親せきは？'),
 L(Z,'ブタ？ゾウ？','ブタ？ゾウ？',clip='river',miss=True),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='river',gap=0.1,reach=2),
 L(K,'クジラと、イルカ。','クジラと、イルカ',clip='orca',cap='クジラと\nイルカ',pay=True,big=True,src='研究：Nikaido ほか 1999・Boisserie ほか 2005（PNAS）'),
 L(Z,'泳げない子の親せきが、泳ぎの天才…','泳げない子の親せきが\n泳ぎの天才…',clip='orca',src='研究：Nikaido ほか 1999・Boisserie ほか 2005（PNAS）'),
 L(K,'DNAの研究で、そうわかってきた。','DNAの研究で、そうわかってきた',clip='orca',src='研究：Nikaido ほか 1999・Boisserie ほか 2005（PNAS）'),
 # まとめ
 L(K,'まとめ。カバは泳げない。水の底を、歩いている。','カバは泳げない\n水の底を歩いている',clip='under',note='映像：川の底（イメージ）',ch='まとめ',cap='泳がずに\n歩く'),
 L(K,'でも皮ふが乾きやすいから、水からは出られない。','でも皮ふが乾きやすいから\n水からは出られない',clip='river'),
 L(Z,'じゃあボクも今日から、水の中で寝る。','じゃあボクも今日から\n水の中で寝る',clip='river'),
 L(K,'やめとけ。','やめとけ',clip='river',gap=0.6),
 L(K,'次は、動物クイズ30問。全部当てたら、動物博士だ。','次は動物クイズ30問\n全部当てたら、動物博士',clip='savanna'),
]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        f=f'/tmp/claude-0/hm_{i}.wav'; d=eng.tts(Ln['say'],13 if Ln['w']==K else 3,f,1.06 if Ln['w']==K else 1.15)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/hm_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/hmn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/hm_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/hm_times.json'))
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
    fr=CL[Ln['clip']].get(t).convert('RGBA')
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
    d.text((28,58),Ln.get('note','映像：Adobe Stock'),font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=CL['river'].get(1.0).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/hmn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('hmn',tot,'/home/claude/bgm/Investigations.mp3','/tmp/claude-0/hmn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/hm_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
