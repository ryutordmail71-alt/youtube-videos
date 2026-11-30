"""サムネ（プロ型）：切り抜いたササラダニを大きく、ヒグマを小さく。「体重の 1180倍」"""
import sys; sys.path.insert(0, '/home/claude/yv/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw
P = '/home/claude/ssr/ph/'
cv = pro.background(P + 'bg2.jpg', blur=30, dark=0.30, tint=(40, 8, 6), tint_a=0.55)
pro.light(cv, 1350, 520, 560, (255, 70, 40), 120)
pro.light(cv, 300, 800, 420, (60, 140, 255), 80)
mite = pro.grade(pro.cutout(P + 'orib1.jpg'), 1.2, 1.15, 1.1); mite = pro.rim(mite, (255, 110, 80), 14, 255, 16)
bear = pro.grade(pro.cutout(P + 'bear1.jpg'), 1.1, 1.0, 0.9); bear = pro.rim(bear, (120, 190, 255), 8, 220, 10)
pro.place(cv, mite, 1330, 560, w=1000, rot=-8)
pro.place(cv, bear, 1720, 880, h=260, flip=True)
g = np.zeros((1080, 1920, 4), np.uint8); a = np.clip(1 - np.arange(1920) / 1100, 0, 1) ** 1.2 * 215; g[..., 3] = a[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
pro.title(cv, (80, 300), '体重の', 150, anchor='ls', fill=(255, 255, 255), stroke=5)
pro.title(cv, (60, 600), '1180倍', 300, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
pro.title(cv, (80, 830), '最強生物', 170, anchor='ls', fill=(255, 255, 255), stroke=5)
pro.title(cv, (90, 990), 'ランキング20', 110, anchor='ls', fill=(200, 230, 255), stroke=4)
cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
pro.save(cv, '/home/claude/ssr/ssr_thumb.jpg')
# 縦カバー（1080×1920）
V = Image.new('RGBA', (1080, 1920), (0, 0, 0, 255))
bg = pro.background(P + 'bg2.jpg', blur=30, dark=0.30, tint=(40, 8, 6), tint_a=0.55).resize((3413, 1920)).crop((1166, 0, 2246, 1920)); V.alpha_composite(bg)
gl = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((40, 700, 1040, 1500), fill=(255, 70, 40, 110))
from PIL import ImageFilter
V.alpha_composite(gl.filter(ImageFilter.GaussianBlur(160)))
m2 = mite.rotate(-8, expand=True, resample=Image.BICUBIC); s = 980 / m2.width; m2 = m2.resize((980, int(m2.height * s)), Image.LANCZOS); V.alpha_composite(m2, (50, 1100 - m2.height // 2))
b2 = bear.transpose(Image.FLIP_LEFT_RIGHT); s = 300 / b2.height; b2 = b2.resize((int(b2.width * s), 300), Image.LANCZOS); V.alpha_composite(b2, (1080 - b2.width - 30, 1500))
f = pro.BLACK
def vt(xy, t, size, fill=(255, 255, 255), grad=None):
    W0, H0 = pro.W, pro.H; pro.W, pro.H = 1080, 1920
    try: pro.title(V, xy, t, size, anchor='mm', fill=fill, stroke=5 if not grad else 9, stroke_fill=(255, 255, 255) if grad else (0, 0, 0), grad=grad)
    finally: pro.W, pro.H = W0, H0
vt((540, 260), '最強生物', 170); vt((540, 430), '体重の', 120); vt((540, 620), '1180倍', 250, grad=((255, 90, 70), (210, 10, 10)))
vt((420, 1720), 'ランキング20', 110, fill=(200, 230, 255))
V.convert('RGB').save('/home/claude/ssr/ssr_cover.jpg', quality=92)
print('ok')
