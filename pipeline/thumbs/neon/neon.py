"""ちゃるめら専属サムネ（ネオン・メタリック・立体文字）の部品（ユーザー指定 2026-12-21）
使い方の例は example_jumbo.py。1920×1080 で描いて 1280×720 に縮小する。"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
W, H = 1920, 1080
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
DELA = '/home/claude/youtube-videos/assets/fonts/DelaGothicOne-Regular.ttf'
BR = '/home/claude/youtube-videos/assets/branding/'
# 質感の色（上→下のグラデーションの段）
CHROME = [(0, (255, 255, 255)), (0.35, (215, 222, 230)), (0.5, (120, 128, 140)), (0.56, (245, 248, 252)), (0.8, (175, 182, 192)), (1, (240, 244, 248))]
GOLD = [(0, (255, 252, 210)), (0.32, (255, 214, 70)), (0.5, (190, 115, 10)), (0.56, (255, 235, 130)), (0.85, (225, 150, 20)), (1, (255, 220, 110))]
RED = [(0, (255, 140, 130)), (0.3, (245, 40, 40)), (0.5, (165, 0, 10)), (0.56, (250, 60, 55)), (0.85, (200, 10, 20)), (1, (240, 70, 60))]
EMERALD = [(0, (200, 255, 220)), (0.3, (40, 230, 130)), (0.5, (0, 120, 60)), (0.56, (90, 245, 160)), (0.85, (0, 170, 90)), (1, (120, 255, 180))]

def F(path, s): return ImageFont.truetype(path, s)

def _grad(h, stops):
    y = np.linspace(0, 1, h)
    return np.stack([np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], axis=1)

def _noise(w, h, seed, amp):
    r = np.random.default_rng(seed)
    n = r.normal(0, 1, (h // 4 + 2, w // 4 + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) - 128
    return n / 40 * amp

def metal_text(text, size, stops, rims=((40, 0, 0), (255, 255, 255), (20, 10, 10)), rim_w=(6, 5, 12), glow=None, font=FONT, depth=14, depth_col=(60, 10, 10), seed=1, tilt=0.0):
    """立体の金属文字：面（段グラデ＋ざらつき＋上のつや）→ 内側の暗いふち → 色のふち → 外の黒ふち → 押し出し → 外の光"""
    f = F(font, size)
    bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), text, font=f)
    pad = int(size * 0.35) + sum(rim_w) + depth
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255)
    if tilt:
        m = m.transform(m.size, Image.AFFINE, (1, tilt, -tilt * h / 2, 0, 1, 0), Image.BICUBIC)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    def lay(mask, col, off=(0, 0)):
        l = Image.new('RGBA', (w, h), col + (0,)); a = Image.new('L', (w, h), 0); a.paste(mask, off); l.putalpha(a); out.alpha_composite(l)
    grow = lambda k: m.filter(ImageFilter.MaxFilter(k * 2 + 1)) if k > 0 else m
    r1, r2, r3 = rim_w
    big = grow(r1 + r2 + r3)
    # 外の光
    if glow:
        g = big.filter(ImageFilter.GaussianBlur(size / 6)).point(lambda v: min(255, int(v * 1.5)))
        lay(g, glow)
    # 押し出し（影の立体）
    for k in range(depth, 0, -1):
        c = tuple(int(x * (0.6 + 0.4 * (1 - k / depth))) for x in depth_col)
        lay(big, c, (int(k * 0.6), k))
    lay(big, rims[2])                       # 外の黒ふち
    mid = grow(r1 + r2)
    # 色のふち（金属っぽく上下で明暗）
    rg = _grad(h, [(0, tuple(min(255, int(x * 1.25)) for x in rims[1])), (0.5, rims[1]), (1, tuple(int(x * 0.6) for x in rims[1]))])
    rimimg = Image.fromarray(np.repeat(rg[:, None, :], w, axis=1).astype(np.uint8)).convert('RGBA'); rimimg.putalpha(mid); out.alpha_composite(rimimg)
    lay(grow(r1), rims[0])                  # 内側の暗いふち
    # 面
    A = np.asarray(m).astype(np.float32) / 255
    rows = np.where(A.max(axis=1) > 0.5)[0]; y0, y1 = rows.min(), rows.max()
    gy = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)
    col = np.stack([np.interp(gy, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], axis=1)[:, None, :].repeat(w, axis=1)
    col = col + _noise(w, h, seed, 5)[..., None]
    # 斜めの光の筋
    yy, xx = np.mgrid[0:h, 0:w]
    streak = np.exp(-(((xx * 0.35 + yy) - (h * 0.55 + w * 0.12)) / (h * 0.07)) ** 2) * 90 + np.exp(-(((xx * 0.35 + yy) - (h * 0.75 + w * 0.3)) / (h * 0.04)) ** 2) * 60
    col = col + streak[..., None]
    # うすい立体（ふちが明るく、内が少し暗い）
    bl = np.asarray(m.filter(ImageFilter.GaussianBlur(size / 28))).astype(np.float32) / 255
    gyy, gxx = np.gradient(bl); sh = np.clip(-(gxx + gyy) * size / 8, -1, 1)
    col = col * (1 + 0.45 * np.clip(sh, 0, 1)[..., None]) * (1 - 0.35 * np.clip(-sh, 0, 1)[..., None])
    face = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert('RGBA'); face.putalpha(m); out.alpha_composite(face)
    # 上のふちの細いつや
    hl = ImageChops.subtract(m, m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, -max(2, size // 40)))).filter(ImageFilter.GaussianBlur(1.2))
    lay(hl.point(lambda v: int(v * 0.8)), (255, 255, 255))
    return out

def burst_bg(c_center=(255, 200, 80), c_edge=(120, 0, 160), c_rays=(255, 230, 160), center=(0.5, 0.42), seed=3):
    """中心から放射する光の筋＋ネオンの色＋光の粒"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * center[0], H * center[1]
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.6)
    ang = np.arctan2(yy - cy, xx - cx)
    rnd = np.random.default_rng(seed)
    rays = np.zeros_like(r)
    for k in range(5):
        fq = rnd.integers(14, 40); ph = rnd.uniform(0, 6.28)
        rays += np.clip(np.sin(ang * fq + ph), 0, 1) ** 8 * rnd.uniform(0.3, 0.8)
    base = np.array(c_center)[None, None] * np.clip(1 - r * 1.2, 0, 1)[..., None] ** 1.6 + np.array(c_edge)[None, None] * np.clip(r, 0, 1)[..., None]
    img = base * 0.85 + np.array(c_rays)[None, None] * (rays * np.clip(1.1 - r, 0, 1) * 0.55)[..., None]
    img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    for _ in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); s = rnd.uniform(1, 4)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, int(rnd.uniform(80, 220))))
    return img

