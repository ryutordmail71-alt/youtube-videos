import sys, wave
sys.path.insert(0, '/home/claude/jb')
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
from jbk import *
W, H = 1920, 1080
TAG = 'jbm'
import os
BGM = '/home/claude/bgm/Investigations.mp3'
lines = [
    dict(emo='smug', spk=K, say='年末ジャンボを全部買うと、1等は必ず当たる。', sub='年末ジャンボを全部買うと\n1等は必ず当たる', fx='title', cap='1等は\n必ず当たる', speed=1.15, pay=True),
    dict(emo='surprise', spk=Z, say='え、じゃあ大もうけじゃん！', sub='え、じゃあ\n大儲けじゃん！', fx='title'),
    dict(spk=K, say='全部ってのは、1ユニット。にせんまんまい。', sub='全部＝1ユニット\n2000万枚', fx='title', cap='2000万枚'),
    dict(spk=K, say='1等は、その中に1本だけ入ってる。', sub='1等は、その中に\n1本だけ入ってる', fx='title'),
    dict(spk=K, say='1枚300円だから、全部で60億円。', sub='1枚300円だから\n全部で60億円', fx='title', cap='60億円'),
    dict(emo='think', spk=Z, say='60億円って、ニンジン何本分？', sub='60億円って\nニンジン何本分？', fx='carrot'),
    dict(emo='smug', spk=K, say='数えなくていい。', sub='数えなくていい', fx='carrot_fall'),
    dict(spk=K, say='さて、戻ってくるのはいくら？3秒で決めて。', sub='さて、戻ってくるのはいくら？\n3秒で決めて', fx='count', gap=3.1, ch='60億円で全部買うと？'),
    dict(emo='surprise', spk=Z, say='1等が7億円、前後賞もある。百億円！', sub='1等が7億円、前後賞もある\n100億円！', fx='mount', g=0, miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='mount', g=0, flash=True, gap=0.2),
    dict(spk=K, say='全部足すと、約30億円。', sub='全部足すと\n約30億円', fx='mount', g=9, anim=True, cap='約30億円', react='surprise', pay=True, big=True),
    dict(emo='surprise', spk=Z, say='30億円、消えた！？', sub='30億円\n消えた！？', fx='mount', g=9),
    dict(spk=K, say='1等を当てても、30億円の赤字。', sub='1等を当てても\n30億円の赤字', fx='mount', g=9, cap='30億円の\n赤字'),
    dict(emo='scared', spk=Z, say='1等、当たってるのに…', sub='1等、当たってるのに…', fx='mount', g=9),
    # 日本全体
    dict(emo='think', spk=Z, say='そもそも、年末ジャンボって全部でどれくらい？', sub='そもそも年末ジャンボって\n全部でどれくらい？', fx='japan', k=23, anim=True, ch='日本全体だと'),
    dict(spk=K, say='今年は、23ユニット。発売予定は1380億円。', sub='今年は23ユニット\n発売予定は1380億円', fx='japan', k=23, cap='1380億円'),
    dict(spk=K, say='1等は、日本全部で23本だけ。', sub='1等は\n日本全部で23本だけ', fx='japan', k=23, one=True, cap='1等は\n23本'),
    dict(emo='scared', spk=Z, say='クラスの人数より、少ない…', sub='クラスの人数より\n少ない…', fx='japan', k=23, one=True),
    dict(spk=K, say='百万円の4等は、1380本。去年の1.5倍。', sub='100万円の4等は1380本\n去年の1.5倍', fx='japan', k=23, cap='4等は\n去年の1.5倍'),
    # 中身
    dict(emo='smug', spk=K, say='でも本当に面白いのは、30億円の中身。', sub='でも本当に面白いのは\n30億円の中身', fx='grades', k=0, ch='30億円の中身'),
    dict(spk=K, say='1等は7億円。', sub='1等は7億円', fx='grades', k=1),
    dict(spk=K, say='前後賞は、1等のとなりの番号。前と後ろで、3億円。', sub='前後賞は1等の隣の番号\n前と後ろで3億円', fx='grades', k=2),
    dict(spk=K, say='2等は1億円。ここまでで、11億円。', sub='2等は1億円\nここまでで11億円', fx='grades', k=3, cap='11億円', capdy=300),
    dict(emo='think', spk=Z, say='じゃあ、残りの19億円は？', sub='じゃあ\n残りの19億円は？', fx='grades', k=3, grow=False),
    dict(spk=K, say='3等、4等、組違い賞で、合わせて約1億円。', sub='3等・4等・組違い賞で\n合わせて約1億円', fx='grades', k=6, hl=[3, 4, 5]),
    dict(emo='surprise', spk=Z, say='え、まだ18億円足りないよ？', sub='え、まだ\n18億円足りないよ？', fx='grades', k=6, grow=False),
    dict(emo='smug', spk=K, say='残りは、小さい当たりのかたまり。', sub='残りは\n小さい当たりの塊', fx='grades', k=6, grow=False),
    dict(spk=K, say='1万円の5等が、6万本で6億円。', sub='1万円の5等が\n6万本で6億円', fx='grades', k=7),
    dict(spk=K, say='3000円の6等が、20万本で6億円。', sub='3000円の6等が\n20万本で6億円', fx='grades', k=8),
    dict(spk=K, say='300円の7等が、200万本で6億円。', sub='300円の7等が\n200万本で6億円', fx='grades', k=9, react='surprise', pay=True),
    dict(emo='surprise', spk=Z, say='300円が、1等とほぼ同じ！？', sub='300円が\n1等とほぼ同じ！？', fx='grades', k=9, hl=[0, 8], grow=False),
    dict(spk=K, say='戻るお金の6割は、1万円以下の当たり。', sub='戻るお金の6割は\n1万円以下の当たり', fx='mount', g=9, smallfirst=True, cap='6割は\n1万円以下', pay=True),
    # 何枚に1枚
    dict(emo='think', spk=Z, say='300円って、どれくらい当たるの？', sub='300円って\nどれくらい当たるの？', fx='tickets', k=0, ch='何枚に1枚当たる？'),
    dict(spk=K, say='10枚に1枚。', sub='10枚に1枚', fx='tickets', k=1, cap='10枚に1枚', capdy=330),
    dict(emo='think', spk=Z, say='じゃあ、3000円の6等は？', sub='じゃあ\n3000円の6等は？', fx='big', bigt='6等 3000円'),
    dict(spk=K, say='100枚に1枚。', sub='100枚に1枚', fx='big', bigt='6等 3000円', cap='100枚に1枚', capdy=230),
    dict(emo='think', spk=Z, say='1万円の5等は？', sub='1万円の5等は？', fx='big', bigt='5等 1万円'),
    dict(spk=K, say='約333枚に1枚。', sub='約333枚に1枚', fx='big', bigt='5等 1万円', cap='約333枚に1枚', capdy=230),
    dict(emo='think', spk=Z, say='百万円の4等は？', sub='100万円の4等は？', fx='big', bigt='4等 100万円'),
    dict(spk=K, say='約33万枚に1枚。', sub='約33万枚に1枚', fx='big', bigt='4等 100万円', cap='約33万枚に1枚', capdy=230),
    dict(emo='surprise', spk=Z, say='急に、遠くなった！', sub='急に\n遠くなった！', fx='big', bigt='4等 100万円'),
    dict(spk=K, say='当たりの紙は、全部で約226万枚。', sub='当たる紙は\n全部で約226万枚', fx='tickets', k=2),
    dict(spk=K, say='残りの約1774万枚は、0円。', sub='残りの約1774万枚は\n0円', fx='tickets', k=3, cap='約9割が\n0円', capdy=-40, react='surprise', pay=True),
    dict(emo='scared', spk=Z, say='9割が、ただの紙…', sub='9割が\nただの紙…', fx='tickets', k=3),
    dict(spk=K, say='2000万枚を、1枚1秒で確かめると…', sub='2000万枚を\n1枚1秒で確かめると…', fx='clock', ch='確かめるだけで…'),
    dict(spk=K, say='休まずやって、約231日。', sub='休まずやって\n約231日', fx='clock', anim=False, cap='約231日', capdy=260),
    dict(emo='surprise', spk=Z, say='確かめ終わるの、夏じゃん！', sub='確かめ終わるの\n夏じゃん！', fx='clock', anim=False),
    # 残りの30億
    dict(emo='think', spk=Z, say='消えた30億円は、どこへ行くの？', sub='消えた30億円は\nどこへ行くの？', fx='half', g=9, ch='残りの30億円は？'),
    dict(spk=K, say='当たりに回すのは、売上の半分まで。法律で決まってる。', sub='当たりに回すのは売上の半分まで\n法律で決まってる', fx='half', g=9, cap='半分まで'),
    dict(spk=K, say='残りは、売るための費用と、自治体の公共事業などに使われる。', sub='残りは売るための費用と\n自治体の公共事業などに', fx='half', g=9, cap='公共事業\nなど'),
    dict(emo='normal', spk=Z, say='じゃあ、町のためには、なってるんだ。', sub='じゃあ\n町のためにはなってるんだ', fx='half', g=9),
    # 1万6400年
    dict(emo='think', spk=Z, say='60億円って、ためると何日？', sub='60億円って\n貯めると何日？', fx='yen1000', anim=True, ch='60億円って？'),
    dict(spk=K, say='1日千円ずつなら、600万日。', sub='1日1000円ずつなら\n600万日', fx='yen1000'),
    dict(spk=K, say='約1万6400年。', sub='約1万6400年', fx='yen1000', yr=True),
    dict(emo='scared', spk=Z, say='ボク、そんなに生きられない…', sub='ボク、そんなに\n生きられない…', fx='yen1000', yr=True),
    # 1枚だけ
    dict(emo='smug', spk=K, say='いちばんやばいのは、ここから。', sub='いちばんやばいのは\nここから', fx='stack3d', ch='1枚だけ買うと？'),
    dict(spk=K, say='1枚だけ買ったら、1等の確率は？', sub='1枚だけ買ったら\n1等の確率は？', fx='stack3d'),
    dict(emo='think', spk=Z, say='百万分の1、くらい？', sub='100万分の1\nくらい？', fx='stack3d', miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='big', bigt='1等', flash=True, gap=0.2),
    dict(spk=K, say='2000万分の1。', sub='2000万分の1', fx='big', bigt='1等の確率', cap='2000万分の1', react='surprise', pay=True, big=True),
    dict(emo='surprise', spk=Z, say='1ユニットに、1本だけだから…', sub='1ユニットに\n1本だけだから…', fx='big', bigt='2000万枚に\n1本'),
    dict(spk=K, say='ちなみに、年末ジャンボミニは、1等が3000万円。', sub='ちなみに年末ジャンボミニは\n1等が3000万円', fx='big', bigt='ミニの1等\n3000万円', ch='ミニなら？'),
    dict(spk=K, say='1ユニットに10本。確率は、百万分の1。', sub='1ユニットに10本\n確率は100万分の1', fx='big', bigt='1000万枚に\n10本', cap='100万分の1', capdy=250),
    dict(emo='surprise', spk=Z, say='ボクの予想、ミニなら当たってた！', sub='ボクの予想\nミニなら当たってた！', fx='big', bigt='1000万枚に\n10本'),
    dict(emo='smug', spk=K, say='でも、ミニも戻る平均は、約半分。', sub='でも、ミニも\n戻る平均は約半分', fx='big', bigt='ミニも\n約半分'),
    dict(spk=K, say='全部買っても、1枚買っても、平均で戻るのは約半分。', sub='全部買っても、1枚買っても\n平均で戻るのは約半分', fx='mount', g=9, cap='平均は\n約半分'),
    dict(emo='think', spk=Z, say='60億円、ニンジンにしとけばよかった…', sub='60億円\nニンジンにしとけばよかった…', fx='carrot'),
    dict(emo='smug', spk=K, say='それなら、全部食べられるね。', sub='それなら\n全部食べられるね', fx='carrot'),
    dict(spk=K, say='買うなら、なくなってもいい額で楽しもう。', sub='買うなら\nなくなってもいい額で楽しもう', fx='mount', g=9, cap='なくなっても\nいい額で'),
    dict(spk=K, say='次は、全力で走る馬が、口で息できない話。', sub='次は、全力で走る馬が\n口で息できない話', fx='title'),
    dict(emo='scared', spk=Z, say='それ、ボクのことじゃん…', sub='それ\nボクのことじゃん…', fx='title'),
    dict(emo='think', spk=Z, say='いくら戻ると思ってた？コメントしてね！', sub='いくら戻ると思ってた？\nコメントしてね！', fx='mount', g=9, ch='あなたの予想は？'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', fx='mount', g=9, endscreen=True, gap=0.1),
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
    chn = '年末ジャンボ、全部買うと？'
    for M in lines:
        if M['t0'] <= t and 'ch' in M: chn = M['ch']
    d.rounded_rectangle((1000, 50, 1880, 160), 28, fill=(8, 10, 14), outline=(90, 100, 130), width=4)
    text_c(d, (1440, 105), chn, min(56, int(820 / max(1, len(chn)))), fill='white', stroke=0)
    low = L.get('fx') in ('count', 'japan', 'grades')
    cap_draw(d, L, t, CX, CY + L.get('capdy', 285 if low else 0), 620 if low else 700, 64 if low else 110, L is lines[0])
    d.rectangle((990, 200, 1890, 206), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 690, 1040, 1880 - hakase.width, 360, 92, 1005, 860, sx=1440)
    text_c(d, (CX, 1000), '※当せん金・本数は2026年 年末ジャンボ（第1134回）の公式発表。買い方の紹介ではありません', 22, fill=(170, 175, 190), stroke=0)
    text_c(d, (CX, 1034), '※戻る額は1ユニット（2000万枚）の当せん金の合計。1枚ずつの結果はばらつきます', 22, fill=(150, 160, 170), stroke=0)
    text_c(d, (CX, 1064), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(150, 160, 170), stroke=0)
    if L.get('fx') in ('stack3d',): text_c(d, (CX, 120), '※3DCGのイメージ', 26, fill=(200, 200, 210), stroke=4)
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
    chs = [('0:00', 'オープニング・年末ジャンボを全部買うと、1等は必ず当たる')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/jb/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    import json
    json.dump([dict(t0=L['t0'], t1=L['t1'], pay=L.get('pay', False), miss=L.get('miss', False), big=L.get('big', False), say=L['say']) for L in lines], open('/home/claude/jb/jm_times.json', 'w'), ensure_ascii=False)
    print('total', total)
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]:
            frame(float(tt)).save(f'/tmp/claude-0/jbm_{tt}.jpg')
    else:
        render(TAG, total, frame, '/home/claude/jb/main_raw.mp4')
        print('ok')
