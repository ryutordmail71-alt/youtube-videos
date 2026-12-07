"""地球の輪を、日本の空に描く（1ピクセルずつ、視線と赤道面の交点を計算）"""
import math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
RS = 60268.0
BANDS = [(74658, 92000, 0.22, (190, 182, 170)), (92000, 117580, 0.85, (236, 226, 208)), (117580, 122170, 0.08, (150, 150, 160)), (122170, 136775, 0.55, (220, 214, 202))]
def ring_layer(w, h, lat, yh, ppd, az0=180.0, sun=None, bright=1.0):
    """yh=地平線のy、ppd=1度あたりのピクセル。sun=(赤緯, 時角) で地球の影を入れる"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    az = np.radians(az0 + (xx - w / 2) / ppd); el = np.radians((yh - yy) / ppd)
    e = np.cos(el) * np.sin(az); n = np.cos(el) * np.cos(az); u = np.sin(el)
    p = math.radians(lat)
    dx = -n * math.sin(p) + u * math.cos(p); dy = e; dz = n * math.cos(p) + u * math.sin(p)
    ox, oz = math.cos(p), math.sin(p)
    with np.errstate(divide='ignore', invalid='ignore'):
        t = -oz / dz
    ok = (t > 0) & (el > -0.02)
    px = ox + t * dx; py = t * dy; r = np.sqrt(px ** 2 + py ** 2) * RS
    A = np.zeros((h, w), np.float32); C = np.zeros((h, w, 3), np.float32)
    rng = np.random.default_rng(1); stri = 0.82 + 0.18 * np.sin(r / 380.0) * np.sin(r / 1270.0 + 1) + 0.06 * np.sin(r / 97.0)
    for a, b, al, col in BANDS:
        m = ok & (r >= a) & (r < b)
        A[m] = al * stri[m]; C[m] = col
    if sun is not None:
        d, H = map(math.radians, sun)
        s = np.array([math.cos(d) * math.cos(H), -math.cos(d) * math.sin(H), math.sin(d)])
        dot = px * s[0] + py * s[1]
        perp = np.sqrt((px - dot * s[0]) ** 2 + (py - dot * s[1]) ** 2 + (0 - dot * s[2]) ** 2)
        sh = (dot < 0) & (perp < 1.0)
        A[sh & ok] *= 0.08
    # 地平線の近くは大気で薄く
    fade = np.clip((yh - yy) / (ppd * 3.0), 0, 1); A *= fade * bright
    return C, np.clip(A, 0, 1)
def compose(bg, C, A, mask=None, glow=True):
    a = np.asarray(bg.convert('RGB')).astype(np.float32)
    if mask is not None: A = A * mask
    out = a * (1 - A[..., None]) + C * A[..., None]
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if glow:
        g = Image.fromarray((A * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
        ga = np.asarray(g).astype(np.float32)[..., None] / 255 * 0.35
        o = np.asarray(im).astype(np.float32); o = o + (255 - o) * ga * 0.5
        im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
    return im
def night_sky(w, h, yh, seed=3):
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    t = np.clip(yy / yh, 0, 1)[..., None]
    c = np.array((6, 10, 26), np.float32) * (1 - t) + np.array((40, 46, 78), np.float32) * t
    c = np.broadcast_to(c, (h, w, 3)).copy()
    rng = np.random.default_rng(seed)
    for _ in range(int(w * h / 4000)):
        x, y = rng.integers(0, w), rng.integers(0, int(yh)); v = rng.uniform(60, 200)
        c[y, x] = np.maximum(c[y, x], v)
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
def tokyo_night(W=1920, H=1080, sun=(-22.5, 120.0), yh=720, ppd=17.0):
    """東京の夜景（写真の下半分）＋計算した輪"""
    sky = night_sky(W, H, yh)
    ph = Image.open('/home/claude/sat/ph/nt3.jpg').convert('RGB')
    s = W / ph.width; ph = ph.resize((W, int(ph.height * s)), Image.LANCZOS)
    # 写真のビル（明るい部分）を下に：写真の y=0.33 を地平線あたりに
    top = int(yh - ph.height * 0.40); bg = sky.copy(); bg.paste(ph, (0, top))
    a = np.asarray(bg).astype(np.float32); sk = np.asarray(sky).astype(np.float32)
    # 写真の上の暗い空は、計算した夜空にまぜる
    yy = np.mgrid[0:H, 0:W][0]; L = np.asarray(ph.convert('L').resize((W, ph.height))).astype(np.float32)
    lum = np.zeros((H, W), np.float32); y0, y1 = max(0, top), min(H, top + ph.height); lum[y0:y1] = L[y0 - top:y1 - top]
    inphoto = (yy >= top) & (yy < top + ph.height)
    # ビルの形：列ごとに、上から最初に明るい画素が出る位置
    sl = np.full(W, H, np.int32)
    br = (lum > 55) & inphoto
    first = np.where(br.any(0), br.argmax(0), H); sl = np.minimum(sl, first)
    sl = np.asarray(Image.fromarray(sl.astype(np.float32)[None]).filter(ImageFilter.MinFilter(3))).ravel() if False else sl
    k = 25; slm = np.array([sl[max(0, i - k):i + k].min() for i in range(W)])
    skymask = (yy < (slm[None, :] - 6)).astype(np.float32)
    skymask = np.asarray(Image.fromarray((skymask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    a = a * (1 - skymask[..., None]) + sk * skymask[..., None]
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    C, A = ring_layer(W, H, 35.7, yh, ppd, sun=sun)
    return compose(bg, C, A, mask=skymask)
def tokyo_day(W=1920, H=1080):
    ph = Image.open('/home/claude/sat/ph/tt3.jpg').convert('RGB')
    s = max(W / ph.width, H / ph.height); ph = ph.resize((int(ph.width * s) + 1, int(ph.height * s) + 1), Image.LANCZOS).crop((0, 0, W, H))
    a = np.asarray(ph).astype(np.float32)
    blue = (a[..., 2] > a[..., 0] + 25) & (a[..., 2] > 90)
    m = np.asarray(Image.fromarray((blue * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    # 見上げた写真：地平線は画面の下のずっと外。南を向いて見上げている想定
    C, A = ring_layer(W, H, 35.7, yh=H + 100, ppd=16.0, az0=185)
    A = np.clip(A * 0.9, 0, 0.8)
    return compose(ph, C, A, mask=m, glow=False)
def city_panel(lat, w=460, h=560, name=''):
    yh = int(h * 0.86); ppd = (yh - 10) / 90.0
    sky = night_sky(w, h, yh, seed=int(lat * 10) + 5)
    a = np.asarray(sky).copy(); a[yh:] = (14, 16, 22); bg = Image.fromarray(a)
    C, A = ring_layer(w, h, lat, yh, ppd * 1.0, az0=180)
    # 横は 180±(w/2)/ppd 度
    return compose(bg, C, A)
if __name__ == '__main__':
    import sys
    tokyo_night(sun=(-22.5, 97.0)).save('/home/claude/sat/ph/c_night.jpg', quality=92)
    tokyo_night(sun=(-22.5, 180.0)).save('/home/claude/sat/ph/c_midnight.jpg', quality=92)
    tokyo_day().save('/home/claude/sat/ph/c_day.jpg', quality=92)
    for lat, n in [(1.3, 'sg'), (26.2, 'naha'), (35.7, 'tokyo'), (43.1, 'sapporo'), (66.0, 'north')]:
        city_panel(lat).save(f'/home/claude/sat/ph/p_{n}.png')
    print('ok')
