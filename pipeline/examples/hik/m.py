import sys, wave, json
sys.path.insert(0, '/home/claude/hik')
import eng
eng.W, eng.H = 1920, 1080
from hk import *
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'hkm'
WORLD = (30, 135, -42, 63)
SOM = (38, 72, -6, 28)
JAVA = (94, 128, -26, 8)
LSOM = [(45.5, 6.0, 'ソマリア'), (64.0, 18.5, 'アラビア海'), (58.0, -2.0, 'インド洋')]
LJAVA = [(110.0, -6.8, 'ジャワ島'), (113.0, -18.0, 'インド洋'), (117.0, 2.0, 'ボルネオ島')]
LWORLD = [(60.0, 20.0, 'アラビア海'), (78.0, -15.0, 'インド洋'), (110.0, -12.5, 'ジャワ島の南'), (46.0, 4.0, 'ソマリア')]
PSOM = (53.5, 9.0); PJAVA = (111.0, -9.5)
SEA = dict(sea=1, g=1.0, ship=True)
V = lambda a, b: ('voy', a, b)
lines = [
    # --- フック（0秒で結論の手前：白い海の絵）
    dict(emo='smug', spk=K, say='夜の海が、地平線まで、真っ白に光った。', sub='夜の海が 地平線まで\n真っ白に光った', **SEA, cap='海が\n真っ白', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、雪！？海の上に！？', sub='え、雪！？\n海の上に！？', **SEA),
    dict(spk=K, say='あなたの船は、この光の中を、走り続けた。', sub='あなたの船は\nこの光の中を走り続けた', **SEA, hud=V(0, 0.15)),
    dict(spk=K, say='問題。抜けるまで、何時間かかった？', sub='問題　抜けるまで\n何時間かかった？', **SEA, cap='何時間？', capdy=-250),
    dict(spk=K, say='1時間？3時間？6時間？', sub='1時間？ 3時間？\n6時間？', **SEA, cap='1？3？6？', capdy=-250),
    dict(emo='smug', spk=K, say='3秒で決めて。', sub='3秒で決めて', **SEA, fx='count', gap=3.1),
    dict(emo='think', spk=Z, say='ラーメンがのびる前に抜けたい！1時間！', sub='ラーメンが伸びる前に\n抜けたい！1時間！', **SEA),
    dict(emo='smug', spk=K, say='答えは…', sub='答えは…', **SEA, hud=V(0.15, 0.6), gap=0.5),
    dict(spk=K, say='6時間。', sub='6時間', **SEA, hud=V(0.6, 1.0), cap='6時間', capdy=-250, react='surprise', big=True),
    dict(emo='surprise', spk=Z, say='6時間！？ラーメン、6杯のびる！', sub='6時間！？\nラーメン6杯伸びる！', **SEA, hud=V(1, 1)),
    dict(spk=K, say='走った距離は、ひゃくよんじゅうろっキロ。', sub='走った距離は\n146km', **SEA, cap='146km', capdy=-250),
    dict(spk=K, say='東京から、静岡くらいまで、ずっと白い海。', sub='東京から静岡くらいまで\nずっと白い海', **SEA),
    dict(emo='scared', spk=Z, say='どこまで行っても、白…', sub='どこまで行っても\n白…', sea=1, g=1.0, ship=False),
    dict(emo='smug', spk=K, say='しかもこのあと、もっと大きいのが出てくる。', sub='しかもこのあと\nもっと大きいのが出てくる', **SEA),
    # --- どこ？
    dict(emo='think', spk=Z, say='これ、どこの海？', sub='これ、どこの海？', map=WORLD, labels=LWORLD[:2], ch='白い海はどこに出た？', hud=('text', '1995年1月25日', 'インド洋・夜')),
    dict(spk=K, say='1995年1月。アフリカの、ソマリアの沖。', sub='1995年1月\nアフリカ・ソマリアの沖', map=SOM, labels=LSOM, pins=[PSOM], cap='ソマリアの沖', capdy=270),
    dict(spk=K, say='1隻の船が、夜の海で出会った。', sub='1隻の船が\n夜の海で出会った', img='ship1.jpg', note='写真は夜の貨物船（イメージ）'),
    dict(spk=K, say='船の記録には、こう書いてある。', sub='船の記録には\nこう書いてある', img='ship2.jpg', focus=(0.3, 0.5), note='写真は夜の貨物船（イメージ）'),
    dict(spk=K, say='雪の原っぱの上を、走っているみたい。', sub='「雪の原っぱの上を\n走っているみたい」', sea=1, g=1.0, ship=True, cap='雪の原っぱ', capdy=-250),
    dict(emo='think', spk=Z, say='白い海…ミルク？飲める？', sub='白い海…ミルク？\n飲める？', sea=1, g=1.0),
    dict(emo='normal', spk=K, say='飲まない。', sub='飲まない。', sea=1, g=1.0, gap=0.25),
    dict(spk=K, say='でも名前は、ミルキーシー。ミルクの海。', sub='でも名前は「ミルキーシー」\nミルクの海', sea=1, g=1.0, cap='ミルキーシー', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='ほんとにミルクだった！', sub='本当にミルクだった！', sea=1, g=1.0),
    # --- ふつうの光る海とちがう
    dict(emo='think', spk=Z, say='光る海って、波が青くキラキラするやつでしょ？', sub='光る海って 波が\n青くキラキラするやつでしょ？', img='biolum1.jpg', ch='青い光る海と何がちがう？', note='写真は青く光る波（夜光虫など）'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='biolum1.jpg', zoom=(1.3, 1.3), flash=True, gap=0.2),
    dict(spk=K, say='青い光は、波でゆれた時だけ、パッと光る。', sub='青い光は 波でゆれた時だけ\nパッと光る', sea=1, g=0.0, blue=True, noimg=False),
    dict(spk=K, say='ミルキーシーは、白っぽい光が、ずっと続く。', sub='ミルキーシーは\n白っぽい光がずっと続く', sea=1, g=(0.0, 1.0), cap='ずっと光る', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='つけっぱなしの電気！', sub='つけっぱなしの電気！', sea=1, g=1.0),
    # --- 宇宙から
    dict(spk=K, say='こういう報告は、1915年から235回。', sub='こういう報告は\n1915年から235回', img='ship1.jpg', focus=(0.7, 0.5), ch='宇宙から撮れる？', cap='235回', capdy=250, hud=('text', '報告 235回', '1915年から')),
    dict(spk=K, say='でも、ほとんどが船の人の話だけ。写真もない。', sub='でもほとんどが\n船の人の話だけ 写真もない', img='andaman.jpg', note='写真は夜のインド洋（アンダマン海）'),
    dict(emo='surprise', spk=Z, say='じゃあ、宇宙から撮れば一発じゃん！', sub='じゃあ宇宙から\n撮れば一発じゃん！', img='iss_night.jpg', focus=(0.6, 0.5)),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='iss_night.jpg', zoom=(1.3, 1.3), flash=True, gap=0.2),
    dict(spk=K, say='光が、暗すぎる。月の光の、100分の1から1000分の1。', sub='光が暗すぎる\n月の光の100〜1000分の1', img='iss_night.jpg', focus=(0.7, 0.5), cap='月の\n1000分の1', capdy=-30),
    dict(emo='scared', spk=Z, say='暗っ！見えないじゃん…', sub='暗っ！\n見えないじゃん…', img='iss_night.jpg', dark=0.5),
    dict(spk=K, say='そこで研究者は、夜を見る特別な衛星の、昔の記録をさがした。', sub='夜を見る特別な衛星の\n記録をさがした', img='sat_moon.jpg', note='夜を見る衛星の画像（月明かりの海。NOAA）'),
    dict(spk=K, say='そして、見つけた。', sub='そして、見つけた', map=SOM, labels=LSOM, pins=[PSOM], gap=0.4),
    dict(spk=K, say='ソマリアの沖に、白く光る形。3晩続けて。', sub='ソマリアの沖に白く光る形\n3晩続けて', map=SOM, labels=LSOM, blobs=[(PSOM[0], PSOM[1], 0.07, 0.035, 1)], grow=True, cap='3晩', capdy=-270, react='surprise', big=True),
    dict(spk=K, say='広さは、約1万5400平方キロメートル。岩手県くらい。', sub='広さは約1万5400km²\n岩手県くらい', map=SOM, labels=LSOM, blobs=[(PSOM[0], PSOM[1], 0.07, 0.035, 1)], cap='岩手県くらい', capdy=-270),
    dict(emo='surprise', spk=Z, say='岩手県が、まるごと光ってる！？', sub='岩手県が\nまるごと光ってる！？', areas=[('岩手県', 15275, '約1.5万km²', (120, 140, 160)), ('白い海', 15400, '約1.5万km²', (215, 240, 240))]),
    dict(emo='smug', spk=K, say='じゃあ、何が光ってると思う？', sub='じゃあ、何が\n光ってると思う？', sea=1, g=1.0),
    # --- 正体
    dict(emo='think', spk=Z, say='クラゲ？それとも、海の底のライト？', sub='クラゲ？それとも\n海の底のライト？', sea=1, g=1.0, ch='光っているのは何？', hud=('text', '光っているのは？', 'ソマリアの沖・1995年')),
    dict(spk=K, say='正体は、たぶん細菌。目に見えない、小さな生き物。', sub='正体は たぶん細菌\n目に見えない小さな生き物', img='flask.jpg', focus=(0.5, 0.6), cap='細菌', capdy=-250, react='surprise'),
    dict(spk=K, say='これは、光る細菌を育てたびん。', sub='これは\n光る細菌を育てたびん', img='flask.jpg', focus=(0.5, 0.7), note='光る細菌のびん（研究室）'),
    dict(emo='surprise', spk=Z, say='ほんとに光ってる！', sub='本当に光ってる！', img='flask.jpg', zoom=(1.25, 1.35), focus=(0.4, 0.75)),
    dict(spk=K, say='でも、1匹だけだと、ほぼ光らない。', sub='でも 1匹だけだと\nほぼ光らない', qs=1),
    dict(emo='think', spk=Z, say='え、じゃあどうやって？', sub='え、じゃあ\nどうやって？', qs=1),
    dict(spk=K, say='仲間がどんどん集まって、', sub='仲間がどんどん集まって', qs=2, gap=0.05),
    dict(spk=K, say='1ミリリットルに約1億匹をこえると、そろって光り出す。', sub='1mLに約1億匹をこえると\nそろって光り出す', qs=3, cap='1mLに\n約1億匹', capdy=-200, react='surprise'),
    dict(emo='surprise', spk=Z, say='合図して、いっせいに光るの！？', sub='合図して\n一斉に光るの！？', qs=3),
    dict(spk=K, say='出す物質のこさで、仲間の数を感じとっていると考えられている。', sub='出す物質の濃さで\n仲間の数を感じとる', qs=3),
    dict(spk=K, say='ソマリアの沖で光っていた細菌は、約よんひゃくがい匹。', sub='ソマリアの沖で光っていた細菌は\n約400垓匹', sea=1, g=1.0, cap='約400垓匹', capdy=-250, ch='細菌は何匹？', big=True),
    dict(emo='think', spk=Z, say='がい…？ニンジン何本分？', sub='垓…？\nニンジン何本分？', sea=1, g=1.0, carrot='up'),
    dict(emo='normal', spk=K, say='数えなくていい。', sub='数えなくていい。', sea=1, g=1.0, carrot='down', gap=0.25),
    dict(spk=K, say='4のあとに、ゼロが22個。地球の人間の、約5兆倍。', sub='4のあとにゼロが22個\n地球の人間の約5兆倍', sea=1, g=1.0, cap='人間の\n約5兆倍', capdy=-200, react='surprise'),
    dict(emo='scared', spk=Z, say='5兆倍…海、細菌だらけ…', sub='5兆倍…\n海、細菌だらけ…', sea=1, g=1.0),
    dict(emo='think', spk=Z, say='でも、なんで光るの？目立ったら食べられちゃう。', sub='でも なんで光るの？\n目立ったら食べられちゃう', img='flask.jpg', focus=(0.5, 0.6)),
    dict(emo='smug', spk=K, say='それが、ねらいかもしれない。', sub='それが\n狙いかもしれない', img='flask.jpg', focus=(0.5, 0.4)),
    dict(spk=K, say='光ると、小さな生き物や魚に食べられやすくなる。', sub='光ると 小さな生き物や\n魚に食べられやすくなる', img='biolum2.jpg', note='写真は光る生き物（イメージ）'),
    dict(spk=K, say='魚のおなかは、細菌にとって、栄養たっぷりの家。', sub='魚のおなかは 細菌にとって\n栄養たっぷりの家', img='biolum2.jpg', zoom=(1.2, 1.3), cap='わざと\n食べられる？', capdy=-30, react='surprise'),
    dict(emo='surprise', spk=Z, say='食べられに行くの！？ボクは、ニンジンに食べられたくない！', sub='食べられに行くの！？\nボクはニンジンに食べられたくない！', img='biolum2.jpg', zoom=(1.3, 1.3)),
    dict(emo='normal', spk=K, say='ニンジンは、食べない。', sub='ニンジンは食べない。', img='biolum2.jpg', zoom=(1.3, 1.3), gap=0.3),
    # --- 2019年
    dict(emo='smug', spk=K, say='そして、いちばん大きいのが、これ。', sub='そして いちばん\n大きいのが、これ', map=WORLD, labels=LWORLD, pins=[PSOM, PJAVA], ch='いちばん大きい白い海', hud=('text', '2019年7月〜9月', 'ジャワ島の南')),
    dict(spk=K, say='2019年、インドネシア、ジャワ島の南。', sub='2019年\nインドネシア・ジャワ島の南', map=JAVA, labels=LJAVA, pins=[PJAVA]),
    dict(emo='think', spk=Z, say='また岩手県くらい？', sub='また岩手県くらい？', map=JAVA, labels=LJAVA, pins=[PJAVA]),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', map=JAVA, labels=LJAVA, flash=True, gap=0.2),
    dict(spk=K, say='約10万平方キロメートル。アイスランドの国くらい。', sub='約10万km²\nアイスランドの国くらい', map=JAVA, labels=LJAVA, blobs=[(PJAVA[0] + 0.5, PJAVA[1] - 1.0, 0.2, 0.11, 1)], grow=True, cap='アイスランド\nくらい', capdy=-250, react='surprise', big=True),
    dict(emo='surprise', spk=Z, say='国！？岩手県の6こ分以上！', sub='国！？\n岩手県の6個分以上！', areas=[('1995年', 15400, '約1.5万km²', (190, 215, 220)), ('2019年', 100000, '約10万km²', (225, 248, 248))]),
    dict(spk=K, say='しかも、45夜以上、光り続けた。', sub='しかも\n45夜以上 光り続けた', img='java_iss.jpg', cap='45夜以上', capdy=-250, note='宇宙から見たジャワ島付近の夜（NASA）'),
    dict(emo='scared', spk=Z, say='1か月半、ずっと白い海…', sub='1か月半\nずっと白い海…', sea=1, g=1.0, ship=False),
    # --- 中に入ったヨット
    dict(spk=K, say='そして、この中を、本当に走ったヨットがいた。', sub='この中を 本当に\n走ったヨットがいた', sea=1, g=1.0, ship=True, ch='白い海を走ったヨット', hud=V(0, 0)),
    dict(spk=K, say='長さ16メートル。8月2日の夜から、夜明けまで、約8時間。', sub='長さ16m　8月2日の夜から\n夜明けまで約8時間', sea=1, g=1.0, ship=True, cap='約8時間', capdy=-250, hud=('text', '2019年8月2日', 'ヨットが約8時間')),
    dict(spk=K, say='船の記録には、雪の上を走っているみたい、と書いてある。', sub='記録には「雪の上を\n走っているみたい！」', sea=1, g=1.0, ship=True),
    dict(emo='think', spk=Z, say='船が走ったら、波でもっと光るでしょ？', sub='船が走ったら\n波でもっと光るでしょ？', sea=1, g=1.0, ship=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', sea=1, g=1.0, ship=True, flash=True, gap=0.2),
    dict(spk=K, say='船のうしろの波は、まわりと同じ明るさ。', sub='船の後ろの波は\nまわりと同じ明るさ', sea=1, g=1.0, ship=True),
    dict(spk=K, say='船の前の波は、むしろ、暗く見えた。', sub='船の前の波は\nむしろ暗く見えた', sea=1, g=1.0, ship=True, bow=True, cap='前の波が\n暗い', capdy=-250, react='surprise'),
    dict(emo='scared', spk=Z, say='なにそれ…ちょっと怖い…', sub='なにそれ…\nちょっと怖い…', sea=1, g=1.0, ship=True, bow=True),
    dict(spk=K, say='船長は、光が水の約10メートルしたから来ているように見えた、と話している。', sub='船長「光は 水の\n約10m下から来ているみたい」', sea=1, g=1.0, ship=True, bow=True),
    dict(spk=K, say='光は、目にやさしい、光るシールのような色。', sub='目にやさしい\n光るシールのような色', sea=1, g=1.0, ship=False),
    # --- いま
    dict(spk=K, say='衛星で見つかった白い海は、2012年から2021年で、12回。', sub='衛星で見つかった白い海は\n2012〜2021年で12回', img='sat_moon.jpg', ch='いま、わかっていること', cap='12回', capdy=250, hud=('text', '衛星で12回', '2012〜2021年')),
    dict(spk=K, say='でも、海の中で調べられたことは、ほとんどない。', sub='でも 海の中で調べられたことは\nほとんどない', img='andaman.jpg', focus=(0.4, 0.5)),
    dict(emo='think', spk=Z, say='じゃあ、まだ謎だらけ？', sub='じゃあ\nまだ謎だらけ？', img='andaman.jpg', focus=(0.6, 0.5)),
    dict(spk=K, say='そう。だから今は、衛星で見つけたら、すぐ船が向かえるようにしようとしている。', sub='衛星で見つけたら\nすぐ船が向かえるように', img='iss_city.jpg', note='宇宙から見た夜の地球（NASA）'),
    # --- オチ
    dict(emo='smug', spk=K, say='夜の海を、真っ白にしていたのは、目に見えない細菌、よんひゃくがい匹。', sub='夜の海を真っ白にしたのは\n目に見えない細菌 400垓匹', **SEA, ch='白い海を走ってみたい？', cap='細菌\n400垓匹', capdy=-200),
    dict(emo='surprise', spk=Z, say='へぇ〜って言った？', sub='へぇ〜って言った？', **SEA),
    dict(spk=K, say='白い海の上、走ってみたい？', sub='白い海の上\n走ってみたい？', **SEA),
    dict(spk=K, say='行きたいなら1、こわいなら2で、コメントしてね。', sub='行きたいなら1\n怖いなら2でコメント', **SEA, cap='行きたい＝1\n怖い＝2', capdy=-200),
    dict(spk=K, say='深い海が気になったら、マリアナ海溝の動画も見てね。', sub='深い海が気になったら\nマリアナ海溝の動画も見てね', img='andaman.jpg'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', img='andaman.jpg', endscreen=True, gap=0.1),
]
for L in lines:
    if L['spk'] == Z and 'speed' not in L: L['speed'] = 1.15
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'count':
    print(len(lines), sum(1 for L in lines if L['spk'] == Z)); sys.exit()
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'kana':
    import urllib.request, urllib.parse
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for L in lines:
        q = json.loads(op.open(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(L["say"])}&speaker={L["spk"]}', method='POST')).read())
        print(L['say'], '→', q['kana'])
    sys.exit()
voice_total = build_voice(lines, TAG)
END0 = lines[-1]['t0']; total = END0 + 12.0
with wave.open(f'/tmp/{TAG}_voice.wav') as w_: sr = w_.getframerate(); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16)
a = np.concatenate([a, np.zeros(max(0, int((total + 1) * sr) - len(a)), np.int16)])
with wave.open(f'/tmp/{TAG}_voice.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(a.tobytes())
sr = 48000; buf = np.zeros(int((total + 1) * sr), np.float32)
def put(t, s): i = int(t * sr); buf[i:i + len(s)] += s[:len(buf) - i]
x = np.arange(int(0.25 * sr)) / sr
pop = (np.sin(2 * np.pi * 587.3 * x) * np.exp(-x * 18) * np.minimum(1, x / 0.004) * 0.10).astype(np.float32)
x2 = np.arange(int(0.12 * sr)) / sr
tick = (np.sin(2 * np.pi * 784 * x2) * np.exp(-x2 * 30) * np.minimum(1, x2 / 0.004) * 0.08).astype(np.float32)
for L in lines:
    if 'cap' in L or L.get('flash'): put(L['t0'] + (0 if L is lines[0] else 0.2), pop)
    if L.get('fx') == 'count':
        for kk in range(3): put(L['t1'] + kk, tick)
aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
mix(TAG, total, '/home/claude/bgm/Investigations.mp3', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (8, 18, 30)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(13, 26, 40))

def scene(t, L):
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 1000, 30, 1880, 210, lines, t, 64)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 238, 1890, 244), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 700, 1040, 1880 - hakase.width, 380, 88, 1010, 860, sx=1440)
    text_c(d, (CX, 1003), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(170, 175, 180), stroke=0)
    text_c(d, (CX, 1035), '※白い海の絵・地図の光はイメージ。数字は目安（Miller ほか 2005・2021・2022）', 20, fill=(150, 155, 160), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        b = sea_scene(0, dict(t0=0, g=1.0, noimg=True), (W, H)).filter(ImageFilter.GaussianBlur(14))
        _es['bg'] = Image.blend(b, Image.new('RGB', (W, H), (0, 0, 0)), 0.6)
    fr = _es['bg'].copy(); d = ImageDraw.Draw(fr)
    x0, y0, x1, y1 = 130, 297, 994, 783
    d.rounded_rectangle((x0, y0, x1, y1), 16, outline=(230, 230, 235), width=6)
    text_c(d, ((x0 + x1) // 2, y0 - 60), '次に見るならコレ ▶', 60, fill='white', stroke=6)
    cx, cy, r = 1450, 540, 140
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(230, 230, 235), width=6)
    text_c(d, (cx, cy + r + 60), 'チャンネル登録', 56, fill=(255, 110, 110), stroke=6)
    lt = t - END0
    for img, bx, flip, who in ((horse, 1180, 1, Z), (hakase, 1600, -1, K)):
        im = img.resize((img.width * 2 // 3, img.height * 2 // 3))
        dy = -abs(math.sin(t * 14)) * 16 if (who == Z and lt < lines[-1]['t1'] - END0) else -math.sin(t * 2 + flip) * 4
        fr.paste(im, (bx, int(1060 - im.height + dy)), im)
    return fr

def frame(t):
    if t >= END0: return endscreen(t)
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t + 3); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', '夜の海が真っ白に光った')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/hik/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    print('total', total); print(open('/home/claude/hik/chapters.txt').read())
    # 本編の hooks.json（大事な答え：6時間・3晩・4垓匹・10万km²。リーチは1〜2分に1回）
    def tt(i, d=0.2): return round(lines[i]['t0'] + d, 2)
    bigs = [i for i, L in enumerate(lines) if L.get('big')]
    hk_ = {"window": [CX, CY, R], "meter": {"x": 46, "y": 200}, "payoffs": [tt(i) for i in bigs],
           "reach": [{"a": round(lines[i - 1]['t0'] + 0.1, 2) if lines[i]['t0'] - lines[i - 1]['t0'] < 2.6 else round(lines[i]['t0'] - 2.2, 2), "b": tt(i)} for i in bigs]}
    json.dump(hk_, open('/home/claude/hik/hooks_main.json', 'w')); print(hk_)
    if len(sys.argv) > 1:
        args = sys.argv[1:]
        if args[0] == 'auto':
            args = [str(round(L['t0'] + 1.0, 2)) for L in lines[::2]] + [str(round(END0 + 3, 2))]
        for a_ in args:
            frame(float(a_)).save(f'/tmp/hkm_{a_}.jpg')
        print(args)
    else:
        render(TAG, total, frame, '/home/claude/hik/main.mp4')
        print('ok')
