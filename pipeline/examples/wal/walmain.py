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
sys.path.insert(0,'/home/claude/wal')
import lib_clip as LC
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
def C(n,st=0,cx=.5,cy=.5,z=1.0,sp=1.0): return (n,st,cx,cy,z,sp)
SC='研究：Kaharudin ほか 2026（Science）'
AU='資料：Animal Diversity Web'
ADB='資料：Science News・ANU（2026）'
KH='資料：国立科学博物館・東京大学（2019）'
PH='写真：iNaturalist'
IM='映像：Adobe Stock（島・海の映像はイメージ）'
WAL=lambda st=0,**k: C('wal1',st,**k)
S=[
 # つかみ
 L(K,'人類が、はじめて舟で海をこえて運んだ動物。なんだと思う？','人類が初めて舟で\n海をこえて運んだ動物は？',clip=C('papua',0),cap='初めて舟で\n運んだ動物は？',src=SC,note=IM),
 L(Z,'え、イヌでしょ！いつもいっしょだし。','え、イヌでしょ！\nいつも一緒だし',clip=C('sea2',0),miss=True,src=SC),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=C('sea2',3.0,z=1.2),gap=0.1,reach=2,src=SC),
 L(K,'わかっている中で、いちばん古いのは、ワラビー。','わかっている中で一番古いのは\nワラビー',clip=WAL(0.5),pay=True,cap='ワラビー',capx=1400,src=SC),
 L(Z,'カンガルーの、ちっちゃい版！？かわいすぎる！','カンガルーの小さい版！？\nかわいすぎる！',clip=WAL(3.5,cx=.38,cy=.45,z=1.5),src=SC),
 L(K,'しかも、よんまんにせんねんまえ。','しかも、4万2000年前',clip=C('@agile_4',cy=.35),pay=True,cap='4万2000年前',capx=1330,src=SC,note=PH),
 L(Z,'よんまん…ニンジン何本ぶん昔？','4万…\nニンジン何本分昔？',clip=C('@agile_4',cx=.4,cy=.3,z=1.6),src=SC,note=PH),
 L(K,'数えなくていい。','数えなくていい',clip=C('quokka',0.5),src=SC,note='映像：Adobe Stock（ワラビーの仲間・クオッカ）'),
 L(K,'今日は、この謎の船旅を追う。最後に、いちばん意外な理由がくる。','今日は、この謎の船旅を追う\n最後に、一番意外な理由が来る',clip=C('sea1',0)),
 # 場所
 L(K,'場所は、インドネシアの東。フォルダタ島。','場所はインドネシアの東\nフォルダタ島',clip=C('raja',0),fx='map',pts=[('フォルダタ島（タニンバル諸島）',131.8,-7.0,'ここ')],ch='どこで見つかった？',src=ADB,note=IM),
 L(K,'にせんにじゅうにねん、岩かげの下を、ほった。','2022年、岩かげの下を掘った',clip=C('dig',0),src=ADB),
 L(K,'ほったのは、たった、いちメートル四方。','掘ったのは、たった1m四方',clip=C('dig',4.0,cx=.6,z=1.3),cap='たった\n1m四方',capx=1420,src=ADB),
 L(Z,'いちメートル！？ちっちゃ！','1m！？小っちゃ！',clip=C('dig',8.0,cx=.55,cy=.6,z=1.6),src=ADB),
 L(K,'そこから、骨のかけらが、きゅうひゃっこ以上。','そこから骨のかけらが\n900個以上',clip=C('dig',11.0),pay=True,cap='900個以上',capx=1400,src='資料：Smithsonian（2026）'),
 L(K,'調べたら、にしゅるいの、ワラビーのなかまだった。','調べたら、2種類の\nワラビーの仲間だった',clip=C('@agile_11',cy=.45),src=SC,note=PH),
 L(K,'アジャイルワラビーと、','アジャイルワラビーと…',clip=C('@agile_1',cx=.45,cy=.5),src=SC,note=PH,gap=0.08),
 L(K,'パデメロン。','パデメロン',clip=C('@pade_3',cx=.6,cy=.45),src=SC,note=PH),
 L(Z,'パデ…メロン？メロンのなかま？','パデ…メロン？\nメロンの仲間？',clip=C('@pade_3',cx=.7,cy=.4,z=1.5),src=SC,note=PH),
 L(K,'メロンじゃない。小さめのワラビーのなかま。','メロンじゃない\n小さめのワラビーの仲間',clip=C('@pade_6',cy=.55),src=SC,note=PH),
 L(K,'どっちも、この島には、今も昔も、記録がない動物だ。','どっちも、この島には\n今も昔も、記録がない動物',clip=C('papua',3.0,z=1.2),src=ADB,note=IM),
 # 泳いできた？
 L(Z,'じゃあさ、自分で泳いで来たんでしょ。','じゃあさ\n自分で泳いで来たんでしょ',clip=C('storm',0),ch='泳いで来た？',miss=True,src=ADB),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=C('storm',4.0,z=1.2),gap=0.1,reach=1,src=ADB),
 L(K,'当時の陸地から、海を、およそひゃっキロ。','当時の陸地から\n海をおよそ100km',clip=C('raja',6.0),fx='map',pts=[('フォルダタ島',131.8,-7.0,'')],arrow=True,pay=True,src=ADB,note=IM),
 L(K,'ワラビーが泳いだ記録は、じっキロくらい。','ワラビーが泳いだ記録は\n10kmくらい',clip=C('wal2',0),cap='10km',capx=1430,src='資料：Live Science（2026）'),
 L(Z,'じゅうばい！むりむり！','10倍！無理無理！',clip=C('wal2',3.5,cx=.45,z=1.3),src='資料：Live Science（2026）'),
 L(K,'しかも、にしゅるいが、べつべつに流れつくのは、もっと考えにくい。','しかも、2種類が別々に流れ着くのは\nもっと考えにくい',clip=C('sea1',2.0),src=ADB),
 L(K,'だから研究チームは、人が舟で運んだ、と考えた。','だから研究チームは\n人が舟で運んだ、と考えた',clip=C('sea2',4.0,z=1.15),cap='人が運んだ',pay=True,src=SC),
 L(K,'ただ、昔は海が今より低くて、泳げたかも、という研究者もいる。','ただ「昔は海が低くて泳げたかも」\nという研究者もいる',clip=C('sea2',6.0),src='資料：Science News（2026）'),
 # 記録
 L(K,'これまでの、いちばん古い記録は、どれくらいだと思う？','これまでの一番古い記録は\nどれくらいだと思う？',clip=C('possum',2.0),ch='これまでの記録は？',fx='grid',grid=(0,0,''),src=ADB),
 L(Z,'うーん、よんまんねん、ちょっと前！','うーん、4万年ちょっと前！',clip=C('possum',6.0),fx='grid',grid=(0,0,''),miss=True,src=ADB),
 L(K,'およそ、にまんねんまえ。クスクスっていう動物。','およそ2万年前\nクスクスという動物',clip=C('@cus_0',cy=.45),fx='grid',grid=(0,1,''),src=ADB,note=PH),
 L(K,'沖縄にわたったイノシシも、にまんねんあまり前。','沖縄に渡ったイノシシも\n2万年あまり前',clip=C('boar',1.0,cx=.5,cy=.6,z=1.6),fx='grid',grid=(0,1,''),src=ADB),
 L(K,'ワラビーは、それを、およそにまんねんも、さかのぼった。','ワラビーは、それを\nおよそ2万年もさかのぼった',clip=WAL(6.0),fx='grid',grid=(0,2,''),pay=True,src=SC),
 L(Z,'にまんねん！？ニンジン何本ぶん？','2万年！？\nニンジン何本分？',clip=WAL(8.5,cx=.4,cy=.45,z=1.5),fx='grid',grid=(0,2,''),src=SC),
 L(K,'だから、数えなくていい。','だから、数えなくていい',clip=C('kang3',0),src=SC),
 # 日本
 L(K,'ちなみに、にほん列島に人が来たのは、さんまんはっせんねんまえごろ。','ちなみに、日本列島に人が来たのは\n3万8000年前ごろ',clip=C('sea2',9.0),fx='grid',grid=(0,3,''),ch='日本とくらべると？',src=KH),
 L(Z,'え、にほんに人が来るより前に、ワラビーが舟に乗ってた！？','え、日本に人が来るより前に\nワラビーが舟に乗ってた！？',clip=C('@agile_1',cx=.45,cy=.5),pay=True,cap='日本より\n先',capx=1420,src=KH,note=PH),
 L(K,'昔の舟で海をこえるのが、どれだけ大変か。にほんで試した人たちがいる。','昔の舟で海をこえるのが、どれだけ大変か\n日本で試した人たちがいる',clip=C('storm',2.0,z=1.1),src=KH),
 L(K,'にせんじゅうきゅうねん、まるきぶねで、台湾から与那国島へ。にひゃっキロ以上。','2019年、丸木舟で\n台湾から与那国島へ。200km以上',clip=C('storm',8.0),src=KH),
 L(K,'地図も時計もなし。よんじゅうごじかん、こぎつづけた。','地図も時計もなし\n45時間、こぎ続けた',clip=C('sea1',3.5),cap='45時間',capx=1420,pay=True,src=KH),
 L(Z,'よんじゅうごじかん！？うで、とれちゃう。','45時間！？\n腕、取れちゃう',clip=C('sea2',11.0),src=KH),
 L(K,'これはにほんの、べつの実験。でも、海をわたるのは、命がけだった。','※日本の別の実験\nでも、海を渡るのは命がけだった',clip=C('storm',12.0),src=KH),
 # 舟は？
 L(Z,'で、ワラビーを乗せた舟って、どんなの？','で、ワラビーを乗せた舟って\nどんなの？',clip=C('sea1',1.0,z=1.15),ch='どんな舟？',src=ADB),
 L(K,'じつは、わかっていない。','それが、わかっていない',clip=C('raja',12.0),cap='わかって\nいない',capx=1400,src='資料：Live Science（2026）',note=IM),
 L(K,'木は、あつい地域では、くさって残らない。いかだだったかも、と研究チームは見ている。','木は暑い地域では腐って残らない\nいかだだったかも、と研究チーム',clip=C('raja',8.0,z=1.3),src='資料：Live Science（2026）',note=IM),
 # 理由
 L(K,'では、いちばんの謎。なんで、わざわざワラビーを運んだ？','では、一番の謎\nなんで、わざわざワラビーを？',clip=C('@agile_5',cy=.5),ch='なぜ運んだ？',src=SC,note=PH),
 L(K,'さん秒で予想して。','3秒で予想して',clip=C('@agile_21',cy=.45),src=SC,note=PH),
 L(K,'さん、に、いち。','3、2、1',clip=C('@agile_21',cy=.45,z=1.2),fx='count',src=SC,note=PH),
 L(Z,'わかった！かわいいから、ペット！','わかった！\nかわいいから、ペット！',clip=WAL(10.0),miss=True,src=SC),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=WAL(12.0,z=1.25),gap=0.1,reach=2,src=SC),
 L(K,'研究チームの考えは、生きた冷蔵庫。','研究チームの考えは\n生きた冷蔵庫',clip=C('fridge',9.0),pay=True,big=True,cap='生きた\n冷蔵庫',capx=480,src=SC),
 L(Z,'れいぞうこ！？','冷蔵庫！？',clip=C('fridge',14.0,cx=.6,z=1.3),src=SC),
 L(K,'冷蔵庫がない時代。生きたまま連れていけば、新鮮な肉を、とっておける。','冷蔵庫がない時代\n生きたまま連れていけば、新鮮な肉を保てる',clip=C('fire',4.0),src='資料：Live Science（2026）'),
 L(Z,'ひぇ…かわいいのに、ごはんだった。','ひぇ…\nかわいいのに、ごはんだった',clip=C('quokka',6.0,cx=.45,z=1.3),src=SC,note='映像：Adobe Stock（ワラビーの仲間・クオッカ）'),
 L(K,'骨が細かくくだけていたのも、中まで食べたからかも、と言われている。','骨が細かく砕けていたのも\n中まで食べたからかも',clip=C('dig',14.0),src='資料：Science News（2026）'),
 L(K,'でも、べつの研究者は、旅の仲間だったかも、と言う。','でも、別の研究者は\n「旅の仲間だったかも」と言う',clip=C('kang2',3.0),src='資料：Smithsonian・Live Science（2026）'),
 L(Z,'ほら！ボクのペット説も、生きてる！','ほら！\nボクのペット説も、生きてる！',clip=C('kang2',8.0),src='資料：Smithsonian・Live Science（2026）'),
 L(K,'どっちが正しいかは、まだ、わかっていない。','どっちが正しいかは\nまだ、わかっていない',clip=C('kang2',12.0),src=SC),
 # いま
 L(K,'そのあとワラビーは、じゅうななから、じゅうきゅうせいきごろ、島から姿を消した。','その後ワラビーは、17〜19世紀ごろ\n島から姿を消した',clip=C('papua',5.0),ch='いま、その島は？',src='資料：Live Science・ANU（2026）',note=IM),
 L(K,'ほったのは、まだ、いちメートル四方だけ。','掘ったのは\nまだ1m四方だけ',clip=C('dig',2.0,cx=.45,z=1.2),src=ADB),
 L(Z,'じゃあ、まだ何か、ねむってるかも！','じゃあ、まだ何か\n眠ってるかも！',clip=C('raja',15.0),src=ADB,note=IM),
 # まとめ
 L(K,'人が、はじめて海の向こうへ運んだ動物は、ワラビー。よんまんにせんねんまえ。','人が初めて海の向こうへ運んだ動物は\nワラビー。4万2000年前',clip=WAL(1.0),ch='まとめ',cap='ワラビー',capx=1400,pay=True,src=SC),
 L(Z,'ボクも、いつか、舟に乗せてもらえる？','ボクも、いつか\n舟に乗せてもらえる？',clip=C('kang1',2.0)),
 L(K,'ちゃるめらは、自分でこいで。','ちゃるめらは、自分でこいで',clip=C('kang1',6.0,z=1.2),gap=0.5),
 L(K,'きみなら、無人島に、どの動物を一頭つれていく？コメントで教えて。','きみなら、無人島に\nどの動物を1頭つれていく？',clip=C('wal2',1.0)),
]
TL=[(20000,'クスクス・イノシシ',(230,230,236)),(42000,'ワラビー（フォルダタ島）',(255,90,90)),(38000,'日本列島に人が来る',(170,205,255))]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        f=f'/tmp/claude-0/wm_{i}.wav'; d=eng.tts(Ln['say'],13 if Ln['w']==K else 3,f,1.06 if Ln['w']==K else 1.15)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/wm_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/wmn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/wm_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/wm_times.json'))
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

