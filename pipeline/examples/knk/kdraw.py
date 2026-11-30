"""くねくね：描画部品（陽炎のゆらぎ・くねくねの絵・田んぼの絵・陽炎の図・日本地図の割合）"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, PALE, GOLD, RED, GREY, ICE, alpha_text, ease, fade

def shimmer(im, y0, y1, amp, t, freq=0.09, speed=5.0):
    """y0〜y1 の行を左右に少しずつずらして、陽炎のゆらぎを作る（下ほど強い）"""
    W, H = im.size; y0 = max(0, int(y0)); y1 = min(H, int(y1))
    if y1 <= y0 or amp <= 0.05: return im
    a = np.asarray(im).copy(); ys = np.arange(y0, y1); k = ((ys - y0) / max(1, y1 - y0)) ** 0.7
    dx = amp * k * (np.sin(ys * freq + t * speed) * 0.7 + np.sin(ys * freq * 2.7 - t * speed * 1.6) * 0.3)
    idx = (np.arange(W)[None, :] - dx[:, None]).round().astype(int).clip(0, W - 1)
    a[y0:y1] = a[y0:y1][np.arange(y1 - y0)[:, None], idx]
    return Image.fromarray(a)

def figure(im, x, yb, h, t, a=0.88, col=(240, 242, 248), blur=2.0, wig=1.0):
    """くねくね（うわさの姿のイメージ）：白く細い人の形が、体をくねらせる"""
    if a <= 0.01 or h < 4: return im
    W, H = im.size; L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    n = max(28, int(h / 2)); pts = []
    for i in range(n + 1):
        u = i / n; amp = h * 0.10 * wig * (0.25 + u)
        pts.append((x + amp * math.sin(u * 5.0 - t * 4.2) + amp * 0.4 * math.sin(u * 11 + t * 2.3), yb - u * h))
    for i in range(n + 1):
        r = max(0.8, h * (0.075 - 0.03 * i / n) / 2); px, py = pts[i]; d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(255 * a),))
    hx, hy = pts[-1]; r = h * 0.055; d.ellipse((hx - r, hy - r * 1.3, hx + r, hy + r * 0.9), fill=col + (int(255 * a),))
    sx, sy = pts[int(n * 0.78)]
    for side in (-1, 1):   # うで
        q = [(sx, sy)]
        for j in range(1, 13):
            v = j / 12; ang = -0.35 + 0.9 * math.sin(t * 3.1 + side * 1.3 + v * 2.2) * wig
            px, py = q[-1]; step = h * 0.035
            q.append((px + side * step * math.cos(ang * v * 2), py + step * math.sin(ang * 2 + v * 3.0)))
        for j in range(12):
            (x0, y0), (x1, y1) = q[j], q[j + 1]; r = max(0.6, h * 0.014 * (1 - j / 16))
            for m in range(6):
                v = m / 6; px, py = x0 + (x1 - x0) * v, y0 + (y1 - y0) * v; d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(255 * a),))
    if blur: L = L.filter(ImageFilter.GaussianBlur(blur))
    im.paste(L, (0, 0), L); return im

_FIELD = {}
def field(W, H, dark=1.0, hz=0.42):
    """田んぼの絵（夏の昼の田舎。写真ではない、イメージの絵）"""
    k = (W, H, round(dark, 2), hz)
    if k in _FIELD: return _FIELD[k].copy()
    yy = np.linspace(0, 1, H)[:, None]; hy = int(H * hz)
    top = np.array((70, 110, 170), float); hor = np.array((205, 220, 228), float)
    sky = top + (hor - top) * np.clip(yy / hz, 0, 1) ** 1.6
    g0 = np.array((150, 175, 90), float); g1 = np.array((40, 85, 40), float)
    gr = g0 + (g1 - g0) * np.clip((yy - hz) / (1 - hz), 0, 1) ** 0.8
    a = np.where(yy < hz, sky, gr)[:, :, None].repeat(1, 1) if False else np.where((yy < hz)[..., None], sky[:, None, :], gr[:, None, :])
    a = np.broadcast_to(a, (H, W, 3)).copy()
    im = Image.fromarray(np.clip(a * dark, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4); pts = [(0, hy)]
    for x in range(0, W + 40, 40): pts.append((x, hy - 30 - 70 * (0.5 + 0.5 * math.sin(x / 260)) * (0.6 + 0.4 * math.sin(x / 97)) - rng.random() * 8))
    pts += [(W, hy), (0, hy)]; d.polygon(pts, fill=tuple(int(c * dark) for c in (70, 100, 80)))
    for i in range(1, 7):   # あぜ道
        u = i / 7; y = hy + (H - hy) * u ** 2.2
        d.line((0, y, W, y), fill=tuple(int(c * dark) for c in (110, 120, 80)), width=max(1, int(10 * u)))
    for j in range(5000):   # 稲の株（遠くほど小さく）
        u = rng.random() ** 1.8; y = hy + 6 + (H - hy) * u; x = rng.random() * W; s = 2 + 26 * u
        c = tuple(int(v * dark * (0.8 + 0.4 * rng.random())) for v in (95, 140, 60))
        for q in (-0.5, 0, 0.5): d.line((x, y, x + q * s * 0.6, y - s), fill=c, width=max(1, int(s * 0.12)))
    im = im.filter(ImageFilter.GaussianBlur(1.0)); _FIELD[k] = im; return im.copy()

def hazediagram(im, t, u_ray=1.0, a=1.0, show_temp=1.0, show_layer=1.0):
    """陽炎・逃げ水のしくみの図：熱い地面→空気の層→光が曲がる"""
    W, H = im.size; d = ImageDraw.Draw(im, 'RGBA'); gy = int(H * 0.80)
    # 空気の層（下ほど熱い＝赤）
    for i in range(60):
        v = i / 60; y = gy - v * H * 0.55; c = (int(200 - 150 * v), int(60 + 40 * v), int(50 + 120 * v))
        d.rectangle((0, y - H * 0.55 / 60, W, y), fill=c + (int(110 * a * show_layer * (1 - v) ** 1.5),))
    d.rectangle((0, gy, W, H), fill=(70, 60, 58, int(255 * a)))
    for x in range(0, W, 60): d.line((x, gy + 4, x + 30, gy + 4), fill=(120, 110, 100, int(255 * a)), width=4)
    # 目（左）と遠くの木（右）
    ex, ey = 230, gy - 300
    d.ellipse((ex - 30, ey - 20, ex + 30, ey + 20), fill=(240, 240, 245, int(255 * a))); d.ellipse((ex - 10, ey - 10, ex + 10, ey + 10), fill=(30, 40, 60, int(255 * a)))
    tx, ty = W - 260, gy
    d.rectangle((tx - 12, ty - 220, tx + 12, ty), fill=(90, 70, 50, int(255 * a))); d.ellipse((tx - 90, ty - 380, tx + 90, ty - 190), fill=(60, 120, 70, int(255 * a)))
    # 光の道すじ（下にふくらんで曲がる）
    n = 60; pts = []
    for i in range(n + 1):
        v = i / n; x = tx - 20 + (ex + 40 - (tx - 20)) * v; y = (ty - 260) + ((ey) - (ty - 260)) * v + 230 * math.sin(math.pi * v)
        pts.append((x, y))
    m = int(n * fade(u_ray))
    for i in range(m): d.line((pts[i], pts[i + 1]), fill=(150, 220, 255, int(255 * a)), width=8)
    if m >= 2:
        (x0, y0), (x1, y1) = pts[m - 1], pts[m]; ang = math.atan2(y1 - y0, x1 - x0); s = 30
        d.polygon([(x1 + s * math.cos(ang), y1 + s * math.sin(ang)), (x1 + s * math.cos(ang + 2.4), y1 + s * math.sin(ang + 2.4)), (x1 + s * math.cos(ang - 2.4), y1 + s * math.sin(ang - 2.4))], fill=(150, 220, 255, int(255 * a)))
    if show_temp > 0:
        alpha_text(im, (W / 2, gy + 70), '熱い地面　50℃をこえることも', Fb(52), (255, 140, 120), a * show_temp)
    return gy

def jpmap_share(im, x, y, s, u, a=1.0):
    """国の広さ100マスのうち6マスが田んぼ（割合の図）"""
    d = ImageDraw.Draw(im, 'RGBA'); g = s / 10
    for i in range(100):
        cx, cy = x + (i % 10) * g, y + (i // 10) * g
        on = i >= 94 and fade(u * 6 - (i - 94)) > 0.5
        col = (120, 200, 110) if on else (60, 70, 90)
        d.rounded_rectangle((cx + 3, cy + 3, cx + g - 3, cy + g - 3), 6, fill=col + (int(235 * a),))

_SEA = {}
def sea(W, H, dark=0.7, hz=0.45):
    """海の絵（イメージ）"""
    k = (W, H, dark, hz)
    if k not in _SEA:
        yy = np.linspace(0, 1, H)[:, None]
        top = np.array((60, 90, 140), float); hor = np.array((190, 205, 215), float); s0 = np.array((70, 100, 130), float); s1 = np.array((20, 40, 70), float)
        sky = top + (hor - top) * np.clip(yy / hz, 0, 1) ** 1.5; sw = s0 + (s1 - s0) * np.clip((yy - hz) / (1 - hz), 0, 1) ** 0.7
        a = np.broadcast_to(np.where((yy < hz)[..., None], sky[:, None, :], sw[:, None, :]), (H, W, 3)).copy()
        im = Image.fromarray(np.clip(a * dark, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); rng = np.random.default_rng(9); hy = H * hz
        for j in range(2500):
            u = rng.random() ** 1.7; y = hy + 4 + (H - hy) * u; x = rng.random() * W; L = 6 + 120 * u
            d.line((x, y, x + L, y), fill=tuple(int(v * dark) for v in (150, 175, 195)), width=max(1, int(3 * u)))
        _SEA[k] = im.filter(ImageFilter.GaussianBlur(1.0))
    return _SEA[k].copy()
