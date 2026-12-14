# 笑い＋派手な演出のお試し（ヒグマ vs トラ）。合体型＋天丼（ニンジン）＋ハズレ→発展→きた〜
import sys, json, random
sys.path.insert(0, '/home/claude/hv')
from eng import *
TAG = 'hv'; Z, K = 3, 13
PH = 'higuma-vs-tora/'
lines = [
    dict(emo='smug', spk=K, say='トラは、ヒグマを食べる。', sub='トラは、ヒグマを食べる。', v='vs', cap='トラが\nクマを食べる', speed=1.1, react='surprise', gap=0.1),
    dict(emo='surprise', spk=Z, say='え、逆じゃないの！？', sub='え、逆じゃないの！？', v='vs'),
    dict(emo='normal', spk=K, say='ヒグマのオスは、最大400キロ。', sub='ヒグマのオスは\n最大400kg', v='bear', cap='最大\n400kg', react='surprise'),
    dict(emo='think', spk=Z, say='400キロ…ニンジン何本分？', sub='400kg…\nニンジン何本分？', v='carrot'),
    dict(emo='normal', spk=K, say='数えなくていい。', sub='数えなくていい。', v='carrot_stop', gap=0.25),
    dict(emo='surprise', spk=Z, say='じゃあヒグマの圧勝！ボク天才！', sub='じゃあヒグマの圧勝！\nボク天才！', v='bear2'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', v='flash', gap=0.15),
    dict(emo='normal', spk=K, say='ロシアの森では、トラの獲物の、45回に1回がクマ。', sub='ロシアの森では\nトラの獲物の45回に1回がクマ', v='tiger', cap='45回に1回は\nクマ', capdelay=1.6, react='surprise'),
    dict(emo='scared', spk=Z, say='トラこわ…ニンジンで許して…', sub='トラこわ…\nニンジンで許して…', v='tiger2'),
    dict(emo='normal', spk=K, say='でもクマも、トラの獲物を横取りする。', sub='でもクマも\nトラの獲物を横取りする', v='bear3', cap='横取り'),
    dict(emo='think', spk=Z, say='で、結局どっちが勝つの？', sub='で、結局\nどっちが勝つの？', v='vs', gap=0.05),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] + L.get('capdelay', 0.2) for L in lines if 'cap' in L] + [L['t0'] for L in lines if L['v'] == 'flash'])
mix(TAG, total, '/home/claude/bgm/Investigations.mp3', f'/tmp/{TAG}_mix.m4a')

GREEN = (140, 240, 122); BLUE = (170, 205, 255); RED = (255, 70, 70)
horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 660, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)

# 下の背景：ゆっくり流れる斜めの帯（色はうすく、酔わない速さ）
bgbase = Image.new('RGB', (W, H), (16, 18, 28))
def background(t, L):
    fr = bgbase.copy(); d = ImageDraw.Draw(fr, 'RGBA')
    col = (90, 140, 255, 16) if L['spk'] == K else (140, 240, 122, 14)
    off = (t * 40) % 160
    for i in range(-4, 20):
        x = i * 160 + off
        d.polygon([(x, 0), (x + 70, 0), (x + 70 - 600, H), (x - 600, H)], fill=col)
    return fr

def carrot(d, x, y, s, rot=0):
    pts = [(-0.18, -0.5), (0.18, -0.5), (0, 0.55)]
    ca, sa_ = math.cos(rot), math.sin(rot)
    P = [(x + (px * ca - py * sa_) * s, y + (px * sa_ + py * ca) * s) for px, py in pts]
    d.polygon(P, fill=(255, 140, 40), outline=(190, 90, 20))
    for k in (-1, 0, 1):
        lx, ly = x + (k * 0.12 * ca + 0.62 * sa_) * s, y + (k * 0.12 * sa_ - 0.62 * ca) * s
        d.line((x + 0.5 * sa_ * s, y - 0.5 * ca * s, lx, ly), fill=(60, 170, 60), width=max(2, int(s * 0.07)))

random.seed(4)
carrots = [(random.uniform(-330, 330), random.uniform(-330, 330), random.uniform(0, 6.28), random.uniform(50, 90)) for _ in range(70)]

