import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P = '/home/claude/moon/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
def disc(name, thr=18):
    im = Image.open(P + name).convert('RGB'); a = np.asarray(im).mean(2)
    ys, xs = np.where(a > thr); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    c = im.crop((x0, y0, x1, y1)); m = Image.new('L', c.size, 0); D.Draw(m).ellipse((2, 2, c.width - 3, c.height - 3), fill=255)
    c = c.convert('RGBA'); c.putalpha(m.filter(ImageFilter.GaussianBlur(1.5))); return c
cv = Image.new('RGBA', (W, H), (4, 6, 14, 255))
rng = np.random.default_rng(5); d = D.Draw(cv)
for _ in range(500 if not VERT else 700):
    x, y = rng.random() * W, rng.random() * H; r = rng.random() ** 3 * 2.2 + 0.4; v = int(120 + rng.random() * 120)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, min(255, v + 20), 255))
pro.light(cv, W * 0.7 if not VERT else W * 0.5, H * 0.52, 700, (70, 120, 220), 110)
moon = pro.grade(disc('far.jpg'), 1.25, 1.0, 1.05)
# 地球：三日月の地球（earthset の地球を切り抜く）
es = Image.open(P + 'earthset.jpg').convert('RGB')
R = 1000 if not VERT else 1000; mx, my = (1380, 560) if not VERT else (540, 1180)
# 月の後ろから地球がのぞく
ea = np.asarray(es).astype(float); ys, xs = np.where((ea[..., 2] > 110) & (ea[..., 2] > ea[..., 0] + 30))
ecx = (xs.min() + xs.max()) / 2; er = (xs.max() - xs.min()) / 2 + 6; etop = ys.min() - 6; ecy = etop + er; ebot = ys.max() + 2
ex0, ey0 = int(ecx - er - 4), int(etop - 4); earth = es.crop((ex0, ey0, int(ecx + er + 4), int(ebot))).convert('RGBA')
m = Image.new('L', earth.size, 0); D.Draw(m).ellipse((ecx - er - ex0, ecy - er - ey0, ecx + er - ex0, ecy + er - ey0), fill=255)
g = Image.fromarray(np.clip((np.asarray(earth.convert('L')).astype(float) - 15) * 5, 0, 255).astype(np.uint8))
from PIL import ImageChops; earth.putalpha(ImageChops.multiply(m, g))
earth = earth.resize((int(earth.width * 1.9), int(earth.height * 1.9)), Image.LANCZOS)
ang = math.radians(-72); lx_, ly_ = mx + R / 2 * math.cos(ang), my + R / 2 * math.sin(ang); ex, ey = int(lx_ - earth.width / 2), int(ly_ - earth.height + 95)
pro.light(cv, ex + earth.width / 2, ey + earth.height / 2, 260, (90, 170, 255), 120)
cv.alpha_composite(earth, (ex, ey))
moonr = pro.rim(moon.resize((R, R), Image.LANCZOS), (140, 190, 255), 12, 210, 18)
pro.place(cv, moonr, mx, my, h=R, shadow=False)
# 巨大な穴（南極エイトケン盆地）の位置に赤い輪
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = D.Draw(ov)
cx, cy, rr = mx, my + R * 0.30, R * 0.29
od.ellipse((cx - rr, cy - rr * 0.62, cx + rr, cy + rr * 0.62), outline=(255, 60, 50, 255), width=14)
cv.alpha_composite(ov.filter(ImageFilter.GaussianBlur(10))); cv.alpha_composite(ov)
if not VERT:
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.3 * 200)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (60, 170), '月の裏側に', 175, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (50, 430), '何が', 260, fill=(255, 60, 50), stroke=9)
    pro.title(cv, (60, 730), 'ある？', 200, fill=(255, 255, 255), stroke=8)
else:
    pro.title(cv, (540, 260), '月の裏側に', 150, anchor='mm', fill=(255, 255, 255), stroke=7)
    pro.title(cv, (540, 470), '何がある？', 170, anchor='mm', fill=(255, 60, 50), stroke=8)
cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
if not VERT: pro.save(cv, '/home/claude/moon/moon_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/moon/moon_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/moon/still/cover_s.jpg')
