import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/youtube-videos/assets/photos/shinkai-totatsu/'

def porthole(D):
    ph = pro.grade(Image.open(P + 'deep1.jpg').convert('RGBA'), 1.25, 1.15, 1.15)
    w, h = ph.size; s = min(w, h); ph = ph.convert('RGB')
    ph = ph.crop(((w - s) // 2 + int(s * 0.05), 0, (w - s) // 2 + int(s * 0.05) + s, s)).resize((D, D), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D, D), fill=255); ph.putalpha(m)
    lay = Image.new('RGBA', (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rnd = random.Random(9); cx, cy = D * 0.62, D * 0.38
    for i in range(9):
        ang = rnd.random() * 6.28; x, y = cx, cy; L = (0.22 + rnd.random() * 0.3) * D
        for sgm in range(6):
            ang += rnd.uniform(-0.5, 0.5); nx, ny = x + math.cos(ang) * L / 6, y + math.sin(ang) * L / 6
            d.line((x, y, nx, ny), fill=(235, 245, 255, 210), width=max(2, int(D / 140) - sgm)); x, y = nx, ny
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel('A')), np.asarray(m))))
    ph.alpha_composite(lay)
    out = Image.new('RGBA', (int(D * 1.16), int(D * 1.16)), (0, 0, 0, 0)); od = ImageDraw.Draw(out)
    o = int(D * 0.08)
    od.ellipse((0, 0, out.width - 1, out.height - 1), fill=(70, 84, 100, 255))
    od.ellipse((o * 0.35, o * 0.35, out.width - o * 0.35, out.height - o * 0.35), fill=(150, 168, 188, 255))
    od.ellipse((o * 0.7, o * 0.7, out.width - o * 0.7, out.height - o * 0.7), fill=(40, 50, 62, 255))
    for i in range(12):
        a = i * math.pi / 6; r = out.width / 2 - o * 0.35
        bx, by = out.width / 2 + r * math.cos(a), out.height / 2 + r * math.sin(a); br = D * 0.018
        od.ellipse((bx - br, by - br, bx + br, by + br), fill=(205, 215, 228, 255))
    out.alpha_composite(ph, (o, o))
    return out

def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    cv = pro.background(P + 'okeanos2.jpg', blur=26, dark=0.6, tint=(0, 20, 60), tint_a=0.6)
    if cv.size != (Wd, Ht): cv = cv.resize((Wd, Ht))
    D = int(Ht * (0.8 if not vertical else 0.44))
    pt = porthole(D)
    pcx, pcy = (int(Wd * 0.71), Ht // 2) if not vertical else (Wd // 2, int(Ht * 0.71))
    pro.light(cv, pcx, pcy, int(D * 0.8), (40, 140, 255), 120)
    pro.place(cv, pt, pcx, pcy, h=pt.height)
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Wd) / 1150, 0, 1) ** 1.2 * 210; g[..., 3] = a[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        pro.title(cv, (90, 300), '海の底に', 150, anchor='ls', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (90, 480), '行けた人', 150, anchor='ls', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (70, 900), '3人', 400, anchor='ls', grad=((255, 90, 70), (210, 10, 0)), stroke=12, stroke_fill=(255, 255, 255))
        pro.title(cv, (110, 1010), '2012年まで', 80, anchor='ls', fill=(200, 220, 255), stroke=4)
    else:
        pro.title(cv, (Wd // 2, 300), '海の底に行けた人', 118, anchor='ms', fill=(255, 255, 255), stroke=5)
        pro.title(cv, (Wd // 2, 720), '3人', 400, anchor='ms', grad=((255, 90, 70), (210, 10, 0)), stroke=12, stroke_fill=(255, 255, 255))
        pro.title(cv, (Wd // 2, 815), '2012年まで', 80, anchor='ms', fill=(200, 220, 255), stroke=4)
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    return cv

cv = make(1920, 1080)
pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/shk/thumb.jpg')
make(1080, 1920, vertical=True).convert('RGB').save('/home/claude/shk/cover.jpg', quality=92)
