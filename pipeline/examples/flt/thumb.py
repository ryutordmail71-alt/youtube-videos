import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/flt'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
import ddraw as S, cscn as M
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.gradient_bg((6, 10, 26), (2, 3, 8)) if hasattr(pro, 'gradient_bg') else Image.new('RGBA', (W, H), (5, 8, 20, 255))
cv = cv.convert('RGBA').resize((W, H))
rng = np.random.default_rng(3); d = D.Draw(cv)
for _ in range(260):
    x, y = rng.random() * W, rng.random() * H; r = rng.random() ** 3 * 2 + 0.4; c = int(110 + 120 * rng.random()); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, c + 10, 255))
ex, ey, er = (1450, 480, 350) if not VERT else (560, 1180, 380)
pro.light(cv, ex, ey, er * 2.2, (255, 90, 30), 150)
pro.light(cv, 520 if not VERT else 540, 900 if not VERT else 1650, 700, (60, 130, 255), 110)
# 平らな地球（円盤）：下に大きく、ふちがくずれて火の玉へ飛んでいく
base = Image.new('RGB', (W, H), (0, 0, 0)); 
L = Image.new('RGB', (W, H), (0, 0, 0)); S.disk(L, 600 if not VERT else 540, 900 if not VERT else 1660, 700 if not VERT else 640, 0.30, 46, 18, glow=False)
mask = Image.fromarray((np.asarray(L).sum(2) > 0).astype(np.uint8) * 255)
cv.paste(L, (0, 0), mask)
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = D.Draw(g)
for k in range(55):   # ふちからはがれる岩
    u = rng.random(); cx0 = (600 if not VERT else 540); cy0 = (900 if not VERT else 1660)
    x0 = cx0 + 690 * math.cos(-0.15 - u * 1.5) * (1 if not VERT else 0.9); y0 = cy0 + 205 * math.sin(-0.15 - u * 1.5)
    s_ = rng.random() ** 1.3; x = x0 + (ex - x0) * s_ * 0.7; y = y0 + (ey - y0) * s_ * 0.7; r = 5 + 15 * (1 - s_)
    c = (int(170 + 85 * s_), int(170 - 80 * s_), int(180 - 150 * s_), 255)
    pts = [(x + r * (0.7 + 0.5 * rng.random()) * math.cos(j * 1.25 + u * 6), y + r * (0.7 + 0.5 * rng.random()) * math.sin(j * 1.25 + u * 6)) for j in range(5)]
    gd.polygon(pts, fill=c)
g = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)), g)
cv.alpha_composite(g)
# 主役：本物の地球の写真を、とけた火の玉に
p, m = M.roundph('earth.jpg', er); p = M.fire(p, 0.95).convert('RGBA'); p.putalpha(m)
p = pro.rim(p, (255, 140, 60), 16, 255, 20)
pro.place(cv, p, ex, ey, w=p.width, shadow=False)
if not VERT:
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.2 * 170)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (60, 90), '平らな地球', 200, fill=(255, 255, 255), stroke=8)
    f = pro.BLACK(170); x = 60
    for t, c in (('何秒', (255, 50, 40)), ('で丸くなる？', (255, 255, 255))):
        pro.title(cv, (x, 330), t, 170 if t == '何秒' else 130, fill=c, stroke=8); x += D.Draw(cv).textlength(t, font=pro.BLACK(170 if t == '何秒' else 130))
else:
    pro.title(cv, (540, 250), '平らな地球', 190, anchor='mm', fill=(255, 255, 255), stroke=8)
    pro.title(cv, (540, 470), '何秒で丸くなる？', 120, anchor='mm', fill=(255, 50, 40), stroke=8)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, '/home/claude/flt/flt_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/flt/flt_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/flt/still/cover_s.jpg')
