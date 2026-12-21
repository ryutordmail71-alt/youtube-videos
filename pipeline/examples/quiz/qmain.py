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
V='/home/claude/quiz/clips/'
class Clip:
    def __init__(s,path,fy=0.5): s.cap=cv2.VideoCapture(path); s.fps=s.cap.get(cv2.CAP_PROP_FPS) or 30; s.n=int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT)); s.last=-1; s.img=None; s.fy=fy
    def get(s,t):
        n=max(2,s.n-1); i=int(t*s.fps)%n   # clips/ は行って戻る形に変換済み
        if i!=s.last:
            if i!=s.last+1: s.cap.set(cv2.CAP_PROP_POS_FRAMES,i)
            ok,fr=s.cap.read()
            if ok: s.img=fr
            s.last=i
        fr=s.img; hh,ww=fr.shape[:2]; sc=max(W/ww,H/hh); nw,nh=int(ww*sc+0.5),int(hh*sc+0.5); r=cv2.resize(fr,(nw,nh))
        x=(nw-W)//2; y=int((nh-H)*s.fy); r=r[y:y+H,x:x+W]
        return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB))
NAMES=['owl','giraffe','elephant','octopus','koala','otter','zebra','flamingo','dolphin','cat','cow','pig','humming','chameleon','sloth','panda','capybara','croc','squirrel','bee','frog','penguin','shark','hedgehog','ant','polar','kangaroo','hippo','whale','camel']
CL={n:Clip(V+n+'.mp4') for n in NAMES}
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d
# (clip, 問題, [選択肢3], 正解番号, 正解の言い方, 答えの大文字, 理由, ちゃるめらのボケ, ちゃるめら正解?, ちゃるめらの反応, 出典, 注記)
QS=[
 ('owl','フクロウは、首を何度まで回せる？',['90度','180度','270度'],2,'270度','270度','首の骨が14個。人の2倍あるんだ。','フクロウでしょ？ 首なんて、90度。',False,'ボクがやったら、首がもげる。','研究：Johns Hopkins Medicine 2013',None),
 ('giraffe','キリンの首の骨は、何個？',['7個','14個','30個'],0,'7個','7個','人と同じ7個。1個1個が、すごく長い。','あの長さだよ？ 30個はある。',False,'ボクと同じ数…？','資料：サンディエゴ動物園',None),
 ('elephant','ゾウが走ると、4本の足が全部、地面から浮く？',['浮く','浮かない','ジャンプもする'],1,'浮かない','浮かない','いちばん速く走るときも、どれかの足は、地面についている。','浮くでしょ。ぴょーんって。',False,'ぴょーんは、なし。','研究：Hutchinson ほか 2003（Nature）・42頭',None),
 ('octopus','タコの心臓は、いくつ？',['1つ','2つ','3つ'],2,'3つ','3つ','1つは体に、2つはエラに血を送る。','心臓は1つ。常識でしょ。',False,'ドキドキも3倍…','資料：モントレーベイ水族館',None),
 ('koala','コアラは1日に、何時間ねる？',['8時間','12時間','最大22時間'],2,'最大22時間','最大\n22時間','18時間から22時間。ユーカリは、エネルギーが少ないからだ。','ボクと同じ、8時間。',False,'ほぼ、1日中じゃん。','資料：サンディエゴ動物園',None),
 ('otter','ラッコは寝るとき、流されないように、何をする？',['石をだく','海藻を体に巻く','ずっと泳ぐ'],1,'海藻を体に巻く','海藻を\n巻く','海藻を体に巻きつけて、群れで休む。','石をだいて、しずむ。',False,'しずんだら、だめだった。','資料：アメリカ魚類野生生物局',None),
 ('zebra','シマウマのしま模様は？',['みんな同じ','1頭ずつちがう','オスとメスで2種類'],1,'1頭ずつちがう','1頭ずつ\nちがう','人の指紋みたいに、1頭ずつちがう。','1頭ずつちがう！',True,'当たった！ボク天才！','資料：ブリタニカ',None),
 ('flamingo','フラミンゴがピンクなのは、なぜ？',['生まれつき','食べ物の色','日焼け'],1,'食べ物の色','食べ物の\n色','エサの藻や小さなエビの色素。ヒナは灰色で生まれる。','日焼け。夏休みのあと、みたいな。',False,'じゃあボクも、ニンジンでオレンジになる？','資料：サンディエゴ動物園',None),
 ('dolphin','イルカは、どうやって寝る？',['海の底でねる','脳を半分ずつ休ませる','寝ない'],1,'脳を半分ずつ休ませる','脳を\n半分ずつ','片方の脳が起きていて、息つぎも、まわりの見張りもできる。','寝ない。イルカは、がんばり屋。',False,'半分起きてるの、ずるい。','研究：Lyamin ほか 2008',None),
 ('cat','ネコは、甘い味がわかる？',['わかる','ほぼわからない','人より敏感'],1,'ほぼわからない','ほぼ\nわからない','甘さを感じるセンサーの遺伝子が、働いていない。','ネコはケーキ好きでしょ。',False,'ケーキ、半分もらえないのか…','研究：Li ほか 2005（PLoS Genetics）',None),
 ('cow','ウシの胃は、いくつの部屋に分かれている？',['1つ','2つ','4つ'],2,'4つ','4つ','1つの胃が、4つの部屋に分かれている。','胃は1つ！これは自信ある。',False,'自信、どこ行った。','資料：ブリタニカ',None),
 ('pig','ブタが泥に入るのは、なぜ？',['遊んでいる','体を冷やす','かくれる'],1,'体を冷やす','体を\n冷やす','汗がほとんどかけない。泥で冷やして、日焼けも防ぐ。','泥んこ遊び。楽しいから。',False,'カバと同じ、乾燥対策だ。','資料：ミズーリ大学',None),
 ('humming','ハチドリができる飛び方は？',['後ろ向き','逆さま','両方'],2,'両方','両方','後ろ向きにも、逆さまにも飛べる。','後ろ向きは、無理でしょ。',False,'鳥のくせに、ずるい。','資料：オーデュボン協会',None),
 ('chameleon','カメレオンの舌は、体の何倍まで伸びる？',['半分','約2倍','10倍'],1,'約2倍','約2倍','しっぽを除いた体の約2倍。小さい種類は2.5倍。','10倍！ニンジン10本分！',False,'ニンジンで測るな。','研究：Anderson 2016（Scientific Reports）',None),
 ('sloth','ナマケモノが、トイレのために木から降りるのは？',['毎日','週に1回','月に1回'],1,'週に1回','週に\n1回','ミユビナマケモノは、週に1回だけ、わざわざ地面まで降りる。','毎日。トイレは大事。',False,'1週間ためるの…？','研究：Pauli ほか 2014',None),
 ('panda','パンダは1日に何時間、竹を探して食べている？',['2時間','6時間','10〜16時間'],2,'10時間から16時間','10〜16\n時間','竹は栄養が少ない。だから1日に30キロ以上食べる。','2時間。食べたら寝る。',False,'ほぼ、食べてるだけ。','資料：スミソニアン国立動物園',None),
 ('capybara','カピバラは、何の仲間？',['ブタ','ネズミ','カバ'],1,'ネズミ','ネズミ','世界でいちばん大きなネズミの仲間。','カバ！顔がそっくり。',False,'あれがネズミ…','資料：サンディエゴ動物園',None),
 ('croc','ワニは、舌を出せる？',['出せる','出せない','舌が2枚ある'],1,'出せない','出せない','舌が口の底にくっついていて、ほとんど動かせない。','出せない！',True,'2問目、当たった！','資料：ブリタニカ・サンディエゴ動物園',None),
 ('squirrel','リスが土に埋めた木の実は、どうなる？',['全部食べる','一部は残って木になる','仲間にあげる'],1,'一部は残って木になる','残った実が\n木になる','全部は掘り出さない。残った実が芽を出して、森が育つ。','全部食べる。食いしんぼうだから。',False,'忘れんぼうで、森をつくってる。','資料：ブリタニカ・スミソニアン',None),
 ('bee','ミツバチ1匹が、一生で作るはちみつは？',['スプーン12分の1','スプーン1杯','コップ1杯'],0,'スプーン12分の1','12分の1\nさじ','ティースプーン、約12分の1。だから大事に食べよう。','コップ1杯。毎日がんばってるし。',False,'ひとなめ分…','資料：PBS NOVA',None),
 ('frog','カエルが、えさを飲みこむときに使うのは？',['手','目','しっぽ'],1,'目','目','目を引っこめて、えさをのどへ押しこむのを助ける。','しっぽ。',False,'カエル、しっぽなかった。','研究：Levine ほか 2004（J Exp Biol）',None),
 ('penguin','ペンギンに、ひざはある？',['ない','ある','1本だけ'],1,'ある','ある','羽毛の下、体の中にかくれている。','ない。あの歩き方だもん。',False,'ずっと、しゃがんでる感じ…','資料：Penguins International',None),
 ('shark','サメの骨は、何でできている？',['かたい骨','軟骨','骨がない'],1,'軟骨','軟骨','耳や鼻と同じ、やわらかい軟骨。','かたい骨。強そうだし。',False,'意外とソフト。','資料：オーストラリア博物館・NOAA',None),
 ('hedgehog','ハリネズミのトゲは、何本？',['約500本','約5000〜7000本','約5万本'],1,'約5000本から7000本','5000〜\n7000本','ヨーロッパのハリネズミで、約5000本から7000本。','5万本。数えてないけど。',False,'数えた人、えらい。','資料：PTES Hedgehog Street',None),
 ('ant','アリは、自分の体重の何倍を運べる？',['2倍','10〜50倍','1000倍'],1,'10倍から50倍','10〜50倍','種類によるけど、10倍から50倍といわれる。','2倍。ボクと同じくらい。',False,'ボクなら、ゾウを運ぶ計算…','資料：アリゾナ州立大学 Ask A Biologist',None),
 ('polar','ホッキョクグマの皮ふの色は？',['白','ピンク','黒'],2,'黒','黒','毛には白い色がなく、中が空洞。皮ふは黒。','白に決まってる。',False,'中身、真っ黒だった。','資料：WWF',None),
 ('kangaroo','カンガルーの赤ちゃんは、生まれたとき何センチ？',['約2cm','約20cm','約50cm'],0,'約2センチ','約2cm','約2センチで、1グラムもない。おなかの袋で育つ。','50センチ。ジャンプして出てくる。',False,'ジャンプは、まだ無理。','資料：ブリタニカ',None),
 ('hippo','カバの汗は、何色？',['青','透明から赤','出ない'],1,'透明から赤','透明→赤','出るときは透明。数分で赤くなる。日焼け止めのように働く。','汗は出ない。カバだもん。',False,'今日のお昼の動画で、見たやつだ。','研究：Saikawa ほか 2004（Nature）',None),
 ('whale','シロナガスクジラの心臓の重さは？',['約2kg','約18kg','約180kg'],2,'約180キロ','約180kg','保存された本物の標本で、約180キロ。高さは約2メートル。','18キロ！ニンジン何本分？',False,'数えなくていい、でしょ。','資料：ロイヤル・オンタリオ博物館・スミソニアン誌','映像：コククジラ（イメージ）'),
 ('camel','ラクダのこぶの中身は？',['水','脂肪','空気'],1,'脂肪','脂肪','水じゃない。エネルギーのもとの脂肪。食べ物がないと、こぶがしぼむ。','水！これは知ってる。',False,'ずっと、だまされてた…','資料：サンディエゴ動物園',None),
]
ABC='ABC'
S=[]
S.append(L(K,'全部当てたら、動物博士。動物クイズ、30問。','全部当てたら、動物博士\n動物クイズ30問',clip='owl',cap='動物クイズ\n30問',ch='スタート'))
S.append(L(Z,'ボク、全問正解するから。','ボク、全問正解するから',clip='owl'))
S.append(L(K,'ほんとか？ ちゃるめらと勝負だ。あなたも、3秒で答えて。','ほんとか？ちゃるめらと勝負\nあなたも3秒で答えて',clip='giraffe'))
S.append(L(K,'最後の問題は、知っているつもりの人ほど、まちがえる。','最後の問題は、知っているつもりの人ほど\nまちがえる',clip='camel'))
zs=0
for i,(cl,q,ch,ai,asay,acap,why,boke,zok,react,src,note) in enumerate(QS):
    n=i+1; extra=dict(src=src)
    if note: extra['note']=note
    chap=None
    if n in (1,6,11,16,21,26): chap=f'第{n}問〜第{n+4}問'
    pre=[]
    if n in (6,11,16,21): pre.append(L(K,'ここから、少し難しくなる。','ここから、少し難しくなる',clip=cl,ch=chap,**extra)); chap=None
    if n==26: pre.append(L(K,'ラスト5問。ここからが本番だ。','ラスト5問。ここからが本番',clip=cl,ch=chap,**extra)); chap=None
    S.extend(pre)
    qd=dict(n=n,q=q,ch=ch,ai=ai)
    S.append(L(K,f'第{n}問。{q}',f'第{n}問　{q}',clip=cl,fx='quiz',quiz=qd,ch=chap,**extra))
    S.append(L(Z,boke,boke,clip=cl,fx='quiz',quiz=qd,miss=(not zok and n%3==0),**extra))
    S.append(L(K,'さん、に、いち。','3、2、1',clip=cl,fx='quiz',quiz=dict(qd,count=1),reach=(2 if n%5==0 else 1),gap=1.75,**extra))
    if zok: zs+=1
    S.append(L(K,f'正解は、{ABC[ai]}の、{asay}。',f'正解は {ABC[ai]}　{asay.replace("から","〜")}',clip=cl,fx='quiz',quiz=dict(qd,reveal=1),cap=acap,pay=True,big=(n==30),zscore=zs,**extra))
    S.append(L(K,why,why,clip=cl,**extra))
    S.append(L(Z,react,react,clip=cl,**extra))
    if n==10: S.append(L(Z,'10問おわり。ボクは1問。あなたは何問？','10問おわり。ボクは1問\nあなたは何問？',clip=cl,**extra)); S.append(L(K,'まだ20問ある。ここから一気に変な動物が出てくる。','まだ20問ある\nここから一気に変な動物が出てくる',clip=cl,**extra))
    if n==20: S.append(L(Z,'20問おわり。ボクは2問…','20問おわり。ボクは2問…',clip=cl,**extra)); S.append(L(K,'残り10問。最後の問題は、大人もまちがえる。','残り10問\n最後の問題は、大人もまちがえる',clip=cl,**extra))
