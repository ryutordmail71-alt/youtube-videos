import sys, wave
sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import sting as ST
import eng
from sk import *
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'shm'
DEEP = dict(img='deep1.jpg', grade=False)
lines = [
    # --- フック
    dict(emo='smug', spk=K, say='海の底に行った人、2012年まで、たった3人。', sub='海の底に行った人\n2012年まで たった3人', **DEEP, D=10900, Y=2012, hold=True, cap='たった\n3人', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、3人！？月は12人なのに！', sub='え、3人！？\n月は12人なのに！', **DEEP, fx='moon', D=10900, Y=2012, hold=True),
    dict(spk=K, say='海でいちばん深い、マリアナ海溝の底。深さ、約1万900メートル。', sub='海でいちばん深い\nマリアナ海溝の底', img=None, fx='scale', D=10900, Y=2012, hold=True, cap='約1万900m', capdy=-250),
    dict(spk=K, say='じゃあ問題。最初の2人の次に、底へ行けたのは何年後？', sub='じゃあ問題\n最初の2人の次は何年後？', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, q=True, hold=True, cap='次は\n何年後？'),
    dict(spk=K, say='5年？20年？50年？', sub='5年？20年？50年？', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, q=True, hold=True, cap='5年？20年？\n50年？'),
    dict(emo='smug', spk=K, say='3秒で決めて。', sub='3秒で決めて', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, q=True, hold=True, fx='count', gap=3.1),
    dict(emo='think', spk=Z, say='うーん…10年くらい？', sub='うーん…\n10年くらい？', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, q=True, hold=True),
    dict(emo='smug', spk=K, say='答えは、このあと。', sub='答えは、このあと', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, q=True, hold=True, sting=True, gap=ST.DUR + 0.35),
    # --- 1960年の船
    dict(spk=K, say='1960年1月。あなたは、この船に乗っている。', sub='1960年1月\nあなたは この船に乗っている', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, hold=True, ch='1960年 最初の2人の船'),
    dict(emo='think', spk=Z, say='え、これ、ふね？変な形…', sub='え、これ船？\n変な形…', img='tri2.jpg', focus=(0.3, 0.2), D=0, Y=1960, hold=True),
    dict(spk=K, say='上の大きな部分は、うき。中身は、ガソリン。', sub='上の大きな部分は浮き\n中身はガソリン', img='tri2.jpg', focus=(0.5, 0.0), D=0, Y=1960, hold=True, cap='中身は\nガソリン'),
    dict(emo='surprise', spk=Z, say='ガソリン！？なんで！？', sub='ガソリン！？\nなんで！？', img='tri2.jpg', focus=(0.5, 0.0), D=0, Y=1960, hold=True),
    dict(spk=K, say='ガソリンは水より軽くて、水圧で縮みにくい。', sub='ガソリンは水より軽くて\n水圧で縮みにくい', img='tri5.jpg', focus=(0.3, 0.4), D=0, Y=1960, hold=True),
    dict(spk=K, say='その量、約8万リットル。', sub='その量\n約8万リットル', img='tri5.jpg', focus=(0.3, 0.4), D=0, Y=1960, hold=True, cap='約8万L', react='surprise'),
    dict(spk=K, say='車のガソリンタンク、約1600杯ぶん。', sub='車のガソリンタンク\n約1600杯ぶん', img='tri5.jpg', focus=(0.5, 0.6), D=0, Y=1960, hold=True, cap='タンク\n約1600杯'),
    dict(emo='surprise', spk=Z, say='多すぎ！', sub='多すぎ！', img='tri5.jpg', focus=(0.5, 0.6), D=0, Y=1960, hold=True),
    dict(spk=K, say='人が乗るのは、下の小さな鉄の球。', sub='人が乗るのは\n下の小さな鉄の球', img='tri2.jpg', focus=(0.4, 0.95), D=0, Y=1960, hold=True),
    dict(spk=K, say='壁の厚さは、約13センチ。', sub='壁の厚さは\n約13cm', img='tri2.jpg', focus=(0.4, 0.95), D=0, Y=1960, hold=True, cap='壁の厚さ\n約13cm'),
    dict(emo='think', spk=Z, say='中、狭そう…', sub='中、狭そう…', img='tri2.jpg', focus=(0.4, 0.95), D=0, Y=1960, hold=True),
    dict(spk=K, say='乗ったのは、2人だけ。', sub='乗ったのは\n2人だけ', img='tri2.jpg', focus=(0.4, 0.95), D=0, Y=1960, hold=True, cap='2人'),
    # --- 降りる
    dict(spk=K, say='さあ、もぐるよ。', sub='さあ、潜るよ', img='wave1.jpg', D=0, Y=1960, ch='降りていく 4時間47分'),
    dict(spk=K, say='底まで、何時間かかったと思う？', sub='底まで\n何時間かかったと思う？', img='wave1.jpg', D=0, Y=1960, hold=True, cap='底まで\n何時間？'),
    dict(emo='think', spk=Z, say='うーん、2時間！', sub='うーん、2時間！', img='wave1.jpg', D=0, Y=1960, hold=True),
    dict(emo='scared', spk=Z, say='ちょ、心の準備が…', sub='ちょ、心の準備が…', img=None, D=200, Y=1960),
    dict(spk=K, say='1000メートル。ここから下は、太陽の光が届かない。', sub='1000m\nここから下は光が届かない', img=None, D=1000, Y=1960, cap='光が\n届かない'),
    dict(emo='scared', spk=Z, say='真っ暗…', sub='真っ暗…', img='jelly1.jpg', D=1500, Y=1960),
    dict(spk=K, say='3776メートル。富士山が、まるごと沈む深さ。', sub='3776m\n富士山がまるごと沈む深さ', img=None, fx='scale', D=3776, Y=1960, cap='富士山\n3776m', capdy=-250),
    dict(emo='surprise', spk=Z, say='まだ、半分もいってない！？', sub='まだ\n半分もいってない！？', img=None, fx='scale', D=4200, Y=1960),
    dict(spk=K, say='6500メートル。日本の有人潜水船、しんかい6500が行ける深さ。', sub='6500m　日本の有人潜水船\n「しんかい6500」が行ける深さ', img='sk1.jpg', focus=(0.3, 0.5), D=6500, Y=1960, cap='しんかい\n6500'),
    dict(emo='surprise', spk=Z, say='日本の船より、もっと下！？', sub='日本の船より\nもっと下！？', img=None, fx='scale', D=6800, Y=1960),
    dict(emo='smug', spk=K, say='このあと、もっとやばいことが起きる。', sub='このあと\nもっとやばいことが起きる', img=None, D=8000, Y=1960),
    dict(spk=K, say='約9900メートル。', sub='約9900m', img=None, D=9900, Y=1960, cap='約9900m'),
    dict(spk=K, say='ドン、と大きな音。', sub='ドン、と大きな音', img=None, fx='crack', D=9900, Y=1960, hold=True, flash=True),
    dict(spk=K, say='窓に、ヒビが入った。', sub='窓に\nヒビが入った', img=None, fx='crack', D=9900, Y=1960, hold=True, cap='窓にヒビ', react='surprise'),
    dict(emo='scared', spk=Z, say='こわ…水圧で割れたの！？', sub='怖…水圧で\n割れたの！？', img=None, fx='crack', D=9900, Y=1960, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img=None, fx='crack', D=9900, Y=1960, hold=True, flash=True, gap=0.2),
    dict(spk=K, say='原因は、水圧じゃなくて、温度の変化だった。', sub='原因は水圧じゃなくて\n温度の変化だった', img=None, fx='crack', D=9900, Y=1960, hold=True, cap='温度の\n変化'),
    dict(emo='think', spk=Z, say='で、引き返したの？', sub='で、引き返したの？', img=None, D=9900, Y=1960, hold=True),
    dict(spk=K, say='ううん。そのまま、おりつづけた。', sub='ううん\nそのまま降り続けた', img=None, D=10500, Y=1960),
    dict(spk=K, say='スタートから、4時間47分。', sub='スタートから\n4時間47分', img=None, D=10800, Y=1960, cap='4時間47分'),
    dict(emo='surprise', spk=Z, say='2時間って言ったのに！倍以上！', sub='2時間って言ったのに！\n倍以上！', img=None, D=10850, Y=1960, hold=True),
    dict(spk=K, say='ついに、底に着いた。約1万900メートル。', sub='ついに底に着いた\n約1万900m', **DEEP, D=10900, Y=1960, cap='約1万900m', react='surprise'),
    dict(emo='surprise', spk=Z, say='着いたー！', sub='着いたー！', **DEEP, D=10900, Y=1960, hold=True),
    dict(spk=K, say='ここの水圧は、指先に約1トン。', sub='ここの水圧は\n指先に約1トン', **DEEP, D=10900, Y=1960, hold=True, cap='指先に\n約1トン'),
    dict(emo='scared', spk=Z, say='指に、車が乗ってる感じ…', sub='指に\n車が乗ってる感じ…', **DEEP, D=10900, Y=1960, hold=True),
    dict(emo='think', spk=Z, say='じゃあ、なんで球は潰れないの？', sub='じゃあ、なんで\n球は潰れないの？', img='tri2.jpg', focus=(0.4, 0.95), D=10900, Y=1960, hold=True),
    dict(spk=K, say='球の形は、押される力を、全体で受け止める。', sub='球の形は 押される力を\n全体で受け止める', img='tri2.jpg', focus=(0.4, 0.95), D=10900, Y=1960, hold=True, cap='球は\n全体で受ける'),
    dict(spk=K, say='だから、分厚い鉄の球なんだ。', sub='だから\n分厚い鉄の球なんだ', img='tri2.jpg', focus=(0.4, 0.95), D=10900, Y=1960, hold=True),
    dict(emo='surprise', spk=Z, say='球、強い！', sub='球、強い！', img='tri2.jpg', focus=(0.4, 0.95), D=10900, Y=1960, hold=True),
    # --- 20分
    dict(emo='think', spk=Z, say='で、底には何があったの？', sub='で、底には\n何があったの？', **DEEP, D=10900, Y=1960, hold=True, ch='底にいられたのは何分？'),
    dict(spk=K, say='それが…ほとんど、見えなかった。', sub='それが…\nほとんど見えなかった', **DEEP, fx='dust', D=10900, Y=1960, hold=True),
    dict(spk=K, say='着いたときに、底の細かい砂が、舞い上がった。', sub='着いたときに\n底の細かい砂が舞い上がった', **DEEP, fx='dust', D=10900, Y=1960, hold=True),
    dict(emo='scared', spk=Z, say='せっかく来たのに…', sub='せっかく来たのに…', **DEEP, fx='dust', D=10900, Y=1960, hold=True),
    dict(spk=K, say='底にいられたのは、たった20分。', sub='底にいられたのは\nたった20分', img=None, fx='bars', D=10900, Y=1960, hold=True, react='surprise'),
    dict(emo='surprise', spk=Z, say='4時間47分かけて、20分！？', sub='4時間47分かけて\n20分！？', img=None, fx='bars', D=10900, Y=1960, hold=True),
    dict(spk=K, say='帰りも、3時間15分。', sub='帰りも\n3時間15分', img=None, fx='bars', D=10900, Y=1960, hold=True),
    dict(emo='normal', spk=Z, say='往復8時間で、20分だけ…', sub='往復8時間で\n20分だけ…', img=None, D=5000, Y=1960),
    dict(emo='smug', spk=K, say='でも、もっと驚く数字がある。', sub='でも\nもっと驚く数字がある', img='wave1.jpg', D=0, Y=1960),
    # --- 52年
    dict(spk=K, say='じゃあ、最初の問題。次に行けたのは、何年後？', sub='じゃあ最初の問題\n次に行けたのは何年後？', img='wave1.jpg', D=0, Y=1960, q=True, hold=True, ch='次に行けたのは何年後？'),
    dict(emo='think', spk=Z, say='10年って言った！', sub='10年って言った！', img='wave1.jpg', D=0, Y=1960, q=True, hold=True),
    dict(spk=K, say='答えは、52年後。', sub='答えは\n52年後', img=None, fx='timeline', D=0, Y=2012, cap='52年後', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='52年！？ながすぎ！', sub='52年！？\n長すぎ！', img=None, fx='timeline', D=0, Y=2012, hold=True),
    dict(spk=K, say='そのあいだに、人は月に12人も行った。', sub='そのあいだに\n人は月に12人も行った', img=None, fx='moon', D=0, Y=2012, hold=True),
    dict(emo='think', spk=Z, say='なんで、海の底は誰も行かなかったの？', sub='なんで海の底は\n誰も行かなかったの？', img='okeanos2.jpg', D=6000, Y=1990, hold=True),
    dict(spk=K, say='代わりに、人が乗らない機械が行った。', sub='代わりに\n人が乗らない機械が行った', img=None, fx='kaiko', D=8000, Y=1995),
    dict(spk=K, say='1995年。日本の無人探査機、かいこう。', sub='1995年 日本の無人探査機\n「かいこう」', img=None, fx='kaiko', D=10000, Y=1995, cap='かいこう', capdy=250),
    dict(spk=K, say='1万911メートルまで、潜った。', sub='1万911mまで\n潜った', img=None, fx='kaiko', D=10911, Y=1995, cap='1万911m', capdy=250, react='surprise'),
    dict(emo='surprise', spk=Z, say='日本、すごっ！', sub='日本、すごっ！', img=None, fx='kaiko', D=10911, Y=1995, hold=True),
    # --- 2012年
    dict(spk=K, say='そして2012年3月。一人乗りの潜水艇が、底へ。', sub='そして2012年3月\n一人乗りの潜水艇が底へ', img='tri5.jpg', focus=(1.0, 0.3), D=10900, Y=2012, ch='2012年 一人乗りの潜水艇'),
    dict(spk=K, say='今度は、底に約3時間いた。', sub='今度は\n底に約3時間いた', **DEEP, D=10900, Y=2012, hold=True, cap='約3時間'),
    dict(emo='surprise', spk=Z, say='20分から、3時間！', sub='20分から\n3時間！', **DEEP, D=10900, Y=2012, hold=True),
    dict(emo='think', spk=Z, say='じゃあ、ここから一気に増えた？', sub='じゃあ、ここから\n一気に増えた？', **DEEP, D=10900, Y=2012, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', **DEEP, D=10900, Y=2012, hold=True, flash=True, gap=0.2),
    dict(spk=K, say='2012年が終わっても、まだ3人だけ。', sub='2012年が終わっても\nまだ3人だけ', **DEEP, fx='moon', D=10900, Y=2012, hold=True),
    dict(emo='scared', spk=Z, say='月の、4分の1…', sub='月の、4分の1…', **DEEP, fx='moon', D=10900, Y=2012, hold=True),
    # --- 2019年
    dict(spk=K, say='変わったのは、2019年。', sub='変わったのは\n2019年', img=None, fx='sub', D=10900, Y=2019, hold=True, ch='2019年 何度も潜れる潜水艇'),
    dict(spk=K, say='何度も潜れる潜水艇が、できた。', sub='何度も潜れる\n潜水艇ができた', img=None, fx='sub', D=10900, Y=2019, hold=True, cap='何度も\n潜れる'),
    dict(spk=K, say='1週間あまりで、底へ4回。', sub='1週間あまりで\n底へ4回', img=None, fx='sub', dives=4, D=10900, Y=2019, hold=True, cap='底へ\n4回', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='最初は、20分だった場所に！？', sub='最初は20分だった\n場所に！？', **DEEP, D=10900, Y=2019, hold=True),
    dict(spk=K, say='2022年までに、底へ行けたのは、のべ22回。', sub='2022年までに\n底へ行けたのは のべ22回', **DEEP, D=10900, Y=2022, hold=True, cap='のべ22回'),
    dict(spk=K, say='そのうち19回が、この1隻の潜水艇。', sub='そのうち19回が\nこの1隻の潜水艇', img=None, fx='sub', D=10900, Y=2022, hold=True, cap='22回中\n19回'),
    dict(emo='surprise', spk=Z, say='ほぼ、この船じゃん！', sub='ほぼ、この船じゃん！', img=None, fx='sub', D=10900, Y=2022, hold=True),
    # --- オチ
    dict(emo='smug', spk=K, say='人類が、はじめて海の底にいた時間は、たった20分。', sub='人類がはじめて\n海の底にいた時間は たった20分', img=None, fx='bars', D=10900, Y=1960, hold=True),
    dict(emo='surprise', spk=Z, say='へぇ〜って言った？', sub='へぇ〜って言った？', **DEEP, D=10900, Y=2022, hold=True),
    dict(spk=K, say='月は、見上げれば見える。でも海の底は、今も真っ暗。', sub='月は見上げれば見える\nでも海の底は今も真っ暗', img=None, D=10900, Y=2022, hold=True),
    dict(emo='scared', spk=Z, say='近いのに、遠い…', sub='近いのに、遠い…', img=None, D=10900, Y=2022, hold=True),
    dict(spk=K, say='月と、海の底。行けるなら、あなたはどっち？', sub='月と、海の底\n行けるならどっち？', img=None, fx='moon', D=10900, Y=2022, hold=True, ch='あなたはどっち？'),
    dict(spk=K, say='月なら1、海の底なら2で、コメントしてね。', sub='月なら1\n海の底なら2でコメント', **DEEP, D=10900, Y=2022, hold=True, cap='月＝1\n海の底＝2'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', **DEEP, D=10900, Y=2022, hold=True, endscreen=True, gap=0.1),
]
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'count':
    print(len(lines), sum(1 for L in lines if L['spk'] == Z)); sys.exit()
voice_total = build_voice(lines, TAG)
END0 = lines[-1]['t0']; total = END0 + 12.0
with wave.open(f'/tmp/{TAG}_voice.wav') as w_: sr = w_.getframerate(); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16)
a = np.concatenate([a, np.zeros(max(0, int((total + 1) * sr) - len(a)), np.int16)])
with wave.open(f'/tmp/{TAG}_voice.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(a.tobytes())
L8 = [L for L in lines if L.get('sting')][0]; ST0 = L8['t1'] + 0.15
sr = 48000; buf = np.zeros(int((total + 1) * sr), np.float32)
def put(t, s): i = int(t * sr); buf[i:i + len(s)] += s[:len(buf) - i]
x = np.arange(int(0.25 * sr)) / sr
pop = (np.sin(2 * np.pi * 587.3 * x) * np.exp(-x * 18) * np.minimum(1, x / 0.004) * 0.10).astype(np.float32)
x2 = np.arange(int(0.12 * sr)) / sr
tick = (np.sin(2 * np.pi * 784 * x2) * np.exp(-x2 * 30) * np.minimum(1, x2 / 0.004) * 0.08).astype(np.float32)
for L in lines:
    if 'cap' in L or L.get('flash'): put(L['t0'], pop)
    if L.get('fx') == 'count':
        for k in range(3): put(L['t1'] + k, tick)
put(ST0, ST.sound())
aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (8, 14, 26)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(14, 22, 38))
_last_hook = {}

def scene(t, L):
    D = state_at(lines, t, 'D', 0); Y = state_at(lines, t, 'Y', 1960)
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R), D), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 1000, 30, 1880, 210, D, Y, 70, L.get('q'))
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 238, 1890, 244), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 700, 1040, 1880 - hakase.width, 380, 88, 1010, 860, sx=1440)
    text_c(d, (CX, 1003), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(170, 175, 180), stroke=0)
    text_c(d, (CX, 1035), '※マリアナ海溝チャレンジャー海淵。深さ・気圧・水圧は目安。メーター・探査機の絵はイメージ', 20, fill=(150, 155, 160), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        b = photo(PJ + 'deep1.jpg', (W, H), 0).filter(ImageFilter.GaussianBlur(14))
        _es['bg'] = Image.blend(b, Image.new('RGB', (W, H), (0, 0, 0)), 0.5)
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
    if ST0 <= t < ST0 + ST.DUR:
        if 'hook' not in _last_hook: _last_hook['hook'] = scene(ST0 - 0.05, L8)
        return ST.sting(t - ST0, _last_hook['hook'], W, H)
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', '海の底に行った人は2012年まで3人')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/shk/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    print('total', total, 'sting', ST0); print(open('/home/claude/shk/chapters.txt').read())
    if len(sys.argv) > 1:
        args = sys.argv[1:]
        if args[0] == 'auto':
            idx = [0, 2, 5, 10, 14, 21, 25, 28, 30, 34, 41, 45, 50, 53, 58, 62, 65, 70, 74, 78, 82, 84, 86]
            args = [str(round(lines[i]['t0'] + 1.0 if i != 5 else lines[5]['t1'] + 0.5, 2)) for i in idx] + [str(round(END0 + 3, 2)), str(round(ST0 + 0.8, 2))]
        for tt in args:
            frame(float(tt)).save(f'/tmp/shm_{tt}.jpg')
        print(args)
    else:
        render(TAG, total, frame, '/home/claude/shk/main.mp4')
        print('ok')
