import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P = '/home/claude/chl/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background(P + 'dried2.jpg', blur=14, dark=0.35, tint=(40, 6, 4), tint_a=0.55, zoom=1.3)
hx, hy = (1380, 600) if not VERT else (540, 1250)
pro.light(cv, hx, hy, 700, (255, 70, 30), 150)
pro.light(cv, hx, hy - 150, 400, (255, 160, 60), 80)
# 立ちのぼる熱のゆらぎ
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = D.Draw(g)
for k in range(9):
    x0 = hx - 360 + k * 90; pts = [(x0 + 30 * math.sin(y / 60 + k), y) for y in range(int(hy - 120), int(hy - 620), -10)]
    d.line(pts, fill=(255, 120, 60, 120), width=10)
cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
c = pro.cutout(P + 'hab2.jpg'); c = c.crop((0, 0, c.width, int(c.height * 0.66)))
a = np.asarray(c.getchannel('A')).astype(np.float32); fade = np.clip((c.height - np.arange(c.height)) / (c.height * 0.18), 0, 1)[:, None]
c.putalpha(Image.fromarray((a * fade).astype(np.uint8)))
c = pro.grade(c, 1.2, 1.25, 1.05); c = pro.rim(c, (255, 110, 50), 12, 230, 16)
if not VERT: pro.place(cv, c, hx, hy + 40, h=900, rot=-4)
else: pro.place(cv, c, hx, hy, h=900, rot=-4)
if not VERT:
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.2 * 200)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (60, 90), 'ハバネロの', 170, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (40, 330), '何倍？', 300, fill=(255, 50, 40), stroke=10)
else:
    pro.title(cv, (540, 300), 'ハバネロの', 170, anchor='mm', fill=(255, 255, 255), stroke=8)
    pro.title(cv, (540, 560), '何倍？', 280, anchor='mm', fill=(255, 50, 40), stroke=10)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, '/home/claude/chl/chl_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/chl/chl_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/chl/still/cover_s.jpg')
