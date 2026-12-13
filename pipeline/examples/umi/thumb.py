import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/youtube-videos/assets/photos/'

def rings(cv, cx, cy, n=6, r0=120, step=95, col=(120, 200, 255)):
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        r = r0 + i * step; a = int(200 * (1 - i / n))
        d.arc((cx - r, cy - r, cx + r, cy + r), 120, 240, fill=col + (a,), width=10 - i)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))

def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    cv = pro.background(P + 'umi-mikaimei-20/deep1.jpg', blur=10, dark=0.55, tint=(0, 25, 60), tint_a=0.5)
    whale = pro.cutout(P + 'megalodon-vs-whale/w_fluke.jpg')
    sub = pro.rim(pro.grade(whale, 1.2, 0.9, 1.1), (110, 190, 255), 12, 255, 16)
    if vertical:
        wx, wy, wh = Wd // 2 + 80, int(Ht * 0.80), int(Ht * 0.17)
    else:
        wx, wy, wh = int(Wd * 0.75), int(Ht * 0.60), int(Ht * 0.38)
    pro.light(cv, wx, wy, int(wh * 0.9), (40, 120, 255), 120)
    rings(cv, wx - int(wh * 0.35), wy, 6, int(wh * 0.45), int(wh * 0.16))
    pro.place(cv, sub, wx, wy, h=wh)
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Wd) / 1150, 0, 1) ** 1.2 * 190; g[..., 3] = a[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        pro.title(cv, (90, 420), 'クジラより大きい', 128, anchor='ls', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (70, 790), '謎の音', 330, anchor='ls', grad=((255, 90, 70), (210, 10, 0)), stroke=10, stroke_fill=(255, 255, 255))
        pro.title(cv, (100, 960), '正体は？', 120, anchor='ls', fill=(255, 255, 255), stroke=5)
    else:
        pro.title(cv, (Wd // 2, 360), 'クジラより大きい', 118, anchor='ms', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (Wd // 2, 700), '謎の音', 300, anchor='ms', grad=((255, 90, 70), (210, 10, 0)), stroke=10, stroke_fill=(255, 255, 255))
        pro.title(cv, (Wd // 2, 860), '正体は？', 120, anchor='ms', fill=(255, 255, 255), stroke=5)
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    return cv

cv = make(1920, 1080)
pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/umi/thumb.jpg')
cv2 = make(1080, 1920, vertical=True).convert('RGB')
cv2.save('/home/claude/umi/cover.jpg', quality=92)
