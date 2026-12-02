"""サムネ（プロ型）：巨大な太陽の前に地球、手前に小さなアリ。「宇宙は 地球の 何倍？」"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/szc/ph/'
def canvas():
    cv = pro.background(P + 'mw.png'.replace('.png', '.png'), blur=6, dark=0.55, tint=(6, 10, 30), tint_a=0.4, cx=0.3, cy=0.6, zoom=1.6)
    return cv
cv = Image.new('RGBA', (1920, 1080), (3, 5, 14, 255))
mw = Image.open(P + 'mw.png').convert('RGBA').resize((1500, 1500)); mw = mw.rotate(-20, resample=Image.BICUBIC)
a = mw.getchannel('A').point(lambda v: int(v * 0.55)); mw.putalpha(a); cv.alpha_composite(mw, (650, -380))
# 星
rng = np.random.default_rng(3); d = ImageDraw.Draw(cv)
for _ in range(500):
    x, y = rng.integers(0, 1920), rng.integers(0, 1080); b = int(120 + 135 * rng.random() ** 3); d.point((x, y), fill=(b, b, b, 255))
# 太陽（右端に大きく）
pro.light(cv, 1820, 620, 700, (255, 90, 30), 150)
sun = Image.open(P + 'sun.png').convert('RGBA'); _a = np.asarray(sun).astype(np.float32); _a[..., 0] *= 1.0; _a[..., 1] *= 0.52; _a[..., 2] *= 0.35; sun = pro.grade(Image.fromarray(_a.astype(np.uint8), 'RGBA'), 1.25, 1.1, 1.0); sun = sun.resize((1300, 1300), Image.LANCZOS)
cv.alpha_composite(sun, (1340, -30))
# 地球（太陽の前）
earth = pro.rim(Image.open(P + 'earth.png').convert('RGBA'), (120, 200, 255), 10, 255, 14)
pro.place(cv, earth, 1250, 600, h=520)
# アリ（手前に小さく）
ant = pro.rim(pro.grade(Image.open(P + 'ant.png').convert('RGBA'), 1.2, 1.0, 1.25), (255, 255, 255), 6, 200, 8)
pro.place(cv, ant, 1000, 960, w=280, rot=8)
g = np.zeros((1080, 1920, 4), np.uint8); al = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.2 * 225; g[..., 3] = al[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
pro.title(cv, (70, 330), '宇宙は', 190, anchor='ls', fill=(255, 255, 255), stroke=5)
pro.title(cv, (70, 560), '地球の', 190, anchor='ls', fill=(255, 255, 255), stroke=5)
pro.title(cv, (50, 860), '何倍？', 300, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
pro.title(cv, (80, 1010), 'アリから宇宙まで 21段', 70, anchor='ls', fill=(200, 230, 255), stroke=3)
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
pro.save(cv, '/home/claude/szc/szc_thumb.jpg')
# 縦カバー
V = Image.new('RGBA', (1080, 1920), (3, 5, 14, 255))
mw2 = Image.open(P + 'mw.png').convert('RGBA').resize((1600, 1600)); mw2.putalpha(mw2.getchannel('A').point(lambda v: int(v * 0.5))); V.alpha_composite(mw2, (-260, 700))
gl = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((300, 900, 1300, 1900), fill=(255, 90, 30, 140)); V.alpha_composite(gl.filter(ImageFilter.GaussianBlur(150)))
s2 = sun.resize((1100, 1100)); V.alpha_composite(s2, (380, 1000))
e2 = earth.resize((560, 560), Image.LANCZOS); V.alpha_composite(e2, (180, 1050))
a2 = ant.rotate(8, expand=True, resample=Image.BICUBIC); a2 = a2.resize((320, int(a2.height * 320 / a2.width)), Image.LANCZOS); V.alpha_composite(a2, (60, 1560))
def vt(xy, t, size, fill=(255, 255, 255), grad=None):
    W0, H0 = pro.W, pro.H; pro.W, pro.H = 1080, 1920
    try: pro.title(V, xy, t, size, anchor='mm', fill=fill, stroke=5 if not grad else 9, stroke_fill=(255, 255, 255) if grad else (0, 0, 0), grad=grad)
    finally: pro.W, pro.H = W0, H0
vt((540, 250), '宇宙は', 170); vt((540, 450), '地球の', 170); vt((540, 700), '何倍？', 250, grad=((255, 90, 70), (210, 10, 10)))
vt((540, 900), 'アリから宇宙まで 21段', 70, fill=(200, 230, 255))
V.convert('RGB').save('/home/claude/szc/szc_cover.jpg', quality=92)
print('ok')