def neon_lines(img, cols=((180, 60, 255), (40, 160, 255)), n=10, seed=5):
    """画面のふちから走るネオンの線"""
    rnd = random.Random(seed)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        side = i % 2; c = cols[i % len(cols)]
        y0 = rnd.uniform(0, H); x0 = 0 if side == 0 else W
        x1 = W * (0.25 if side == 0 else 0.75) + rnd.uniform(-120, 120); y1 = H * 0.45 + rnd.uniform(-200, 200)
        d.line((x0, y0, x1, y1), fill=c + (255,), width=rnd.randint(3, 7))
    g = L.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(g); img.alpha_composite(g); img.alpha_composite(L)
    return img

def light(img, x, y, r, col, a=150):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse((x - r, y - r, x + r, y + r), fill=col + (a,))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(r * 0.6)))

def horse(which, h, rim_col=(255, 190, 120), tint=(255, 200, 120), tint_a=0.10, flip=False):
    """元画像の馬（ちゃるめら／博士）をそのまま使い、背景の光をふちと全体に少しだけのせる（顔・色・眼鏡は変えない）"""
    im = Image.open(BR + ('horse_cutout.png' if which == 'charumera' else 'horse_hakase.png')).convert('RGBA')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    s = h / im.height; im = im.resize((int(im.width * s), h), Image.LANCZOS)
    a = im.getchannel('A')
    rgb = Image.blend(im.convert('RGB'), Image.new('RGB', im.size, tint), tint_a)
    im2 = rgb.convert('RGBA'); im2.putalpha(a)
    edge = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(9))).filter(ImageFilter.GaussianBlur(6))
    rl = Image.new('RGBA', im.size, rim_col + (0,)); rl.putalpha(edge.point(lambda v: int(v * 0.7))); im2.alpha_composite(rl)
    # 下の切れ目をぼかして消す
    A = np.asarray(im2.getchannel('A')).astype(np.float32); hh = A.shape[0]
    A *= np.clip((hh - np.arange(hh)[:, None]) / (hh * 0.12), 0, 1)
    im2.putalpha(Image.fromarray(A.astype(np.uint8)))
    return im2

def place(img, layer, x, y, shadow=True):
    if shadow:
        sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); sh.putalpha(layer.getchannel('A').point(lambda v: int(v * 0.6)))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (int(x + 14), int(y + 18)))
    img.alpha_composite(layer, (int(x), int(y)))

def vignette(img, k=0.45):
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - k * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a = np.asarray(img).astype(np.float32); a[..., :3] *= np.clip(v, 0.3, 1)[..., None]
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def save(img, path):
    rgb = img.convert('RGB')
    rgb.resize((1280, 720), Image.LANCZOS).save(path, quality=93)
    rgb.resize((360, 203), Image.LANCZOS).save(path.rsplit('.', 1)[0] + '_small.png')
