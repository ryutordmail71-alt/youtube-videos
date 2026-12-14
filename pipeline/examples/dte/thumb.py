import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/dte')
import pro, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import dk
P = '/home/claude/youtube-videos/assets/photos/dartmoor-te/'

def porthole(D):
    L = dict(img='car3.jpg', fx='hands', nowheel=True, hy=0.50, hx=0.45, st=1, t0=-5, t1=0, fog=True)
    im = dk.window_content(0.0, L, (D, D))
    im = pro.grade(im.convert('RGBA'), 1.2, 1.15, 1.15).convert('RGB')
    m = Image.new('L', (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new('RGBA', (int(D * 1.10), int(D * 1.10)), (0, 0, 0, 0)); od = ImageDraw.Draw(out)
    od.ellipse((0, 0, out.width - 1, out.height - 1), fill=(60, 66, 64, 255))
    o = (out.width - D) // 2
    od.ellipse((o * 0.4, o * 0.4, out.width - o * 0.4, out.height - o * 0.4), fill=(135, 145, 140, 255))
    rgba = im.convert('RGBA'); rgba.putalpha(m)
    out.alpha_composite(rgba, (o, o))
    return out

def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    cv = pro.background(P + 'road.jpg', blur=14, dark=0.55, tint=(10, 22, 48), tint_a=0.55).resize((Wd, Ht)) if False else None
    bg = Image.open(P + 'road.jpg').convert('RGB')
    sc = max(Wd / bg.width, Ht / bg.height) * 1.1
    bg = bg.resize((int(bg.width * sc), int(bg.height * sc)))
    bg = bg.crop(((bg.width - Wd) // 2, (bg.height - Ht) // 2, (bg.width - Wd) // 2 + Wd, (bg.height - Ht) // 2 + Ht)).filter(ImageFilter.GaussianBlur(8))
    a = np.asarray(bg).astype(np.float32); lum = a.mean(axis=2, keepdims=True)
    a = a * 0.12 + lum * np.array([0.22, 0.30, 0.50]) * 0.7 + np.array([3, 5, 12])
    cv = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    D = int(Ht * (0.86 if not vertical else 0.46))
    pt = porthole(D)
    pcx, pcy = (int(Wd * 0.70), int(Ht * 0.50)) if not vertical else (Wd // 2, int(Ht * 0.71))
    pro.light(cv, pcx, pcy, int(D * 0.75), (150, 175, 230), 80)
    pro.place(cv, pt, pcx, pcy, h=pt.height)
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1150, 0, 1) ** 1.2 * 210; g[..., 3] = al[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        pro.spaced(cv, 92, 230, '夜道で', 132)
        pro.spaced(cv, 92, 400, 'ハンドルを', 132)
        pro.spaced(cv, 92, 570, 'つかむ', 132)
        pro.deep_red(cv, (70, 900), '謎の手', 300)
        pro.sub_note(cv, 96, 1000, 'イギリス 100年のうわさ')
    else:
        pro.spaced(cv, 90, 230, '夜道で', 120)
        pro.spaced(cv, 90, 380, 'ハンドルを', 120)
        pro.spaced(cv, 90, 530, 'つかむ', 120)
        pro.deep_red(cv, (70, 820), '謎の手', 290)
        pro.sub_note(cv, 96, 920, 'イギリス 100年のうわさ')
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    return cv

cv = make(1920, 1080)
pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/dte/thumb.jpg')
make(1080, 1920, vertical=True).convert('RGB').save('/home/claude/dte/cover.jpg', quality=92)
