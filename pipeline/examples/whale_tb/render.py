"""クジラに歯ブラシ（アフィリエイト試作・縦1080x1920）"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/whl'); from nar import NAR

W, H, FPS = 1080, 1920, 30
GAP = 0.28
DELA = '/home/claude/fonts/DelaGothicOne-Regular.ttf'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
SANSB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc = {}
def F(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
RED = (235, 45, 50); WHITE = (255, 255, 255); CYAN = (120, 215, 255)

dur = json.load(open('/home/claude/whl/dur.json'))
T = {}; t = 0.35
for k, _, _ in NAR:
    T[k] = (t, dur[k]); t += dur[k] + GAP
TOTAL = t + 0.6
CAP = {k: c for k, c, _ in NAR}

# ---------- 素材 ----------
WHALE = Image.open('/home/claude/whl/whale_cut.png').convert('RGBA')
WHALE = ImageEnhance.Brightness(WHALE).enhance(1.25)
BAL2 = Image.open('/home/claude/whl/ph/baleen2.jpg').convert('RGB')
BAL3 = Image.open('/home/claude/whl/ph/baleen3.jpg').convert('RGB')
FLUKE = Image.open('/home/claude/youtube-videos/assets/photos/megalodon-vs-whale/w_fluke.jpg').convert('RGB')

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def pop(x):
    x = max(0, min(1, x))
    return 1 + 0.25 * math.sin(x * math.pi) * (1 - x) if x < 1 else 1

def ocean_bg(t, deep=0.0):
    a = np.linspace(0, 1, H)[:, None]
    top = np.array([25, 110, 170]) * (1 - deep) + np.array([5, 25, 50]) * deep
    bot = np.array([3, 15, 35])
    arr = (top * (1 - a) + bot * a)[:, None, :].repeat(W, 1) if False else np.broadcast_to((top * (1 - a) + bot * a)[:, None, :], (H, W, 3))
    im = Image.fromarray(arr.astype(np.uint8), 'RGB').convert('RGBA')
    # 光の筋
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(5):
        x = 150 + i * 210 + 40 * math.sin(t * 0.5 + i)
        d.polygon([(x, 0), (x + 90, 0), (x + 260, H * 0.7), (x + 120, H * 0.7)], fill=(180, 230, 255, 18))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))
    # 泡
    d = ImageDraw.Draw(im); rng = np.random.default_rng(3)
    for i in range(40):
        bx = rng.uniform(0, W); sp = rng.uniform(40, 120); r = rng.uniform(3, 9)
        by = (rng.uniform(0, H) - t * sp) % H
        d.ellipse((bx - r, by - r, bx + r, by + r), outline=(200, 240, 255, 90), width=2)
    return im

def photo_bg(img, t, dur, zoom0=1.05, zoom1=1.15, dark=0.55, cx=0.5, cy=0.5):
    z = zoom0 + (zoom1 - zoom0) * (t / max(dur, 0.1))
    s = max(W / img.width, H / img.height) * z
    im = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    x = int((im.width - W) * cx); y = int((im.height - H) * cy)
    im = im.crop((x, y, x + W, y + H))
    return ImageEnhance.Brightness(im).enhance(dark).convert('RGBA')

def text(im, xy, s, size, fill=WHITE, font=DELA, anchor='mm', stroke=10, sfill=(10, 15, 30), shadow=True):
    f = F(font, size); d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).multiline_text((xy[0] + 4, xy[1] + 8), s, font=f, fill=(0, 0, 0, 200), anchor=anchor, align='center', stroke_width=stroke, stroke_fill=(0, 0, 0, 200), spacing=18)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.multiline_text(xy, s, font=f, fill=fill, anchor=anchor, align='center', stroke_width=stroke, stroke_fill=sfill, spacing=18)

def caption(im, s, y=1330, size=62, hl=None):
    """画面中ほどの字幕。hl の文字列だけ赤。"""
    lines = s.split('\n')
    for i, ln in enumerate(lines):
        yy = y + i * (size + 30)
        if hl and hl in ln:
            f = F(DELA, size); d = ImageDraw.Draw(im)
            a, b = ln.split(hl, 1)
            tw = d.textlength(ln, font=f); x = W / 2 - tw / 2
            for part, col in [(a, WHITE), (hl, (255, 80, 80)), (b, WHITE)]:
                if part:
                    text(im, (x, yy), part, size, fill=col, anchor='lm'); x += d.textlength(part, font=f)
        else:
            text(im, (W / 2, yy), ln, size)

def tag(im, n, label, x=W / 2, y=300, a=1.0):
    """検証ラベル（赤い札＋白い札）"""
    f1 = F(SANS, 44); f2 = F(SANS, 44); d = ImageDraw.Draw(im)
    w1 = d.textlength(f'検証{n}', font=f1) + 50; w2 = d.textlength(label, font=f2) + 50
    x0 = x - (w1 + w2) / 2
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((x0, y - 42, x0 + w1, y + 42), 14, fill=RED + (int(255 * a),))
    dl.rounded_rectangle((x0 + w1 + 8, y - 42, x0 + w1 + 8 + w2, y + 42), 14, fill=(255, 255, 255, int(240 * a)))
    dl.text((x0 + w1 / 2, y), f'検証{n}', font=f1, fill=(255, 255, 255, int(255 * a)), anchor='mm')
    dl.text((x0 + w1 + 8 + w2 / 2, y), label, font=f2, fill=(20, 25, 40, int(255 * a)), anchor='mm')
    im.alpha_composite(lay)

def stamp(im, s, x, y, prog, col=RED, size=96, rot=-8):
    if prog <= 0: return
    sc = pop(prog) if prog < 1 else 1
    f = F(DELA, int(size * sc)); d0 = ImageDraw.Draw(im)
    tw = d0.textlength(s, font=f)
    lay = Image.new('RGBA', (int(tw + 120), int(size * sc * 1.9)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((8, 8, lay.width - 8, lay.height - 8), 22, fill=(255, 255, 255, 235), outline=col + (255,), width=10)
    d.text((lay.width / 2, lay.height / 2), s, font=f, fill=col, anchor='mm')
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def whale(im, cx, cy, width, alpha=1.0, flip=False, bob=0.0):
    w = WHALE.transpose(Image.FLIP_LEFT_RIGHT) if flip else WHALE
    h = int(w.height * width / w.width)
    w = w.resize((int(width), h), Image.LANCZOS)
    if alpha < 1: w.putalpha(w.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(w, (int(cx - width / 2), int(cy - h / 2 + bob)))
    return h

def toothbrush(im, x, y, L, ang=0, col=(80, 170, 255)):
    """長さ L px の歯ブラシ（左が柄、右がブラシ）"""
    L = max(40, L); th = max(10, L * 0.075)
    lay = Image.new('RGBA', (int(L + 40), int(th * 4)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cy = lay.height / 2
    d.rounded_rectangle((10, cy - th / 2, L * 0.78, cy + th / 2), th / 2, fill=col + (255,))
    d.rounded_rectangle((L * 0.7, cy - th * 0.38, L + 10, cy + th * 0.38), th * 0.3, fill=(235, 240, 250, 255))
    for i in range(9):
        bx = L * 0.74 + i * (L * 0.27 / 9)
        d.rounded_rectangle((bx, cy - th * 1.6, bx + L * 0.018, cy - th * 0.3), 2, fill=(250, 250, 255, 255))
    if ang: lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def person(im, x, ybase, h, col=(255, 255, 255, 235)):
    """標識のような人の形（高さ h px、足もと ybase）"""
    d = ImageDraw.Draw(im); r = h * 0.11
    d.ellipse((x - r, ybase - h, x + r, ybase - h + 2 * r), fill=col)
    d.rounded_rectangle((x - h * 0.16, ybase - h + 2.3 * r, x + h * 0.16, ybase - h * 0.42), h * 0.06, fill=col)
    d.rounded_rectangle((x - h * 0.15, ybase - h * 0.45, x - h * 0.02, ybase), h * 0.05, fill=col)
    d.rounded_rectangle((x + h * 0.02, ybase - h * 0.45, x + h * 0.15, ybase), h * 0.05, fill=col)

def tub(im, x, y, s, col=(230, 240, 255, 255)):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x - s, y - s * 0.45, x + s, y + s * 0.5), s * 0.25, fill=col)
    d.rectangle((x - s * 0.85, y - s * 0.45, x + s * 0.85, y - s * 0.2), fill=(90, 180, 255, 255))

def teeth_arch(im, cx, cy, r, prog, glow=0):
    d = ImageDraw.Draw(im); n = 14
    for row, (rr, yy) in enumerate([(r, cy - r * 0.15), (r * 0.92, cy + r * 0.95)]):
        for i in range(n):
            if (row * n + i) / 28 > prog: continue
            a = math.pi * (0.08 + 0.84 * i / (n - 1))
            x = cx - rr * math.cos(a); y = yy - (rr * 0.75 * math.sin(a)) * (1 if row == 0 else -1)
            s = r * (0.13 if 3 < i < 10 else 0.10)
            d.rounded_rectangle((x - s * 0.8, y - s, x + s * 0.8, y + s), s * 0.45, fill=(250, 250, 245, 255), outline=(200, 210, 220, 255), width=3)

def etb_old(im, x, y, h, t):
    """（使わない）"""
    lay = Image.new('RGBA', (int(h * 0.5), int(h * 1.15)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx = lay.width / 2; bw = h * 0.2
    d.rounded_rectangle((cx - bw / 2, h * 0.38, cx + bw / 2, h * 1.12), bw * 0.45, fill=(245, 247, 252, 255), outline=(200, 205, 215, 255), width=4)
    d.rounded_rectangle((cx - bw * 0.16, h * 0.1, cx + bw * 0.16, h * 0.42), bw * 0.12, fill=(235, 238, 245, 255))
    d.rounded_rectangle((cx - bw * 0.28, h * 0.02, cx + bw * 0.28, h * 0.16), bw * 0.12, fill=(120, 200, 255, 255))
    d.ellipse((cx - bw * 0.18, h * 0.6, cx + bw * 0.18, h * 0.6 + bw * 0.36), fill=(90, 170, 255, 255))
    for i in range(3):
        d.ellipse((cx - 6, h * 0.8 + i * 26, cx + 6, h * 0.8 + i * 26 + 12), fill=(120, 220, 160, 255) if i == 0 else (210, 215, 225, 255))
    shake = 4 * math.sin(t * 60)
    lay = lay.rotate(-12 + shake * 0.3, expand=True, resample=Image.BICUBIC)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    dg.ellipse((x - h * 0.55, y - h * 0.55, x + h * 0.55, y + h * 0.55), fill=(120, 200, 255, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def etb(im, x, y, h, t):
    """手みがき用の歯ブラシの絵（クリアブラックの柄・白い毛。商品写真ではなくイメージ）"""
    lay = Image.new('RGBA', (int(h * 0.4), int(h * 1.1)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx = lay.width / 2; bw = h * 0.11
    d.rounded_rectangle((cx - bw / 2, h * 0.26, cx + bw / 2, h * 1.08), bw * 0.5, fill=(60, 66, 80, 225), outline=(150, 160, 180, 255), width=3)
    d.line((cx - bw * 0.2, h * 0.32, cx - bw * 0.2, h * 1.02), fill=(200, 210, 230, 120), width=4)
    d.rounded_rectangle((cx - bw * 0.62, h * 0.02, cx + bw * 0.62, h * 0.3), bw * 0.3, fill=(70, 76, 92, 235), outline=(150, 160, 180, 255), width=3)
    for i in range(6):
        for j in range(2):
            bx = cx - bw * 0.45 + j * bw * 0.48; by = h * 0.04 + i * h * 0.043
            d.rounded_rectangle((bx - bw * 0.05, by, bx + bw * 0.38, by + h * 0.034), 4, fill=(250, 252, 255, 255))
    lay = lay.rotate(-14, expand=True, resample=Image.BICUBIC)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    dg.ellipse((x - h * 0.5, y - h * 0.5, x + h * 0.5, y + h * 0.5), fill=(120, 200, 255, 60))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def counter(v0, v1, p): return v0 + (v1 - v0) * ease(p)

def disclaimer(im, light=False):
    f = F(SANSB, 26); d = ImageDraw.Draw(im)
    d.text((W / 2, H - 70), '※実データをもとにした、単純化した空想のシミュレーションです', font=f, fill=(90, 95, 110) if light else (220, 230, 240), anchor='mm', stroke_width=0 if light else 3, stroke_fill=(0, 0, 0))

def pr_badge(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 150, 170, 225), 12, fill=(255, 255, 255, 240))
    d.text((105, 187), 'PR', font=F(SANS, 48), fill=(20, 25, 40), anchor='mm')

def scene_at(tt):
    for k, _, _ in NAR:
        s, dd = T[k]
        if s - 0.001 <= tt < s + dd + GAP: return k, tt - s, dd
    k = NAR[-1][0]; s, dd = T[k]; return k, tt - s, dd

def frame(tt):
    k, lt, dd = scene_at(tt)
    p = lt / max(dd, 0.1)
    if k == 'q':
        im = ocean_bg(tt)
        whale(im, W / 2, 1000, 1040, bob=10 * math.sin(tt * 2))
        toothbrush(im, 960, 900, 170, ang=-25)
        text(im, (W / 2, 330), 'シロナガスクジラの\n歯をみがくなら', 76)
        text(im, (W / 2, 560), '歯ブラシは何m？', 104, fill=(255, 90, 90))
    elif k in ('k1', 'k1a', 'k1b'):
        im = ocean_bg(tt)
        tag(im, 1, '体の長さ')
        # 30m のクジラと人
        sc = 980 / 30.0
        whale(im, W / 2, 780, 980)
        person(im, 120, 1100, 1.7 * sc)
        d = ImageDraw.Draw(im)
        d.line((50, 960, 1030, 960), fill=(255, 255, 255, 200), width=4)
        text(im, (W / 2, 1010), '約30m', 54, font=DELA, stroke=6)
        if k == 'k1a':
            v = counter(1, 18, p * 1.5)
            text(im, (W / 2, 640), f'人の約{int(v)}倍', 90, fill=(255, 90, 90))
        if k == 'k1b':
            L = counter(0.19 * sc, 3.4 * sc, p * 1.3)
            toothbrush(im, W / 2, 1180, L)
            text(im, (W / 2, 640), f'歯ブラシ 約{counter(0.19, 3.4, p * 1.3):.1f}m', 84, fill=(255, 90, 90))
            person(im, W / 2 + L / 2 + 40, 1215, 1.7 * sc)
        caption(im, CAP[k] if k != 'k1' else '', y=1450)
    elif k in ('k2', 'k2a', 'k2b'):
        im = ocean_bg(tt, 0.3)
        tag(im, 2, '口の大きさ')
        whale(im, W / 2 - 80, 640, 1150)
        if k != 'k2':
            n = int(counter(0, 1100, p * 1.4)) if k == 'k2a' else 1100
            text(im, (W / 2, 880), f'約{int(counter(0, 220, p * 1.4)) if k == "k2a" else 220}トンの水', 80, fill=CYAN)
            cols = 10; shown = min(50, int(n / 22))
            for i in range(shown):
                tub(im, 150 + (i % cols) * 87, 1000 + (i // cols) * 48, 30)
            ImageDraw.Draw(im).text((W - 60, 1250), '（1こ＝22杯）', font=F(SANSB, 30), fill=(220, 230, 240), anchor='rm')
            text(im, (W / 2, 1320), f'お風呂 {n}杯分', 60)
        if k == 'k2b':
            toothbrush(im, W / 2 - 200, 1460, 260)
            stamp(im, 'たりない', W / 2 + 180, 1460, min(1, p * 3))
        caption(im, CAP[k], y=1600)
    elif k in ('k3', 'k3a'):
        if k == 'k3':
            im = ocean_bg(tt, 0.6)
            z = 1000 + 1600 * ease(p)
            whale(im, W / 2 + z * 0.42, 820, z)  # 頭に寄る
        else:
            im = photo_bg(BAL2, lt, dd, 1.0, 1.08, 0.75, 0.55, 0.5)
            stamp(im, '歯 0本', W / 2, 520, min(1, p * 3), size=120)
            text(im, (W / 2, 1720), 'ザトウクジラの頭の骨とヒゲ板（同じヒゲクジラの仲間）', 30, font=SANSB, stroke=4)
        tag(im, 3, '口の中')
        caption(im, CAP[k], y=1420, size=70)
    elif k in ('k3b', 'k3c'):
        im = photo_bg(BAL3, lt, dd, 1.05, 1.18, 0.6, 0.5, 0.5)
        if k == 'k3c':
            d = ImageDraw.Draw(im); rng = np.random.default_rng(7)
            for i in range(120):
                x = (rng.uniform(-200, W) + lt * 260) % (W + 200) - 100; y = rng.uniform(700, 1100)
                if x > W * 0.62: x = W * 0.62 - rng.uniform(0, 40)  # ヒゲにひっかかる
                d.ellipse((x - 7, y - 4, x + 7, y + 4), fill=(255, 140, 150, 230))
            text(im, (W / 2, 560), f'1日 約{counter(0, 16, p * 1.3):.0f}トン', 110, fill=(255, 120, 120))
        caption(im, CAP[k], y=1330)
        text(im, (W / 2, 1720), 'ヒゲ板のアップ（ザトウクジラ）', 30, font=SANSB, stroke=4)
    elif k == 'ans':
        im = ocean_bg(tt, 0.2)
        whale(im, W / 2, 1150, 950, bob=8 * math.sin(tt * 2))
        text(im, (W / 2, 420), '答え', 80)
        sc = pop(min(1, p * 2.5))
        text(im, (W / 2, 640), '0m', int(260 * sc), fill=(255, 80, 80))
        caption(im, '歯ブラシはいらない', y=1500)
    elif k in ('tw', 'st'):
        im = Image.new('RGBA', (W, H), (245, 238, 232, 255))
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((90, 450, 990, 1350), fill=(255, 200, 190, 120))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
        prog = min(1, p * 1.6) if k == 'tw' else 1
        acy = 900 if k == 'tw' else 900 - 160 * ease(p * 3)
        ar = 330 if k == 'tw' else 330 - 60 * ease(p * 3)
        teeth_arch(im, W / 2, acy, ar, prog)
        if k == 'tw':
            text(im, (W / 2, 330), '歯があるのは', 80, fill=(40, 45, 60), stroke=0, shadow=False)
            text(im, (W / 2, 470), 'あなたのほう', 110, fill=RED, stroke=0, shadow=False)
        else:
            text(im, (W / 2, 330), '大人の歯は 28本', 84, fill=(40, 45, 60), stroke=0, shadow=False)
            d = ImageDraw.Draw(im); a = 1
            oy = 700 * (1 - ease((p - 0.33) * 6))
            d.rounded_rectangle((90, 1330 + oy, 990, 1650 + oy), 30, fill=(255, 255, 255, int(255 * a)))
            text(im, (W / 2, 1420 + oy), '45歳以上の', 60, fill=(40, 45, 60), stroke=0, shadow=False)
            text(im, (W / 2, 1530 + oy), '半分以上に歯周ポケット', 64, fill=RED, stroke=0, shadow=False)
            d.text((W / 2, 1700), '出典：厚生労働省 e-ヘルスネット（歯科疾患実態調査より）', font=F(SANSB, 28), fill=(90, 95, 110), anchor='mm')
            # 歯ぐきのすき間（イメージ）が半分の歯に順に出る
            nshow = int(max(0, min(14, (p - 0.5) * 30)))
            for i in range(nshow):
                a_ = math.pi * (0.08 + 0.84 * ((i * 2) % 14) / 13)
                x = W / 2 - ar * math.cos(a_); y = acy - ar * 0.15 - ar * 0.75 * math.sin(a_) + ar * 0.14
                d.ellipse((x - 14, y - 9, x + 14, y + 9), fill=(230, 60, 70, 200))
            d.text((W / 2, 1290), '（赤い印はイメージ）', font=F(SANSB, 28), fill=(150, 90, 95), anchor='mm')
    elif k in ('pr', 'end'):
        im = Image.new('RGBA', (W, H), (14, 24, 44, 255))
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((-200, 300, 1280, 1500), fill=(40, 90, 160, 120))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
        if k == 'pr':
            pul = 0.5 + 0.5 * math.sin(lt * 7)
            g2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g2).ellipse((W / 2 - 520, 340, W / 2 + 520, 1380), fill=(90, 180, 255, int(40 + 70 * pul)))
            im.alpha_composite(g2.filter(ImageFilter.GaussianBlur(90)))
            ey = 860 + 900 * (1 - ease(p * 2.5)); er = (-30 + 30 * ease(p * 2.5))
            etb(im, W / 2, ey, 620, tt)
        else:
            etb(im, W / 2, 760, 480, tt)
        pr_badge(im)
        if k == 'pr':
            d = ImageDraw.Draw(im); rng = np.random.default_rng(11)
            for i in range(60):
                bx = W / 2 + rng.normal(0, 160); sp = rng.uniform(80, 220); r = rng.uniform(6, 22)
                by = 700 - ((lt * sp + rng.uniform(0, 600)) % 600)
                d.ellipse((bx - r, by - r, bx + r, by + r), outline=(220, 240, 255, 150), width=3)
            text(im, (W / 2, 330), '毎日の歯みがきは', 72)
            if p > 0.25: text(im, (W / 2, 1360), '歯ブラシ選びから', 92, fill=CYAN)
            if p > 0.5: text(im, (W / 2, 1490), '見直す', 92, fill=CYAN)
        else:
            text(im, (W / 2, 1180), 'くわしくは概要欄で ↓', 70)
            whale(im, W / 2 + 700 * (1 - ease(p * 1.1)), 1520, 720, bob=8 * math.sin(tt * 2))
            if p > 0.45:
                d = ImageDraw.Draw(im); a = min(1, (p - 0.45) * 5)
                d.rounded_rectangle((300, 1300, 860, 1400), 40, fill=(255, 255, 255, int(240 * a)))
                d.polygon([(560, 1398), (600, 1398), (560, 1440)], fill=(255, 255, 255, int(240 * a)))
                d.text((580, 1350), 'ぼくはいらないけどね', font=F(SANS, 42), fill=(30, 35, 50, int(255 * a)), anchor='mm')
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((190, 250, 890, 390), 24, fill=(255, 255, 255, 235))
            d.text((W / 2, 295), '紹介した商品', font=F(SANSB, 30), fill=(90, 95, 110), anchor='mm')
            d.text((W / 2, 347), '奇跡の歯ブラシ（HaRENO/）', font=F(SANS, 44), fill=(20, 25, 40), anchor='mm')
            d.text((W / 2, 1720), '歯ブラシの絵はイメージです', font=F(SANSB, 28), fill=(170, 185, 205), anchor='mm')
    disclaimer(im, light=k in ('tw', 'st'))
    return im.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for k, _, _ in NAR:
            s, dd = T[k]; frame(s + dd * 0.8).resize((360, 640)).save(f'/home/claude/whl/st_{k}.png')
        sys.exit()
    out = '/home/claude/whl/video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('video', TOTAL)
