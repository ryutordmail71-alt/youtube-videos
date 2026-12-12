import sys, math; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter, ImageEnhance
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv = pro.background('/home/claude/bsk/ph/door.jpg', blur=5, dark=0.42, tint=(8, 20, 46), tint_a=0.55)
pro.light(cv, W * (0.7 if not VERT else 0.5), H * (0.45 if not VERT else 0.6), 520, (120, 160, 255), 120)
dog = pro.cutout('/home/claude/bsk/ph/lab2.jpg').transpose(Image.FLIP_LEFT_RIGHT)
dog = ImageEnhance.Brightness(dog).enhance(0.55)
dog = pro.rim(dog, (150, 185, 255), 9, 220, 14)
def eyes(cv, cx, cy, h, w):
    for ex, ey in ((1 - 0.775, 0.15), (1 - 0.885, 0.14)):
        x = cx - w / 2 + w * ex; y = cy - h / 2 + h * ey
        L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = D.Draw(L)
        r = h * 0.05; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 30, 20, 230)); L = L.filter(ImageFilter.GaussianBlur(r * 0.8)); cv.alpha_composite(L)
        d = D.Draw(cv); r2 = h * 0.012; d.ellipse((x - r2, y - r2, x + r2, y + r2), fill=(255, 220, 190, 255))
# 稲妻
def bolt(cv, x0, y1, seed):
    rng = np.random.default_rng(seed); pts = [(x0, 0)]; x, y = x0, 0
    while y < y1: y += rng.uniform(40, 80); x += rng.uniform(-40, 40); pts.append((x, y))
    L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = D.Draw(L); d.line(pts, fill=(190, 205, 255, 255), width=18); L = L.filter(ImageFilter.GaussianBlur(12)); cv.alpha_composite(L)
    d = D.Draw(cv); d.line(pts, fill=(255, 255, 255, 255), width=5)
if not VERT:
    bolt(cv, 1500, 380, 4)
    h = 860; w = int(dog.width * h / dog.height); pro.place(cv, dog, 1330, 640, h=h); eyes(cv, 1330, 640, h, w)
    gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.55), 0, 1) ** 1.2 * 210)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr, 'RGBA'))
    pro.title(cv, (70, 170), '教会に', 200, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (70, 400), '現れた', 200, fill=(255, 255, 255), stroke=8)
    pro.title(cv, (70, 660), '黒い犬', 250, fill=(255, 55, 45), stroke=9)
else:
    bolt(cv, 820, 700, 4)
    h = 900; w = int(dog.width * h / dog.height); pro.place(cv, dog, 540, 1250, h=h); eyes(cv, 540, 1250, h, w)
    pro.title(cv, (540, 260), '教会に現れた', 130, anchor='mm', fill=(255, 255, 255), stroke=7)
    pro.title(cv, (540, 470), '黒い犬', 210, anchor='mm', fill=(255, 55, 45), stroke=8)
fg = np.zeros((H, W, 4), np.uint8); fg[..., :3] = (10, 16, 32); fg[..., 3] = (np.clip((np.arange(H) - H * 0.72) / (H * 0.28), 0, 1) ** 1.1 * 235)[:, None].astype(np.uint8); cv.alpha_composite(Image.fromarray(fg, 'RGBA'))
cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
if not VERT:
    pro.save(cv, '/home/claude/bsk/bsk_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/bsk/bsk_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/bsk/still/cover_s.jpg')
