import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/kowa'); sys.path.insert(0, '/home/claude/hik')
import numpy as np, math
from PIL import Image, ImageFilter, ImageDraw
import pro, fx2
import hk
P = '/home/claude/youtube-videos/assets/photos/hikaru-umi/'
F = '/home/claude/youtube-videos/assets/fonts/MPLUSRounded1c-ExtraBold.ttf'   # 海・ふしぎ＝やわらかい丸ゴシック
def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    sea = hk.sea_scene(0.0, dict(t0=0, g=1.0, ship=False, noimg=True), (Wd, Ht))
    from PIL import ImageEnhance
    sea = ImageEnhance.Brightness(sea).enhance(1.15)
    sea = ImageEnhance.Contrast(sea).enhance(1.15)
    cv = sea.convert('RGBA')
    pro.light(cv, int(Wd * 0.72), int(Ht * 0.62), int(Ht * 0.5), (120, 255, 235), 90)
    fl = pro.rim(pro.cutout(P + 'flask.jpg'), (140, 255, 240), 8, 220, 14)
    a = np.asarray(fl.getchannel('A')).astype(np.float32); hh = a.shape[0]
    yy = np.arange(hh)[:, None]; a *= np.clip((yy - hh * 0.30) / (hh * 0.25), 0, 1)
    fl.putalpha(Image.fromarray(a.astype(np.uint8)))
    if not vertical:
        pro.place(cv, fl, int(Wd * 0.80), int(Ht * 0.52), h=int(Ht * 1.0))
        g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1150, 0, 1) ** 1.2 * 225; g[..., 3] = al[None, :].astype(np.uint8)
        g[..., 0] = 4; g[..., 1] = 10; g[..., 2] = 24
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        s = 1.0; x0, ys = -30, (-30, 190, 470)
    else:
        pro.place(cv, fl, int(Wd * 0.62), int(Ht * 0.78), h=int(Ht * 0.40))
        g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Ht) / 1200, 0, 1) ** 1.2 * 225; g[..., 3] = al[:, None].astype(np.uint8)
        g[..., 0] = 4; g[..., 1] = 10; g[..., 2] = 24
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        s = 0.95; x0, ys = -20, (60, 290, 580)
    t1 = fx2.marble('夜の海が', int(175 * s), (235, 248, 255), (140, 180, 215), (30, 50, 80), (120, 190, 255), F, seed=2, light=(255, 255, 255))
    t2 = fx2.marble('真っ白に', int(250 * s), (255, 255, 252), (150, 235, 225), (40, 90, 100), (90, 255, 230), F, seed=5, light=(255, 255, 255))
    t3 = fx2.marble('何時間？', int(270 * s), (140, 210, 255), (20, 70, 190), (5, 15, 50), (40, 140, 255), F, seed=7, light=(220, 245, 255))
    cv.alpha_composite(t1, (x0, ys[0])); cv.alpha_composite(t2, (x0 - 10, ys[1])); cv.alpha_composite(t3, (x0 - 10, ys[2]))
    p = fx2.plate('400垓匹の正体', 46, F)
    if not vertical: cv.alpha_composite(p, (Wd - p.width - 60, Ht - p.height - 50))
    else: cv.alpha_composite(p, (Wd // 2 - p.width // 2, Ht - p.height - 120))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    return cv
cv = make(1920, 1080); pro.W, pro.H = 1920, 1080
pro.save(cv, '/home/claude/hik/thumb.jpg')
make(1080, 1920, True).convert('RGB').save('/home/claude/hik/cover.jpg', quality=92)
