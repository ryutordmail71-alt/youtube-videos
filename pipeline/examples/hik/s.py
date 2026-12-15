# 光る海のショート（合体型・笑い＋へぇメーター/リーチ/当たり）
import sys, json
sys.path.insert(0, '/home/claude/hik')
from hk import *
import sd_horse
TAG = 'hks'
SOM = (38, 72, -6, 28); JAVA = (94, 128, -26, 8)
PSOM = (53.5, 9.0); PJAVA = (111.0, -9.5)
SEA = dict(sea=1, g=1.0, ship=True)
lines = [
    dict(emo='smug', spk=K, say='夜の海が、地平線まで真っ白。', sub='夜の海が\n地平線まで真っ白', **SEA, cap='海が\n真っ白', react='surprise', speed=1.15, hud=('voy', 0, 0.1)),
    dict(emo='surprise', spk=Z, say='え、雪！？海の上に！？', sub='え、雪！？\n海の上に！？', **SEA),
    dict(spk=K, say='1995年。船はこの光の中を、6時間走った。', sub='1995年 船はこの光の中を\n6時間走った', **SEA, cap='6時間', capdelay=1.5, hud=('voy', 0.1, 1.0), react='surprise'),
    dict(spk=K, say='光の正体は、細菌。約よんひゃくがい匹。', sub='光の正体は細菌\n約400垓匹', img='flask.jpg', focus=(0.5, 0.65), cap='細菌\n400垓匹', capdelay=1.0),
    dict(emo='think', spk=Z, say='がい…ニンジン何本分？', sub='垓…\nニンジン何本分？', img='flask.jpg', focus=(0.5, 0.65), carrot='up'),
    dict(emo='normal', spk=K, say='数えなくていい。', sub='数えなくていい。', img='flask.jpg', focus=(0.5, 0.65), carrot='down', gap=0.25),
    dict(emo='surprise', spk=Z, say='じゃあ宇宙から撮れば一発！ボク天才！', sub='じゃあ宇宙から撮れば一発！\nボク天才！', img='iss_night.jpg', focus=(0.6, 0.5)),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='iss_night.jpg', zoom=(1.3, 1.3), flash=True, gap=0.15),
    dict(spk=K, say='暗すぎて、ふつうは写らない。', sub='暗すぎて\nふつうは写らない', img='sat_moon.jpg', dark=0.2),
    dict(spk=K, say='2019年は、アイスランドくらいの海が、45夜光った。', sub='2019年は アイスランドくらいの海が\n45夜光った', map=JAVA, blobs=[(PJAVA[0] + 0.5, PJAVA[1] - 1.0, 0.2, 0.11, 1)], grow=True, labels=[(110.0, -6.8, 'ジャワ島', 50)], cap='45夜', capdelay=1.9, capdy=-110, react='surprise', hud=('text', '2019年 ジャワ島の南', '約10万km²・45夜以上')),
    dict(emo='scared', spk=Z, say='1か月半…ニンジンで許して…', sub='1か月半…\nニンジンで許して…', sea=1, g=1.0, ship=False),
    dict(emo='think', spk=Z, say='で、白い海、何時間で抜けられる？', sub='で、白い海\n何時間で抜けられる？', **SEA, gap=0.05),
]
for L in lines: L.setdefault('speed', 1.18)
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] + L.get('capdelay', 0.2) for L in lines if 'cap' in L and L is not lines[0]] + [L['t0'] for L in lines if L.get('flash')] + [0.05])
mix(TAG, total, '/home/claude/bgm/Investigations.mp3', f'/tmp/{TAG}_mix.m4a')

RED = (255, 70, 70)
horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 660, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgbase = Image.new('RGB', (W, H), (10, 16, 28))
def background(t, L):
    fr = bgbase.copy(); d = ImageDraw.Draw(fr, 'RGBA')
    col = (90, 140, 255, 16) if L['spk'] == K else (140, 240, 122, 14)
    off = (t * 40) % 160
    for i in range(-4, 20):
        x = i * 160 + off
        d.polygon([(x, 0), (x + 70, 0), (x + 70 - 600, H), (x - 600, H)], fill=col)
    return fr

