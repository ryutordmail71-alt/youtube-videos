import sys
from sk import *
TAG = 'shs'
lines = [
    dict(emo='smug', spk=K, say='海の底に行った人、2012年まで、たった3人。', sub='海の底に行った人\n2012年まで たった3人', img='deep1.jpg', grade=False, D=10900, Y=2012, hold=True, cap='たった\n3人', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、月は12人なのに！？', sub='え、月は\n12人なのに！？', img='deep1.jpg', grade=False, fx='moon', D=10900, Y=2012, hold=True),
    dict(spk=K, say='最初の2人は、1960年。', sub='最初の2人は\n1960年', img='tri2.jpg', focus=(0.5, 0.2), D=0, Y=1960, hold=True, cap='1960年'),
    dict(spk=K, say='4時間47分かけて降りて、底にいたのは20分。', sub='4時間47分かけて降りて\n底にいたのは20分', img=None, fx='bars', D=10900, Y=1960),
    dict(emo='surprise', spk=Z, say='往復8時間で、20分！？', sub='往復8時間で\n20分！？', img=None, fx='dust', D=10900, Y=1960, hold=True),
    dict(emo='smug', spk=K, say='しかも次に行けたのは、52年後。', sub='しかも次に行けたのは\n52年後', img=None, fx='timeline', D=10900, Y=2012, react='surprise'),
    dict(emo='think', spk=Z, say='じゃあ今も、ずっと少ないまま？', sub='じゃあ今も\nずっと少ないまま？', img='okeanos1.jpg', D=10900, Y=2012, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='okeanos1.jpg', D=10900, Y=2012, hold=True, flash=True, gap=0.2),
    dict(spk=K, say='2019年、何度も潜れる潜水艇ができた。', sub='2019年 何度も潜れる\n潜水艇ができた', img=None, fx='sub', D=10900, Y=2019, hold=True, cap='何度も\n潜れる'),
    dict(emo='think', spk=Z, say='で、2012年までに行けたのは、何人だっけ？', sub='で、2012年までに\n行けたのは何人だっけ？', img='deep1.jpg', grade=False, D=10900, Y=2012, hold=True, gap=0.05),
]
for L in lines: L.setdefault('speed', 1.18)
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 680, 375
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (8, 14, 26)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60):  # 船の内壁っぽい暗い青の背景
    for j in range(-1, W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(14, 22, 38))

def frame(t):
    L = cur_line(lines, t) or lines[0]
    D = state_at(lines, t, 'D', 0); Y = state_at(lines, t, 'Y', 1960)
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R), D), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 110, 40, W - 110, 250, D, Y, 80)
    cap_draw(d, L, t, CX, CY, 660, 130, L is lines[0])
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1850, 860)
    text_c(d, (W // 2, 1078), '※実データをもとにした、単純化した空想のシミュレーションです', 27, fill=(170, 175, 180), stroke=0)
    text_c(d, (W // 2, 1898), '※マリアナ海溝チャレンジャー海淵。深さ・気圧は目安。メーターはイメージ', 24, fill=(150, 155, 160), stroke=0)
    return fr

if len(sys.argv) > 1:
    for tt in sys.argv[1:]:
        frame(float(tt)).save(f'/tmp/shs_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/shk/short.mp4')
    print('ok', total)