_G=json.load(open('/home/claude/wal/ne.json')); POL=[]
for f in _G['features']:
    g=f['geometry']; ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for p in ps:
        a=np.array(p[0])
        if a[:,0].max()>110 and a[:,0].min()<152 and a[:,1].max()>-25 and a[:,1].min()<10: POL.append(a)
def proj(lo,la): return 1000+(lo-131.8)*78, 280+(-7.0-la)*78
MAPI=None
def mapimg():
    global MAPI
    if MAPI is None:
        im=Image.new('RGB',(W*2,H*2),(16,40,66)); q=ImageDraw.Draw(im)
        for a in POL:
            P=[tuple(2*v for v in proj(x,y)) for x,y in a]
            if len(P)>2: q.polygon(P,fill=(214,222,210))
        MAPI=im.resize((W,H),Image.LANCZOS).convert('RGBA'); d=ImageDraw.Draw(MAPI)
        for nm,lo,la in (('ニューギニア島',139.0,-4.3),('オーストラリア',134.0,-13.0),('インドネシア',121.5,-3.0),('ティモール島',125.0,-9.6)):
            x,y=proj(lo,la); d.text((x,y),nm,font=F(40),fill='white',anchor='mm',stroke_width=6,stroke_fill=(20,30,40))
    return MAPI
