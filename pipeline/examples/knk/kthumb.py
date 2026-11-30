"""くねくね：サムネ（プロ型）と縦カバー。写真：夏の田んぼ Follow Your Nose（CC BY 2.0）。白い姿は絵（イメージ）"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
sys.path.insert(0, '/home/claude/knk')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import kdraw as K
G = '/home/claude/knk'; RED = (255, 60, 50)
def bg(w, h, cx=0.5, cy=0.5, zoom=1.0, src='paddy_hill.jpg'):
    im = Image.open(f'{G}/ph/{src}').convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS); x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    im = im.crop((x, y, x + w, y + h)); im = ImageEnhance.Color(im).enhance(0.55); im = ImageEnhance.Brightness(im).enhance(0.42)
    a = np.asarray(im).astype(np.float32); a = a * 0.75 + np.array((20, 40, 70), np.float32) * 0.25
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def fig_layer(w, h, x, yb, fh, t=1.7):
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); K.figure(L, x, yb, fh, t, 1.0, col=(248, 250, 255), blur=2.5, wig=1.3)
    # ずらした重ね（揺れている瞬間）
    for k, dx in ((0.35, -26), (0.2, 30)):
        G2 = Image.new('RGBA', (w, h), (0, 0, 0, 0)); K.figure(G2, x + dx, yb, fh, t + 0.25 * np.sign(dx), 1.0, blur=6, wig=1.3)
        G2.putalpha(G2.getchannel('A').point(lambda v: int(v * k))); L = Image.alpha_composite(G2, L)
    return L
def make(w, h, fx, hz, fh, path, vertical=False):
    im = bg(w, h, 0.5, 0.35 if not vertical else 0.5, 1.0 if not vertical else 1.0)
    im = K.shimmer(im, h * hz - fh * 0.9, h * hz + h * 0.1, 7, 2.0)
    cv = im.convert('RGBA'); pro.light(cv, int(w * fx), int(h * hz - fh * 0.5), int(fh * 0.55), (120, 170, 255), 70)
    lay = fig_layer(w, h, w * fx, h * hz + 10, fh); bb = lay.getchannel('A').getbbox()
    sub = pro.rim(lay.crop(bb), (140, 190, 255), 12, 210, 16); pad = 36
    cv.alpha_composite(sub, (bb[0] - pad, bb[1] - pad))
    return cv
# ---- 横サムネ ----
pro.W, pro.H = 1920, 1080
cv = make(1920, 1080, 0.76, 0.66, 560, None)
g = np.zeros((1080, 1920, 4), np.uint8); xx = np.arange(1920); g[..., 3] = (np.clip(1 - xx / 1150, 0, 1) * 170)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
pro.title(cv, (80, 560), 'くねくね', 270, anchor='ls', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
bb = pro.title(cv, (80, 900), '見ては', 170, anchor='ls', fill=RED, stroke=6, stroke_fill=(255, 255, 255))
pro.title(cv, (bb[2] + 6, 900), 'いけない？', 170, anchor='ls', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
cv = pro.vignette(cv, 0.55); cv = pro.grain(cv, 3)
pro.save(cv, f'{G}/knk_thumb.jpg')
# ---- 縦カバー ----
pro.W, pro.H = 1080, 1920
v = make(1080, 1920, 0.55, 0.80, 780, None, True)
yy = np.linspace(0, 1, 1920)[:, None]; m = (np.clip((0.4 - yy) / 0.4, 0, 1) * 0.75 * 255).astype(np.uint8)
v.alpha_composite(Image.fromarray(np.dstack([np.full((1920, 1080), 8, np.uint8)] * 3 + [np.repeat(m, 1080, 1)]), 'RGBA'))
pro.title(v, (540, 260), 'くねくね', 220, anchor='mm', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
pro.title(v, (540, 500), '見てはいけない？', 130, anchor='mm', fill=RED, stroke=5, stroke_fill=(255, 255, 255))
v = pro.vignette(v, 0.5) if False else v
v.convert('RGB').save(f'{G}/knk_short_cover.jpg', quality=92)
print('ok')
