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
V='/home/claude/fusen/v/'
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
NAMES=['blowa','blowb','blowc','girl','party','sky','set']
CL={n:Clip(V+n+'.mp4') for n in NAMES}
import os
CL['e3d']=Clip(V+'e3d.mp4',once=True) if os.path.exists(V+'e3d.mp4') else CL['set']
CL['dark']=CL['set']
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
WK='研究：Merritt・Weinhaus 1978（Am. J. Phys.）'
WB='研究：Weinhaus・Barker 1978（Am. J. Phys.）'
UC='資料：UCSC 物理デモ「つないだ風船」'
SB='資料：Stony Brook大学 物理デモ'
CALC='単純化したゴムの式（Merritt・Weinhaus 1978）から計算'
B3='※3DCGのイメージ（大きさの変わり方は単純化した式で計算）'
BL='映像：風船をふくらませる親子'
GI='映像：風船で遊ぶ子ども'
PA='映像：誕生日パーティー'
S=[
 L(K,'大きい風船と、小さい風船。くだでつないで、コックを開けたら、どうなる？','大きい風船と小さい風船\n管でつないでコックを開けたら、どうなる？',clip='e3d',cap='どっちが\nしぼむ？',note=B3,e3=0),
 L(Z,'大きい方から、小さい方に流れて、同じ大きさになるでしょ。','大きい方から小さい方に流れて\n同じ大きさになるでしょ',clip='blowa',miss=True,note=BL),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='blowa',gap=0.1,reach=2,note=BL),
 L(K,'小さい方が、しぼむ。大きい方は、もっと大きくなる。','小さい方がしぼむ\n大きい方は、もっと大きくなる',clip='e3d',cap='小さい方が\nしぼむ',pay=True,note=B3,src=WB,e3=0.6),
 L(Z,'え、なんで？小さい方が、弱そうなのに。','え、なんで？小さい方が弱そうなのに',clip='e3d',note=B3,src=WB,e3=0.6),
 L(K,'パンパンに見える大きい方より、小さい方が、強く押してるんだ。','パンパンに見える大きい方より\n小さい方が強く押してるんだ',clip='e3d',note=B3,src=WB,e3=0.6),
 L(Z,'意味わかんない。ニンジンで説明して。','意味わかんない。ニンジンで説明して',clip='girl',note=GI),
 L(K,'ニンジンは、関係ない。','ニンジンは関係ない',clip='girl',note=GI),
 # 最初のひと吹き
 L(K,'風船をふくらませるとき、いちばんキツいのは、どこ？','風船をふくらませるとき\nいちばんキツいのは、どこ？',clip='blowa',ch='いちばんキツいのは？',note=BL),
 L(K,'3秒で予想。','3秒で予想',clip='blowa',note=BL),
 L(K,'さん、に、いち。','3、2、1',clip='blowa',fx='count',note=BL),
 L(Z,'最後！パンパンになる直前！','最後！パンパンになる直前！',clip='blowb',miss=True,note=BL),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='blowb',gap=0.1,reach=2,note=BL),
 L(K,'いちばんキツいのは、最初のひと吹き。','いちばんキツいのは、最初のひと吹き',clip='blowa',cap='最初の\nひと吹き',pay=True,note=BL,src=UC),
 L(Z,'たしかに！最初だけ、顔が真っ赤になる。','たしかに！最初だけ顔が真っ赤になる',clip='blowa',note=BL,src=UC),
 L(K,'ある大きさを越えると、急に楽になる。ふくらませたことがある人なら、知ってる感覚だ。','ある大きさを越えると、急に楽になる\nふくらませたことがある人なら、知ってる感覚',clip='blowb',note=BL,src=UC),
 L(Z,'ボク、最初で毎回あきらめてた。','ボク、最初で毎回あきらめてた',clip='blowc',note=BL),
 # グラフ
 L(K,'中の空気を押す力、圧力を、グラフにしてみよう。','中の空気を押す力＝圧力を\nグラフにしてみよう',clip='set',fx='graph',g='axes',ch='風船の中の圧力',src=CALC),
 L(K,'横が、風船の大きさ。縦が、中の圧力。','横が風船の大きさ、縦が中の圧力',clip='set',fx='graph',g='axes',src=CALC),
 L(K,'ふくらみ始めは、圧力が、ぐんぐん上がる。','ふくらみ始めは、圧力がぐんぐん上がる',clip='set',fx='graph',g='rise',src=CALC),
 L(Z,'このまま、ずっと上がるんでしょ。','このまま、ずっと上がるんでしょ',clip='set',fx='graph',g='rise2',miss=True,src=CALC),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='set',fx='graph',g='rise2',gap=0.1,reach=2,src=CALC),
 L(K,'元の大きさの、約1.4倍で、山のてっぺん。そこからは、下がっていく。','元の大きさの約1.4倍で山のてっぺん\nそこからは下がっていく',clip='set',fx='graph',g='peak',cap='約1.4倍で\nてっぺん',pay=True,src=CALC),
 L(Z,'え、大きくなるほど、楽になるの？','え、大きくなるほど楽になるの？',clip='set',fx='graph',g='full',src=CALC),
 L(K,'そう。小さい風船は、ゴムがまだ厚い。のびるほど、ゴムが薄くなって、押し返す力が、弱まる。','小さい風船は、ゴムがまだ厚い\nのびるほど薄くなって、押し返す力が弱まる',clip='blowb',note=BL,src=SB),
 L(K,'それに、大きな丸ほど、おなじ力で引っぱっても、中の圧力は小さくなる。','それに大きな丸ほど、同じ力で引っぱっても\n中の圧力は小さくなる',clip='blowc',note=BL,src='ラプラスの式（球の膜の圧力）'),
 L(Z,'風船って、ふくらむほど、気が弱くなるんだ。','風船って、ふくらむほど気が弱くなるんだ',clip='girl',note=GI),
 L(K,'いいたとえだ。','いいたとえだ',clip='girl',note=GI),
 L(K,'たとえば、のびていないときの直径が、10センチの風船なら、14センチくらいで、山のてっぺん。','のびていないとき直径10cmの風船なら\n14cmくらいで山のてっぺん（計算）',clip='set',fx='graph',g='peak',cap='10cm→\n14cm',src=CALC),
 L(Z,'ちょっとふくらんだところが、いちばんキツいんだ。','ちょっとふくらんだところが\nいちばんキツいんだ',clip='blowa',note=BL),
 # つなぐ
 L(K,'ここで、さっきの実験に、戻ろう。','ここで、さっきの実験に戻ろう',clip='e3d',ch='つなぐとどうなる？',note=B3,e3=0),
 L(K,'小さい赤い風船は、山を越えたばかり。まだ、圧力が高い。','小さい赤い風船は、山を越えたばかり\nまだ圧力が高い',clip='set',fx='graph',g='two',src=CALC),
 L(K,'大きい青い風船は、ずっと下り坂の先。圧力が、低い。','大きい青い風船は、下り坂のずっと先\n圧力が低い',clip='set',fx='graph',g='two',src=CALC),
 L(Z,'じゃあ、空気は…','じゃあ、空気は…',clip='set',fx='graph',g='two',src=CALC),
 L(K,'圧力の高い方から、低い方へ、流れる。','圧力の高い方から、低い方へ流れる',clip='set',fx='graph',g='two',cap='高い→低い',src=CALC),
 L(K,'コックを、開けるぞ。','コックを開けるぞ',clip='e3d',reach=1,note=B3,e3=0.75),
 L(K,'赤から青へ、空気が流れる。赤は、しぼむほど、圧力が上がって、ますます押し出す。','赤から青へ空気が流れる。赤はしぼむほど\n圧力が上がって、ますます押し出す',clip='e3d',note=B3,e3=0.75,flow=True),
 L(K,'最後は、元の大きさの、約1.1倍まで、しぼんで止まる。','最後は元の大きさの約1.1倍まで\nしぼんで止まる',clip='e3d',cap='ほぼ元の\n大きさ',pay=True,big=True,note=B3,src=CALC,e3=0.75,flow=True),
 L(Z,'小さい方が、自分から、空気をあげちゃうんだ。やさしい…','小さい方が、自分から空気をあげちゃうんだ\nやさしい…',clip='e3d',note=B3,e3=0.75),
 L(K,'やさしさじゃない。圧力だ。','やさしさじゃない。圧力だ',clip='e3d',note=B3,e3=0.75),
 # 例外
 L(Z,'じゃあ、どんな風船でも、小さい方が、必ず負ける？','じゃあ、どんな風船でも\n小さい方が必ず負ける？',clip='party',ch='必ず小さい方が負ける？',miss=True,note=PA),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='party',gap=0.1,reach=2,note=PA),
 L(K,'2つとも、まだ山を越えていない、小さいうちは、同じ大きさに、そろって止まる。','2つとも、まだ山を越えていない小さいうちは\n同じ大きさにそろって止まる',clip='set',fx='graph',g='low',cap='同じ大きさに\nそろう',pay=True,src=WB),
 L(Z,'え、そっちは、ふつうなんだ。','え、そっちは、ふつうなんだ',clip='set',fx='graph',g='low',src=WB),
 L(K,'上り坂どうしなら、大きい方が、圧力が高い。だから、そろう。','上り坂どうしなら、大きい方が圧力が高い\nだから、そろう',clip='set',fx='graph',g='low',src=CALC),
 L(K,'逆に、2つとも、ものすごく大きくふくらませると、ほかの結果になることもある。ゴムの性質が、変わってくるからだ。','逆に2つともすごく大きくふくらませると\nほかの結果になることもある（ゴムの性質が変わる）',clip='girl',note=GI,src='資料：英語版 Wikipedia「Two-balloon experiment」'),
 L(Z,'風船、気分屋すぎる。','風船、気分屋すぎる',clip='girl',note=GI),
 # クイズ
 L(K,'ここで、3問クイズ。全部当てたら、風船博士。','ここで3問クイズ\n全部当てたら風船博士',clip='party',ch='3問クイズ',note=PA),
 L(K,'第1問。ふくらませるとき、いちばんキツいのは？','第1問　ふくらませるとき\nいちばんキツいのは？',clip='blowa',note=BL),
 L(Z,'最初のひと吹き！','最初のひと吹き！',clip='blowa',note=BL),
 L(K,'正解。','正解',clip='blowa',cap='正解',pay=True,note=BL),
 L(K,'第2問。大小つないだら、しぼむのは？','第2問　大小つないだら、しぼむのは？',clip='e3d',note=B3,e3=0.75),
 L(Z,'小さい方！','小さい方！',clip='e3d',note=B3,e3=0.75),
 L(K,'正解。','正解',clip='e3d',cap='正解',pay=True,note=B3,e3=0.75),
 L(K,'第3問。2つとも、とても小さいときは？','第3問　2つとも、とても小さいときは？',clip='set',fx='graph',g='low'),
 L(Z,'えっと…やっぱり小さい方がしぼむ！','えっと…やっぱり小さい方がしぼむ！',clip='set',fx='graph',g='low',miss=True),
 L(K,'ざんねん。同じ大きさに、そろう。','ざんねん。同じ大きさに、そろう',clip='set',fx='graph',g='low',cap='そろう',src=WB),
 L(Z,'最後で、気をぬいた…','最後で気をぬいた…',clip='girl',note=GI),
 # まとめ
 L(K,'まとめ。風船は、最初のひと吹きが、いちばんキツい。','まとめ\n風船は、最初のひと吹きがいちばんキツい',clip='blowa',ch='まとめ',note=BL),
 L(K,'だから、大小つなぐと、小さい方がしぼむ。','だから、大小つなぐと\n小さい方がしぼむ',clip='e3d',note=B3,e3=0.75),
 L(Z,'次からボク、最初のひと吹きだけ、博士にやってもらう。','次からボク、最初のひと吹きだけ\n博士にやってもらう',clip='blowc',note=BL),
 L(K,'自分でやれ。','自分でやれ',clip='blowc',gap=0.6,note=BL),
 L(K,'あなたは、最初のひと吹きで、顔が赤くなる派？コメントで教えて。','あなたは、最初のひと吹きで\n顔が赤くなる派？コメントで教えて',clip='sky',note='映像：空にのぼる風船'),
 L(K,'次は、自分は賢いと思う人ほど…？という話。','次は「自分は賢いと思う人ほど…？」',clip='sky',note='映像：空にのぼる風船'),
 L(Z,'なんで、ボクを見るの！？','なんでボクを見るの！？',clip='sky',note='映像：空にのぼる風船'),
]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        import hashlib; spk=13 if Ln['w']==K else 3; sp=1.06 if Ln['w']==K else 1.15
        f='/tmp/claude-0/fmc_'+hashlib.md5(f"{Ln['say']}|{spk}|{sp}".encode()).hexdigest()+'.wav'
        if os.path.exists(f):
            with wave.open(f) as w: d=w.getnframes()/w.getframerate()
        else: d=eng.tts(Ln['say'],spk,f,sp)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/fm_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/fmn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/fm_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/fm_times.json'))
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

