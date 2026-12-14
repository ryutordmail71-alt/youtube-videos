import sys
sys.path.insert(0, '/home/claude/hyo')
from hk import *
TAG = 'hys'
JP = ('jp', 137.5, 38.5, 22); SETO = ('seto', 133.1, 34.1, 4.6); TSUG = ('jp', 140.8, 41.5, 4.2)
LJP = [(142.8, 43.6, '北海道'), (140.4, 39.3, '本州'), (134.6, 39.8, '日本海'), (131.6, 42.4, '大陸')]
LSETO = [(133.0, 34.3, '瀬戸内海'), (133.4, 33.55, '四国'), (133.6, 34.95, '本州')]
BB = [(141.4, 42.5, 'higuma.jpg', 'ヒグマ'), (141.0, 40.4, 'tsuki.jpg', 'ツキノワグマ')]
lines = [
    dict(emo='smug', spk=K, say='瀬戸内海の海の底から、ゾウの骨が出てくる。', sub='瀬戸内海の海の底から\nゾウの骨が出てくる', img='naumann.jpg', cap='海の底から\nゾウの骨', react='surprise', speed=1.15),
    dict(emo='surprise', spk=Z, say='え、海にゾウ！？', sub='え、海にゾウ！？', map=SETO, k=0, labels=LSETO),
    dict(spk=K, say='2万年前、海は約120メートル低かった。', sub='2万年前　海は\n約120m低かった', map=JP, k=(0, 1), labels=LJP, cap='約120m', capdy=-260),
    dict(spk=K, say='瀬戸内海は平均38メートル。まるごと陸。', sub='瀬戸内海は平均38m\nまるごと陸', map=SETO, k=(0, 1), labels=LSETO, cap='まるごと陸', capdy=-260, react='surprise'),
    dict(emo='surprise', spk=Z, say='ゾウが歩いて渡ってた！？', sub='ゾウが\n歩いて渡ってた！？', map=SETO, k=1, labels=LSETO[1:], bubbles=[(133.0, 34.25, 'naumann.jpg', 'ナウマンゾウ')]),
    dict(emo='think', spk=Z, say='じゃあ北海道も、歩いて行けた？', sub='じゃあ北海道も\n歩いて行けた？', map=JP, k=1, labels=LJP),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', map=TSUG, k=1, glow=hmap.TSUGARU, flash=True, gap=0.15),
    dict(spk=K, say='津軽海峡は、120メートルより深い。海が残った。', sub='津軽海峡は120mより深い\n海が残った', map=TSUG, k=1, glow=hmap.TSUGARU, cap='海が残った', capdy=-260),
    dict(spk=K, say='だから北海道はヒグマ、本州はツキノワグマ。', sub='だから北海道はヒグマ\n本州はツキノワグマ', map=TSUG, k=1, glow=hmap.TSUGARU, bubbles=BB, react='surprise'),
    dict(emo='think', spk=Z, say='で、瀬戸内海の海の底から、なんでゾウ？', sub='で、瀬戸内海の\n海の底から なんでゾウ？', img='naumann.jpg', focus=(0.3, 0.5), gap=0.05),
]
for L in lines: L.setdefault('speed', 1.18)
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
mix(TAG, total, '/home/claude/bgm/Investigations_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 680, 375
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (10, 22, 34)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60):
    for j in range(-1, W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(16, 30, 44))

def frame(t):
    L = cur_line(lines, t) or lines[0]
    k = sea_level(lines, t)
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 110, 40, W - 110, 250, k, 80)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 660, 130, L is lines[0])
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1215, 104, 1850, 1000)
    text_c(d, (W // 2, 1078), '※実データをもとにした、単純化した空想のシミュレーションです', 27, fill=(170, 175, 180), stroke=0)
    text_c(d, (W // 2, 1898), '※海面は目安。地図は浅い海を陸として描いたイメージ（Natural Earth）', 24, fill=(150, 155, 160), stroke=0)
    return fr

if len(sys.argv) > 1:
    for tt in sys.argv[1:]:
        frame(float(tt)).save(f'/tmp/hys_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/hyo/short.mp4')
    print('ok', total)
