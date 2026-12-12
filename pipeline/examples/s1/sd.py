from eng import *
import random
# 合体型：結論ドン（0秒で答え）＋ 2頭の掛け合い ＋ あなた目線（丸窓・水深計）
TAG = 'sd'
Z, K = 3, 13
lines = [
    dict(emo='smug', spk=K, say='マリアナ海溝の底では、指先に約1トンの重さがかかる。', sub='マリアナ海溝の底では\n指先に約1トン', d=10900, hold=True, cap='指先に\n約1トン', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、1トン！？指先に？', sub='え、1トン！？指先に？', d=10900, hold=True),
    dict(spk=K, say='あなた目線で、沈んでみよう。', sub='あなた目線で 沈んでみよう', d=0, reset=True),
    dict(spk=K, say='水深200メートル。光がほとんど届かない。', sub='水深200m\n光がほとんど届かない', d=200),
    dict(spk=K, say='1000メートル。ここから先は真っ暗。', sub='1000m\nここから先は真っ暗', d=1000, cap='真っ暗'),
    dict(emo='normal', spk=Z, say='真っ暗なら、もう何もいないでしょ。', sub='真っ暗なら\nもう何もいないでしょ', d=2500),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', d=3000, flash=True, gap=0.2),
    dict(emo='normal', spk=K, say='8000メートルより深くでも、魚が見つかってる。', sub='8000mより深くでも\n魚が見つかってる', d=8000, cap='8000mより深くでも\n魚がいる', fish=True, react='surprise'),
    dict(emo='scared', spk=Z, say='えぐ…', sub='えぐ…', d=9000),
    dict(spk=K, say='そして1万900メートル。ここが底。', sub='そして10,900m\nここが底', d=10900, cap='ここが底'),
    dict(emo='think', spk=Z, say='で、指先に何トンだっけ？', sub='で、指先に何トンだっけ？', d=10900, gap=0.05),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction.mp3', f'/tmp/{TAG}_mix.m4a')

GREEN = (140, 240, 122); BLUE = (170, 205, 255)
horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
random.seed(3)
parts = [(random.random() * W, random.random() * 1150, random.uniform(2, 6), random.uniform(20, 70)) for _ in range(90)]
CX, CY, R = 540, 640, 400
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).ellipse((CX - R, CY - R, CX + R, CY + R), fill=255)

def depth_at(t):
    prev = 0
    for L in lines:
        if t < L['t0']: return prev
        if L.get('hold') or L.get('reset'):
            prev = L['d']
            if t <= L['t1']: return prev
            continue
        if t <= L['t1']:
            x = ease((t - L['t0']) / max(0.3, L['t1'] - L['t0'])); return prev + (L['d'] - prev) * x
        prev = L['d']
    return prev

def water(dep):
    k = min(1, dep / 1000) ** 0.6
    c = np.array([60, 170, 215]) * (1 - k) + np.array([2, 6, 14]) * k
    return tuple(int(x) for x in c)

def window(t, dep, L):
    inner = Image.new('RGB', (W, H), water(dep))
    if dep < 400:
        al = int(90 * (1 - dep / 400))
        ray = Image.new('L', (W // 4, H // 4), 0); rd = ImageDraw.Draw(ray)
        for i in range(4):
            x = 60 + i * 50 + math.sin(t * 0.8 + i) * 10
            rd.polygon([(x, 0), (x + 16, 0), (x + 50, 300), (x + 20, 300)], fill=al)
        ray = ray.filter(ImageFilter.GaussianBlur(10)).resize((W, H))
        inner = Image.composite(Image.new('RGB', (W, H), (220, 245, 255)), inner, ray)
    d = ImageDraw.Draw(inner)
    sp = 1 + min(3, dep / 2000)
    for (px, py, r, v) in parts:
        y = 240 + (py - t * v * sp * 4) % 900
        c = 200 if dep > 800 else 255
        d.ellipse((px - r, y - r, px + r, y + r), fill=(c, c, c))
    if L.get('fish') and t > L['t0'] + 0.3:
        x = CX + 200 - (t - L['t0']) * 120; y = CY + 160 + math.sin(t * 3) * 10
        d.ellipse((x - 70, y - 26, x + 70, y + 26), fill=(225, 205, 215))
        d.polygon([(x + 60, y), (x + 120, y - 34), (x + 120, y + 34)], fill=(225, 205, 215))
        d.ellipse((x - 52, y - 10, x - 36, y + 6), fill=(30, 30, 30))
    if L.get('flash') and t - L['t0'] < 0.12:
        inner = Image.blend(inner, Image.new('RGB', inner.size, 'white'), 0.6)
    return inner

def burst(d, cx, cy, r0, r1, n=14, col=(255, 230, 80), w=8):
    for i in range(n):
        a = i * 2 * math.pi / n
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=col, width=w)

def draw_horse(fr, img, bx, by, emo, lt, t, talking, flip, is_k):
    dx = dy = 0; rot = 0; sc = 1.0
    if emo == 'idle':
        dy = -math.sin(t * 2 + (1 if is_k else 0)) * 4
    elif emo == 'normal':
        dy = -abs(math.sin(t * 14)) * 26 if talking else 0; rot = math.sin(t * 9) * 5 * flip if talking else 0
    elif emo in ('surprise', 'react_surprise'):
        big = 1.0 if emo == 'surprise' else 0.6
        j = ease(lt / 0.18) if lt < 0.18 else max(0, 1 - (lt - 0.18) / 0.5)
        dy = -85 * big * j; sc = 1 + 0.12 * big * j
        if lt > 0.18: dx = math.sin(lt * 70) * 10 * big * max(0, 1 - (lt - 0.18) / 0.8)
        rot = -8 * flip * j
    elif emo == 'scared':
        dx = math.sin(t * 80) * 7; sc = 0.94; dy = 10
    elif emo == 'smug':
        rot = math.sin(t * 6) * 5 * flip; dy = -abs(math.sin(t * 7)) * 12 if talking else 0
    elif emo == 'think':
        rot = 14 * flip * ease(lt / 0.3); dy = -abs(math.sin(t * 10)) * 10 if talking else 0
    im = img
    if sc != 1.0: im = im.resize((int(img.width * sc), int(img.height * sc)), Image.BICUBIC)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    x = int(bx + dx - (im.width - img.width) / 2); y = int(by + dy - (im.height - img.height))
    x = max(10, min(W - 10 - im.width, x))
    d = ImageDraw.Draw(fr)
    hx = x + im.width // 2; hy = y + 40
    if emo in ('surprise', 'react_surprise') and lt < 1.2:
        burst(d, hx, y + im.height // 2, 175, 245, col=(255, 235, 90) if emo == 'surprise' else (255, 255, 255))
    fr.paste(im, (x, y), im)
    d = ImageDraw.Draw(fr)
    if emo in ('surprise', 'react_surprise') and lt < 1.2:
        if emo == 'surprise':
            text_c(d, (hx + 130 * flip, hy + 30), '！！', 96, fill=(255, 60, 60), stroke=10, sc='white')
        else:
            text_c(d, (hx + 110 * flip, hy - 10), '！', 90, fill=(255, 60, 60), stroke=8, sc='white')
    if emo == 'scared':
        for i in range(4):
            xx = x + 40 + i * 40
            d.line((xx, y + 20, xx, y + 120), fill=(110, 140, 255), width=7)
        dyy = (t * 120) % 60
        d.ellipse((x + im.width - 40, y + 60 + dyy, x + im.width - 10, y + 100 + dyy), fill=(150, 210, 255))
        text_c(d, (hx, y - 30), 'ガクブル', 50, fill=(150, 190, 255), stroke=6)
    if emo == 'smug' and is_k:
        for (gx, gy), ph in (((54, 133), 0), ((168, 96), 1.5)):
            k = (math.sin(t * 8 + ph) + 1) / 2
            if k > 0.5:
                r = 14 + 12 * k; cx = x + (im.width - gx) if flip < 0 else x + gx
                cx = x + im.width - (img.width - gx) if flip < 0 else x + gx
                cy = y + gy
                d.line((cx - r, cy, cx + r, cy), fill='white', width=5); d.line((cx, cy - r, cx, cy + r), fill='white', width=5)
    if emo == 'think':
        text_c(d, (hx + 140 * flip, hy - 10 + math.sin(t * 5) * 8), '？', 110, fill='white', stroke=10, sc=(60, 140, 60))

def frame(t):
    L = cur_line(lines, t) or lines[0]; dep = depth_at(t)
    fr = Image.new('RGB', (W, H), (16, 18, 24))
    fr.paste(window(t, dep, L), (0, 0), mask)
    d = ImageDraw.Draw(fr)
    for w_, col in [(42, (95, 100, 108)), (12, (150, 156, 165))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 9, by - 9, bx + 9, by + 9), fill=(185, 190, 198))
    # depth HUD (top)
    alert = dep > 9000
    d.rounded_rectangle((170, 70, W - 170, 190), 30, fill=(8, 10, 14), outline=(255, 70, 70) if alert else (80, 90, 100), width=5)
    atm = 1 + dep / 10
    text_c(d, (W // 2 - 130, 130), f'{int(dep):,}m', 76, fill='white', stroke=0)
    text_c(d, (W // 2 + 210, 130), f'約{int(round(atm, -1) if atm > 20 else atm):,}気圧', 44, fill=(255, 120, 120) if atm > 500 else (190, 200, 210), stroke=0)
    # caption in window (結論ドン / 大事な数字)
    if 'cap' in L:
        s = pop_scale(t, L['t0'] + (0.0 if L is lines[0] else 0.2)) or (1 if L is lines[0] else 0)
        if s:
            ls = L['cap'].split('\n')
            for j, ln in enumerate(ls):
                sz = min(120, int(680 / max(len(x) for x in ls)))
                text_c(d, (CX, CY + (j - (len(ls) - 1) / 2) * (sz + 25)), ln, int(sz * s), fill=(255, 70, 70) if j == len(ls) - 1 else 'white', stroke=12)
    # bottom panel: 2 horses talking
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    talking = L['t0'] <= t <= L['t1']
    lt = t - L['t0']
    for who, img, bx, flip in ((Z, horse, 60, 1), (K, hakase, W - 60 - hakase.width, -1)):
        if L['spk'] == who:
            emo = L.get('emo', 'normal') if talking or lt < L['t1'] - L['t0'] + 0.4 else 'idle'
        else:
            emo = ('react_' + L['react']) if L.get('react') and 0.3 < lt < 1.6 else 'idle'
        draw_horse(fr, img, bx, 1500, emo, lt, t, talking and L['spk'] == who, flip, who == K)
    d = ImageDraw.Draw(fr)
    d.text((200, 1850), 'ずんだもん', font=font(34), fill=GREEN, anchor='mm')
    d.text((W - 200, 1850), '博士', font=font(38), fill=BLUE, anchor='mm')
    col = GREEN if L['spk'] == Z else BLUE
    sub = L['sub'].split('\n'); a = ease((t - L['t0']) / 0.12)
    for j, ln in enumerate(sub):
        sz = 74 if max(len(x) for x in sub) <= 13 else 62
        text_c(d, (W // 2, int(1230 + j * 96 + (1 - a) * 20)), ln, sz, fill=col, stroke=9)
    text_c(d, (W // 2, 1092), '※わかりやすくした空想の体験です。数値は目安', 30, fill=(150, 160, 170), stroke=0)
    return fr

render(TAG, total, frame, '/home/claude/samp/S1-合体型_sample.mp4')
print('ok', total)
