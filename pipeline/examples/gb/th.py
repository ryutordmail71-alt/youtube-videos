import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/kowa')
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import pro, fx2
F = '/home/claude/youtube-videos/assets/fonts/DelaGothicOne-Regular.ttf'
def subj(Wd, Ht):
    im = Image.open('/home/claude/gb/b3d/sframes/s_0024.jpg').convert('RGB').resize((int(Ht * 1.0), int(Ht * 1.0)))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((150, 120, im.width - 150, im.height - 120), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(90)); im = im.convert('RGBA'); im.putalpha(m); return im
def make(Wd=1920, Ht=1080, vertical=False):
    pro.W, pro.H = Wd, Ht
    a = np.zeros((Ht, Wd, 3)); y = np.linspace(0, 1, Ht)[:, None]
    a[:] = (np.array([8, 22, 20]) * (1 - y) + np.array([2, 6, 8]) * y)[:, None, :] if False else 0
    cv = Image.new('RGBA', (Wd, Ht), (6, 14, 14, 255))
    if not vertical:
        pro.light(cv, int(Wd * 0.72), int(Ht * 0.5), int(Ht * 0.7), (60, 200, 140), 120)
        pro.light(cv, int(Wd * 0.95), int(Ht * 0.2), int(Ht * 0.5), (200, 40, 60), 90)
        s = subj(Wd, Ht); cv.alpha_composite(s, (Wd - s.width + 60, 0))
        g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1150, 0, 1) ** 1.3 * 220; g[..., 3] = al[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
        t1 = fx2.marble('100万円で', 170, (240, 244, 248), (140, 150, 160), (40, 45, 55), (170, 190, 210), F, seed=2, light=(255, 255, 255))
        t2 = fx2.marble('1000回賭けたら', 130, (120, 235, 170), (10, 110, 70), (5, 40, 25), (40, 220, 140), F, seed=5, light=(220, 255, 235))
        t3 = fx2.marble('いくら残る？', 205, (255, 255, 255), (170, 205, 200), (40, 60, 60), (215, 25, 45), F, seed=7, light=(255, 255, 255))
        cv.alpha_composite(t1, (-30, -30)); cv.alpha_composite(t2, (-30, 250)); cv.alpha_composite(t3, (-40, 470))
        p = fx2.plate('競馬・ボート・パチンコ・宝くじ・FX', 40, F); cv.alpha_composite(p, (60, Ht - p.height - 60))
    else:
        pro.light(cv, int(Wd * 0.5), int(Ht * 0.68), int(Ht * 0.4), (60, 200, 140), 120)
        s = subj(Wd, Wd).resize((Wd + 200, Wd + 200)); cv.alpha_composite(s, (-100, int(Ht * 0.42)))
        t1 = fx2.marble('100万円で', 170, (240, 244, 248), (140, 150, 160), (40, 45, 55), (170, 190, 210), F, seed=2, light=(255, 255, 255))
        t2 = fx2.marble('1000回賭けたら', 120, (120, 235, 170), (10, 110, 70), (5, 40, 25), (40, 220, 140), F, seed=5, light=(220, 255, 235))
        t3 = fx2.marble('いくら残る？', 165, (255, 255, 255), (170, 205, 200), (40, 60, 60), (215, 25, 45), F, seed=7, light=(255, 255, 255))
        for t, yy in ((t1, 120), (t2, 380), (t3, 590)): cv.alpha_composite(t, ((Wd - t.width) // 2, yy))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    return cv
cv = make(); pro.save(cv, '/home/claude/gb/thumb/thumb.jpg')
cv2 = make(1080, 1920, True); cv2.convert('RGB').save('/home/claude/gb/thumb/cover.jpg', quality=92)
