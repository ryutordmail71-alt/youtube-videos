import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
W, H = 1920, 1080
DG = '/home/claude/youtube-videos/assets/fonts/DelaGothicOne-Regular.ttf'
NB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def F(p, s): return ImageFont.truetype(p, s)

def text_mask(text, font, pad=60, shear=0.12):
    d = ImageDraw.Draw(Image.new('L', (10, 10)))
    bb = d.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    m = Image.new('L', (w + int(h * shear), h), 0)
    ImageDraw.Draw(m).text((pad - bb[0] + int(h * shear), pad - bb[1]), text, font=font, fill=255)
    if shear: m = m.transform(m.size, Image.AFFINE, (1, shear, -h * shear * 0.0, 0, 1, 0), Image.BICUBIC)
    return m

def grad(size, stops):
    w, h = size; y = np.linspace(0, 1, h)
    out = np.zeros((h, w, 3))
    for c in range(3):
        out[..., c] = np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    return Image.fromarray(out.astype(np.uint8))

def noise_tex(size, amt=18, seed=1):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (size[1] // 3 + 1, size[0] // 3 + 1))
    n = Image.fromarray(np.clip(128 + n * amt, 0, 255).astype(np.uint8)).resize(size, Image.BILINEAR)
    return n

def fancy(text, font, face, rim, depth_col, depth=16, stroke=10, shear=0.12, seed=1):
    """3D の立体文字：濃い押し出し＋外の黒ふち＋金/銀の細いふち＋面のグラデーション＋上のつや"""
    m = text_mask(text, font, 80, shear)
    w, h = m.size
    out = Image.new('RGBA', (w + depth + 20, h + depth + 20), (0, 0, 0, 0))
    # 影
    sh = Image.new('L', out.size, 0); sh.paste(m.filter(ImageFilter.MaxFilter(stroke * 2 + 1)), (depth + 10, depth + 16))
    out.alpha_composite(Image.merge('RGBA', [Image.new('L', out.size, 0)] * 3 + [sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 0.85)]))
    big = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    # 押し出し（奥行き）
    for i in range(depth, 0, -1):
        k = i / depth
        col = tuple(int(c * (0.55 + 0.45 * (1 - k))) for c in depth_col)
        lay = Image.new('RGBA', out.size, col + (0,)); a = Image.new('L', out.size, 0); a.paste(big, (i, i)); lay.putalpha(a); out.alpha_composite(lay)
    # 黒い外ふち
    lay = Image.new('RGBA', out.size, (12, 6, 6, 0)); a = Image.new('L', out.size, 0); a.paste(big, (0, 0)); lay.putalpha(a); out.alpha_composite(lay)
    # 金属のふち（rim）
    mid = m.filter(ImageFilter.MaxFilter(max(3, stroke // 2 * 2 + 1)))
    rg = grad(out.size, rim).convert('RGBA'); a = Image.new('L', out.size, 0); a.paste(mid, (0, 0)); rg.putalpha(a); out.alpha_composite(rg)
    # 面
    fg = grad(m.size, face)
    tex = noise_tex(m.size, 7, seed)
    fg = ImageChops.multiply(fg, Image.merge('RGB', [tex.point(lambda v: min(255, v + 165))] * 3))
    fgl = fg.convert('RGBA'); fgl.putalpha(m)
    layer = Image.new('RGBA', out.size, (0, 0, 0, 0)); layer.paste(fgl, (0, 0)); out.alpha_composite(layer)
    # 上のつや（面の上半分に白いうすい光）
    arr = np.asarray(m).astype(np.float32) / 255
    ys = np.linspace(0, 1, h)[:, None]
    bb = m.getbbox(); t = np.clip((np.arange(h)[:, None] - bb[1]) / max(1, (bb[3] - bb[1])), 0, 1)
    gl = (np.clip(1 - t / 0.42, 0, 1) ** 1.6 * 0.38 * arr * 255).astype(np.uint8)
    g = Image.new('RGBA', m.size, (255, 255, 255, 0)); g.putalpha(Image.fromarray(gl))
    layer = Image.new('RGBA', out.size, (0, 0, 0, 0)); layer.paste(g, (0, 0)); out.alpha_composite(layer)
    # 下ふちの細い明るい線（面取り風）
    edge = ImageChops.subtract(m, ImageChops.offset(m, 0, -5)).filter(ImageFilter.GaussianBlur(1.2))
    lay = Image.new('RGBA', m.size, (255, 230, 200, 0)); lay.putalpha(edge.point(lambda v: v * 0.5))
    layer = Image.new('RGBA', out.size, (0, 0, 0, 0)); layer.paste(lay, (0, 0)); out.alpha_composite(layer)
    return out

def flare(cv, x, y, r, col=(255, 240, 210), a=255):
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (rr, aa) in enumerate(((r * 1.0, 60), (r * 0.45, 140), (r * 0.18, 255))):
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(aa * a / 255),))
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.22))
    d = ImageDraw.Draw(lay)
    for ang, L in ((0, 3.2), (90, 3.2), (45, 1.4), (135, 1.4)):
        dx, dy = math.cos(math.radians(ang)) * r * L, math.sin(math.radians(ang)) * r * L
        for wdt, aa in ((5, 90), (2, 255)):
            d.line((x - dx, y - dy, x + dx, y + dy), fill=col + (int(aa * a / 255),), width=wdt)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))

