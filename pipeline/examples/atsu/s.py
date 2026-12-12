import sys
from ak import *
TAG = 'aks'
lines = [
    dict(emo='smug', spk=K, say='湿度100パーセントなら、たった31度で、体は限界。', sub='湿度100%なら\nたった31℃で限界', img='humid.jpg', T=31, RH=100, cool=0, hold=True, cap='31℃で\n限界', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、31度！？普通の夏じゃん！', sub='え、31℃！？\n普通の夏じゃん！', img='humid.jpg', T=31, RH=100, cool=0, hold=True),
    dict(spk=K, say='あなた目線で、上げてみよう。', sub='あなた目線で\n上げてみよう', img='ginza.jpg', T=30, RH=50, cool=0.75, hold=True),
    dict(spk=K, say='35度。空気が、肌より熱くなる。', sub='35℃\n空気が肌より熱くなる', img='shibuya.jpg', fx='in', T=35, RH=50, cool=0.5, cap='空気＞肌'),
    dict(emo='normal', spk=Z, say='じゃあ、60度なんて即アウトでしょ。', sub='じゃあ60℃なんて\n即アウトでしょ', img='haze_road.jpg', T=60, RH=13, cool=0.15),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='haze_road.jpg', T=60, RH=13, cool=0.15, hold=True, flash=True, gap=0.2),
    dict(spk=K, say='サウナは80度から100度。でも乾いてるから、少しならはいれる。', sub='サウナは80〜100℃\nでも乾いてるから入れる', img='sauna1.jpg', T=90, RH=15, cool=0.1, cap='80〜100℃', react='surprise'),
    dict(spk=K, emo='smug', say='本当に怖いのは湿気。汗が乾かないと、熱が逃げない。', sub='本当に怖いのは湿気\n汗が乾かず熱が逃げない', img='humid.jpg', fx='drip', T=31, RH=100, cool=0, hold=True, cap='汗が\n乾かない'),
    dict(emo='scared', spk=Z, say='こわ…', sub='こわ…', img='humid.jpg', fx='drip', T=31, RH=100, cool=0, hold=True),
    dict(emo='think', spk=Z, say='で、湿度100パーセントだと、何度で限界？', sub='で、湿度100%だと\n何℃で限界？', img='humid.jpg', T=31, RH=100, cool=0, hold=True, gap=0.05),
]
for L in lines: L.setdefault('speed', 1.18)
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
mix(TAG, total, '/home/claude/bgm/Inspired_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 680, 375
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (30, 20, 16)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60):  # タイルっぽい暖色の暗い背景
    y = i * 60
    for j in range(-1, W // 60 + 1):
        bd.rectangle((j * 60 + 3, y + 3, j * 60 + 57, y + 57), fill=(40, 28, 22))

def frame(t):
    L = cur_line(lines, t) or lines[0]
    Tn = state_at(lines, t, 'T', 30); RH = state_at(lines, t, 'RH', 50); cool = state_at(lines, t, 'cool', 0.5)
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R), Tn, RH), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 110, 40, W - 110, 250, Tn, RH, cool, L.get('Tq'), 74, L.get('T'))
    cap_draw(d, L, t, CX, CY, 660, 130, L is lines[0])
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1850, 860)
    text_c(d, (W // 2, 1078), '※実データをもとにした、単純化した空想のシミュレーションです', 27, fill=(170, 175, 180), stroke=0)
    text_c(d, (W // 2, 1898), '※31℃は若く健康な人の実験（軽い運動）の値。メーターはイメージ', 24, fill=(150, 155, 160), stroke=0)
    return fr

if len(sys.argv) > 1:
    for tt in sys.argv[1:]:
        frame(float(tt)).save(f'/tmp/aks_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/atsu/short.mp4')
    print('ok', total)
