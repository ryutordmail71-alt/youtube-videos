import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/hyo')
import pro, hmap, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/youtube-videos/assets/photos/hyoga-nihon/'

def porthole(D):
    im, Pj = hmap.view('seto', 1, 133.1, 34.15, 4.4, D, coast=1)
    im = pro.grade(im.convert('RGBA'), 1.15, 1.2, 1.0).convert('RGB')
    d = ImageDraw.Draw(im)
    # 今の海岸線の内側（元は海だった所）をうすく光らせる
    m = Image.new('L', (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new('RGBA', (int(D * 1.12), int(D * 1.12)), (0, 0, 0, 0)); od = ImageDraw.Draw(out)
    od.ellipse((0, 0, out.width - 1, out.height - 1), fill=(70, 84, 100, 255))
    o = (out.width - D) // 2
    od.ellipse((o * 0.4, o * 0.4, out.width - o * 0.4, out.height - o * 0.4), fill=(150, 168, 188, 255))
    rgba = im.convert('RGBA'); rgba.putalpha(m)
    out.alpha_composite(rgba, (o, o))
    return out

def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    big, _ = hmap.view('jp', 1, 137.5, 37.5, 16, max(Wd, Ht))
    cv = big.crop(((big.width - Wd) // 2, (big.height - Ht) // 2, (big.width - Wd) // 2 + Wd, (big.height - Ht) // 2 + Ht)).filter(ImageFilter.GaussianBlur(10))
    cv = Image.blend(cv, Image.new('RGB', (Wd, Ht), (4, 12, 26)), 0.62).convert('RGBA')
    D = int(Ht * (0.78 if not vertical else 0.4))
    pt = porthole(D)
    pcx, pcy = (int(Wd * 0.70), int(Ht * 0.47)) if not vertical else (Wd // 2, int(Ht * 0.62))
    pro.light(cv, pcx, pcy, int(D * 0.8), (220, 170, 90), 90)
    pro.place(cv, pt, pcx, pcy, h=pt.height)
    ele = pro.cutout(P + 'naumann.jpg')
    ele = pro.rim(ele, (255, 210, 150), 8, 200, 12)
    eh = int(Ht * (0.55 if not vertical else 0.3))
    ex, ey = (int(Wd * 0.80), int(Ht * 0.70)) if not vertical else (int(Wd * 0.66), int(Ht * 0.78))
    pro.place(cv, ele, ex, ey, h=eh)
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Wd) / 1100, 0, 1) ** 1.2 * 200; g[..., 3] = a[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        pro.spaced(cv, 92, 260, '瀬戸内海の', 128)
        pro.spaced(cv, 92, 420, '海の底から', 128)
        pro.deep_red(cv, (70, 840), 'ゾウ', 400)
        pro.sub_note(cv, 96, 980, '2万年前は陸だった')
    else:
        pro.spaced(cv, 90, 250, '瀬戸内海の', 120)
        pro.spaced(cv, 90, 400, '海の底から', 120)
        pro.deep_red(cv, (70, 760), 'ゾウ', 360)
        pro.sub_note(cv, 96, 880, '2万年前は陸だった')
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    return cv

cv = make(1920, 1080)
pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/hyo/thumb.jpg')
make(1080, 1920, vertical=True).convert('RGB').save('/home/claude/hyo/cover.jpg', quality=92)