S.append(L(K,'30問、終了。','30問、終了',clip='owl',ch='結果発表'))
S.append(L(Z,'ボク、何問当たった？','ボク、何問当たった？',clip='owl'))
S.append(L(K,f'{zs}問。','2問',clip='owl',cap=f'ちゃるめら\n{zs}問',pay=True))
S.append(L(Z,'あなたは、何問だった？ コメントで教えて。','あなたは何問だった？\nコメントで教えて',clip='koala'))
S.append(L(K,'次は、一撃必殺の生き物ランキング。','次は、一撃必殺の生き物ランキング',clip='shark',gap=0.4))
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        f=f'/tmp/claude-0/qm_{i}.wav'; d=eng.tts(Ln['say'],13 if Ln['w']==K else 3,f,1.06 if Ln['w']==K else 1.15)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/qm_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/qmn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/qm_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/qm_times.json'))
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
    if fx=='quiz':
        qd=Ln['quiz']; first=(idx==0 or S[idx-1].get('fx')!='quiz')
        k=ease(lt/0.3) if first else 1
        fr.alpha_composite(Image.new('RGBA',(W,H),(8,10,20,int(110*k)))); d=ImageDraw.Draw(fr)
        # 問題文（上）
        qs=f"Q{qd['n']}. {qd['q']}"; fs=min(60,int(1700/max(1,len(qs))))
        d.rounded_rectangle((W//2-880,150,W//2+880,250),24,fill=(20,24,44,int(225*k)),outline=(255,255,255,int(200*k)),width=3)
        d.text((W//2,200),qs,font=F(fs),fill=(255,255,255,int(255*k)),anchor='mm')
        # 選択肢
        for j,c in enumerate(qd['ch']):
            u=ease((lt-0.15-j*0.12)/0.3) if first else 1
            if u<=0: continue
            cx=W//2-560+j*560; y0=600; bx=(cx-250,y0,cx+250,y0+120)
            col=(30,36,60,235); oc=(255,255,255,255)
            if qd.get('reveal'):
                if j==qd['ai']: col=(220,40,70,245); oc=(255,230,120,255)
                else: col=(40,40,50,170); oc=(140,140,150,200)
            dy=int((1-u)*40); bx=(bx[0],bx[1]+dy,bx[2],bx[3]+dy)
            d.rounded_rectangle(bx,22,fill=col,outline=oc,width=5)
            d.ellipse((bx[0]+18,bx[1]+28,bx[0]+82,bx[1]+92),fill=(255,255,255))
            d.text((bx[0]+50,bx[1]+60),'ABC'[j],font=F(44),fill=(30,30,50),anchor='mm')
            cs=min(54,int(380/max(1,len(c))))
            d.text(((bx[0]+bx[2])//2+36,bx[1]+60),c,font=F(cs),fill='white',anchor='mm',stroke_width=4,stroke_fill=(0,0,0))
        if qd.get('count'):
            per=1.0; n=3-min(2,int(lt/per)); k2=min(1,(lt%per)/per)
            txt(d,(W//2,430),str(n),int(260*(1.25-0.25*ease(k2*3))),fill=(255,90,90),st=16)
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
    if Ln.get('ch') and lt<2.2 and fx!='quiz':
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
    # 進み具合（第n問/30）とちゃるめらの得点
    qn=0; zsc=0
    for x in S[:idx+1]:
        if x.get('quiz'): qn=x['quiz']['n']
        if 'zscore' in x and t>=x['t0']: zsc=x['zscore']
    if qn:
        d.rounded_rectangle((W-330,20,W-24,64),12,fill=(0,0,0,150)); d.rounded_rectangle((W-322,52,W-322+int(290*qn/30),58),3,fill=(255,90,90))
        d.text((W-177,36),f'第{qn}問 / 30',font=F(28),fill='white',anchor='mm')
        d.text((W-177,86),f'ちゃるめら {zsc}問正解',font=F(24),fill=GREEN,anchor='mm',stroke_width=4,stroke_fill='black')
    if Ln.get('src'): d.text((28,22),Ln['src'],font=F(24),fill=(230,230,236),anchor='la',stroke_width=3,stroke_fill='black')
    d.text((28,58),Ln.get('note','映像：Adobe Stock'),font=F(20),fill=(210,210,218),anchor='la',stroke_width=3,stroke_fill='black')
    return fr.convert('RGB')
ENDBG=None
def endscreen(lt,body):
    global ENDBG
    if ENDBG is None:
        ENDBG=CL['owl'].get(1.0).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/qmn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('qmn',tot,'/home/claude/bgm/Investigations.mp3','/tmp/claude-0/qmn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/qm_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