def rays(cv, cx, cy, n, col, a, seed=3):
    lay = Image.new('L', cv.size, 0); d = ImageDraw.Draw(lay); r = random.Random(seed)
    for i in range(n):
        ang = r.uniform(0, 6.283); w = r.uniform(0.01, 0.04); L = 2200
        d.polygon([(cx, cy), (cx + math.cos(ang - w) * L, cy + math.sin(ang - w) * L), (cx + math.cos(ang + w) * L, cy + math.sin(ang + w) * L)], fill=r.randint(60, 200))
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    yy, xx = np.mgrid[0:cv.size[1], 0:cv.size[0]]; fall = np.clip(1 - np.hypot(xx - cx, yy - cy) / 1100, 0, 1) ** 1.5
    al = (np.asarray(lay) * fall * a / 255).astype(np.uint8)
    l2 = Image.new('RGBA', cv.size, col + (0,)); l2.putalpha(Image.fromarray(al)); cv.alpha_composite(l2)

def glow(cv, x, y, r, col, a):
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r * 0.5)))

def brush(cv, x0, y0, x1, y1, th, col, seed=5):
    """筆でこすったような赤い帯"""
    r = random.Random(seed); lay = Image.new('L', cv.size, 0); d = ImageDraw.Draw(lay)
    for i in range(60):
        yy = r.uniform(-th / 2, th / 2); xa = x0 + r.uniform(-40, 120); xb = x1 - r.uniform(0, 260) * abs(yy) / th * 2
        d.line((xa, y0 + yy, xb, y1 + yy), fill=r.randint(120, 255), width=r.randint(3, 12))
    lay = lay.filter(ImageFilter.GaussianBlur(1.5))
    l2 = Image.new('RGBA', cv.size, col + (0,)); l2.putalpha(lay); cv.alpha_composite(l2)

def banner(cv, x, y, w, h, text, font):
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x, y, x + w, y + h), fill=(14, 10, 10, 235))
    g = grad((w, 8), [(0, (255, 236, 170)), (1, (190, 130, 40))]).convert('RGBA')
    for yy in (y - 4, y + h - 4): lay.alpha_composite(g, (x, yy))
    d = ImageDraw.Draw(lay)
    tw = d.textlength(text, font=font)
    d.text((x + w / 2, y + h / 2), text, font=font, fill=(255, 255, 255), anchor='mm')
    gap = (w - tw) / 2 - 40
    if gap > 40:
        L = min(100, gap - 20)
        for sx in (x + w / 2 - tw / 2 - 20 - L, x + w / 2 + tw / 2 + 20): d.line((sx, y + h / 2, sx + L, y + h / 2), fill=(240, 200, 110), width=6)
    cv.alpha_composite(lay)

def bg(variant):
    im = Image.open('/home/claude/gb/thumb/hero.png').convert('RGB')
    s = max(W / im.width, H / im.height) * (1.05 if variant != 'C' else 1.25)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    ox = {'A': 0.75, 'B': 0.75, 'C': 0.5}[variant]
    x = int((im.width - W) * ox); y = int((im.height - H) * 0.75); im = im.crop((x, y, x + W, y + H))
    # 札束を暖かい色に（金の光が当たった感じ）
    a = np.asarray(im).astype(np.float32)
    a = a * np.array([1.22, 1.10, 0.90]) + np.array([14, 8, 0])
    im = ImageEnhance.Contrast(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))).enhance(1.15)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    base = Image.new('RGBA', (W, H), (10, 6, 8, 255))
    cv.alpha_composite(base)
    return im.convert('RGBA')

