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

def overlay(fr, draw_fn):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(ov))
    fr.paste(ov, (0, 0), ov)

def draw_horse(fr, img, bx, by, emo, lt, t, talking, flip, is_k):
    dx = dy = 0; rot = 0; sx = sy = 1.0; tint = None
    if emo == 'idle':
        dy = -math.sin(t * 2 + (1 if is_k else 0)) * 4
    elif emo == 'normal':
        dy = -abs(math.sin(t * 14)) * 22 if talking else 0; rot = math.sin(t * 9) * 4 * flip if talking else 0
    elif emo in ('surprise', 'react_surprise'):
        big = 1.0 if emo == 'surprise' else 0.5
        if lt < 0.08:            # 溜め（つぶれる）
            k = lt / 0.08; sx, sy = 1 + 0.10 * big * k, 1 - 0.12 * big * k
        elif lt < 0.30:          # 跳ねる（のびる）
            k = (lt - 0.08) / 0.22; dy = -95 * big * math.sin(math.pi * k); sx, sy = 1 - 0.08 * big, 1 + 0.12 * big
        elif lt < 0.42:          # 着地（つぶれる）
            k = (lt - 0.30) / 0.12; sx, sy = 1 + 0.08 * big * (1 - k), 1 - 0.08 * big * (1 - k)
        else:                    # 余韻のふるえ
            dx = math.sin(lt * 55) * 7 * big * max(0, 1 - (lt - 0.42) / 0.6)
    elif emo == 'scared':
        dx = math.sin(t * 70) * 5; sx = sy = 0.95; dy = 8; tint = None  # 2026-12-21: 馬の色は変えない（CLAUDE.md の固定ルール）
    elif emo == 'smug':
        rot = math.sin(t * 5) * 4 * flip; dy = -abs(math.sin(t * 6)) * 10 if talking else 0
    elif emo == 'think':
        rot = 12 * flip * ease(lt / 0.35); dy = -abs(math.sin(t * 9)) * 8 if talking else 0
    im = img.resize((max(1, int(img.width * sx)), max(1, int(img.height * sy))), Image.BICUBIC) if (sx, sy) != (1.0, 1.0) else img
    if tint:
        col = Image.new('RGBA', im.size, tint); col.putalpha(Image.eval(im.getchannel('A'), lambda v: v * tint[3] // 255))
        im = Image.alpha_composite(im, col)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    x = int(bx + dx - (im.width - img.width) / 2); y = int(by + dy - (im.height - img.height))
    x = max(10, min(W - 10 - im.width, x))
    cx, cy = x + im.width // 2, y + im.height // 2
    if emo in ('surprise', 'react_surprise') and lt < 0.7:
        def ring(d):
            k = lt / 0.7; r = 120 + 160 * ease(k); a = int(150 * (1 - k))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, a), width=max(2, int(10 * (1 - k))))
            if emo == 'surprise':
                for i in range(10):          # 細い動きの線（白・半透明）
                    ang = i * 2 * math.pi / 10 + 0.3
                    r0, r1 = 150 + 60 * k, 190 + 90 * k
                    d.line((cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)), fill=(255, 255, 255, a), width=3)
        overlay(fr, ring)
    if emo == 'scared':
        def cold(d):
            for i in range(3):
                yy = y + 20 + ((t * 90 + i * 40) % 120)
                d.line((x + 30 + i * 22, yy, x + 30 + i * 22, yy + 40), fill=(170, 200, 255, 120), width=3)
        overlay(fr, cold)
    fr.paste(im, (x, y), im)
    if emo == 'smug' and is_k:
        ph = (t * 0.9) % 1.6
        if ph < 0.5:   # 眼鏡に光がすっと走る
            k = ph / 0.5
            def glint(d):
                for (gx, gy) in ((54, 133), (168, 96)):
                    px = x + im.width - (img.width - gx) if flip < 0 else x + gx
                    py = y + gy; o = -24 + 48 * k
                    d.line((px + o - 10, py - 18, px + o + 10, py + 18), fill=(255, 255, 255, int(200 * math.sin(math.pi * k))), width=6)
            overlay(fr, glint)
    if emo == 'think':
        n = min(3, int(lt / 0.25) + 1)
        def dots(d):
            bxx = cx + 150 * flip; byy = y + 20
            d.rounded_rectangle((bxx - 70, byy - 34, bxx + 70, byy + 34), 34, fill=(255, 255, 255, 230))
            for i in range(n):
                d.ellipse((bxx - 42 + i * 34, byy - 8, bxx - 26 + i * 34, byy + 8), fill=(60, 70, 80, 255))
        overlay(fr, dots)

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
