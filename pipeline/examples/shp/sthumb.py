import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background('/home/claude/shp/ph/tank1.jpg', blur=14, dark=0.55, tint=(6, 18, 40), tint_a=0.55, zoom=1.2)
gy = int(H * (0.93 if not VERT else 0.90))
sh_h = int(H * (0.80 if not VERT else 0.62)); tw_h = int(sh_h * 333 / 458)
sx, tx = (1620, 1270) if not VERT else (720, 380)
pro.light(cv, sx, gy - sh_h * 0.5, sh_h * 0.7, (255, 70, 40), 110)
pro.light(cv, tx, gy - tw_h * 0.5, tw_h * 0.7, (90, 170, 255), 90)
ship = Image.open('th/sg_cut.png').rotate(90, expand=True, resample=Image.BICUBIC)   # 船首が上
ship = ship.resize((int(ship.width * sh_h / ship.height * 1.25), sh_h), Image.LANCZOS)
ship = pro.grade(ship, 1.2, 1.15, 1.1); ship = pro.rim(ship, (255, 110, 80), 10, 230, 14)
tw = Image.open('th/tt_cut.png'); tw = tw.resize((int(tw.width * tw_h / tw.height), tw_h), Image.LANCZOS); tw = pro.grade(tw, 1.15, 1.15, 1.05); tw = pro.rim(tw, (140, 200, 255), 8, 210, 12)
# 地面（夜の街の帯）
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = D.Draw(g); d.rectangle((0, gy, W, H), fill=(6, 10, 18, 255)); cv.alpha_composite(g)
cv.alpha_composite(tw, (int(tx - tw.width / 2), gy - tw_h)); cv.alpha_composite(ship, (int(sx - ship.width / 2), gy - sh_h))
# タワーの高さの線（比べる数字が問いそのもの）
d = D.Draw(cv)
y = gy - tw_h + int(tw_h * 0.03)
for x in range(int(tx - 160), int(sx + 140), 34): d.line((x, y, x + 18, y), fill=(255, 255, 255, 230), width=5)
fs = 70 if not VERT else 60
pro.title(cv, (tx, gy - tw_h - 120), '333m', fs, anchor='mm', fill=(200, 225, 255), stroke=4)
pro.title(cv, (sx, gy - sh_h - 50) if not VERT else (sx + 230, gy - sh_h + 80), '458m', fs + 10, anchor='mm', fill=(255, 255, 255), stroke=5)
if not VERT:
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.62), 0, 1) ** 1.1 * 225)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.title(cv, (70, 300), '船を立てたら', 165, anchor='ls', fill=(255, 255, 255), stroke=7)
    f = pro.BLACK(200); x = 70
    for t, c in (('タワー', (255, 255, 255)), ('超え', (255, 50, 40)), ('？', (255, 255, 255))):
        pro.title(cv, (x, 560), t, 200, anchor='ls', fill=c, stroke=8); x += D.Draw(cv).textlength(t, font=f)
else:
    pro.title(cv, (540, 250), '船を立てたら', 140, anchor='mm', fill=(255, 255, 255), stroke=7)
    f = pro.BLACK(170); parts = (('タワー', (255, 255, 255)), ('超え', (255, 50, 40)), ('？', (255, 255, 255)))
    tw_ = sum(D.Draw(cv).textlength(t, font=f) for t, _ in parts); x = 540 - tw_ / 2
    for t, c in parts:
        pro.title(cv, (x, 470), t, 170, anchor='lm', fill=c, stroke=8); x += D.Draw(cv).textlength(t, font=f)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT: pro.save(cv, '/home/claude/shp/shp_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/shp/shp_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/shp/still/cover_s.jpg')
