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
sys.path.insert(0,'/home/claude/jpn')
import lib_clip as LC
HZ=Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA'); HZ.thumbnail((210,210))
HK=Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); HK.thumbnail((210,210))
Z,K='Z','K'
def L(w,say,sub=None,**k):
    k={a:b for a,b in k.items() if b is not None}; d=dict(w=w,say=say,sub=sub or say,**k); return d

A='映像：Adobe Stock'
def C(n,st=0,cx=.5,cy=.5,z=1.0,sp=1.0): return (n,st,cx,cy,z,sp)
def pick(v,p): return v if LC.have(v[0]) else p
ENV='資料：環境省'
MK='資料：政府広報・青森県教育委員会'
CC='映像：Wikimedia Commons（CC BY）'
PH='写真：iNaturalist'
SEROW=lambda st=0,p=C('@serow_9',cy=.55),**k: pick(C('serowv',st,**k),p)
TANU=lambda st=0,p=C('@tanuki_2',cy=.45),**k: pick(C('tanukiv',st,**k),p)
KUI=lambda st=0,p=C('@kuina_14'),**k: pick(C('kuinav',st,**k),p)
CAT=lambda st=0,**k: pick(C('catv',st,**k),C('@kuina_5'))
def nt(v,video,photo): return video if not v[0].startswith('@') else photo
S=[
 # つかみ
 L(K,'この動物、世界で日本にしかいない。','この動物\n世界で日本にしかいない',clip=C('snow1',0),capx=1330,cap='世界で\n日本だけ',src=MK),
 L(Z,'え、サルなんて、どこにでもいるでしょ。','え、サルなんて\nどこにでもいるでしょ',clip=C('snow1',3.2,cx=.32,cy=.45,z=1.5),src=MK),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=C('snow1',5.5,cx=.32,cy=.42,z=1.9),gap=0.1,reach=2,capx=960,src=MK),
 L(K,'ニホンザルは、日本にしかいない。','ニホンザルは\n日本にしかいない',clip=C('snow2',0),pay=True,capx=470,cap='日本に\nしかいない',src=MK),
 L(K,'しかも、人をのぞく霊長類で、世界一、北にすんでる。','しかも、人をのぞく霊長類で\n世界一、北にすんでる',clip=C('snow2',3.0,cx=.48,cy=.4,z=1.5),fx='map',pts=[('下北半島（青森）',141.0,41.35,'世界一 北のサル')],pay=True,src=MK),
 L(Z,'雪かぶってるのに、温泉入ってる…うらやましい。','雪かぶってるのに温泉入ってる\n…うらやましい',clip=C('snow1',9.0),src=MK),
 L(K,'だから外国人は、雪の中のサルにびっくりする。英語の名前は、スノーモンキー。','外国人は、雪の中のサルにびっくりする\n英語の名前は「スノーモンキー」',clip=C('snow1',12.5,cx=.35,cy=.42,z=1.35),src=MK),
 L(K,'今日は、日本にしかいない動物を、次々出す。最後に、もっとやばい数字が来る。','日本にしかいない動物を、次々出す\n最後に、もっとやばい数字が来る',clip=C('forest',2.0)),
 # シカ
 L(Z,'はい！じゃあ奈良のシカ！外国人に大人気！','はい！じゃあ奈良のシカ！\n外国人に大人気！',clip=C('deer1',0),ch='奈良のシカは？',src='資料：環境イノベーション情報機構'),
 L(Z,'名前もニホンジカだし、日本だけでしょ。','名前もニホンジカだし\n日本だけでしょ',clip=C('deer2',2.0),miss=True,src='資料：環境イノベーション情報機構'),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=C('deer2',9.0,cx=.5,z=1.3),gap=0.1,reach=1,src='資料：環境イノベーション情報機構'),
 L(K,'残念。ベトナムから極東まで、アジアに広くいる。','残念。ベトナムから極東まで\nアジアに広くいる',clip=C('deer2',13.0),capx=1430,cap='名前だけ\n日本',pay=True,src='資料：環境イノベーション情報機構'),
 L(Z,'名前に、だまされた！','名前に、だまされた！',clip=C('deer2',18.0,cx=.42,z=1.3),src='資料：環境イノベーション情報機構'),
 # タヌキ
 L(K,'逆に、外国人が見て、なにこれってなるのが、こいつ。','外国人が見て「なにこれ」ってなるのが\nこいつ',clip=TANU(0),ch='タヌキは？',src='資料：米国哺乳類学会データベース',note=nt(TANU(),'映像：東武動物公園（CC BY-SA）',PH)),
 L(Z,'タヌキじゃん。見飽きてる。','タヌキじゃん\n見飽きてる',clip=TANU(3.2,C('@tanuki_2',cx=.47,cy=.3,z=1.9),z=1.25),src='資料：米国哺乳類学会データベース',note=nt(TANU(),'映像：東武動物公園（CC BY-SA）',PH)),
 L(K,'アライグマに見えるけど、イヌの仲間。','アライグマに見えるけど\nイヌの仲間',clip=C('@tanuki_11',cx=.3,cy=.45,z=1.45),capx=1440,cap='中身は\nイヌ',pay=True,src='資料：米国哺乳類学会データベース',note=PH),
 L(K,'タヌキの仲間は、東アジアにしかいなかった。','タヌキの仲間は、もともと\n東アジアにしかいなかった',clip=C('@tanuki_11',cx=.5,cy=.5),src='資料：Hong ほか 2018',note=PH),
 L(K,'しかも最近は、日本のタヌキは日本だけの、べつのしゅ、とする学会もある。','しかも最近は、日本のタヌキは\n日本だけの別の種、とする学会もある',clip=C('@tanuki_2',cy=.42),src='研究：Kim ほか 2015／米国哺乳類学会データベース',note=PH),
 L(Z,'裏山のタヌキ、世界レベルだった。','裏山のタヌキ\n世界レベルだった',clip=C('@tanuki_15',cy=.55),src='研究：Kim ほか 2015／米国哺乳類学会データベース',note=PH),
 # ムササビ
 L(K,'次は、よるの森。木の上に、座布団がいる。','次は夜の森\n木の上に、座布団がいる',clip=C('musasabi',0),ch='夜の森の座布団',src='資料：愛知県・京都府',note='映像：高尾山のムササビ（CC BY-SA）'),
 L(Z,'座布団！？','座布団！？',clip=C('musasabi',3.2,cx=.42,z=1.3),src='資料：愛知県・京都府',note='映像：高尾山のムササビ（CC BY-SA）'),
 L(K,'ムササビ。これも、日本だけ。','ムササビ\nこれも、日本だけ',clip=C('@musasabi_1',cy=.45),cap='これも\n日本だけ',capx=420,pay=True,src='資料：愛知県・京都府',note=PH),
 L(Z,'顔、かわいすぎる。','顔、かわいすぎる',clip=C('@musasabi_1',cy=.45,z=1.5),src='資料：愛知県・京都府',note=PH),
 L(K,'手と足のあいだの膜を広げて、木から木へ飛ぶ。','手と足のあいだの膜を広げて\n木から木へ飛ぶ',clip=C('musasabi',6.5,cx=.45,z=1.15),src='資料：愛知県・京都府',note='映像：高尾山のムササビ（CC BY-SA）'),
 L(Z,'10メートルくらい？','10mくらい？',clip=C('musasabi',10.5,cx=.45,z=1.3),miss=True,src='資料：英語版ウィキペディア',note='映像：高尾山のムササビ（CC BY-SA）'),
 L(K,'160メートル飛んだ、という記録がある。','160m飛んだ、という記録がある',clip=C('@musasabi_4',cy=.5),capx=440,cap='最長記録\n160m',pay=True,src='資料：英語版ウィキペディア',note=PH),
 L(Z,'ニンジン何本分？','ニンジン何本分？',clip=C('@musasabi_4',cy=.45,z=1.4),src='資料：英語版ウィキペディア',note=PH),
 L(K,'数えなくていい。','数えなくていい',clip=C('musasabi',13.0,cx=.45,z=1.1),note='映像：高尾山のムササビ（CC BY-SA）'),
 # カモシカ
 L(K,'じゃあクイズ。これは、なんの仲間？','じゃあクイズ\nこれは、何の仲間？',clip=SEROW(0),ch='これは何の仲間？',src='資料：熊本県',note=nt(SEROW(),'映像：Wikimedia Commons（CC BY-SA）',PH)),
 L(Z,'ニホンカモシカ。名前にシカって入ってる。シカ！','ニホンカモシカ\n名前に「シカ」って入ってる。シカ！',clip=SEROW(4.0,C('@serow_2',cx=.52,cy=.4,z=1.5),z=1.2),miss=True,src='資料：熊本県',note=nt(SEROW(),'映像：Wikimedia Commons（CC BY-SA）',PH)),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=C('@serow_0',cy=.5),gap=0.1,reach=2,src='資料：熊本県',note=PH),
 L(K,'ウシの仲間です。','ウシの仲間です',clip=C('@serow_4',cy=.32,z=1.05),cap='ウシ科',pay=True,capx=480,src='資料：熊本県',note=PH),
 L(Z,'また名前に、だまされた！','また名前に、だまされた！',clip=C('@serow_4',cy=.3,z=1.5),src='資料：熊本県',note=PH),
 L(K,'シカの角は毎年生えかわる。カモシカの角は、一生そのまま。','シカの角は毎年生えかわる\nカモシカの角は、一生そのまま',clip=SEROW(8.0,C('@serow_9',cx=.32,cy=.45,z=2.0),z=1.15),src='資料：熊本県',note=nt(SEROW(),'映像：Wikimedia Commons（CC BY-SA）',PH)),
 L(K,'日本固有で、国の特別天然記念物。動物の、国宝みたいなものだ。','日本固有で、国の特別天然記念物\n動物の「国宝」みたいなもの',clip=C('@serow_9',cy=.55),capx=1330,cap='動物の\n国宝',pay=True,src='資料：熊本県',note=PH),
 # オオサンショウウオ
 L(K,'国宝クラスを、もう1匹。川の底に、岩がある。','国宝クラスを、もう1匹\n川の底に、岩がある',clip=C('@salam_2',cy=.5),ch='川の底の岩',src='資料：環境省・兵庫県',note=PH),
 L(Z,'ただの岩じゃん。','ただの岩じゃん',clip=C('@salam_2',cx=.62,cy=.48,z=1.4),src='資料：環境省・兵庫県',note=PH),
 L(K,'目、合ってるよ。','目、合ってるよ',clip=C('@salam_2',cx=.72,cy=.5,z=2.4),reach=1,src='資料：環境省・兵庫県',note=PH),
 L(Z,'ひえっ！','ひえっ！',clip=C('@salam_1',cy=.5),pay=True,cap='生きてる',src='資料：環境省・兵庫県',note=PH),
 L(K,'オオサンショウウオ。世界最大級の両生類で、日本固有。','オオサンショウウオ\n世界最大級の両生類で、日本固有',clip=C('@salam_0',cy=.62,z=1.1),src='資料：環境省・兵庫県',note=PH),
 L(K,'日本記録は、150.5センチ。小学6年生の平均身長より、長い。','日本記録は、150.5cm\n小学6年生の平均身長より長い',clip=C('@salam_4',cy=.45),cap='150.5cm',pay=True,src='資料：兵庫県・学校保健統計（目安）',note=PH),
 L(K,'飼われていたものは、60年以上生きた。','飼われていたものは\n60年以上生きた',clip=C('@salam_7',cy=.55),src='資料：環境省',note=PH),
 L(Z,'川に、おじいちゃんいる。','川に、おじいちゃんいる',clip=C('@salam_0',cy=.62,z=1.5),src='資料：環境省',note=PH),
 # 島
 L(K,'ここから、もっとせまくなる。日本でも、この島だけ。','ここから、もっとせまくなる\n日本でも、この島だけ',clip=C('forest',6.0),fx='map',pts=[('奄美大島・徳之島',129.3,28.2,''),('沖縄島の北部',128.2,26.75,'')]+([('西表島',123.82,24.34,'')] if LC.have('catv') else []),ch='この島だけの動物'),
 L(K,'耳の短い、黒いウサギ。奄美大島と徳之島の、2つの島だけ。','耳の短い、黒いウサギ\n奄美大島と徳之島の、2つの島だけ',clip=C('@amami_5',cy=.42),cap='2つの島\nだけ',capx=1420,pay=True,src='資料：環境省（アマミノクロウサギ）',note=PH),
 L(K,'近い親せきは、今の大陸にはもういない。','近い親せきは\n今の大陸にはもういない',clip=C('@amami_1',cy=.5),src='資料：環境省（アマミノクロウサギ）',note=PH),
 L(Z,'最後の生き残り…。','最後の生き残り…',clip=C('@amami_0',cy=.5),src='資料：環境省（アマミノクロウサギ）',note=PH),
 L(K,'次は、赤い足の鳥。ヤンバルクイナ。沖縄島の北だけ。','次は、赤い足の鳥。ヤンバルクイナ\n沖縄島の北だけ',clip=KUI(4,C('@kuina_5',cx=.5,cy=.5)),src='資料：環境省（ヤンバルクイナ）',note=nt(KUI(),CC,PH)),
 L(Z,'鳥なら、飛んで外国行けるじゃん。','鳥なら、飛んで\n外国行けるじゃん',clip=KUI(12),miss=True,src='資料：環境省（ヤンバルクイナ）',note=nt(KUI(),CC,PH)),
 L(K,'飛べない。日本でただ1種の、飛べない鳥。','飛べない\n日本でただ1種の、飛べない鳥',clip=KUI(24,C('@kuina_3',cy=.42)),capx=430,cap='飛べない\n鳥',pay=True,src='資料：環境省（ヤンバルクイナ）',note=nt(KUI(),CC,PH)),
 L(K,'しかも、新種とわかったのは1981年。わりと最近だ。','しかも、新種とわかったのは1981年\nわりと最近',clip=C('@kuina_12',cy=.45),src='資料：環境省（ヤンバルクイナ）',note=PH),
 L(Z,'え、それまで、だれも気づかなかったの？','え、それまで\nだれも気づかなかったの？',clip=C('@kuina_0',cx=.5,cy=.55,z=1.1),src='資料：琉球新報',note=PH),
 L(K,'地元の人は、ヤマドゥイって呼んで、知ってた。','地元の人は「ヤマドゥイ」って呼んで\n知ってた',clip=KUI(40,C('@kuina_2',cy=.5)),src='資料：琉球新報',note=nt(KUI(),CC,PH)),
 L(Z,'地元、最強。','地元、最強',clip=KUI(48,C('@kuina_14',cx=.78,cy=.42,z=1.7)),src='資料：琉球新報',note=nt(KUI(),CC,PH)),
]
if LC.have('catv'): S+=[
 L(K,'そして西表島に、約100頭だけ。イリオモテヤマネコ。','そして西表島に、約100頭だけ\nイリオモテヤマネコ',clip=CAT(2),cap='約100頭',pay=True,src='資料：環境省（西表野生生物保護センター）',note=CC),
 L(K,'アジアのヤマネコの仲間が、島で独自に進化した。','アジアのヤマネコの仲間が\n島で独自に進化した',clip=CAT(9),src='資料：国土交通省 多言語解説',note=CC),
 L(Z,'100頭って、うちの学校より少ない。','100頭って\nうちの学校より少ない',clip=CAT(16),src='資料：環境省（西表野生生物保護センター）',note=CC),
]
S+=[
 # 数字
 L(K,'お待たせ。いちばんやばい数字、行くよ。','お待たせ\nいちばんやばい数字、行くよ',clip=C('shibuya',0),ch='日本だけの動物は何割？',src='資料：環境省'),
 L(K,'陸の哺乳類99種のうち、日本にしかいないのは？','陸の哺乳類99種のうち\n日本にしかいないのは？',clip=C('forest',9.0),fx='grid',grid=(99,0,'日本'),src='資料：環境省'),
 L(Z,'うーん、5種！','うーん、5種！',clip=C('forest',9.0),fx='grid',grid=(99,5,'日本'),miss=True,src='資料：環境省'),
 L(K,'39種。ざっと4割だ。','39種。ざっと4割',clip=C('forest',9.0),fx='grid',grid=(99,39,'日本'),pay=True,reach=None,src='資料：環境省'),
 L(Z,'4割！？おおっ！','4割！？多っ！',clip=C('forest',9.0),fx='grid',grid=(99,39,'日本'),src='資料：環境省'),
 L(K,'じゃあ、同じ島国のイギリスは？3秒で予想して。','じゃあ、同じ島国のイギリスは？\n3秒で予想して',clip=C('uk',0),src='資料：環境省'),
 L(K,'さん、に、いち。','3、2、1',clip=C('uk',4.0),fx='count',src='資料：環境省'),
 L(Z,'島国だから、うちと同じで、4割！','島国だから、うちと同じで、4割！',clip=C('uk',6.0),miss=True,src='資料：環境省'),
 L(K,'と思うじゃん？','…と思うじゃん？',clip=C('uk',8.5),gap=0.1,reach=2,src='資料：環境省'),
 L(K,'ゼロ。1種も、いない。','ゼロ。1種も、いない',clip=C('uk',10.0),cap='0種',pay=True,big=True,src='資料：環境省（イギリス本土の陸の哺乳類48種）'),
 L(Z,'ゼロ！？なんで！？','ゼロ！？なんで！？',clip=C('uk',12.0,z=1.2),src='資料：環境省（イギリス本土の陸の哺乳類48種）'),
 L(K,'氷河期に、イギリスは氷で、すみかが大きくこわれた。','氷河期に、イギリスは氷で\nすみかが大きくこわれた',clip=C('uk',14.0),src='資料：環境省'),
 L(K,'日本は南北に長いから、寒くなったら南へ、暑くなったら山や北へ、逃げられた。','日本は南北に長いから、寒くなったら南へ\n暑くなったら山や北へ、逃げられた',clip=C('forest',4.0),fx='map',pts=[],arrow=True,cap=None,pay=True,src='資料：環境省'),
 L(Z,'細長くて、よかった！','細長くて、よかった！',clip=C('forest',4.0),fx='map',pts=[],arrow=True,src='資料：環境省'),
 L(K,'両生類にいたっては、約8割が日本だけ。','両生類にいたっては\n約8割が日本だけ',clip=pick(C('newtv',0),C('@imori_4',cy=.5)),cap='約8割',pay=True,src='資料：環境省',note=nt(pick(C('newtv',0),C('@imori_4')),'映像：アカハライモリ（CC BY-SA）',PH)),
 L(K,'田んぼにいるアカハライモリも、その1匹。','田んぼにいるアカハライモリも\nその1匹',clip=pick(C('newtv',5),C('@imori_8',cy=.5)),src='資料：環境省',note=nt(pick(C('newtv',0),C('@imori_4')),'映像：アカハライモリ（CC BY-SA）',PH)),
 L(Z,'世界の宝が、田んぼにいた。','世界の宝が、田んぼにいた',clip=pick(C('newtv',9,z=1.2),C('@imori_4',cy=.5,z=1.3)),src='資料：環境省',note=nt(pick(C('newtv',0),C('@imori_4')),'映像：アカハライモリ（CC BY-SA）',PH)),
 # まとめ
 L(K,'だから、いなくなったら、世界からいなくなる。','だから、日本からいなくなったら\n世界からいなくなる',clip=C('snow1',14.5),ch='まとめ',cap='日本で消えたら\n世界から消える',capx=1300,pay=True),
 L(Z,'…裏山のタヌキに、もっとやさしくする。','…裏山のタヌキに\nもっとやさしくする',clip=TANU(5.0,C('@tanuki_15',cx=.5,cy=.5,z=1.5)),note=nt(TANU(),'映像：東武動物公園（CC BY-SA）',PH)),
 L(K,'えさは、あげちゃだめ。','えさは、あげちゃだめ',clip=C('@tanuki_14',cy=.45),gap=0.4,note=PH),
 L(Z,'じゃあボクは？日本だけ？','じゃあボクは？\n日本だけ？',clip=C('deer2',22.0)),
 L(K,'ちゃるめらは、世界に1頭だけ。','ちゃるめらは\n世界に1頭だけ',clip=C('snow2',5.0,cx=.48,cy=.4,z=1.3),gap=0.5),
 L(K,'きみが見たことあるのは、どれ？コメントで教えて。','きみが見たことあるのは、どれ？\nコメントで教えて',clip=C('snow1',0.5)),
]
END=12.0
def build():
    sr=24000; t=0.15; chunks=[]
    for i,Ln in enumerate(S):
        f=f'/tmp/claude-0/jp_{i}.wav'; d=eng.tts(Ln['say'],13 if Ln['w']==K else 3,f,1.06 if Ln['w']==K else 1.15)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        Ln['t0']=t; Ln['t1']=t+d; chunks.append((t,a)); t+=d+Ln.get('gap',0.18)
    body=t+0.3
    f='/tmp/claude-0/jp_end.wav'; d=eng.tts('ほかの動画も、見てみてね。',3,f,1.15)
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
    chunks.append((body+0.6,a))
    tot=body+END; buf=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in chunks: i=int(t0*sr); buf[i:i+len(a)]+=a
    with wave.open('/tmp/jpn_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(buf,-32768,32767).astype(np.int16).tobytes())
    json.dump({'body':body,'tot':tot,'t0':[x['t0'] for x in S],'t1':[x['t1'] for x in S]},open('/tmp/claude-0/jp_times.json','w'))
    return body,tot
def load_times():
    j=json.load(open('/tmp/claude-0/jp_times.json'))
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

_G=json.load(open('/home/claude/jpn/ne.json')); POL={'JP':[],'X':[]}
for f in _G['features']:
    g=f['geometry']; ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    k='JP' if f['properties']['ADMIN']=='Japan' else 'X'
    for p in ps:
        a=np.array(p[0]); 
        if a[:,0].max()>112 and a[:,0].min()<152 and a[:,1].max()>18 and a[:,1].min()<52: POL[k].append(a)
def proj(lo,la): s=27.5; return 520+(lo-122.5)*s*0.80, 60+(46.0-la)*s*1.13
MAPI=None
def mapimg():
    global MAPI
    if MAPI is None:
        im=Image.new('RGB',(W*2,H*2),(16,34,58)); q=ImageDraw.Draw(im)
        for k,c in (('X',(44,60,78)),('JP',(226,232,240))):
            for a in POL[k]:
                P=[tuple(2*v for v in proj(x,y)) for x,y in a]
                if len(P)>2: q.polygon(P,fill=c)
        MAPI=im.resize((W,H),Image.LANCZOS).convert('RGBA')
    return MAPI
def draw_map(fr,Ln,lt,k):
    m=mapimg(); fr.alpha_composite(Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),m,0.96*k)); d=ImageDraw.Draw(fr)
    for i,(nm,lo,la,sub) in enumerate(Ln.get('pts',[])):
        u=ease((lt-0.35-i*0.45)/0.35)
        if u<=0: continue
        x,y=proj(lo,la); r=16*u; pr=(lt*1.1)%1; R=20+pr*60
        d.ellipse((x-R,y-R,x+R,y+R),outline=(255,90,90),width=max(1,int(6*(1-pr)))); d.ellipse((x-r,y-r,x+r,y+r),fill=RED,outline='white',width=4)
        lx=x+60 if x<1000 else x+50; d.text((lx,y),nm,font=F(44*u),fill='white',anchor='lm',stroke_width=6,stroke_fill='black')
        if sub: d.text((lx,y+62),sub,font=F(60*u),fill=RED,anchor='lm',stroke_width=9,stroke_fill='black')
    if Ln.get('arrow'):
        if k==1 and Ln['w']==Z: lt=99
        for (a,b,c,nm) in (((141.5,41.5),(131.5,32.0),(120,190,255),'寒いとき → 南へ'),((133.5,33.0),(142.8,43.3),(255,120,100),'暑いとき → 山や北へ')):
            o=0 if nm[0]=='寒' else 1; u=ease((lt-0.3-o*1.3)/1.0)
            if u<=0: continue
            sh=-90 if o==0 else 90; x0,y0=proj(*a); x1,y1=proj(*b); x0+=sh;x1+=sh; x2=x0+(x1-x0)*u; y2=y0+(y1-y0)*u
            d.line((x0,y0,x2,y2),fill=c,width=22); an=math.atan2(y1-y0,x1-x0)
            d.polygon([(x2+46*math.cos(an),y2+46*math.sin(an)),(x2+34*math.cos(an+2.2),y2+34*math.sin(an+2.2)),(x2+34*math.cos(an-2.2),y2+34*math.sin(an-2.2))],fill=c)
            d.text((430,300) if o==0 else (1380,560),nm,font=F(56),fill=c,anchor='mm',stroke_width=8,stroke_fill='black')