def Pf(l): return 1/l-1/l**7
GX0,GX1,GY0,GY1=430,1490,215,650
def gx(l): return GX0+(l-1)/2.2*(GX1-GX0)
def gy(p): return GY1-p/0.82*(GY1-GY0)
GB=None
def gbg():
    global GB
    if GB is None:
        g=np.zeros((H,W,3),np.uint8); yy=np.linspace(0,1,H)[:,None]; g[...,0]=(14+12*yy); g[...,1]=(18+14*yy); g[...,2]=(34+20*yy)
        GB=Image.fromarray(g)
    fr=GB.copy().convert('RGBA'); return fr
SIMJ=json.load(open('/home/claude/fusen/sim.json'))
def graph(fr,mode,lt,idx):
    P=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(P)
    d.line((GX0,GY1,GX1+30,GY1),fill='white',width=5); d.line((GX0,GY1,GX0,GY0-30),fill='white',width=5)
    d.polygon([(GX1+44,GY1),(GX1+22,GY1-12),(GX1+22,GY1+12)],fill='white'); d.polygon([(GX0,GY0-44),(GX0-12,GY0-22),(GX0+12,GY0-22)],fill='white')
    for l in (1,2,3):
        d.line((gx(l),GY1,gx(l),GY1+14),fill='white',width=4); d.text((gx(l),GY1+24),f'{l}倍',font=F(38),fill='white',anchor='mt')
    d.text(((GX0+GX1)/2,GY1+78),'風船の大きさ（のびていないときの何倍）',font=F(40),fill=(220,225,235),anchor='mt')
    d.text((GX0-28,GY0-10),'中の\n圧力',font=F(40),fill=(220,225,235),anchor='ra',align='right')
    first=(idx==0 or S[idx-1].get('fx')!='graph' or S[idx-1].get('g')!=mode)
    def curve(l0,l1,u,col=(255,255,255),wd=9):
        n=200; ls=np.linspace(l0,l0+(l1-l0)*max(0.001,u),n); pts=[(gx(l),gy(Pf(l))) for l in ls]
        d.line(pts,fill=col,width=wd,joint='curve'); return pts[-1]
    k=ease(lt/1.2) if first else 1
    if mode=='rise':
        e=curve(1,1.383,k,(255,120,110)); d.ellipse((e[0]-14,e[1]-14,e[0]+14,e[1]+14),fill=(255,230,120))
    elif mode=='rise2':
        e=curve(1,1.383,1,(255,120,110))
        for i in range(8):
            x0=e[0]+i*50; y0=e[1]-i*30
            if i/8<k: d.line((x0,y0,x0+28,y0-17),fill=(120,190,255),width=7)
        d.text((e[0]+380,e[1]-270),'？',font=F(80),fill=(120,190,255),anchor='mm')
    elif mode in ('peak','full','two','low'):
        uu=k if mode=='peak' else 1
        curve(1,1.383,min(1,uu*2.2),(255,120,110)); 
        if uu>0.45: curve(1.383,3.2,(uu-0.45)/0.55,(120,190,255))
        if mode=='peak' and uu>0.4:
            px,py=gx(1.383),gy(Pf(1.383)); d.ellipse((px-18,py-18,px+18,py+18),outline=(255,230,120),width=6)
            d.line((px,py+22,px,GY1),fill=(255,230,120),width=3)
            d.text((px+30,py-40),'てっぺん（約1.4倍）',font=F(44),fill=(255,230,120),anchor='lm')
            d.text((gx(1.12),gy(0.25)),'上り坂',font=F(40),fill=(255,150,140),anchor='mm'); d.text((gx(2.6),gy(0.47)),'下り坂',font=F(40),fill=(150,200,255),anchor='mm')
        if mode=='two':
            for l,col,lab in ((1.8,(255,80,80),'小（赤）'),(2.6,(80,150,255),'大（青）')):
                x,y=gx(l),gy(Pf(l)); d.line((GX0,y,x,y),fill=col,width=3)
                d.ellipse((x-22,y-22,x+22,y+22),fill=col,outline='white',width=4); d.text((x+30,y-36),lab,font=F(42),fill=col,anchor='lm',stroke_width=4,stroke_fill='black')
            d.text((GX0+14,gy(Pf(1.8))-8),'高い',font=F(34),fill=(255,120,120),anchor='lb'); d.text((GX0+14,gy(Pf(2.6))-8),'低い',font=F(34),fill=(120,170,255),anchor='lb')
        if mode=='low':
            u=ease((lt-0.3)/2.0) if first else 1
            m=1.19; l1=1.07+(m-1.07)*u; l2=1.31+(m-1.31)*u
            for l,col,dx in ((l1,(255,80,80),-1),(l2,(80,150,255),1)):
                x,y=gx(l),gy(Pf(l)); d.ellipse((x-20,y-20,x+20,y+20),fill=col,outline='white',width=4)
            d.text((gx(2.1),gy(0.25)),'小さいうちは、そろう',font=F(42),fill=(255,230,200),anchor='mm',stroke_width=4,stroke_fill='black')
    fr.alpha_composite(P)
