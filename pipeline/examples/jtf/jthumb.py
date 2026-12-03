"""サムネ（プロ型）：切り抜いた地球に、赤い血管の線が2周半巻きつく。「体の血管 地球2周半？」"""
import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/jtf/ph/'
cv = pro.background(P + 'rbc1.jpg', blur=34, dark=0.22, tint=(40, 6, 10), tint_a=0.6)
pro.light(cv, 1340, 540, 600, (255, 50, 40), 110)
pro.light(cv, 1340, 540, 380, (60, 140, 255), 70)
earth = pro.grade(pro.cutout(P + 'earth1.jpg'), 1.15, 1.15, 1.05); earth = pro.rim(earth, (120, 190, 255), 10, 230, 16)
heart = pro.grade(pro.cutout(P + 'heart2.jpg'), 1.1, 1.1, 1.0); heart = pro.rim(heart, (255, 90, 70), 10, 240, 14)
EX, EY, ER = 1340, 560, 400
def ring(cv, front):
    """地球のまわりを2周半まわる、赤い血管の線（傾いたらせん）"""
    L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pts = []
    for i in range(0, 901):
        th = 2 * math.pi * 2.5 * i / 900; z = math.sin(th)
        x = EX + ER * 1.32 * math.cos(th); y = EY + ER * 0.30 * math.sin(th) + (i / 900 - 0.5) * 520
        rx = x - EX; ry = y - EY; c, s = math.cos(-0.35), math.sin(-0.35); x, y = EX + rx * c - ry * s, EY + rx * s + ry * c
        pts.append((x, y, z))
    seg = []
    for x, y, z in pts + [(0, 0, None)]:
        if z is not None and (z > 0) == front: seg.append((x, y))
        else:
            if len(seg) > 1: d.line(seg, fill=(235, 30, 35, 255), width=26, joint='curve')
            seg = []
    g = L.filter(ImageFilter.GaussianBlur(18)); cv.alpha_composite(g); cv.alpha_composite(g); cv.alpha_composite(L)
    hl = Image.new('RGBA', cv.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        if (z0 > 0) == front: dh.line((x0, y0 - 5, x1, y1 - 5), fill=(255, 150, 140, 160), width=5)
    cv.alpha_composite(hl)
ring(cv, False)
pro.place(cv, earth, EX, EY, h=ER * 2)
ring(cv, True)
pro.place(cv, heart, 1750, 880, h=330, rot=8)
art = cv.copy()
g = np.zeros((1080, 1920, 4), np.uint8); a = np.clip(1 - np.arange(1920) / 1050, 0, 1) ** 1.2 * 225; g[..., 3] = a[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
pro.title(cv, (70, 330), '体の血管', 190, anchor='ls', fill=(255, 255, 255), stroke=6)
pro.title(cv, (60, 610), '地球', 230, anchor='ls', fill=(255, 255, 255), stroke=7)
pro.title(cv, (60, 870), '2周半？', 250, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
pro.save(cv, '/home/claude/jtf/jtf_thumb.jpg')
# 縦カバー（1080×1920）
V = pro.background(P + 'rbc1.jpg', blur=34, dark=0.22, tint=(40, 6, 10), tint_a=0.6).resize((3413, 1920)).crop((1166, 0, 2246, 1920))
sub = art.crop((1340 - 700, 0, 1340 + 600, 1080)).resize((1080, int(1080 * 1080 / 1300)))
sub = sub.convert('RGBA'); _m = np.ones((sub.height, sub.width), np.float32); _r = np.arange(sub.height); _m *= np.clip(_r / 200, 0, 1)[:, None] * np.clip((sub.height - _r) / 120, 0, 1)[:, None]
_c = np.arange(sub.width); _m *= np.clip(_c / 80, 0, 1)[None, :] * np.clip((sub.width - _c) / 80, 0, 1)[None, :]
sub.putalpha(Image.fromarray((_m * 255).astype(np.uint8))); V.alpha_composite(sub, (0, 820))
def vt(xy, t, size, fill=(255, 255, 255), grad=None):
    W0, H0 = pro.W, pro.H; pro.W, pro.H = 1080, 1920
    try: pro.title(V, xy, t, size, anchor='mm', fill=fill, stroke=6 if not grad else 9, stroke_fill=(255, 255, 255) if grad else (0, 0, 0), grad=grad)
    finally: pro.W, pro.H = W0, H0
vt((540, 250), '体の血管', 170); vt((540, 470), '地球', 200); vt((540, 700), '2周半？', 230, grad=((255, 90, 70), (210, 10, 10)))
V.convert('RGB').save('/home/claude/jtf/jtf_cover.jpg', quality=92)
print('ok')
