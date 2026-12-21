import sys, wave
sys.path.insert(0, '/home/claude/hb')
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
from hbk import *
W, H = 1920, 1080
TAG = 'hbm'
import os
BGM = '/home/claude/bgm/Investigations.mp3'
lines = [
    dict(emo='smug', spk=K, say='全力で走る馬は、口で息ができない。', sub='全力で走る馬は\n口で息ができない', fx='photo', img='p3.jpg', focus=(0.55, 0.5), puff=(0.25, 0.30), cap='口で息が\nできない', speed=1.15, pay=True),
    dict(emo='surprise', spk=Z, say='え、それ、ボクのこと！？', sub='え、それ\nボクのこと！？', fx='photo', img='p4.jpg', puff=(0.12, 0.33)),
    dict(spk=K, say='鼻だけで、1分に何リットル吸うと思う？3秒で決めて。', sub='鼻だけで1分に何L吸うと思う？\n3秒で決めて', fx='count', gap=3.1, ch='全力の馬、1分で何L？'),
    dict(emo='think', spk=Z, say='うーん、バケツ10杯で、百リットル！', sub='うーん、バケツ10杯で\n100L！', fx='meter', val=100, anim=True, ijo=False, miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='meter', val=100, ijo=False, flash=True, gap=0.2),
    dict(spk=K, say='1分で、せんはっぴゃくリットル以上。', sub='1分で\n1800L以上', fx='meter', v0=100, val=1800, anim=True, nonum=True, cap='1800L\n以上', react='surprise', pay=True, big=True, lv2=True),
    dict(emo='surprise', spk=Z, say='せんはっぴゃく！？鼻だけで！？', sub='1800！？\n鼻だけで！？', fx='meter', val=1800),
    dict(spk=K, say='1秒にすると、30リットル。', sub='1秒にすると\n30L', fx='bottles', cap='1秒で30L', capdy=-280),
    dict(spk=K, say='2リットルのペットボトル、15本。それを毎秒。', sub='2Lのペットボトル15本\nそれを毎秒', fx='bottles'),
    dict(emo='scared', spk=Z, say='鼻、こわれない…？', sub='鼻、壊れない…？', fx='photo', img='p6.jpg'),
    # しくみ
    dict(emo='think', spk=Z, say='そもそも、なんで口で吸えないの？', sub='そもそも\nなんで口で吸えないの？', fx='diagram', k=0, ch='なぜ口で吸えない？'),
    dict(spk=K, say='馬ののどの奥には、ふたがある。', sub='馬の喉の奥には\nふたがある', fx='diagram', k=1),
    dict(spk=K, say='なんこうがい。口の天井の、やわらかいつづきだ。', sub='軟口蓋（なんこうがい）\n口の天井の柔らかい続き', fx='diagram', k=1),
    dict(spk=K, say='これが、のどの入り口とぴったりくっつく。', sub='これが喉の入り口と\nぴったりくっつく', fx='diagram', k=2),
    dict(spk=K, say='だから空気は、鼻から肺へ一直線。', sub='だから空気は\n鼻から肺へ一直線', fx='diagram', k=3, cap='鼻→肺', capdy=300),
    dict(emo='think', spk=Z, say='じゃあ、口を開けて走ったら？', sub='じゃあ\n口を開けて走ったら？', fx='diagram', k=3, mouth=True),
    dict(emo='smug', spk=K, say='口から入った空気は、ふたで止まる。肺には行けない。', sub='口から入った空気は、ふたで止まる\n肺には行けない', fx='diagram', k=3, mouth=True, cap='肺に\n行けない', capdy=300, pay=True, reach=2.0),
    dict(emo='scared', spk=Z, say='ボク、ずっと鼻だけで生きてたんだ…', sub='ボク、ずっと\n鼻だけで生きてたんだ…', fx='diagram', k=3, mouth=True),
    dict(spk=K, say='人は、口と鼻の道がつながってる。だから、どっちでも吸える。', sub='人は口と鼻の道がつながってる\nだから、どっちでも吸える', fx='big', bigt='人は\n口でも鼻でも'),
    # 鼻の穴
    dict(emo='think', spk=Z, say='じゃあ、馬は鼻の穴が命？', sub='じゃあ\n馬は鼻の穴が命？', fx='photo', img='p5.jpg', ch='鼻の穴が命'),
    dict(spk=K, say='そう。空気の入り口は、この2つだけ。', sub='そう\n空気の入り口は、この2つだけ', fx='photo', img='p5.jpg', hl=(0.42, 0.42, 0.20)),
    dict(spk=K, say='競馬の記事でも、鼻の穴の大きさがチェックされるほど。', sub='競馬の記事でも\n鼻の穴の大きさがチェックされる', fx='photo', img='p6.jpg', hl=(0.82, 0.55, 0.18), cap='鼻の穴を\nチェック'),
    dict(emo='surprise', spk=Z, say='鼻の穴で、勝負が決まる！？', sub='鼻の穴で\n勝負が決まる！？', fx='photo', img='p6.jpg'),
    dict(emo='smug', spk=K, say='それだけで決まるわけじゃ、ないけどね。', sub='それだけで決まるわけじゃ\nないけどね', fx='photo', img='p1.jpg'),
    dict(emo='think', spk=Z, say='もし、あのふたが外れたら？', sub='もし、あのふたが\n外れたら？', fx='diagram', k=3, ch='ふたが外れると？'),
    dict(spk=K, say='走っているときに、ふたがずれて、ばたばた動くことがある。', sub='走っているときに、ふたがずれて\nバタバタ動くことがある', fx='diagram', k=3, flip=True),
    dict(spk=K, say='のどがゴロゴロ鳴って、息が苦しくなる。', sub='喉がゴロゴロ鳴って\n息が苦しくなる', fx='diagram', k=3, flip=True, cap='ゴロゴロ', capdy=300),
    dict(spk=K, say='スピードが落ちたり、止まったりしてしまう。', sub='スピードが落ちたり\n止まったりしてしまう', fx='diagram', k=3, flip=True),
    dict(emo='scared', spk=Z, say='ふた一枚で、レースが終わる…', sub='ふた1枚で\nレースが終わる…', fx='diagram', k=3, flip=True),
    dict(spk=K, say='疲れたときや、首を強く曲げたときに起きやすい。獣医さんが調べて、治すこともある。', sub='疲れたときや、首を強く曲げたときに起きやすい\n獣医さんが調べて治すこともある', fx='diagram', k=3),
    dict(emo='think', spk=Z, say='せんはっぴゃくリットルって、ニンジン何本分？', sub='1800Lって\nニンジン何本分？', fx='carrot'),
    dict(emo='smug', spk=K, say='空気は、ニンジンで数えない。', sub='空気は\nニンジンで数えない', fx='carrot_fall'),
    # 1歩1回
    dict(emo='smug', spk=K, say='でも、本当にすごいのは、息のリズム。', sub='でも本当にすごいのは\n息のリズム', fx='stride', hz=1.0, ch='1歩に1回'),
    dict(spk=K, say='全力で走る馬は、1歩ごとに、1回息をする。', sub='全力で走る馬は\n1歩ごとに1回息をする', fx='stride', hz=2.0, cap='1歩＝1呼吸', capdy=-300, react='surprise', pay=True, reach=2.2),
    dict(emo='think', spk=Z, say='え、好きなときに吸えないの？', sub='え、好きなときに\n吸えないの？', fx='stride', hz=2.0),
    dict(spk=K, say='足が地面をけるリズムと、息がセットになってる。', sub='足が地面を蹴るリズムと\n息がセットになってる', fx='stride', hz=2.0),
    dict(spk=K, say='走るのが速いほど、息も速くなる。', sub='走るのが速いほど\n息も速くなる', fx='stride', hz=2.6),
    dict(emo='surprise', spk=Z, say='走るのと息するの、同じボタン！？', sub='走るのと息するの\n同じボタン！？', fx='stride', hz=2.6),
    # 人と比べる
    dict(emo='think', spk=Z, say='人間なら、全力でどれくらい？', sub='人間なら\n全力でどれくらい？', fx='bars', k=1, ch='人と比べると'),
    dict(spk=K, say='大人の男の人の平均で、約百リットル。', sub='大人の男の人の平均で\n約100L', fx='bars', k=1),
    dict(spk=K, say='馬は、そのじゅうハチばい以上。', sub='馬は\nその18倍以上', fx='bars', k=2, cap='18倍以上', react='surprise', pay=True, reach=2.0),
    dict(emo='surprise', spk=Z, say='ボク、人間じゅうハチにんぶん！？', sub='ボク\n人間18人分！？', fx='bars', k=2, grow=False),
    dict(spk=K, say='お風呂の浴槽を、200リットルとすると…', sub='お風呂の浴槽を\n200Lとすると…', fx='baths', anim=False, k0=True),
    dict(spk=K, say='1分で、お風呂9杯分。', sub='1分で\nお風呂9杯分', fx='baths', cap='お風呂9杯', capdy=-300),
    dict(emo='scared', spk=Z, say='お風呂9杯、吸ってる…', sub='お風呂9杯\n吸ってる…', fx='baths', anim=False),
    # 休むとき
    dict(emo='think', spk=Z, say='休んでるときは？', sub='休んでるときは？', fx='photo', img='p2.jpg', ch='休んでいるときは？'),
    dict(spk=K, say='1分で、百リットルもない。', sub='1分で\n100Lもない', fx='meter', img='p2.jpg', val=100, ijo=False, miman=True, anim=True),
    dict(spk=K, say='全力になると、一気に、じゅうハチばい以上。', sub='全力になると\n一気に18倍以上', fx='meter', v0=100, val=1800, anim=True),
    # それでも足りない
    dict(emo='smug', spk=K, say='でも、いちばん驚くのは、ここから。', sub='でも、いちばん驚くのは\nここから', fx='o2', drop=False, ch='それでも足りない'),
    dict(emo='think', spk=Z, say='せんはっぴゃくリットルもあれば、空気は余裕でしょ？', sub='1800Lもあれば\n空気は余裕でしょ？', fx='o2', drop=False, miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='o2', drop=False, flash=True, gap=0.2),
    dict(spk=K, say='全力で走ると、ほとんどの馬は、血の中の酸素が足りなくなる。', sub='全力で走ると、ほとんどの馬は\n血の中の酸素が足りなくなる', fx='o2', react='surprise', pay=True, big=True, lv2=True),
    dict(emo='surprise', spk=Z, say='せんはっぴゃくリットルでも！？', sub='1800Lでも！？', fx='o2', anim=False),
    dict(spk=K, say='体が使う酸素が多すぎて、肺が追いつかない。', sub='体が使う酸素が多すぎて\n肺が追いつかない', fx='o2', anim=False),
    dict(spk=K, say='研究者は、馬の限界を決めるのは、足より呼吸だと考えてる。', sub='研究者は、馬の限界を決めるのは\n足より呼吸だと考えてる', fx='photo', img='p1.jpg', cap='限界は\n呼吸', pay=True),
    dict(emo='surprise', spk=Z, say='ボクの足、悪くなかったんだ…', sub='ボクの足\n悪くなかったんだ…', fx='photo', img='p1.jpg'),
    dict(emo='think', spk=Z, say='じゃあ、ニンジン食べたら、肺が強くなる？', sub='じゃあ、ニンジン食べたら\n肺が強くなる？', fx='carrot'),
    dict(emo='smug', spk=K, say='それは、ただのおやつ。', sub='それは\nただのおやつ', fx='carrot_fall'),
    dict(emo='smug', spk=K, say='ここで、3問クイズ。全部わかったら、馬博士。', sub='ここで3問クイズ\n全部わかったら馬博士', fx='big', bigt='3問クイズ', ch='3問クイズ'),
    dict(spk=K, say='第1問。馬は、口で息ができる？', sub='第1問\n馬は口で息ができる？', fx='quiz', qn='第1問', q='馬は口で\n息ができる？', opts=['できる', 'できない'], gap=3.1),
    dict(spk=K, say='答えは、できない。', sub='答えは\nできない', fx='quiz', qn='第1問', q='馬は口で\n息ができる？', opts=['できる', 'できない'], ans=1, cap='できない', capdy=-300),
    dict(spk=K, say='第2問。全力で走る馬は、1歩で何回息をする？', sub='第2問\n全力の馬は1歩で何回息をする？', fx='quiz', qn='第2問', q='全力の馬は\n1歩で何回息？', opts=['1回', '3回'], gap=3.1),
    dict(spk=K, say='答えは、1回。', sub='答えは\n1回', fx='quiz', qn='第2問', q='全力の馬は\n1歩で何回息？', opts=['1回', '3回'], ans=0, cap='1回', capdy=-300),
    dict(spk=K, say='第3問。全力の馬が1分で吸う空気は、お風呂何杯分？', sub='第3問\n全力の馬が1分で吸う空気は、お風呂何杯分？', fx='quiz', qn='第3問', q='1分で吸う空気は\nお風呂何杯分？', opts=['約2杯', '約9杯'], gap=3.1),
    dict(spk=K, say='答えは、約9杯。', sub='答えは\n約9杯', fx='quiz', qn='第3問', q='1分で吸う空気は\nお風呂何杯分？', opts=['約2杯', '約9杯'], ans=1, cap='約9杯', capdy=-300, pay=True, reach=2.0),
    dict(emo='surprise', spk=Z, say='ボク、3問とも当てた！馬だから！', sub='ボク、3問とも当てた！\n馬だから！', fx='big', bigt='全問正解？'),
    dict(emo='smug', spk=K, say='さっきまで、知らなかったよね。', sub='さっきまで\n知らなかったよね', fx='big', bigt='全問正解？'),
    # まとめ
    dict(spk=K, say='馬は鼻だけで、1分にせんはっぴゃくリットル以上。1歩ごとに、1回の息。', sub='馬は鼻だけで1分に1800L以上\n1歩ごとに1回の息', fx='meter', val=1800, nonum=True, cap='鼻だけで\n1800L', ch='まとめ'),
    dict(spk=K, say='次は、目を使わずに、音で壁がわかる人間の話。', sub='次は、目を使わずに\n音で壁がわかる人間の話', fx='big', bigt='次回\n音で見る人間'),
    dict(emo='surprise', spk=Z, say='え、コウモリじゃなくて、人間！？', sub='え、コウモリじゃなくて\n人間！？', fx='big', bigt='次回\n音で見る人間'),
    dict(emo='think', spk=Z, say='1分で何リットルだと思ってた？コメントしてね！', sub='1分で何Lだと思ってた？\nコメントしてね！', fx='meter', val=1800, ch='あなたの予想は？'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', fx='photo', img='p4.jpg', endscreen=True, gap=0.1),
]
if __name__ == '__main__' and sys.argv[1:2] == ['kana']:
    import urllib.request, urllib.parse, json
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for L in lines:
        q = json.loads(op.open(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(L["say"])}&speaker=13', method='POST')).read())
        print(q['kana'])
    sys.exit()
voice_total = build_voice(lines, TAG, gap=0.2)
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
    if 'cap' in L or L.get('flash'): put(L['t0'], pop)
    if L.get('fx') == 'count' and 'gap' in L:
        for k in range(3): put(L['t1'] + k, tick)
aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
mix(TAG, total, BGM, f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = bg_grad((W, H), (20, 24, 44), (8, 10, 20))

def scene(t, L):
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    # 右上：いまの章
    chn = '全力の馬、1分で何L？'
    for M in lines:
        if M['t0'] <= t and 'ch' in M: chn = M['ch']
    d.rounded_rectangle((1000, 50, 1880, 160), 28, fill=(8, 10, 14), outline=(90, 100, 130), width=4)
    text_c(d, (1440, 105), chn, min(56, int(820 / max(1, len(chn)))), fill='white', stroke=0)
    low = L.get('fx') in ('count', 'diagram')
    cap_draw(d, L, t, CX, CY + L.get('capdy', 285 if low else 0), 620 if low else 700, 64 if low else 110, L is lines[0])
    d.rectangle((990, 200, 1890, 206), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 690, 1040, 1880 - hakase.width, 360, 92, 1005, 860, sx=1440)
    text_c(d, (CX, 1000), '※数字は馬・人の呼吸の研究（論文）の目安。お風呂・ボトルは計算です', 22, fill=(170, 175, 190), stroke=0)
    if L.get('fx') == 'diagram': text_c(d, (CX, 1034), '※断面はわかりやすくした図です', 22, fill=(150, 160, 170), stroke=0)
    text_c(d, (CX, 1064), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(150, 160, 170), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        L = dict(lines[-2]); L['t0'] = 0; L['t1'] = 1
        b = scene(5, L).filter(ImageFilter.GaussianBlur(14))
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
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t + 3); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', 'オープニング・全力で走る馬は、口で息ができない')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/hb/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    import json
    json.dump([dict(t0=L['t0'], t1=L['t1'], pay=L.get('pay', False), miss=L.get('miss', False), big=L.get('big', False), say=L['say']) for L in lines], open('/home/claude/hb/jm_times.json', 'w'), ensure_ascii=False)
    print('total', total)
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]:
            frame(float(tt)).save(f'/tmp/claude-0/hbm_{tt}.jpg')
    else:
        json.dump(hooks_from(lines, [520, 545, 400], {'x': 46, 'y': 200}), open('/home/claude/hb/hooks_m.json', 'w')); render(TAG, total, frame, '/home/claude/hb/main_raw.mp4')
        print('ok')