GOLD_FACE = [(0, (255, 255, 235)), (0.40, (255, 225, 110)), (0.50, (255, 190, 50)), (1, (215, 125, 20))]
GOLD_RIM = [(0, (255, 250, 220)), (0.5, (220, 160, 50)), (1, (120, 70, 10))]
WHITE_FACE = [(0, (255, 255, 255)), (0.5, (240, 240, 244)), (0.56, (200, 202, 210)), (1, (150, 152, 165))]
RED_FACE = [(0, (255, 120, 100)), (0.4, (235, 30, 30)), (0.6, (190, 10, 15)), (1, (110, 0, 5))]
SILVER_RIM = [(0, (255, 255, 255)), (0.5, (190, 195, 205)), (1, (90, 95, 110))]

def make(variant, out):
    cv = bg(variant)
    # 左を暗く＋赤い光
    g = np.zeros((H, W, 4), np.uint8); a = np.clip(1 - np.arange(W) / 1150, 0, 1) ** 1.4 * 200; g[..., 3] = a[None, :].astype(np.uint8)
    cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    glow(cv, 200, 650, 700, (150, 10, 10), 120)
    rays(cv, 1560, 520, 60, (255, 200, 110), 150)
    glow(cv, 1560, 560, 420, (255, 170, 60), 110)
    if variant == 'A':
        brush(cv, -40, 345, 1250, 345, 150, (175, 8, 12), 5)
        t1 = fancy('100万円を', F(DG, 215), GOLD_FACE, GOLD_RIM, (90, 40, 0), 14, 12)
        t2 = fancy('賭け続けたら…', F(NB, 150), WHITE_FACE, SILVER_RIM, (40, 40, 50), 12, 10)
        t3 = fancy('400円', F(DG, 440), RED_FACE, GOLD_RIM, (70, 0, 5), 26, 16, seed=3)
        cv.alpha_composite(t1, (-30, -30)); cv.alpha_composite(t2, (-20, 200)); cv.alpha_composite(t3, (-30, 400))
        banner(cv, 60, 950, 1060, 96, '宝くじ1万回の平均（目安）', F(NB, 58))
        for (x, y, r) in ((800, 70, 38), (1230, 560, 46), (190, 520, 30), (1700, 300, 30)): flare(cv, x, y, r)
    elif variant == 'B':
        t1 = fancy('100万円が', F(DG, 200), GOLD_FACE, GOLD_RIM, (90, 40, 0), 14, 12)
        t3 = fancy('400円', F(DG, 430), RED_FACE, GOLD_RIM, (70, 0, 5), 24, 16, seed=3)
        cv.alpha_composite(t1, (-30, -20))
        # 矢印
        lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon([(330, 300), (450, 300), (450, 380), (520, 380), (390, 470), (260, 380), (330, 380)], fill=(255, 255, 255, 240), outline=(20, 10, 10, 255))
        cv.alpha_composite(lay)
        cv.alpha_composite(t3, (-30, 420))
        banner(cv, 60, 950, 1180, 96, '賭け続けたら…宝くじ1万回の平均（目安）', F(NB, 50))
        for (x, y, r) in ((610, 110, 36), (1180, 600, 46), (240, 540, 30), (1700, 300, 30)): flare(cv, x, y, r)
    else:  # C：問いのまま
        brush(cv, -40, 345, 1250, 345, 150, (175, 8, 12), 9)
        t1 = fancy('100万円で1000回', F(DG, 150), GOLD_FACE, GOLD_RIM, (90, 40, 0), 12, 11)
        t2 = fancy('賭けたら…', F(NB, 150), WHITE_FACE, SILVER_RIM, (40, 40, 50), 12, 10)
        t3 = fancy('いくら残る？', F(DG, 250), RED_FACE, GOLD_RIM, (70, 0, 5), 22, 15, seed=3)
        cv.alpha_composite(t1, (-30, 0)); cv.alpha_composite(t2, (-20, 200)); cv.alpha_composite(t3, (-30, 520))
        banner(cv, 60, 950, 1180, 96, '競馬・ボート・パチンコ・宝くじ・FX', F(NB, 54))
        for (x, y, r) in ((1150, 60, 36), (1180, 640, 44), (190, 560, 30), (1700, 300, 30)): flare(cv, x, y, r)
    # 仕上げ：周辺減光
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.6 - 0.35, 0, 1) * 170
    l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); l.putalpha(Image.fromarray(v.astype(np.uint8))); cv.alpha_composite(l)
    cv = cv.convert('RGB')
    cv.resize((1280, 720), Image.LANCZOS).save(out, quality=93)
    cv.resize((360, 203), Image.LANCZOS).save(out.replace('.jpg', '_small.png'))
for v in 'ABC': make(v, f'/home/claude/gb/thumb/t3{v}.jpg')
