import sys
from jk import *
TAG = 'jks'
lines = [
    dict(emo='smug', spk=K, say='バネ足ジャックは、67年つかまらなかった。', sub='バネ足ジャックは\n67年捕まらなかった', img='jack_crop2.jpg', grade=False, yr=1904, hold=True, cap='67年\n捕まらない', speed=1.15, react='surprise', fog=False),
    dict(emo='surprise', spk=Z, say='え、67年！？', sub='え、67年！？', img='jack_crop2.jpg', grade=False, yr=1904, hold=True, fog=False),
    dict(spk=K, say='あなたは、1837年のロンドンにいる。', sub='あなたは\n1837年のロンドンにいる', img='clap.jpg', yr=1837, hold=True),
    dict(spk=K, say='夜道で、屋根の上に影が立つ。', sub='夜道で\n屋根の上に影が立つ', img='chim.jpg', fx='stand', roof=0.47, fh=0.28, yr=1837, hold=True),
    dict(emo='scared', spk=Z, say='こわ…でも、ただの人でしょ？', sub='こわ…\nでも、ただの人でしょ？', img='chim.jpg', fx='stand', roof=0.47, fh=0.28, yr=1837, hold=True),
    dict(emo='normal', spk=K, say='2.7メートルの壁を、ひと跳び。', sub='2.7mの壁を\nひと跳び', img='chim.jpg', fx='jump', roof=0.47, fh=0.28, cap='2.7mを\nひと跳び', react='surprise'),
    dict(spk=K, say='1877年、兵士が撃った。', sub='1877年\n兵士が撃った', img='ald.jpg', fx='shot', roof=0.40, fh=0.22, yr=1877, cap='兵士が\n撃った'),
    dict(emo='think', spk=Z, say='さすがに、つかまったでしょ。', sub='さすがに\n捕まったでしょ', img='ald.jpg', fx='shot', roof=0.40, fh=0.22, yr=1877, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='ald.jpg', fx='shot', roof=0.40, fh=0.22, flash=True, gap=0.2, yr=1877, hold=True),
    dict(spk=K, say='効かずに、闇へ消えたという。', sub='効かずに\n闇へ消えたという', img='ald.jpg', fx='vanish', roof=0.40, fh=0.22, cap='効かずに\n消えた', react='surprise', yr=1877, hold=True),
    dict(spk=K, say='正体は、たぶんひとりじゃない。', sub='正体は\nたぶん一人じゃない', img='clap2.jpg', fx='many', roof=0.60, fh=0.30, yr=1904, cap='一人じゃない？'),
    dict(spk=K, say='まねする人が、次々出たから。', sub='真似する人が\n次々出たから', img='pd1.jpg', grade=False, focus=(0.5, 0.3), yr=1904, hold=True, fog=False),
    dict(emo='think', spk=Z, say='で、何年つかまらなかったっけ？', sub='で、何年\n捕まらなかったっけ？', img='jack_crop2.jpg', grade=False, yr=1904, hold=True, gap=0.05, fog=False),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 640, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (14, 15, 22)); bd = ImageDraw.Draw(bgc)
for i in range(H // 40):  # レンガっぽい暗い背景
    y = i * 40
    for j in range(-1, W // 120 + 1):
        x = j * 120 + (60 if i % 2 else 0)
        bd.rectangle((x + 3, y + 3, x + 117, y + 37), fill=(24, 22, 26))

def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud_year(d, 150, 70, W - 150, 190, year_at(lines, t), 72)
    cap_draw(d, L, t, CX, CY, 700, 130, L is lines[0])
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1850, 860)
    text_c(d, (W // 2, 1085), '※言い伝え・うわさの紹介です。立ち入り禁止区域には入らないでください', 26, fill=(150, 160, 170), stroke=0)
    return fr

if len(sys.argv) > 1:
    for tt in sys.argv[1:]:
        frame(float(tt)).save(f'/tmp/jks_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/jack/short_gattai.mp4')
    print('ok', total)