def flow(fr,t,idx):
    j=idx
    while j>0 and S[j-1]['clip']=='e3d': j-=1
    f=(t-S[j]['t0'])*S[idx].get('e3',0.75)*30
    if f<34 or f>110: return
    a=min(1,(f-34)/8)*min(1,(110-f)/10)
    P=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(P)
    for i in range(4):
        x=FX0+((f*6+i*40)%160)+i*0; y=FY
        d.polygon([(x+44,y),(x+10,y-22),(x+10,y+22)],fill=(255,255,255,int(220*a)))
    fr.alpha_composite(P.filter(ImageFilter.GaussianBlur(2))); fr.alpha_composite(P)
FX0,FY=860,470
CH=[]
def frame(t,body,tot):
    if t>=body: return endscreen(t-body,body)
    Ln,idx=cur(t); lt=t-Ln['t0']; fx=Ln.get('fx')
    if Ln['clip']=='e3d':
        j=idx
        while j>0 and S[j-1]['clip']=='e3d': j-=1
        sp=Ln.get('e3',0.75); fr=(CL['e3d'].get(0.3) if sp==0 else CL['e3d'].get((t-S[j]['t0'])*sp)).convert('RGBA')
    elif fx=='graph':
        fr=gbg()
    else: fr=CL[Ln['clip']].get(t).convert('RGBA')
    # 切り替わりの短い白み（場面が変わったとき）
    prev=S[idx-1]['clip'] if idx>0 else None
    if prev and prev!=Ln['clip'] and lt<0.18: fr.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(90*(1-lt/0.18)))))
    fr.alpha_composite(grad()); d=ImageDraw.Draw(fr)
    if fx=='count':
        n=3-min(2,int(lt/max(0.4,(Ln['t1']-Ln['t0'])/3))); fr.alpha_composite(Image.new('RGBA',(W,H),(10,10,18,120))); d=ImageDraw.Draw(fr)
        k2=(lt%max(0.4,(Ln['t1']-Ln['t0'])/3))/max(0.4,(Ln['t1']-Ln['t0'])/3); txt(d,(W//2,430),str(n),int(300*(1.25-0.25*ease(k2*3))),fill=RED,st=16)
    if fx=='graph': graph(fr,Ln['g'],lt,idx); d=ImageDraw.Draw(fr)
    if Ln.get('flow') and Ln['clip']=='e3d': flow(fr,t,idx); d=ImageDraw.Draw(fr)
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
            cy0=430
            if fx=='graph': base=int(base*0.6); cy0=150 if len(ls)==1 else 175
            elif Ln['clip']=='e3d': base=int(base*0.8); cy0=200
            sz=int(base*min(1.12,s)); txt(d,(W//2+(380 if fx=='graph' else 0),int(cy0+(j-(len(ls)-1)/2)*(base*1.15))),ln,sz,fill=RED if j==len(ls)-1 else 'white',st=14)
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
    nt=Ln.get('note','' if fx=='graph' else '映像：Adobe Stock'); nt=('映像：Adobe Stock（'+nt[3:]+'）') if nt.startswith('映像：') and 'Adobe' not in nt else nt
    d.text((28,58),nt,font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    if fx=='graph' or Ln['clip']=='e3d': d.text((28,58 if not nt else 88),'※実データをもとにした、単純化した空想のシミュレーションです',font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=CL['party'].get(1.0).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/fmn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('fmn',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/claude-0/fmn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/fm_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