def draw_grid(fr,Ln,lt,k):
    fr.alpha_composite(Image.new('RGBA',(W,H),(10,14,26,int(205*k)))); d=ImageDraw.Draw(fr); n,m,nm=Ln['grid']; cols=20
    prev=Ln.get('gprev',0); hit=round(prev+(m-prev)*ease((lt-0.1)/1.1)) if m>=prev else m
    for i in range(n):
        x=420+(i%cols)*57; y=215+(i//cols)*78; on=i<hit; r=24
        d.ellipse((x-r,y-r,x+r,y+r),fill=RED if on else (120,130,150),outline='white' if on else None,width=3)
    d.text((420-24,130),f'{nm}の陸の哺乳類 {n}種',font=F(50),fill='white',anchor='lm',stroke_width=6,stroke_fill='black')
    if m: d.text((1500,130),f'日本だけ {hit}種',font=F(66),fill=RED,anchor='rm',stroke_width=9,stroke_fill='black')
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
        ENDBG=LC.get(('snow2',2.0,.5,.5,1.0,1.0),0,W,H).filter(ImageFilter.GaussianBlur(18)); ENDBG=Image.blend(ENDBG,Image.new('RGB',(W,H),(10,10,18)),0.55)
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
        with wave.open('/tmp/jpn_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(s2); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
        eng.mix('jpn',tot,'/home/claude/bgm/Investigations_loop.wav','/tmp/claude-0/jpn_mix.m4a')
        print('body',body,'tot',tot)
        CHS=[(x['t0'],x['ch']) for x in S if x.get('ch')]
        print(json.dumps(CHS,ensure_ascii=False))
    elif cmd=='snap':
        body,tot=load_times()
        for tt in sys.argv[2:]: frame(float(tt),body,tot).save(f'/tmp/claude-0/jp_{tt}.jpg')
    elif cmd=='seg':
        body,tot=load_times(); a,bb,out=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        bb=min(bb,tot)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(int(round(a*FPS)),int(round(bb*FPS))): p.stdin.write(frame(i/FPS,body,tot).tobytes())
        p.stdin.close(); p.wait(); print('ok',out)
