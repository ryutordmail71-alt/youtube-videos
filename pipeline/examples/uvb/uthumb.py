import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background('/home/claude/uvb/ph/pine.jpg', blur=10, dark=0.42, tint=(8, 22, 40), tint_a=0.5)
pro.light(cv, W * (0.68 if not VERT else 0.5), H * (0.55 if not VERT else 0.62), 620, (60, 200, 140), 90)
rx = pro.grade(pro.cutout('/home/claude/uvb/ph/rx.jpg'), 1.2, 1.0, 1.15)
rx = pro.rim(rx, (110, 255, 170), 10, 220, 16)
# 波形（ブザーの帯）を受信機の後ろに横切らせる
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = D.Draw(ov)
wy = H * (0.33 if not VERT else 0.47); pts = []
x0 = W * (0.42 if not VERT else 0.0)
for i in range(700):
    x = x0 + (W - x0) * i / 700; tt = i / 700 * 9.6; on = (tt % 2.4) < 1.2
    amp = (H * (0.11 if not VERT else 0.06)) if on else 4
    pts.append((x, wy + amp * (math.sin(tt * 97) * 0.6 + math.sin(tt * 233) * 0.4)))
od.line(pts, fill=(120, 255, 170, 255), width=6 if not VERT else 7)
cv.alpha_composite(ov.filter(ImageFilter.GaussianBlur(14))); cv.alpha_composite(ov)
if not VERT:
    pro.place(cv, rx, 1330, 690, w=1150, rot=-6)
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.5), 0, 1) ** 1.3 * 210)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (60, 90), '50年', 300, fill=(255, 60, 50), stroke=8)
    pro.title(cv, (60, 470), '鳴りやまない', 170, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (60, 700), 'ブザー', 210, fill=(255, 255, 255), stroke=8)
else:
    pro.place(cv, rx, 540, 1250, w=1000, rot=-6)
    pro.title(cv, (540, 260), '50年', 260, anchor='mm', fill=(255, 60, 50), stroke=8)
    pro.title(cv, (540, 520), '鳴りやまない', 140, anchor='mm', fill=(255, 255, 255), stroke=7)
    pro.title(cv, (540, 1700), 'ブザー', 170, anchor='mm', fill=(255, 255, 255), stroke=7)
cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
if not VERT: pro.save(cv, '/home/claude/uvb/uvb_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/uvb/uvb_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/uvb/still/cover_s.jpg')
