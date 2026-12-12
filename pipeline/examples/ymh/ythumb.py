import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background('/home/claude/ymh/ph/for1.jpg', blur=6, dark=0.4, tint=(8, 22, 48), tint_a=0.6)
pro.light(cv, W * (0.71 if not VERT else 0.52), H * (0.5 if not VERT else 0.6), 420, (150, 200, 255), 150)
g = pro.grade(pro.cutout('/home/claude/ymh/ph/hira.jpg'), 1.15, 0.8, 0.95)
g = pro.rim(g, (150, 190, 255), 8, 200, 14)
# 霧
fogl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = D.Draw(fogl)
for k in range(7):
    y = H * (0.75 + 0.04 * k); fd.ellipse((-200 + k * 150, y - 90, W * 0.7 + k * 160, y + 90), fill=(170, 190, 220, 70))
fogl = fogl.filter(ImageFilter.GaussianBlur(50))
if not VERT:
    pro.place(cv, g, 1350, 560, h=1000)
    cv.alpha_composite(fogl)
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.2 * 225)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (70, 150), 'あの世の', 190, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (70, 380), '入り口', 250, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (70, 690), '島根にある', 190, fill=(255, 60, 50), stroke=8)
else:
    pro.place(cv, g, 540, 1180, h=1050)
    cv.alpha_composite(fogl)
    pro.title(cv, (540, 230), 'あの世の入り口', 140, anchor='mm', fill=(255, 255, 255), stroke=7)
    pro.title(cv, (540, 430), '島根にある', 170, anchor='mm', fill=(255, 60, 50), stroke=8)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, '/home/claude/ymh/ymh_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/ymh/ymh_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/ymh/still/cover_s.jpg')
