import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np, random
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/youtube-videos/assets/photos/atsusa-genkai/'

def droplets(cv, box, n, seed=2):
    x0, y0, x1, y1 = box; rnd = random.Random(seed)
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); r = rnd.uniform(6, 22)
        d.ellipse((x - r, y - r * 1.15, x + r, y + r), fill=(230, 240, 255, 70), outline=(255, 255, 255, 150), width=2)
        d.ellipse((x - r * 0.5, y - r * 0.8, x - r * 0.1, y - r * 0.4), fill=(255, 255, 255, 200))
    cv.alpha_composite(lay)

def make(Wd, Ht, out, vertical=False):
    pro.W, pro.H = Wd, Ht
    cv = pro.background(P + 'humid.jpg', blur=22, dark=0.35, tint=(90, 30, 0), tint_a=0.45)
    if cv.size != (Wd, Ht): cv = cv.resize((Wd, Ht))
    th = Image.open(P + 'dv_thermo.jpg').convert('RGB')
    # 温度計の丸い文字盤を切り抜く
    w, h = th.size; r0 = int(h * 0.47); cx, cy, r = int(w * 0.505 + 0.10 * r0), int(h * 0.47 + 0.04 * r0), int(0.83 * r0)
    crop = pro.grade(th.crop((cx - r, cy - r, cx + r, cy + r)).convert('RGBA'), 1.15, 1.0, 1.05)
    D = int(Ht * (0.95 if not vertical else 0.42))
    crop = crop.resize((D, D), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (D, D), 0); ImageDraw.Draw(m).ellipse((4, 4, D - 4, D - 4), fill=255); crop.putalpha(m)
    sub = pro.rim(crop, (255, 120, 60), 14, 255, 18)
    if vertical:
        pcx, pcy = Wd // 2, int(Ht * 0.66)
    else:
        pcx, pcy = int(Wd * 0.72), Ht // 2
    pro.light(cv, pcx, pcy, int(D * 0.75), (255, 90, 30), 130)
    pro.place(cv, sub, pcx, pcy, h=D)
    droplets(cv, (pcx - D * 0.45, pcy - D * 0.45, pcx + D * 0.45, pcy + D * 0.45), 26)
    # 湿気のもや
    fog = Image.new('L', (Wd // 8, Ht // 8), 0); fd = ImageDraw.Draw(fog)
    for i in range(6): fd.ellipse((i * Wd // 48 - 40, Ht // 8 * 0.7, i * Wd // 48 + 80, Ht // 8 + 30), fill=70)
    fog = fog.filter(ImageFilter.GaussianBlur(8)).resize((Wd, Ht))
    cv.alpha_composite(Image.merge('RGBA', [Image.new('L', (Wd, Ht), 235)] * 3 + [fog]))
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Wd) / 1100, 0, 1) ** 1.2 * 200; g[..., 3] = a[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        pro.title(cv, (90, 330), '湿度100%なら', 120, anchor='ls', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (80, 640), '31℃', 330, anchor='ls', grad=((255, 90, 70), (210, 10, 0)), stroke=10, stroke_fill=(255, 255, 255))
        pro.title(cv, (100, 860), 'で限界', 170, anchor='ls', fill=(255, 255, 255), stroke=6)
    else:
        pro.title(cv, (Wd // 2, 330), '湿度100%なら', 120, anchor='ms', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (Wd // 2, 680), '31℃', 330, anchor='ms', grad=((255, 90, 70), (210, 10, 0)), stroke=10, stroke_fill=(255, 255, 255))
        pro.title(cv, (Wd // 2, 880), 'で限界', 170, anchor='ms', fill=(255, 255, 255), stroke=6)
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    return cv

cv = make(1920, 1080, 'thumb')
pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/atsu/thumb.jpg')
cv2 = make(1080, 1920, 'cover', vertical=True).convert('RGB')
cv2.save('/home/claude/atsu/cover.jpg', quality=92)
