from eng import *
import random
TAG = 'sc'
Z, K = 3, 13
lines = [
    dict(spk=K, say='あなたは今、海の底へ沈んでいる。', d=60, cap='あなたは今\n沈んでいる'),
    dict(spk=K, say='水深200メートル。光が、ほとんど届かない。', d=200, cap='光が ほとんど\n届かない'),
    dict(spk=K, say='1000メートル。ここから先は、真っ暗だ。', d=1000, cap='ここから先は\n真っ暗'),
    dict(spk=Z, say='こわ…', d=1400),
    dict(spk=K, say='3776メートル。富士山ひとつ分、沈んだ。', d=3776, cap='富士山\nひとつ分', fuji=True),
    dict(spk=K, say='でも、まだ3分の1。', d=4300, cap='まだ 3分の1'),
    dict(spk=K, say='1万900メートル。マリアナ海溝の底。', d=10900, cap='マリアナ海溝\nの底'),
    dict(spk=K, say='指先に、約1トンの重さがかかる。', d=10900, cap='指先に\n約1トン', finger=True),
    dict(spk=Z, say='むりむりむり！', d=10900),
    dict(spk=K, say='さて、あなたは今、何メートル？', d=0, cap='あなたは今\n何メートル？', gap=0.05),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L])
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction.mp3', f'/tmp/{TAG}_mix.m4a')
random.seed(3)
parts = [(random.random() * W, random.random() * H, random.uniform(2, 7), random.uniform(20, 70)) for _ in range(120)]
CX, CY, R = 540, 830, 455
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).ellipse((CX - R, CY - R, CX + R, CY + R), fill=255)
shk = Image.open(P + 'shinkai-fukasa/shk.jpg').convert('RGB')

def depth_at(t):
    prev = 0
    for i, L in enumerate(lines):
        if t < L['t0']: return prev
        if L['d'] == 0 and i == len(lines) - 1:
            return L['d'] if t > L['t1'] - 0.3 else prev
        if t <= L['t1']:
            x = ease((t - L['t0']) / max(0.3, L['t1'] - L['t0']))
            return prev + (L['d'] - prev) * x
        prev = L['d']
    return prev

def water(dep):
    k = min(1, dep / 1000) ** 0.6
    top = np.array([60, 170, 215]) * (1 - k) + np.array([2, 6, 14]) * k
    return tuple(int(c) for c in top)

def frame(t):
    dep = depth_at(t); L = cur_line(lines, t) or lines[0]
    inner = Image.new('RGB', (W, H), water(dep))
    if dep < 150:
        a = 0.55 * (1 - dep / 150)
        bg = photo('shinkai-fukasa/shk.jpg', (W, H), t, dur=4)
        inner = Image.blend(inner, bg, a)
    d = ImageDraw.Draw(inner)
    # light rays fade (soft)
    if dep < 400:
        al = int(90 * (1 - dep / 400))
        ray = Image.new('L', (W // 4, H // 4), 0); rd = ImageDraw.Draw(ray)
        for i in range(4):
            x = 40 + i * 60 + math.sin(t * 0.8 + i) * 10
            rd.polygon([(x, 0), (x + 18, 0), (x + 60, H // 4), (x + 25, H // 4)], fill=al)
        ray = ray.filter(ImageFilter.GaussianBlur(10)).resize((W, H))
        inner = Image.composite(Image.new('RGB', (W, H), (220, 245, 255)), inner, ray)
        d = ImageDraw.Draw(inner)
    # marine snow rising (we are sinking)
    sp = 1 + min(3, dep / 2000)
    for (px, py, r, v) in parts:
        y = (py - t * v * sp * 4) % H
        c = 200 if dep > 800 else 255
        d.ellipse((px - r, y - r, px + r, y + r), fill=(c, c, c))
    fr = Image.new('RGB', (W, H), (16, 18, 22))
    fr.paste(inner, (0, 0), mask)
    d = ImageDraw.Draw(fr)
    # porthole ring + bolts
    for w_, col in [(46, (95, 100, 108)), (14, (150, 156, 165))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 22) * math.cos(a), CY + (R + 22) * math.sin(a)
        d.ellipse((bx - 10, by - 10, bx + 10, by + 10), fill=(185, 190, 198))
    # caption inside window
    if 'cap' in L and t >= L['t0']:
        s = pop_scale(t, L['t0'] + 0.15)
        if s:
            ls = L['cap'].split('\n')
            for j, ln in enumerate(ls):
                text_c(d, (CX, CY + (j - (len(ls) - 1) / 2) * 135), ln, int(118 * s), fill=(255, 70, 70) if j == len(ls) - 1 and len(ls) > 1 else 'white', stroke=12)
    if L.get('fuji') and t >= L['t0'] + 0.4:
        d.polygon([(CX - 260, CY + 400), (CX - 60, CY + 210), (CX + 60, CY + 210), (CX + 260, CY + 400)], fill=(90, 110, 150))
        d.polygon([(CX - 60, CY + 210), (CX + 60, CY + 210), (CX + 30, CY + 250), (CX - 30, CY + 250)], fill='white')
    if L.get('finger') and t >= L['t0'] + 0.3:
        text_c(d, (CX, CY + 330), '☝', 140)
    # HUD
    d.rounded_rectangle((60, 1360, W - 60, 1720), 36, fill=(10, 12, 16), outline=(255, 70, 70) if dep > 9000 else (80, 90, 100), width=6)
    text_c(d, (W // 2, 1420), '水深', 50, stroke=0, fill=(170, 180, 190))
    text_c(d, (W // 2, 1525), f'{int(dep):,}m', 150, fill='white', stroke=0)
    atm = 1 + dep / 10
    text_c(d, (W // 2, 1650), f'水の重さ　約{int(round(atm, -1) if atm > 20 else atm):,}気圧', 54, fill=(255, 120, 120) if atm > 500 else (190, 200, 210), stroke=0)
    # depth bar on side
    d.rectangle((W - 50, 400, W - 34, 1260), fill=(50, 55, 60))
    yy = 400 + 860 * min(1, dep / 10900)
    d.rectangle((W - 50, 400, W - 34, yy), fill=(255, 70, 70))
    if L['spk'] == Z and L['t0'] <= t <= L['t1'] + 0.3:
        hb = Image.open(HORSE).convert('RGBA'); hb.thumbnail((240, 240))
        fr.paste(hb, (50, 1080), hb); d = ImageDraw.Draw(fr)
        d.rounded_rectangle((290, 1110, 680, 1215), 30, fill='white')
        d.text((485, 1162), L['say'], font=font(58), fill=(40, 140, 40), anchor='mm')
    text_c(d, (W // 2, 230), 'あなた目線', 44, fill=(200, 210, 220), stroke=0)
    text_c(d, (W // 2, 1790), '※わかりやすくした空想の体験です。数値は目安', 34, fill=(150, 160, 170), stroke=0)
    return fr

render(TAG, total, frame, '/home/claude/samp/S1-C_anatamesen.mp4')
print('ok', total)
