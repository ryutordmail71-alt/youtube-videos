import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/kal'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P = '/home/claude/kal/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
import kdraw as K
cv = pro.background(P + 'lava.jpg', blur=10, dark=0.5, tint=(6, 10, 30), tint_a=0.55, zoom=1.2)
ex, ey, er = (1380, 560, 400) if not VERT else (540, 1180, 400)
pro.light(cv, ex, ey, er * 1.9, (60, 140, 255), 110)
pro.light(cv, ex + er * 0.7, ey - er * 0.6, er * 0.9, (255, 70, 50), 90)
# 地球（本物の写真を丸く切り抜く）
e = Image.open(P + 'earth1.jpg').convert('RGB'); s = min(e.size); e = e.crop(((e.width - s) // 2, (e.height - s) // 2, (e.width + s) // 2, (e.height + s) // 2))
g_ = np.asarray(e.convert('L')).astype(np.float32); ys, xs = np.where(g_ > 40); e = e.crop((xs.min() + 4, ys.min() + 4, xs.max() - 4, ys.max() - 4))
m = Image.new('L', e.size, 0); D.Draw(m).ellipse((2, 2, e.width - 3, e.height - 3), fill=255); m = m.filter(ImageFilter.GaussianBlur(2)); e = e.convert('RGBA'); e.putalpha(m)
e = e.resize((er * 2, er * 2), Image.LANCZOS); e = pro.grade(e, 1.15, 1.2, 1.05); e = pro.rim(e, (120, 190, 255), 14, 240, 18)
pro.place(cv, e, ex, ey, w=e.width)
# 飛んでいくカレンダーの紙（めくれていく瞬間）
L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L2 = L.copy()
for i, (mo, dd, x, y, ang, sc, a) in enumerate([(6, 24, ex + er * 0.05, ey - er * 1.15, -14, 0.5, 0.7), (12, 26, ex + er * 0.95, ey - er * 0.55, 18, 0.55, 0.85)]):
    pg = Image.new('RGBA', (500, 560), (0, 0, 0, 0)); K.calpage(pg, 250, 280, 440, mo, dd, a=1.0)
    pg = pg.rotate(ang, expand=True, resample=Image.BICUBIC); pg = pg.resize((int(pg.width * sc), int(pg.height * sc)), Image.LANCZOS)
    pg.putalpha(pg.getchannel('A').point(lambda v: int(v * a)))
    L.alpha_composite(pg, (int(x - pg.width / 2), int(y - pg.height / 2)))
cv.alpha_composite(L)
# 手前の大きな「12月31日」＋時計
pg = Image.new('RGBA', (620, 700), (0, 0, 0, 0)); K.calpage(pg, 310, 350, 600, 12, 31, a=1.0); pg = pg.rotate(-6, expand=True, resample=Image.BICUBIC)
cx_, cy_ = (ex - er * 0.55, ey + er * 0.55) if not VERT else (ex - 230, ey + 420)
pro.place(cv, pg, cx_, cy_, h=520 if not VERT else 560)
ck = Image.new('RGBA', (560, 560), (0, 0, 0, 0)); K.clock(ck, 280, 280, 250, 23, 26, hi=(26, 60, (235, 50, 45)))
pro.place(cv, ck, cx_ + (360 if not VERT else 390), cy_ + 40, h=380 if not VERT else 420)
if not VERT:
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.1 * 200)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (60, 120), '46億年を1年に', 150, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (60, 330), '人類は', 150, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (60, 520), '何時？', 230, fill=(255, 50, 40), stroke=9)
else:
    pro.title(cv, (540, 230), '46億年を1年に', 130, anchor='mm', fill=(255, 255, 255), stroke=8)
    pro.title(cv, (540, 470), '人類は 何時？', 150, anchor='mm', fill=(255, 50, 40), stroke=8)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, '/home/claude/kal/kal_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/kal/kal_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/kal/still/cover_s.jpg')
