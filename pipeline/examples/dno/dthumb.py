import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P='/home/claude/dno/ph/'
V = len(sys.argv) > 1 and sys.argv[1] == 'v'
if V: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background(P+'PIA18033.jpg', blur=2, dark=0.55, tint=(10,20,40), tint_a=0.3, cx=0.62, cy=0.48, zoom=1.6 if not V else 2.2)
# 隕石と、光る尾
ex, ey = (1350, 560) if not V else (620, 820)
g = Image.new('RGBA', cv.size, (0,0,0,0)); gd = ImageDraw.Draw(g)
for i in range(40):
    u = i/40; r = 120*(1-u*0.85); x = ex + 60 + u*900; y = ey - 50 - u*700
    gd.ellipse((x-r, y-r, x+r, y+r), fill=(255, 140+int(80*u), 70, int(230*(1-u))))
g = g.filter(ImageFilter.GaussianBlur(22)); cv.alpha_composite(g)
pro.light(cv, ex, ey, 260, (255,150,70), 200)
a = Image.open(P+'PIA02467.jpg').convert('RGB'); bb = a.convert('L').point(lambda v: 255 if v > 25 else 0).getbbox(); a = a.crop(bb).rotate(50, expand=True, resample=Image.BICUBIC)
s = 330/max(a.size); a = a.resize((int(a.width*s), int(a.height*s)), Image.LANCZOS)
m = a.convert('L').point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(1.5))
ast = a.convert('RGBA'); ast.putalpha(m); ast = pro.rim(ast, (255,150,80), 10, 255, 12)
pro.place(cv, ast, ex+40, ey-30, w=360)
# ティラノサウルスの頭の骨（切り抜き）
sk = pro.grade(pro.cutout(P+'trex.jpg'), 1.15, 1.0, 1.05); A = np.asarray(sk.getchannel('A')).astype(np.float32); hh = A.shape[0]; A *= np.clip((hh*0.93 - np.arange(hh))/(hh*0.12), 0, 1)[:, None]; sk.putalpha(Image.fromarray(A.astype(np.uint8))); sk = pro.rim(sk, (120,190,255), 12, 255, 14)
if not V: pro.place(cv, sk, 520, 760, w=900)
else: pro.place(cv, sk, 540, 1350, w=1000)
g = np.zeros((H, W, 4), np.uint8); a_ = np.clip((np.arange(W) - (W*0.55))/(-W*0.55), 0, 1)**1.2*170 if not V else None
if not V: g[..., 3] = a_[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
if not V:
    pro.title(cv, (70, 120), '本当に怖いのは', 150, fill=(255,255,255), stroke=5)
    pro.title(cv, (70, 300), '衝突のあと', 190, fill=(255,60,50), stroke=6)
else:
    pro.title(cv, (540, 230), '本当に怖いのは', 118, anchor='mm', fill=(255,255,255), stroke=5)
    pro.title(cv, (540, 400), '衝突のあと', 150, anchor='mm', fill=(255,60,50), stroke=6)
cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
if V: cv.convert('RGB').save('/home/claude/dno/dno_cover.jpg', quality=92)
else: pro.save(cv, '/home/claude/dno/dno_thumb.jpg')