def cap_at(t):
    for i, L in enumerate(lines):
        if 'cap' in L:
            st = 0 if i == 0 else L['t0'] + L.get('capdelay', 0.2)
            nxt = lines[i + 1]['t0'] if i + 1 < len(lines) else total
            if st <= t < nxt: return L, st, i == 0
    return None, 0, False

def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = background(t, L)
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    for w_, col in [(40, (95, 100, 108)), (12, (160, 166, 175))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    hud(d, 150, 50, W - 150, 210, lines, t, 58)
    C, st, first = cap_at(t)
    if C:
        s = (pop_scale(t, st, 0.22) or 0) if not first else (pop_scale(t, 0.05, 0.22) or 1)
        if s:
            ls = C['cap'].split('\n')
            for j, ln in enumerate(ls):
                sz = min(150, int(700 / max(len(x) for x in ls)))
                text_c(d, (CX, CY - 120 + C.get('capdy', 0) + (j - (len(ls) - 1) / 2) * (sz + 25)), ln, int(sz * s), fill=RED if j == len(ls) - 1 else 'white', stroke=14)
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    talking = L['t0'] <= t <= L['t1']; lt = t - L['t0']
    for who, img, bx, flip in ((Z, horse, 60, 1), (K, hakase, W - 60 - hakase.width, -1)):
        if L['spk'] == who: emo = L.get('emo', 'normal') if talking or lt < L['t1'] - L['t0'] + 0.4 else 'idle'
        else: emo = ('react_' + L['react']) if L.get('react') and 0.3 < lt < 1.6 else 'idle'
        sd_horse.draw_horse(fr, img, bx, 1500, emo, lt, t, talking and L['spk'] == who, flip, who == K)
    d = ImageDraw.Draw(fr)
    d.text((200, 1850), 'ちゃるめら', font=font(36), fill=GREEN, anchor='mm')
    d.text((W - 200, 1850), '博士', font=font(38), fill=BLUE, anchor='mm')
    col = GREEN if L['spk'] == Z else BLUE
    sub = L['sub'].split('\n'); a = ease((t - L['t0']) / 0.12)
    sz = min(74, int(960 / max(len(x) for x in sub)))
    for j, ln in enumerate(sub):
        text_c(d, (W // 2, int(1230 + j * sz * 1.3 + (1 - a) * 20)), ln, sz, fill=col, stroke=9)
    text_c(d, (W // 2, 1088), '※実データをもとにした、単純化した空想のシミュレーションです', 28, fill=(150, 160, 170), stroke=0)
    text_c(d, (W // 2, 1900), '※白い海の絵・地図の光はイメージ。数字は目安', 24, fill=(140, 150, 160), stroke=0)
    return fr

# hooks.json：へぇ＝0秒の結論・6時間・400垓匹・45夜（いちばん大きい）
p6 = lines[2]['t0'] + 1.5; p400 = lines[3]['t0'] + 1.0; p45 = lines[9]['t0'] + 1.9
hooks = {"window": [CX, CY, R], "meter": {"x": 60, "y": 330}, "hype": True, "speed": 1.12,
         "payoffs": [0.3, round(p6, 2), round(p400, 2), round(p45, 2)],
         "reach": [{"a": round(lines[2]['t0'] + 0.1, 2), "b": round(p6, 2)},
                   {"a": round(lines[6]['t0'], 2), "b": round(lines[7]['t0'] + 0.05, 2), "miss": True},
                   {"a": round(p45 - 2.3, 2), "b": round(p45, 2), "level": 2}]}
json.dump(hooks, open('/home/claude/hik/hooks_short.json', 'w'))
if len(sys.argv) > 1:
    for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/hks_{tt}.jpg')
    print([round(L['t0'], 2) for L in lines], total, hooks)
else:
    render(TAG, total, frame, '/home/claude/hik/short_base.mp4'); print('ok', total)
