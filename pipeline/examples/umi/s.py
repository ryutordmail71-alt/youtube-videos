import sys, os
sys.path.insert(0, '/home/claude/umi')
from uk import *
TAG = 'ums'
MG = 'megalodon-vs-whale/'
lines = [
    dict(emo='smug', spk=K, say='クジラの声より大きいと言われた、謎の音。', sub='クジラの声より大きい？\n謎の音', img='hydro1.jpg', fx='wave', cap='クジラより\n大きい音？', speed=1.18, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、何の音！？', sub='え、何の音！？', img='hydro1.jpg', fx='wave'),
    dict(spk=K, say='3000キロ以上はなれたマイクに、届いた。', sub='3000km以上離れた\nマイクに届いた', img=MG + 'w_blow.jpg', fx='wave', cap='3000km\n以上'),
    dict(emo='think', spk=Z, say='深海の、怪物でしょ！', sub='深海の\n怪物でしょ！', img=MG + 'w_blow.jpg'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='deep1.jpg', flash=True, gap=0.2),
    dict(spk=K, say='正体は、南極の氷山が割れる音。', sub='正体は\n南極の氷山が割れる音', img='iceberg1.jpg', cap='正体は\n氷', react='surprise'),
    dict(emo='surprise', spk=Z, say='氷！？それで3000キロ！？', sub='氷！？\nそれで3000km！？', img='iceberg2.jpg'),
    dict(spk=K, say='海の謎、残りの19個は本編で。', sub='海の謎\n残りの19個は本編で', img='iceberg2.jpg', endthumb=True),
    dict(emo='think', spk=Z, say='で、クジラより大きい音の正体は？', sub='で、クジラより大きい\n音の正体は？', img='hydro1.jpg', fx='wave', gap=0.05),
]
for L in lines: L.setdefault('speed', 1.18)

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'still':
    import pickle
    for L, (a, b) in zip(lines, pickle.load(open(f'/tmp/{TAG}_tim.pkl', 'rb'))): L['t0'], L['t1'] = a, b
    total = lines[-1]['t1'] + 0.35
else:
    import pickle
    total = build_voice(lines, TAG)
    pickle.dump([(L['t0'], L['t1']) for L in lines], open(f'/tmp/{TAG}_tim.pkl', 'wb'))
    sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
    mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 660, 390
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (8, 16, 28)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(12, 24, 40))
TH = '/home/claude/umi/thumb.jpg'
thumb = Image.open(TH).convert('RGB').resize((480, 270)) if os.path.exists(TH) else None

def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud_rank(d, 100, 40, W - 100, 220, 1, t)
    cap_draw(d, L, t, CX, CY, 680, 130, L is lines[0])
    if L.get('endthumb') and thumb is not None:
        a = ease((t - L['t0']) / 0.25)
        x, y = CX - 240, int(CY + 120 + (1 - a) * 60)
        d.rounded_rectangle((x - 8, y - 8, x + 488, y + 278), 14, fill=(255, 255, 255))
        fr.paste(thumb, (x, y))
        text_c(d, (CX, y - 60), '続きは本編で ↓', 64, fill='white', stroke=8)
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1850, 860)
    text_c(d, (W // 2, 1085), '※実データをもとにした、単純化した空想のシミュレーションです', 27, fill=(170, 175, 180), stroke=0)
    text_c(d, (W // 2, 1898), '※観測の記録の紹介。写真の一部はイメージ。数値は目安', 24, fill=(150, 155, 160), stroke=0)
    return fr

if len(sys.argv) > 1 and sys.argv[1] == 'still':
    for tt in sys.argv[2:]:
        frame(float(tt)).save(f'/tmp/ums_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/umi/short.mp4')
    print('ok', total)