def window(t, L):
    lt = t - L['t0']; v = L['v']; S = (2 * R, 2 * R)
    def ph(name, zoom=(1.05, 1.25), dur=2.5, focus=(0.5, 0.45)):
        return photo(PH + name, S, lt, zoom, dur, focus)
    if v == 'vs':
        a = ph('b1.jpg', focus=(0.45, 0.4)); b = ph('t1.jpg', focus=(0.5, 0.4))
        m = Image.new('L', S, 0); sl = 60 * math.sin(t * 2)          # 斜めの境目（少しゆれる）
        ImageDraw.Draw(m).polygon([(R + 80 + sl, 0), (2 * R, 0), (2 * R, 2 * R), (R - 80 + sl, 2 * R)], fill=255)
        img = Image.composite(b, a, m); d = ImageDraw.Draw(img)
        d.line((R + 80 + sl, 0, R - 80 + sl, 2 * R), fill='white', width=10)
        s = 1 + 0.12 * abs(math.sin(t * 5))
        text_c(d, (R, R + 300), 'VS', int(120 * s), fill='white', stroke=14, sc=(20, 20, 30))
        return img
    if v in ('bear', 'bear2'): return ph('b1.jpg' if v == 'bear' else 'b2.jpg', zoom=(1.0, 1.35), dur=2.2)
    if v == 'bear3': return ph('b3.jpg', zoom=(1.2, 1.6))
    if v in ('tiger', 'tiger2'): return ph('t1.jpg' if v == 'tiger' else 't4.jpg', zoom=(1.0, 1.3), dur=3)
    if v in ('carrot', 'carrot_stop'):
        img = ph('b1.jpg', zoom=(1.3, 1.3)); img = Image.blend(img, Image.new('RGB', S, (20, 25, 40)), 0.55)
        d = ImageDraw.Draw(img)
        if v == 'carrot':
            n = min(len(carrots), int(lt * 40))                      # ニンジンがどんどん増える
            for (cx, cy, rot, s) in carrots[:n]: carrot(d, R + cx, R + cy, s, rot + t)
            text_c(d, (R, R - 250), f'{n * 7}本…', 90, fill=(255, 170, 70), stroke=10)
        else:
            for (cx, cy, rot, s) in carrots:                          # 「数えなくていい」→ 全部落ちる
                yy = R + cy + 900 * max(0, lt - 0.1) ** 2
                carrot(d, R + cx, yy, s, rot)
        return img
    if v == 'flash':
        img = ph('t3.jpg', zoom=(1.6, 1.6))
        return Image.blend(img, Image.new('RGB', S, 'white'), max(0, 0.7 - lt * 2.5))
    return ph('b1.jpg')

def cap_at(t):
    for L in lines:
        if 'cap' in L:
            st = L['t0'] + L.get('capdelay', 0.2) if L is not lines[0] else 0
            nxt = lines[lines.index(L) + 1]['t0'] if L is not lines[-1] else total
            if st <= t < nxt + (0 if L is not lines[0] else 0): return L, st
    return None, 0

import sd_horse  # draw_horse（sd.py の感情の動き）
def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = background(t, L)
    # 丸窓：話し始めで少し寄る（hooks_fx のパンチと合わせて勢いを出す）
    win = window(t, L)
    fr.paste(win, (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    for w_, col in [(40, (95, 100, 108)), (12, (160, 166, 175))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    # 上：タイトル帯（問いをずっと出す）
    d.rounded_rectangle((150, 60, W - 150, 190), 30, fill=(8, 10, 16), outline=(90, 100, 120), width=4)
    text_c(d, (W // 2, 125), 'ヒグマ vs トラ', 68, fill='white', stroke=0)
    # 窓の中の大きな文字（ドンと出る）
    C, st = cap_at(t)
    if C:
        s = pop_scale(t, st, 0.22) or 0
        if s:
            ls = C['cap'].split('\n')
            for j, ln in enumerate(ls):
                sz = min(150, int(700 / max(len(x) for x in ls)))
                text_c(d, (CX, CY + (j - (len(ls) - 1) / 2) * (sz + 25)), ln, int(sz * s), fill=RED if j == len(ls) - 1 else 'white', stroke=14)
    # 下：2頭の掛け合い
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
    for j, ln in enumerate(sub):
        sz = 74 if max(len(x) for x in sub) <= 13 else 60
        text_c(d, (W // 2, int(1230 + j * 96 + (1 - a) * 20)), ln, sz, fill=col, stroke=9)
    text_c(d, (W // 2, 1088), '※実データをもとにした、単純化した空想の対決です。数字は目安', 28, fill=(150, 160, 170), stroke=0)
    return fr

# hooks.json を台本から作る：へぇ＝0秒の結論・400kg・45回に1回（いちばん大きい）
T = {i: L for i, L in enumerate(lines)}
p400 = lines[2]['t0'] + 0.2; p45 = lines[7]['t0'] + 1.6
hooks = {"window": [CX, CY, R], "meter": {"x": 76, "y": 470}, "hype": True, "speed": 1.12,
         "payoffs": [0.3, round(p400, 2), round(p45, 2)],
         "reach": [{"a": round(lines[1]['t0'], 2), "b": round(p400, 2)},
                   {"a": round(lines[5]['t0'], 2), "b": round(lines[6]['t0'] + 0.05, 2), "miss": True},
                   {"a": round(lines[6]['t1'] + 0.05, 2), "b": round(p45, 2), "level": 2}]}
json.dump(hooks, open('/home/claude/hv/hooks.json', 'w'))
if len(sys.argv) > 1:
    for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/hv_{tt}.jpg')
    print([round(L['t0'], 2) for L in lines], total, hooks)
else:
    render(TAG, total, frame, '/home/claude/hv/hv_base.mp4'); print('ok', total)
