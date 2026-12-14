import sys
sys.path.insert(0, '/home/claude/dte')
from dk import *
TAG = 'dts'
HD = dict(img='car3.jpg', fx='hands', nowheel=True, hy=0.50, hx=0.45)
lines = [
    dict(emo='smug', spk=K, say='見えない手が、ハンドルをつかむ道がある。', sub='見えない手が\nハンドルをつかむ道', **HD, st=1, cap='見えない手', capdy=-230, react='surprise', yr=1921, hold=True),
    dict(emo='surprise', spk=Z, say='え、運転中に！？むりむり！', sub='え、運転中に！？\n無理無理！', **HD, st=2, yr=1921, hold=True),
    dict(spk=K, say='イギリスの荒れ野の道、ビー、さん、に、いち、に。', sub='イギリスの荒れ野の道\nB3212', img='road.jpg', cap='B3212', capdy=-230, yr=1921, hold=True),
    dict(spk=K, say='1921年、新聞が、見えない手と書いた。', sub='1921年 新聞が\n「見えない手」と書いた', img='clapper.jpg', grade=False, cap='1921年', capdy=-230, yr=1921, hold=True),
    dict(emo='scared', spk=Z, say='ゆうれいの手…？', sub='幽霊の手…？', img='houndtor.jpg', yr=1921, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='road.jpg', fx='curve', st=1, flash=True, gap=0.15, yr=1921, hold=True),
    dict(spk=K, say='調べると、あぶないカーブがあると言われた。', sub='調べると　危ない\nカーブがあると言われた', img='road.jpg', fx='curve', st=2, cap='危ないカーブ', capdy=-260, react='surprise', yr=1921, hold=True),
    dict(emo='surprise', spk=Z, say='道のせい！？', sub='道のせい！？', img='road.jpg', fx='curve', st=2, yr=1921, hold=True),
    dict(spk=K, say='でも、うわさは100年たっても消えない。', sub='でも うわさは\n100年たっても消えない', img='fogq.jpg', yr=2026, cap='100年', capdy=-230),
    dict(emo='think', spk=Z, say='じゃあ、あの手は、なに？', sub='じゃあ、あの手は\n何？', **HD, st=1, gap=0.05, yr=2026, hold=True),
]
for L in lines: L.setdefault('speed', 1.18)
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 640, 390
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = bg_moor(W, H)

def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud_year(d, 150, 70, W - 150, 190, year_at(lines, t), 72)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1215, 104, 1850, 1000)
    text_c(d, (W // 2, 1062), '※言い伝え・うわさをもとにした紹介です。', 26, fill=(150, 160, 170), stroke=0)
    text_c(d, (W // 2, 1094), '実在の場所の立ち入り禁止区域には入らないでください', 26, fill=(150, 160, 170), stroke=0)
    text_c(d, (W // 2, 1898), '※実データをもとにした単純化した紹介。手・道の図はイメージ', 24, fill=(150, 155, 160), stroke=0)
    return fr

if len(sys.argv) > 1:
    for tt in sys.argv[1:]:
        frame(float(tt)).save(f'/tmp/dts_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/dte/short.mp4')
    print('ok', total)
