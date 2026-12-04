"""サムネ（プロ型）：ブラックホールに足から落ちていく、細長く引きのばされた人の影。「ブラックホールに 落ちたら？」"""
import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/uch/ph/'
cv = pro.background(P + 'bh1.jpg', blur=30, dark=0.25, tint=(40, 10, 6), tint_a=0.5)
pro.light(cv, 1300, 600, 620, (255, 90, 30), 90)
pro.light(cv, 1500, 300, 380, (60, 120, 255), 60)
# くっきりしたブラックホール（円形にぼかしたマスクで切り出す）
src = Image.open(P + 'bh1.jpg').convert('RGB'); s = 1500 / src.width; src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
src = pro.grade(src.convert('RGBA'), 1.2, 1.25, 1.1)
bx, by = int(src.width * 0.43), int(src.height * 0.66)   # 黒い穴の位置（目安）
ry = min(360, src.height - by - 30); m = Image.new('L', src.size, 0); ImageDraw.Draw(m).ellipse((bx - 640, by - 360, bx + 640, by + ry - 120), fill=255); m = m.filter(ImageFilter.GaussianBlur(70))
src.putalpha(m); cv.alpha_composite(src, (1300 - bx, 700 - by))
# 引きのばされる人（白く光る影）
def body(d, x, yb, hp, sx, col):
    hr = hp * 0.12; d.ellipse((x - hr * sx, yb - hp, x + hr * sx, yb - hp + 2 * hr), fill=col)
    bw = hp * 0.26 * sx; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), 6, fill=col)
    lw = hp * 0.1 * sx; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=col); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=col)
L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
for k, al in ((3, 40), (2, 70), (1, 110)):   # 残像（引きのばされていく途中）
    body(d, 1560 - k * 18, 640 - k * 30, 330 + k * 60, 1 / (1 + k * 0.25), (200, 230, 255, al))
body(d, 1560, 640, 560, 0.42, (245, 250, 255, 255))
L = L.rotate(-28, center=(1560, 500), resample=Image.BICUBIC)
g = L.filter(ImageFilter.GaussianBlur(22)); cv.alpha_composite(g); cv.alpha_composite(g); cv.alpha_composite(L)
art = cv.copy()
gr = np.zeros((1080, 1920, 4), np.uint8); a = np.clip(1 - np.arange(1920) / 1000, 0, 1) ** 1.2 * 230; gr[..., 3] = a[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
pro.title(cv, (64, 130), '宇宙の怖い話 20選', 64, anchor='ls', fill=(200, 225, 255), stroke=4)
pro.title(cv, (60, 430), 'ブラック', 220, anchor='ls', fill=(255, 255, 255), stroke=7)
pro.title(cv, (60, 640), 'ホールに', 200, anchor='ls', fill=(255, 255, 255), stroke=7)
pro.title(cv, (50, 900), '落ちたら？', 240, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
pro.save(cv, '/home/claude/uch/uch_thumb.jpg')
# 縦カバー
V = pro.background(P + 'bh1.jpg', blur=30, dark=0.25, tint=(40, 10, 6), tint_a=0.5).resize((3413, 1920)).crop((1166, 0, 2246, 1920))
sub = art.crop((1300 - 650, 80, 1300 + 650, 1080)).resize((1080, int(1000 * 1080 / 1300))).convert('RGBA')
_m = np.ones((sub.height, sub.width), np.float32); _r = np.arange(sub.height); _m *= np.clip(_r / 160, 0, 1)[:, None] * np.clip((sub.height - _r) / 120, 0, 1)[:, None]
_c = np.arange(sub.width); _m *= np.clip(_c / 80, 0, 1)[None, :] * np.clip((sub.width - _c) / 80, 0, 1)[None, :]
sub.putalpha(Image.fromarray((_m * 255).astype(np.uint8))); V.alpha_composite(sub, (0, 900))
def vt(xy, t, size, fill=(255, 255, 255), grad=None):
    W0, H0 = pro.W, pro.H; pro.W, pro.H = 1080, 1920
    try: pro.title(V, xy, t, size, anchor='mm', fill=fill, stroke=6 if not grad else 9, stroke_fill=(255, 255, 255) if grad else (0, 0, 0), grad=grad)
    finally: pro.W, pro.H = W0, H0
vt((540, 180), '宇宙の怖い話 20選', 70, fill=(200, 225, 255)); vt((540, 400), 'ブラックホールに', 120); vt((540, 650), '落ちたら？', 200, grad=((255, 90, 70), (210, 10, 10)))
V.convert('RGB').save('/home/claude/uch/uch_cover.jpg', quality=92)
print('ok')
