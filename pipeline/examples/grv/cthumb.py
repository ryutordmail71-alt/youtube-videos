import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P = '/home/claude/grv/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background(P + 'tree1.jpg', blur=6, dark=0.62, tint=(4, 20, 14), tint_a=0.5, zoom=1.2)
ex, ey, er = (1450, 620, 370) if not VERT else (540, 1280, 420)
pro.light(cv, ex, ey, er * 2.0, (255, 60, 40), 120)
pro.light(cv, ex, ey - er * 0.8, er * 1.2, (120, 190, 255), 70)
# 上から押しつぶす重力の矢印（太く、ぼかして光らせる）
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = D.Draw(g)
for k in range(5):
    x = ex + (k - 2) * er * 0.42; y1 = ey - er - 40 + abs(k - 2) * er * 0.18; y0 = y1 - er * 0.75
    d.rectangle((x - 22, y0, x + 22, y1 - 50), fill=(255, 255, 255, 210)); d.polygon([(x - 58, y1 - 60), (x + 58, y1 - 60), (x, y1 + 20)], fill=(255, 255, 255, 230))
cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(18))); cv.alpha_composite(g)
# 地球（本物の写真を丸く切り抜き、少し横につぶす）
e = Image.open(P + 'earth1.jpg').convert('RGB'); s = min(e.size); e = e.crop(((e.width - s) // 2, (e.height - s) // 2, (e.width + s) // 2, (e.height + s) // 2))
g_ = np.asarray(e.convert('L')).astype(np.float32); ys, xs = np.where(g_ > 40); e = e.crop((xs.min() + 4, ys.min() + 4, xs.max() - 4, ys.max() - 4))
m = Image.new('L', e.size, 0); D.Draw(m).ellipse((2, 2, e.width - 3, e.height - 3), fill=255); m = m.filter(ImageFilter.GaussianBlur(2)); e = e.convert('RGBA'); e.putalpha(m)
e = e.resize((int(er * 2 * 1.10), int(er * 2 * 0.90)), Image.LANCZOS); e = pro.grade(e, 1.15, 1.2, 1.05); e = pro.rim(e, (255, 70, 50), 14, 240, 18)
pro.place(cv, e, ex, ey + er * 0.1, w=e.width)
# 地面へのひび（衝撃の線）
if not VERT:
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.58), 0, 1) ** 1.1 * 215)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (60, 110), '重力2倍', 230, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (60, 400), '最初の限界は？', 130, fill=(255, 50, 40), stroke=8)
else:
    pro.title(cv, (540, 280), '重力2倍', 230, anchor='mm', fill=(255, 255, 255), stroke=8)
    pro.title(cv, (540, 520), '最初の限界は？', 130, anchor='mm', fill=(255, 50, 40), stroke=8)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, '/home/claude/grv/grv_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/grv/grv_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/grv/still/cover_s.jpg')
