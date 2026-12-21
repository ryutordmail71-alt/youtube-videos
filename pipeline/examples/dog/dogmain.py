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
V='/home/claude/stockv/'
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
NAMES=['brown','collie','corgi','dog','jack','lab','pug','puppy','sofa','wolf']
CL={n:Clip(V+n+'.mov') for n in NAMES}
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k): d=dict(w=w,say=say,sub=sub or say,**k); return d
SRC0='研究：Kujala ほか 2020（Scientific Reports）'
S=[
 L(K,'犬は、あなたの顔を見て、何秒で気持ちがわかる？','犬は、あなたの顔を見て\n何秒で気持ちがわかる？',clip='collie',cap='何秒で\nわかる？'),
 L(Z,'うーん、10秒くらい？','うーん、10秒くらい？',clip='collie',miss=True),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='collie',gap=0.1,reach=2),
 L(K,'答えは、れいてんに秒も、かからない。','答えは、0.2秒もかからない',clip='lab',cap='0.2秒\nもかからない',pay=True,src=SRC0),
 L(Z,'はやっ！ボクがニンジンを見つけるより速い！','速っ！ボクがニンジンを\n見つけるより速い！',clip='lab',src=SRC0),
 L(K,'脳の反応だけどね。今日は、その中身を全部見せる。','脳の反応だけどね\n今日はその中身を全部見せる',clip='lab',src=SRC0),
 # 脳波
 L(K,'フィンランドの研究。犬8頭に、脳波の機械をつけた。','フィンランドの研究\n犬8頭に脳波の機械をつけた',clip='brown',cap='犬8頭\n脳波',src=SRC0,ch='脳の反応は何秒？'),
 L(Z,'痛くないの？','痛くないの？',clip='brown',src=SRC0),
 L(K,'手術なし。じっとする練習をした犬たちだ。','手術なし\nじっとする練習をした犬たち',clip='brown',src=SRC0),
 L(K,'画面に、人の顔の写真を出す。笑った顔、怒った顔、ふつうの顔。','人の顔の写真を見せる\n笑顔・怒った顔・ふつうの顔',clip='brown',fx='faces',src=SRC0),
 L(Z,'で、何秒で違いが出たの？','で、何秒で違いが出たの？',clip='brown',fx='faces',reach=1,src=SRC0),
 L(K,'れいてんいちさん秒から、れいてんいちなな秒。','0.13秒〜0.17秒',clip='collie',cap='0.13〜0.17秒',pay=True,src=SRC0),
 L(Z,'ボクが「え？」って言うより速い。','ボクが「え？」って\n言うより速い',clip='collie',src=SRC0),
 L(K,'しかも、知らない人の顔の写真で、だ。','しかも、知らない人の\n顔の写真で',clip='collie',src=SRC0),
 L(Z,'じゃあ、飼い主の顔なら、もっと速い？','じゃあ飼い主の顔なら\nもっと速い？',clip='sofa',src=SRC0),
 L(K,'それは、まだ測られていない。','それは、まだ測られていない',clip='sofa',src=SRC0),
 L(Z,'なーんだ。','なーんだ',clip='sofa',src=SRC0),
 # 顔の半分
 L(K,'じゃあ、顔のどこを見ているのか。','じゃあ、顔のどこを見ているのか',clip='puppy',ch='顔の半分でわかる？',src='研究：Müller ほか 2015（Current Biology）'),
 L(K,'オーストリアの研究。顔写真の、上半分か下半分だけを見せた。','オーストリアの研究\n顔写真の上半分か下半分だけ',clip='puppy',fx='half',src='研究：Müller ほか 2015（Current Biology）'),
 L(Z,'目だけ？口だけ？それは無理でしょ。','目だけ？口だけ？\nそれは無理でしょ',clip='puppy',fx='half',miss=True,src='研究：Müller ほか 2015（Current Biology）'),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='puppy',fx='half',gap=0.1,reach=2,src='研究：Müller ほか 2015（Current Biology）'),
 L(K,'合格した11頭は、初めて見る顔でも、笑顔と怒った顔を当てた。','合格した11頭は、初めての顔でも\n笑顔と怒った顔を当てた',clip='dog',cap='初めての顔でも\n当てた',pay=True,src='研究：Müller ほか 2015（Current Biology）'),
 L(Z,'目だけで！？','目だけで！？',clip='dog',src='研究：Müller ほか 2015（Current Biology）'),
 L(K,'しかも、練習とは反対の半分を見せても、当てた。','練習とは反対の半分を見せても\n当てた',clip='dog',src='研究：Müller ほか 2015（Current Biology）'),
 L(Z,'上で覚えて、下でもわかる。天才じゃん。','上で覚えて、下でもわかる\n天才じゃん',clip='dog',src='研究：Müller ほか 2015（Current Biology）'),
 L(K,'もう1つ。笑顔を選ぶ練習のほうが、早く覚えた。','もう1つ\n笑顔を選ぶ練習のほうが早く覚えた',clip='puppy',src='研究：Müller ほか 2015（Current Biology）'),
 L(Z,'怒った顔は、選びたくないんだ。','怒った顔は\n選びたくないんだ',clip='pug',src='研究：Müller ほか 2015（Current Biology）'),
 L(K,'研究者も、怒った顔は犬にとって嫌なもの、と見ている。','研究者も、怒った顔は\n犬にとって嫌なものと見ている',clip='pug',src='研究：Müller ほか 2015（Current Biology）'),
 # 声と顔
 L(K,'次は、声と顔。','次は、声と顔',clip='jack',ch='声と顔を合わせる？',src='研究：Albuquerque ほか 2016（Biology Letters）'),
 L(K,'うれしい声か、怒った声を聞かせて、顔を2つ並べる。','うれしい声か怒った声を聞かせて\n顔を2つ並べる',clip='jack',fx='pair',src='研究：Albuquerque ほか 2016（Biology Letters）'),
 L(Z,'合っているほうを見る、ってこと？','合っているほうを見る\nってこと？',clip='jack',fx='pair',reach=1,src='研究：Albuquerque ほか 2016（Biology Letters）'),
 L(K,'17頭で調べたら、声に合う顔のほうを、長く見た。','17頭で調べたら\n声に合う顔のほうを長く見た',clip='jack',cap='声に合う顔を\n長く見た',pay=True,src='研究：Albuquerque ほか 2016（Biology Letters）'),
 L(K,'人の顔でも、犬の顔でも、だ。','人の顔でも、犬の顔でも',clip='corgi',src='研究：Albuquerque ほか 2016（Biology Letters）'),
 L(Z,'耳と目を、セットで使ってるんだ。','耳と目を\nセットで使ってるんだ',clip='corgi',src='研究：Albuquerque ほか 2016（Biology Letters）'),
 # 心臓
 L(K,'体も反応する。イタリアの研究で、21頭。','体も反応する\nイタリアの研究で21頭',clip='pug',ch='体はどう反応する？',src='研究：Siniscalchi ほか 2018（Learning & Behavior）'),
 L(K,'ごはん中に、横から人の顔の写真を出した。','ごはん中に\n横から人の顔の写真を出した',clip='pug',src='研究：Siniscalchi ほか 2018（Learning & Behavior）'),
 L(Z,'ごはん中は、やめてあげて。','ごはん中は\nやめてあげて',clip='pug',src='研究：Siniscalchi ほか 2018（Learning & Behavior）'),
 L(K,'怒った顔、こわがる顔、笑った顔で、心臓がドキドキした。','怒った顔・こわがる顔・笑った顔で\n心臓がドキドキした',clip='brown',cap='心臓が\nドキドキ',pay=True,src='研究：Siniscalchi ほか 2018（Learning & Behavior）'),
 L(K,'怒った顔のあとは、ごはんに戻るのが、いちばん遅かった。','怒った顔のあとは\nごはんに戻るのがいちばん遅かった',clip='brown',src='研究：Siniscalchi ほか 2018（Learning & Behavior）'),
 L(Z,'わかる。怒られたら、ニンジンも喉を通らない。','わかる。怒られたら\nニンジンも喉を通らない',clip='brown',src='研究：Siniscalchi ほか 2018（Learning & Behavior）'),
 # 泣いている人
 L(K,'じゃあ、泣いている人には？','じゃあ、泣いている人には？',clip='sofa',ch='泣いている人には？',src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(K,'飼い主か、知らない人が、泣くふりをした。','飼い主か知らない人が\n泣くふりをした',clip='sofa',src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(Z,'ボクなら、そっと逃げる。','ボクなら、そっと逃げる',clip='sofa',miss=True,src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(K,'と思うじゃん？','…と思うじゃん？',clip='sofa',gap=0.1,reach=2,src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(K,'18頭のうち、15頭が、泣いている人に近づいた。','18頭のうち15頭が\n泣いている人に近づいた',clip='corgi',cap='18頭中\n15頭',pay=True,src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(K,'鼻歌のときは6頭。ふつうに話すときは、0頭。','鼻歌のときは6頭\nふつうに話すときは0頭',clip='corgi',fx='bars',src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(Z,'知らない人でも？','知らない人でも？',clip='corgi',src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(K,'知らない人が泣くと、その人のところへ行った。','知らない人が泣くと\nその人のところへ行った',clip='corgi',src='研究：Custance・Mayer 2012（Animal Cognition）'),
 L(K,'やさしさなのか、うつっただけなのかは、まだわかっていない。','やさしさなのか、うつっただけなのかは\nまだわかっていない',clip='corgi',src='研究：Custance・Mayer 2012（Animal Cognition）'),
 # 犬の顔
 L(Z,'ねえ、犬のほうにも、表情あるよね？','ねえ、犬のほうにも\n表情あるよね？',clip='brown',ch='犬の顔は変わった？',src='研究：Kaminski ほか 2017（Scientific Reports）'),
 L(K,'ある。人が見ていると、犬は表情が増える。','ある。人が見ていると\n犬は表情が増える',clip='brown',src='研究：Kaminski ほか 2017（Scientific Reports）・24頭'),
 L(K,'いちばん目立ったのが、眉の内側を上げる顔。','いちばん目立ったのが\n眉の内側を上げる顔',clip='brown',cap='眉を\n上げる',pay=True,src='研究：Kaminski ほか 2017（Scientific Reports）・24頭'),
 L(Z,'あの、うるうるの目！','あの、うるうるの目！',clip='brown',src='研究：Kaminski ほか 2017（Scientific Reports）・24頭'),
 L(K,'その筋肉、オオカミにはない。','その筋肉、オオカミにはない',clip='wolf',reach=2,src='研究：Kaminski ほか 2019（PNAS）'),
 L(K,'調べた犬6頭には全部あって、オオカミ4頭にはなかった。','調べた犬6頭には全部あって\nオオカミ4頭にはなかった',clip='wolf',cap='オオカミには\nない',pay=True,big=True,src='研究：Kaminski ほか 2019（PNAS）'),
 L(Z,'人に見せるために、顔が変わったってこと？','人に見せるために\n顔が変わったってこと？',clip='collie',src='研究：Kaminski ほか 2019（PNAS）'),
 L(K,'研究者は、人と暮らした約3万3千年で変わった、と考えている。','研究者は、人と暮らした\n約3万3千年で変わったと考えている',clip='collie',src='研究：Kaminski ほか 2019（PNAS）'),
 # 見つめ合う
 L(K,'最後。見つめ合うと、どうなるか。','最後。見つめ合うと\nどうなるか',clip='corgi',ch='見つめ合うと？',src='研究：Nagasawa ほか 2015（Science）'),
 L(K,'日本の研究。よく見つめてくる犬の飼い主は、オキシトシンというホルモンが増えた。','よく見つめてくる犬の飼い主は\nオキシトシンというホルモンが増えた',clip='jack',cap='見つめ合うと\nホルモンが増える',pay=True,src='研究：Nagasawa ほか 2015（Science）'),
 L(K,'犬のほうも増えた。オオカミでは、起きなかった。','犬のほうも増えた\nオオカミでは起きなかった',clip='jack',src='研究：Nagasawa ほか 2015（Science）'),
 L(Z,'見つめるだけで、仲良しになるんだ。','見つめるだけで\n仲良しになるんだ',clip='sofa',src='研究：Nagasawa ほか 2015（Science）'),
 # まとめ
 L(K,'まとめ。犬の脳は、れいてんに秒もしないうちに、顔の違いに反応する。','犬の脳は0.2秒もしないうちに\n顔の違いに反応する',clip='lab',cap='0.2秒',ch='まとめ',src=SRC0),
 L(K,'顔の半分でも、笑顔と怒った顔がわかる。','顔の半分でも\n笑顔と怒った顔がわかる',clip='puppy'),
 L(Z,'じゃあ、今のボクの顔も…','じゃあ、今のボクの顔も…',clip='collie'),
 L(K,'もう、バレてる。','もう、バレてる',clip='collie'),
 L(Z,'…ニンジンほしい顔、してた？','…ニンジンほしい顔\nしてた？',clip='collie'),
 L(K,'してた。','してた',clip='collie',gap=0.6),
 L(K,'次は、カバ。じつは泳げない？ 水の中で何をしているのか。','次はカバ\n泳げないって本当？',clip='lab'),
]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        f=f'/tmp/claude-0/dm_{i}.wav'; d=eng.tts(Ln['say'],13 if Ln['w']==K else 3,f,1.12 if Ln['w']==K else 1.18)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/dm_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/dmn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/dm_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/dm_times.json'))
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
            txt(d,(W//2,140),'人に近づいた犬（18頭のうち）',52,st=8)
            for i,(lab,v) in enumerate((('泣くふり',15),('鼻歌',6),('ふつうに話す',0))):
                u=ease((lt-i*0.35)/0.6); y=290+i*140; d.text((560,y+40),lab,font=F(46),fill='white',anchor='rm',stroke_width=6,stroke_fill='black')
                bw=int(900*v/18*u); d.rounded_rectangle((600,y+8,600+max(bw,6),y+72),12,fill=RED if i==0 else (200,200,210))
                d.text((620+bw,y+40),f'{v}頭',font=F(46),fill='white',anchor='lm',stroke_width=6,stroke_fill='black')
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
    d.text((28,58),'映像：Adobe Stock',font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=CL['lab'].get(1.0).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/dmn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('dmn',tot,'/home/claude/bgm/Investigations.mp3','/tmp/claude-0/dmn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/dm_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
