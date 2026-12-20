import sys, wave
sys.path.insert(0, '/home/claude/gb')
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
from gbk import *
W, H = 1920, 1080
TAG = 'gbm'
import os
BGM = '/home/claude/bgm/bgm_loop.wav'
lines = [
    dict(emo='smug', spk=K, say='百万円で千回賭けたら、いちばん残るのは？', sub='100万円で1000回賭けたら\nいちばん残るのは？', fx='title', cap='100万円×\n1000回', speed=1.15),
    dict(spk=K, say='競馬、ボートレース、パチンコ、宝くじ、エフエックス。', sub='競馬、ボートレース\nパチンコ、宝くじ、FX', fx='lanes_intro'),
    dict(emo='think', spk=Z, say='宝くじでしょ！一発あるし！', sub='宝くじでしょ！\n一発あるし！', fx='lanes_intro'),
    dict(emo='smug', spk=K, say='じゃあ、まず宝くじだけ。', sub='じゃあ\nまず宝くじだけ', fx='race', lanes=[3], u=(0, 0)),
    dict(spk=K, say='千円ずつ、千回。早送り。', sub='1000円ずつ1000回\n早送り', fx='race', lanes=[3], u=(0, 1)),
    dict(spk=K, say='結果は、約46万円。', sub='結果は\n約46万円', fx='race', lanes=[3], u=(1, 1), cap='約46万円', react='surprise', pay=True),
    dict(emo='surprise', spk=Z, say='半分以上、消えた！？', sub='半分以上\n消えた！？', fx='race', lanes=[3], u=(1, 1)),
    dict(spk=K, say='当たりに回るのは、半分以下。', sub='当たりに回るのは\n半分以下', fx='race', lanes=[3], u=(1, 1), cap='売上の\n50%以下'),
    dict(spk=K, say='法律で、そう決まってる。', sub='法律で\nそう決まってる', fx='race', lanes=[3], u=(1, 1)),
    dict(emo='think', spk=Z, say='でも、当たる人もいるよね？', sub='でも\n当たる人もいるよね？', fx='race', lanes=[3], u=(1, 1)),
    dict(spk=K, say='いる。でも当たりのお金は、ごく一部に集まる。', sub='いる。でも当たりのお金は\nごく一部に集まる', fx='race', lanes=[3], u=(1, 1)),
    dict(spk=K, say='だから多くの人は、平均より減りやすい。', sub='だから多くの人は\n平均より減りやすい', fx='race', lanes=[3], u=(1, 1), cap='多くの人は\n平均より減る'),
    dict(emo='think', spk=Z, say='54万円って、ニンジン何本分？', sub='54万円って\nニンジン何本分？', fx='carrot'),
    dict(emo='smug', spk=K, say='数えなくていい。', sub='数えなくていい', fx='carrot_fall'),
    dict(emo='smug', spk=K, say='でも本当にやばいのは、このあと。', sub='でも本当にやばいのは\nこのあと', fx='title'),
    # ルール
    dict(spk=K, say='ルールはこう。百万円を、千円ずつ。', sub='ルールはこう\n100万円を1000円ずつ', fx='title', ch='ルール：1回1000円×1000回'),
    dict(spk=K, say='当たったお金は、とっておく。', sub='当たったお金は\nとっておく', fx='title'),
    dict(emo='think', spk=Z, say='千回も、やるの？', sub='1000回も\nやるの？', fx='title'),
    dict(spk=K, say='早送りでやる。いちばん残るのを予想して。', sub='早送りでやる\nいちばん残るのを予想して', fx='count', gap=3.1),
    dict(emo='think', spk=Z, say='パチンコかな。負けにくそう。', sub='パチンコかな\n負けにくそう', fx='count'),
    dict(emo='smug', spk=K, say='よーい、スタート！', sub='よーい、スタート！', fx='race', u=(0, 0.02), ch='1000回レース'),
    dict(spk=K, say='百回目。まだ、横ならび。', sub='100回目\nまだ横ならび', fx='race', u=(0.02, 0.1)),
    dict(emo='normal', spk=Z, say='ボート、そこだ、まくれー！', sub='ボート、そこだ\nまくれー！', fx='race', u=(0.1, 0.18)),
    dict(emo='surprise', spk=Z, say='宝くじ、もう遅れてる！', sub='宝くじ\nもう遅れてる！', fx='race', u=(0.18, 0.3)),
    dict(spk=K, say='300回目。宝くじが、ひとり旅で最下位。', sub='300回目\n宝くじが一人旅で最下位', fx='race', u=(0.3, 0.38), hl=3),
    dict(emo='scared', spk=Z, say='ひとり旅って、さみしい言い方…', sub='一人旅って\n寂しい言い方…', fx='race', u=(0.38, 0.45)),
    dict(spk=K, say='五百回目。競馬とボートが、競ってる。', sub='500回目\n競馬とボートが競ってる', fx='race', u=(0.45, 0.55)),
    dict(emo='normal', spk=Z, say='がんばれ、競馬ー！', sub='がんばれ\n競馬ー！', fx='race', u=(0.55, 0.7)),
    dict(spk=K, say='800回目。パチンコが、少しリード。', sub='800回目\nパチンコが少しリード', fx='race', u=(0.7, 0.8), hl=2),
    dict(emo='normal', spk=Z, say='そのまま、そのまま！', sub='そのまま\nそのまま！', fx='race', u=(0.8, 0.88)),
    dict(emo='smug', spk=K, say='千回目、ゴール！', sub='1000回目\nゴール！', fx='race', u=(0.88, 1.0)),
    dict(spk=K, say='ボートレース、約75万円。', sub='ボートレース\n約75万円', fx='race', u=(1, 1), hl=1, cap='ボート\n約75万円'),
    dict(spk=K, say='競馬の単勝、約80万円。', sub='競馬の単勝\n約80万円', fx='race', u=(1, 1), hl=0, cap='競馬（単勝）\n約80万円'),
    dict(spk=K, say='パチンコは、目安で約85万円。', sub='パチンコは\n目安で約85万円', fx='race', u=(1, 1), hl=2, cap='パチンコ\n約85万円（目安）', react='surprise', pay=True),
    dict(emo='surprise', spk=Z, say='予想、当たった！ボク天才！', sub='予想、当たった！\nボク天才！', fx='race', u=(1, 1), hl=2, miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='race', u=(1, 1), hl=2, flash=True, gap=0.2),
    dict(spk=K, say='それでも、15万円消えてる。', sub='それでも\n15万円消えてる', fx='shrink', cap='−15万円', pay=True),
    dict(emo='scared', spk=Z, say='…あ、減ってる。', sub='…あ、減ってる', fx='shrink'),
    dict(spk=K, say='どれも、百万円より増えてない。', sub='どれも\n100万円より増えてない', fx='stacks5', cap='どれも\n増えない'),
    dict(emo='think', spk=Z, say='パチンコの85万円って、だれが決めたの？', sub='パチンコの85万円って\n誰が決めたの？', fx='stacks5', ch='パチンコと競馬の「目安」'),
    dict(spk=K, say='公式の数字は、ないんだ。', sub='公式の数字は\nないんだ', fx='stacks5', cap='公式の数字\nなし'),
    dict(spk=K, say='お店や台で、ちがうから。だから、目安。', sub='お店や台で違うから\nだから、目安', fx='stacks5'),
    dict(emo='think', spk=Z, say='競馬は、買い方でちがうの？', sub='競馬は\n買い方で違うの？', fx='kenshu', k=0),
    dict(spk=K, say='ちがう。単勝は80パーセント。', sub='違う。\n単勝は80%', fx='kenshu', k=1),
    dict(spk=K, say='三連単は、72.5パーセント。', sub='3連単は\n72.5%', fx='kenshu', k=2),
    dict(spk=K, say='ウィンファイブは、70パーセント。', sub='WIN5は\n70%', fx='kenshu', k=3, react='surprise'),
    dict(emo='surprise', spk=Z, say='むずかしいほど、減るの！？', sub='難しいほど\n減るの！？', fx='kenshu', k=3),
    dict(spk=K, say='ウィンファイブで千回なら、約70万円。', sub='WIN5で1000回なら\n約70万円', fx='kenshu', k=3, cap='約70万円'),
    dict(emo='scared', spk=Z, say='夢を買うほど、高くつく…', sub='夢を買うほど\n高くつく…', fx='kenshu', k=3),
    # なぜ
    dict(emo='think', spk=Z, say='なんで、みんな減るの？', sub='なんで\nみんな減るの？', fx='balls', ch='なぜ全部減る？'),
    dict(spk=K, say='賭けたお金から、先に引かれる分がある。', sub='賭けたお金から\n先に引かれる分がある', fx='balls'),
    dict(spk=K, say='主催者の取り分だ。', sub='主催者の取り分', fx='balls', cap='主催者の\n取り分'),
    dict(spk=K, say='ボートレースなら、売上の約25パーセント。', sub='ボートレースなら\n売上の約25%', fx='take', cap='約25%', capdy=-295),
    dict(emo='surprise', spk=Z, say='最初から、取られてるの！？', sub='最初から\n取られてるの！？', fx='take'),
    dict(spk=K, say='平均すると、千円が750円になる。', sub='平均すると\n1000円が750円になる', fx='take', cap='1000円→\n750円', capdy=-295),
    # FX
    dict(emo='think', spk=Z, say='じゃあ、エフエックスは？', sub='じゃあ\nFXは？', fx='fxline', ch='FXは？'),
    dict(spk=K, say='エフエックスは、賭けじゃなくて取引。', sub='FXは\n賭けじゃなくて取引', fx='fxline'),
    dict(spk=K, say='主催者の取り分は、ない。', sub='主催者の取り分は\nない', fx='fxline'),
    dict(emo='surprise', spk=Z, say='じゃあ、エフエックスが最強？', sub='じゃあ\nFXが最強？', fx='fxline'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='fxline', flash=True, gap=0.2),
    dict(spk=K, say='平均は、手数料の分だけマイナス。', sub='平均は\n手数料の分だけマイナス', fx='fxline', cap='平均は\n少しマイナス', pay=True),
    dict(spk=K, say='上がるか下がるかも、読めない。', sub='上がるか下がるかも\n読めない', fx='fxline'),
    dict(emo='scared', spk=Z, say='ゆれ、こわ…', sub='ゆれ、こわ…', fx='fxline'),
    # 続けたら
    dict(emo='smug', spk=K, say='いちばんやばいのは、ここから。', sub='いちばんやばいのは\nここから', fx='stack3d', ch='続けたら？1万回'),
    dict(spk=K, say='残ったお金で、また千回賭けたら？', sub='残ったお金で\nまた1000回賭けたら？', fx='stack3d'),
    dict(emo='think', spk=Z, say='取り返せる、かも！', sub='取り返せる\nかも！', fx='stack3d'),
    dict(spk=K, say='10周、つまり一万回やると…', sub='10周、つまり\n1万回やると…', fx='repeat', rd=2.0),
    dict(spk=K, say='競馬の単勝は、約11万円。', sub='競馬の単勝は\n約11万円', fx='repeat', anim=False, hl=0, cap='約11万円'),
    dict(spk=K, say='ボートレースは、約5万6000円。', sub='ボートレースは\n約5万6000円', fx='repeat', anim=False, hl=1, cap='約5万6000円'),
    dict(spk=K, say='宝くじは、約400円。', sub='宝くじは\n約400円', fx='repeat', anim=False, hl=3, cap='約400円', react='surprise', pay=True, big=True),
    dict(emo='surprise', spk=Z, say='百万円が、400円！？', sub='100万円が\n400円！？', fx='repeat', anim=False, hl=3),
    dict(spk=K, say='続けるほど、どれも減っていく。', sub='続けるほど\nどれも減っていく', fx='stack3d', spd=1.6, cap='続けるほど\n減る'),
    dict(emo='think', spk=Z, say='そもそも、百万円って、どのくらい？', sub='そもそも\n100万円ってどのくらい？', fx='big', bigt='100万円'),
    dict(spk=K, say='毎日千円ずつ貯めたら、千日。', sub='毎日1000円ずつ貯めたら\n1000日', fx='big', bigt='1日1000円\n×1000日'),
    dict(spk=K, say='だいたい、2年と9か月。', sub='だいたい\n2年と9か月', fx='big', bigt='1日1000円\n×1000日', cap='約2年9か月', capdy=230),
    dict(emo='surprise', spk=Z, say='それが、400円！？', sub='それが\n400円！？', fx='big', bigt='約400円'),
    dict(spk=K, say='宝くじで一万回なら、平均はそうなる。', sub='宝くじで1万回なら\n平均はそうなる', fx='repeat', anim=False, hl=3),
    dict(emo='scared', spk=Z, say='2年9か月が、400円…', sub='2年9か月が\n400円…', fx='repeat', anim=False, hl=3),
    # 最後
    dict(spk=K, say='最後に、5つの山を並べよう。', sub='最後に\n5つの山を並べよう', fx='stacks5', ch='5つの山を並べると'),
    dict(spk=K, say='いちばん残っても、百万円より少ない。', sub='いちばん残っても\n100万円より少ない', fx='stacks5', cap='増えたのは\n0個'),
    dict(emo='normal', spk=Z, say='百万円、ニンジンにしとけばよかった…', sub='100万円\nニンジンにしとけばよかった…', fx='carrot'),
    dict(emo='smug', spk=K, say='それなら、全部食べられるね。', sub='それなら\n全部食べられるね', fx='carrot'),
    dict(spk=K, say='遊ぶなら、なくなってもいい額だけ。', sub='遊ぶなら\nなくなってもいい額だけ', fx='stacks5', cap='なくなっても\nいい額だけ'),
    dict(spk=K, say='競馬やボートは、はたち未満はできないよ。', sub='競馬やボートは\n20歳未満はできないよ', fx='stacks5', cap='20歳未満は\nできません'),
    dict(spk=K, say='次は、あと1回で取り返せる、がやめられない理由。', sub='次は「あと1回で取り返せる」が\nやめられない理由', fx='stack3d', spd=0.6),
    dict(emo='scared', spk=Z, say='それ、ボクのことじゃん…', sub='それ\nボクのことじゃん…', fx='stack3d', spd=0.6),
    dict(emo='think', spk=Z, say='どの山が残ると思ってた？コメントしてね！', sub='どの山が残ると思ってた？\nコメントしてね！', fx='stacks5', ch='あなたの予想は？'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', fx='stacks5', endscreen=True, gap=0.1),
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
    chn = '100万円で1000回賭けたら？'
    for M in lines:
        if M['t0'] <= t and 'ch' in M: chn = M['ch']
    d.rounded_rectangle((1000, 50, 1880, 160), 28, fill=(8, 10, 14), outline=(90, 100, 130), width=4)
    text_c(d, (1440, 105), chn, min(56, int(820 / max(1, len(chn)))), fill='white', stroke=0)
    low = L.get('fx') in ('race', 'repeat', 'lanes_intro', 'count', 'kenshu', 'take')
    cap_draw(d, L, t, CX, CY + L.get('capdy', 285 if low else 0), 620 if low else 700, 64 if low else 110, L is lines[0])
    d.rectangle((990, 200, 1890, 206), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 690, 1040, 1880 - hakase.width, 360, 92, 1005, 860, sx=1440)
    text_c(d, (CX, 1000), '※競馬・ボートは20歳未満不可（パチンコは18歳未満不可）。必勝法の紹介ではありません', 22, fill=(170, 175, 190), stroke=0)
    text_c(d, (CX, 1034), '※公開データの払戻率をもとにした平均（期待値）の目安。パチンコは公式の数字なし', 22, fill=(150, 160, 170), stroke=0)
    text_c(d, (CX, 1064), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(150, 160, 170), stroke=0)
    if L.get('fx') in ('balls', 'stack3d'): text_c(d, (CX, 120), '※3DCGのイメージ', 26, fill=(200, 200, 210), stroke=4)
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
    chs = [('0:00', 'オープニング・100万円で1000回賭けたら？')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/gb/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    import json
    json.dump([dict(t0=L['t0'], t1=L['t1'], pay=L.get('pay', False), miss=L.get('miss', False), big=L.get('big', False), say=L['say']) for L in lines], open('/home/claude/gb/gm_times.json', 'w'), ensure_ascii=False)
    print('total', total)
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]:
            frame(float(tt)).save(f'/tmp/gbm_{tt}.jpg')
    else:
        render(TAG, total, frame, '/home/claude/gb/main_raw.mp4')
        print('ok')
