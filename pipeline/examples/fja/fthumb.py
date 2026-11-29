"""富士山の灰：サムネ（プロ型）と縦カバー。写真：新宿と富士山 Morio（CC BY-SA 3.0）、山手線 MaedaAkihiko（CC BY-SA 4.0）"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
G = '/home/claude/fja'; P = G + '/ph/'
RED = (255, 60, 50)
def ashlayer(size, n, seed=2, a0=120):
    w, h = size; L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = np.random.default_rng(seed)
    for i in range(n):
        x, y, s = r.random() * w, r.random() * h, r.random(); rr = 1.5 + 4 * s; c = int(170 + 60 * s)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(c, c, c - 8, int(a0 + 110 * s)))
    return L
def bgimg(w, h, cx=0.42, cy=0.5, zoom=1.0):
    im = Image.open(P + 'shinjuku.jpg').convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    im = im.crop((x, y, x + w, y + h)); im = ImageEnhance.Color(im).enhance(0.5); im = ImageEnhance.Brightness(im).enhance(0.62)
    im = Image.blend(im, Image.new('RGB', (w, h), (95, 92, 88)), 0.35)   # 灰でかすんだ空気
    yy = np.linspace(0, 1, h)[:, None]; m = (np.clip(1 - yy / 0.55, 0, 1) ** 1.2 * 120).astype(np.uint8)
    im = im.convert('RGBA'); im.alpha_composite(Image.fromarray(np.dstack([np.full((h, w), 70, np.uint8)] * 3 + [np.repeat(m, w, 1)]), 'RGBA'))
    return im
train = pro.cutout(P + 'yama.jpg')
# 右の1編成だけ使う（切り抜きの右半分）
train = train.crop((int(train.width * 0.47), int(train.height * 0.12), train.width, train.height))
_a = np.asarray(train.getchannel('A')).astype(np.float32); _h = _a.shape[0]; _f = np.clip(np.arange(_h) / (_h * 0.12), 0, 1)[:, None]; train.putalpha(Image.fromarray((_a * _f).astype(np.uint8)))
a = np.asarray(train.getchannel('A')).astype(np.float32); hh = a.shape[0]; f = np.clip((hh - np.arange(hh)) / (hh * 0.25), 0, 1)[:, None]
train.putalpha(Image.fromarray((a * f).astype(np.uint8))); train = pro.grade(train, 1.1, 0.9, 0.85)
# 屋根に積もる灰
tl = Image.new('RGBA', train.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(tl); ab = train.getchannel('A').getbbox()
dt.rectangle((0, 0, train.width, int(train.height * 0.05)), fill=(185, 182, 175, 140)); tl.putalpha(Image.fromarray(np.minimum(np.asarray(tl.getchannel('A')), np.asarray(train.getchannel('A')))))
train.alpha_composite(tl); trainr = pro.rim(train, (150, 200, 255), 12, 230, 14)
# ---- 横サムネ ----
cv = bgimg(1920, 1080, 0.0, 0.5, 1.0)
pro.light(cv, 600, 430, 330, (255, 70, 40), 55)
pro.place(cv, trainr, 1580, 690, h=800)
g = np.zeros((1080, 1920, 4), np.uint8); yy = np.arange(1080); aa = (np.clip(1 - yy / 330, 0, 1) * 200 + np.clip((yy - 760) / 320, 0, 1) * 210); g[..., 3] = aa[:, None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
cv.alpha_composite(ashlayer(cv.size, 900).filter(ImageFilter.GaussianBlur(0.8)))
pro.title(cv, (70, 220), '富士山の灰', 200, anchor='ls', fill=(255, 255, 255), stroke=5)
pro.title(cv, (1110, 220), '何mmで', 200, anchor='ls', grad=((255, 255, 255), (200, 210, 222)), stroke=6, stroke_fill=(10, 12, 18))
pro.title(cv, (70, 1030), '電車は止まる？', 190, anchor='ls', fill=RED, stroke=6, stroke_fill=(255, 255, 255))
cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
pro.save(cv, f'{G}/fja_thumb.jpg')
# ---- 縦カバー ----
W, H = 1080, 1920
v = bgimg(W, H, 0.4, 0.5, 1.0)
pro.light(v, 540, 760, 460, (255, 70, 40), 60)
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); t2 = trainr.resize((int(trainr.width * 1150 / trainr.height), 1150), Image.LANCZOS)
lay.paste(t2, (int(W / 2 - t2.width / 2 + 60), H - t2.height + 40), t2); v.alpha_composite(lay)
yy = np.linspace(0, 1, H)[:, None]; m = ((np.clip((0.42 - yy) / 0.42, 0, 1) * 0.8 + np.clip((yy - 0.8) / 0.2, 0, 1) * 0.7) * 255).astype(np.uint8)
v.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), 8, np.uint8)] * 3 + [np.repeat(m, W, 1)]), 'RGBA'))
v.alpha_composite(ashlayer(v.size, 900, 5))
import importlib
pro.W, pro.H = W, H
pro.title(v, (540, 250), '富士山の灰', 150, anchor='mm', fill=(255, 255, 255), stroke=5)
pro.title(v, (540, 450), '何mmで', 200, anchor='mm', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
pro.title(v, (540, 650), '電車は止まる？', 140, anchor='mm', fill=RED, stroke=5, stroke_fill=(255, 255, 255))
v.convert('RGB').save(f'{G}/fja_short_cover.jpg', quality=92)
print('ok')
