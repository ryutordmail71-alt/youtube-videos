import sys, os
sys.path.insert(0, '/home/claude/dz')
from uk import *
TAG = 'dzs'
MG = 'megalodon-vs-whale/'
lines = [
    dict(emo='smug', spk=K, say='シロナガスクジラの心臓。深くもぐると、1分に2回。', sub='シロナガスクジラの心臓\n潜ると1分に2回', img=MG + 'w_blow.jpg', cap='1分に\n2回', react='surprise'),
    dict(emo='surprise', spk=Z, say='2回！？止まってない！？', sub='2回！？\n止まってない！？', img=MG + 'w_blow.jpg'),
    dict(spk=K, say='心臓の重さは、やく180キロ。', sub='心臓の重さは\n約180kg', img=MG + 'w_fluke.jpg', cap='約180kg'),
    dict(emo='think', spk=Z, say='車くらい大きいって、聞いたよ？', sub='車くらい大きいって\n聞いたよ？', img=MG + 'w_fluke.jpg'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img=MG + 'w_back.jpg', flash=True, gap=0.2),
    dict(spk=K, say='大きさは、ゴルフカートくらい。', sub='大きさは\nゴルフカートくらい', img=MG + 'w_back.jpg', cap='ゴルフカート\nくらい', react='surprise'),
    dict(spk=K, say='動物の数字、残り29個は本編で。', sub='動物の数字\n残り29個は本編で', img=MG + 'w_pico.jpg', endthumb=True),
    dict(emo='think', spk=Z, say='で、もぐると1分に何回だっけ？', sub='で、潜ると\n1分に何回だっけ？', img=MG + 'w_blow.jpg', gap=0.05),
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
    mix(TAG, total, '/home/claude/bgm/Investigations_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 660, 390
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (14, 22, 20)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(20, 32, 28))
TH = '/home/claude/dz/thumb.jpg'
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
    text_c(d, (W // 2, 1898), '※研究・資料の数字の紹介。数値は目安', 24, fill=(150, 155, 160), stroke=0)
    return fr

if len(sys.argv) > 1 and sys.argv[1] == 'still':
    for tt in sys.argv[2:]:
        frame(float(tt)).save(f'/tmp/dzs_{tt}.jpg')
    print([round(L['t0'], 1) for L in lines], total)
else:
    render(TAG, total, frame, '/home/claude/dz/short.mp4')
    print('ok', total)
