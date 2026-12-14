import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs')
import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/youtube-videos/assets/photos/'

def ecg(cv, x0, x1, y, amp, col=(205, 40, 50), w=10):
    """2回だけ打つ心電図の線（間が長い＝1分に2回）"""
    pts = []; n = 600
    for i in range(n + 1):
        u = i / n; x = x0 + (x1 - x0) * u; v = 0
        for c in (0.3, 0.72):
            k = (u - c) / 0.02
            if -1 < k < 0: v += (1 + k) * 0 + (-k) * 0 + (1 - abs(k + 0.5) * 2)  # 上の山
            elif 0 <= k < 1: v -= 0.45 * (1 - abs(k - 0.5) * 2)                # 下の谷
        pts.append((x, y - v * amp))
    glow = Image.new('RGBA', cv.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).line(pts, fill=col + (140,), width=w * 3)
    cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(pts, fill=col + (255,), width=w, joint='curve')
    cv.alpha_composite(lay)

def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    cv = pro.background(P + 'megalodon-vs-whale/w_back.jpg', blur=8, dark=0.5, tint=(0, 25, 50), tint_a=0.45)
    whale = pro.cutout(P + 'megalodon-vs-whale/w_fluke.jpg')
    sub = pro.rim(pro.grade(whale, 1.2, 0.95, 1.1), (130, 200, 255), 10, 230, 14)
    if vertical:
        wx, wy, wh = Wd // 2 + 60, int(Ht * 0.66), int(Ht * 0.24)
    else:
        wx, wy, wh = int(Wd * 0.665), int(Ht * 0.40), int(Ht * 0.56)
    pro.light(cv, wx, wy, int(wh * 0.9), (40, 120, 220), 110)
    pro.place(cv, sub, wx, wy, w=int(Wd * (0.62 if not vertical else 0.86)))
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Wd) / 1150, 0, 1) ** 1.2 * 200; g[..., 3] = a[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        ecg(cv, 1000, 1880, 900, 110)
        pro.spaced(cv, 92, 260, 'クジラの心臓', 136)
        pro.deep_red(cv, (70, 700), '1分に2回', 300)
        pro.sub_note(cv, 96, 890, '動物の雑学30選')
    else:
        ecg(cv, 80, 1000, 1720, 100)
        pro.spaced(cv, 90, 300, 'クジラの心臓', 128)
        pro.deep_red(cv, (60, 640), '1分に2回', 235)
        pro.sub_note(cv, 96, 800, '動物の雑学30選')
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    return cv

cv = make(1920, 1080)
pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/dz/thumb.jpg')
make(1080, 1920, vertical=True).convert('RGB').save('/home/claude/dz/cover.jpg', quality=92)
