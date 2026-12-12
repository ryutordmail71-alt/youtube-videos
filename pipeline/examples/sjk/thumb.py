import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter, ImageEnhance
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
G = '/home/claude/sjk'
cv = pro.background(f'{G}/ph/moon.jpg', blur=3, dark=0.5, tint=(8, 20, 50), tint_a=0.5, cx=0.6, cy=0.45, zoom=1.1)
# 屋根の影（街なみ）
L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = D.Draw(L); rng = np.random.default_rng(3); x = 0; by = H * (0.80 if not VERT else 0.78)
while x < W:
    w = rng.integers(140, 300); h = rng.integers(40, 160); y = by - h
    d.rectangle((x, y, x + w, H), fill=(4, 6, 12, 255)); d.polygon([(x - 8, y), (x + w / 2, y - rng.integers(30, 90)), (x + w + 8, y)], fill=(4, 6, 12, 255))
    cx = x + rng.integers(20, max(21, w - 40)); d.rectangle((cx, y - 70, cx + 24, y), fill=(4, 6, 12, 255)); x += w
cv.alpha_composite(L)
jack = pro.cutout(f'{G}/jack_crop2.jpg'); jack = ImageEnhance.Brightness(jack).enhance(0.9); jack = pro.rim(jack, (140, 175, 255), 10, 220, 16)
def eyes(cx, cy, h, w):
    for ex, ey in ((0.325, 0.305), (0.39, 0.305)):
        x = cx - w / 2 + w * ex; y = cy - h / 2 + h * ey
        L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); dd = D.Draw(L); r = h * 0.025; dd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 30, 20, 240)); L = L.filter(ImageFilter.GaussianBlur(r * 0.9)); cv.alpha_composite(L)
        dd = D.Draw(cv); r2 = h * 0.007; dd.ellipse((x - r2, y - r2, x + r2, y + r2), fill=(255, 225, 200, 255))
if not VERT:
    pro.light(cv, 1400, 420, 520, (110, 150, 255), 110)
    h = 1000; w = int(jack.width * h / jack.height); pro.place(cv, jack, 1420, 560, h=h); eyes(1420, 560, h, w)
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.2 * 200)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (70, 120), '67年', 360, fill=(255, 55, 45), stroke=10)
    pro.title(cv, (80, 560), 'つかまらない', 150, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (80, 760), '怪人', 190, fill=(255, 255, 255), stroke=8)
else:
    pro.light(cv, 540, 1150, 520, (110, 150, 255), 110)
    h = 1150; w = int(jack.width * h / jack.height); pro.place(cv, jack, 560, 1250, h=h); eyes(560, 1250, h, w)
    pro.title(cv, (540, 300), '67年', 330, anchor='mm', fill=(255, 55, 45), stroke=10)
    pro.title(cv, (540, 560), 'つかまらない怪人', 120, anchor='mm', fill=(255, 255, 255), stroke=7)
fg = np.zeros((H, W, 4), np.uint8); fg[..., :3] = (6, 10, 22); fg[..., 3] = (np.clip((np.arange(H) - H * 0.68) / (H * 0.3), 0, 1) ** 0.8 * 250)[:, None].astype(np.uint8); cv.alpha_composite(Image.fromarray(fg, 'RGBA'))
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, f'{G}/thumb.jpg')
else: cv.convert('RGB').save(f'{G}/cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save(f'{G}/cover_s.jpg')