def draw_map(fr,Ln,lt,k):
    m=mapimg(); fr.alpha_composite(Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),m,0.96*k)); d=ImageDraw.Draw(fr)
    for i,(nm,lo,la,sub) in enumerate(Ln.get('pts',[])):
        u=ease((lt-0.35-i*0.45)/0.35)
        if u<=0: continue
        x,y=proj(lo,la); r=16*u; pr=(lt*1.1)%1; R=20+pr*60
        d.ellipse((x-R,y-R,x+R,y+R),outline=(255,90,90),width=max(1,int(6*(1-pr)))); d.ellipse((x-r,y-r,x+r,y+r),fill=RED,outline='white',width=4)
        d.text((x-50,y-10),nm,font=F(46*u),fill='white',anchor='rm',stroke_width=6,stroke_fill='black')
        if sub: d.text((x-50,y+58),sub,font=F(62*u),fill=RED,anchor='rm',stroke_width=9,stroke_fill='black')
    if Ln.get('arrow'):
        x0,y0=proj(131.8,-7.0); u=ease((lt-0.4)/1.0); x1=x0+30; x2=x0+330
        xs=x2-(x2-x1)*u
        for xx in range(int(xs),int(x2),36): d.line((xx,y0,min(xx+20,x2),y0),fill=(255,220,120),width=10)
        if u>0.05: d.polygon([(xs-8,y0),(xs+22,y0-18),(xs+22,y0+18)],fill=(255,220,120))
        if u>0.6:
            d.text(((x1+x2)//2+20,y0-70),'約100km',font=F(80),fill=(255,220,120),anchor='mm',stroke_width=10,stroke_fill='black')
            d.text(((x1+x2)//2+20,y0+70),'当時の陸地から（目安）',font=F(36),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
def draw_grid(fr,Ln,lt,k):
    fr.alpha_composite(Image.new('RGBA',(W,H),(10,14,26,int(200*k)))); d=ImageDraw.Draw(fr)
    n=Ln['grid'][1]; x0,x1,y=260,1660,420
    def X(yr): return x0+(45000-yr)/45000*(x1-x0)
    d.line((x0,y,x1+40,y),fill='white',width=8); d.polygon([(x1+70,y),(x1+30,y-22),(x1+30,y+22)],fill='white')
    for yr,lab in ((40000,'4万年前'),(30000,'3万年前'),(20000,'2万年前'),(10000,'1万年前'),(0,'今')):
        x=X(yr); d.line((x,y-14,x,y+14),fill='white',width=5); d.text((x,y+48),lab,font=F(34),fill=(220,220,230),anchor='mm',stroke_width=5,stroke_fill='black')
    d.text((W//2,150),'海をこえて動物を運んだ記録',font=F(54),fill='white',anchor='mm',stroke_width=7,stroke_fill='black')
    for i,(yr,lab,col) in enumerate(TL[:n]):
        u=ease((lt-0.1)/0.5) if i==n-1 and not (Ln.get('gprev_same')) else 1
        x=X(yr); up=(i%2==0); yy=y-150 if up else y+150
        d.line((x,y,x,y+(yy-y)*u),fill=col,width=6); r=18; d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline='white',width=3)
        if u>0.5:
            d.text((x,yy-(30 if up else -30)),lab,font=F(48),fill=col,anchor='mm',stroke_width=7,stroke_fill='black')
            d.text((x,yy+(30 if up else -30)),{20000:'約2万年前',42000:'約4万2000年前',38000:'約3万8000年前'}[yr],font=F(38),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
CH=[]
def frame(t,body,tot):
    if t>=body: return endscreen(t-body,body)
    Ln,idx=cur(t); lt=t-Ln['t0']
    fr=LC.get(Ln['clip'],max(0,lt+0.05),W,H).convert('RGBA')
    # 切り替わりの短い白み（場面が変わったとき）
    prev=S[idx-1]['clip'] if idx>0 else None
    if prev and prev!=Ln['clip'] and lt<0.18: fr.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(90*(1-lt/0.18)))))
    fr.alpha_composite(grad()); d=ImageDraw.Draw(fr)
    fx=Ln.get('fx')
    if fx=='count':
        n=3-min(2,int(lt/max(0.4,(Ln['t1']-Ln['t0'])/3))); fr.alpha_composite(Image.new('RGBA',(W,H),(10,10,18,120))); d=ImageDraw.Draw(fr)
        k2=(lt%max(0.4,(Ln['t1']-Ln['t0'])/3))/max(0.4,(Ln['t1']-Ln['t0'])/3); txt(d,(W//2,430),str(n),int(300*(1.25-0.25*ease(k2*3))),fill=RED,st=16)
    if fx in ('map','grid'):
        k=1 if (idx>0 and S[idx-1].get('fx')==fx) else ease(lt/0.35)
        if fx=='grid' and idx>0 and S[idx-1].get('fx')=='grid': Ln['gprev']=S[idx-1]['grid'][1] if S[idx-1]['grid'][1]!=5 else 0
        (draw_map if fx=='map' else draw_grid)(fr,Ln,lt,k); d=ImageDraw.Draw(fr)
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
    CX=Ln.get('capx',W//2)
    if 'cap' in Ln:
        s=back((lt-0.05)/0.3)
        ls=Ln['cap'].split('\n')
        for j,ln in enumerate(ls):
            base=170 if len(ln)<=6 else (130 if len(ln)<=9 else 110)
            sz=int(base*min(1.12,s)); txt(d,(CX,int(430+(j-(len(ls)-1)/2)*(base*1.15))),ln,sz,fill=RED if j==len(ls)-1 else 'white',st=14)
    if True:
        if Ln.get('pay') and 0<lt<1.0:
            P=Image.new('RGBA',(W,H),(0,0,0,0)); dp=ImageDraw.Draw(P); kk=ease(lt/1.0); A=int(255*(1-lt/1.0))
            for rr0 in ((0,0.12,0.24) if Ln.get('big') else (0,)):
                k2=ease(max(0,lt-rr0)/1.0); R=100+k2*760; dp.ellipse((CX-R,430-R,CX+R,430+R),outline=(255,255,255,A),width=max(2,int(16*(1-k2))))
            rr=random.Random(idx)
            for _ in range(70 if Ln.get('big') else 40):
                an=rr.uniform(0,6.28); sp=rr.uniform(400,900); x=CX+math.cos(an)*sp*kk; y=430+math.sin(an)*sp*kk+260*kk*kk; sz=rr.uniform(4,10)*(1-kk)+1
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
        y=66+i*34; fill=(255,255,255) if i<paid else (0,0,0)
        d.ellipse((W-62,y,W-40,y+22),fill=fill,outline=(255,255,255),width=3)
    d.text((W-53,58),'へぇ',font=F(24),fill='white',anchor='mb',stroke_width=4,stroke_fill='black')
    if Ln.get('src'): d.text((28,22),Ln['src'],font=F(24),fill=(230,230,236),anchor='la',stroke_width=3,stroke_fill='black')
    d.text((28,58),Ln.get('note','映像：Adobe Stock'),font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=LC.get(('wal1',2.0,.5,.5,1.0,1.0),0,W,H).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/wmn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('wmn',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/claude-0/wmn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/wm_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
