import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/kowa')
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import pro, fx2
from example_dartmoor import cover, tone
P = '/home/claude/youtube-videos/assets/photos/higuma-vs-tora/'
F = '/home/claude/youtube-videos/assets/fonts/DelaGothicOne-Regular.ttf'   # 対決＝力強い極太ゴシック

def make(Wd=1920, Ht=1080):
    pro.W, pro.H = Wd, Ht
    bg = cover(Image.open(P + 'b2.jpg'), Wd, Ht, 0.5, 0.5, 1.1).filter(ImageFilter.GaussianBlur(10))
    cv = tone(bg, (0.75, 0.9, 1.1), (10, 18, 34), 0.45).convert('RGBA')
    pro.light(cv, int(Wd * 0.62), int(Ht * 0.55), int(Ht * 0.6), (255, 120, 60), 110)
    pro.light(cv, int(Wd * 0.92), int(Ht * 0.45), int(Ht * 0.6), (80, 170, 255), 110)
    bear = pro.rim(pro.cutout(P + 'b1.jpg'), (255, 150, 90), 9, 230, 14)
    tiger = pro.rim(pro.cutout(P + 't1.jpg'), (130, 200, 255), 9, 230, 14)
    a = np.asarray(tiger.getchannel('A')).astype(np.float32); hh, ww = a.shape
    yy = np.arange(hh)[:, None]; xx = np.arange(ww)[None, :]
    a *= np.clip(yy / (hh * 0.18), 0, 1) * np.clip((hh - yy) / (hh * 0.12), 0, 1) * np.clip((ww - xx) / (ww * 0.10), 0, 1)
    tiger.putalpha(Image.fromarray(a.astype(np.uint8)))
    pro.place(cv, tiger, int(Wd * 0.87), int(Ht * 0.58), h=int(Ht * 0.95))
    pro.place(cv, bear, int(Wd * 0.60), int(Ht * 0.62), h=int(Ht * 0.84))
    g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1050, 0, 1) ** 1.3 * 215; g[..., 3] = al[None, :].astype(np.uint8)
    cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    # 対決の色：上＝鋼（銀）、ヒグマ＝燃える炭火（こげ茶→橙）、トラ＝電気の青（2頭を寒暖で分ける）
    t1 = fx2.marble('勝つのは', 185, (235, 240, 245), (130, 140, 155), (40, 45, 55), (160, 180, 210), F, seed=2, light=(255, 255, 255))
    t2 = fx2.marble('ヒグマ？', 245, (255, 150, 60), (150, 40, 10), (50, 15, 5), (255, 90, 20), F, seed=5, light=(255, 210, 150))
    t3 = fx2.marble('トラ？', 290, (150, 225, 255), (30, 90, 220), (10, 20, 60), (40, 130, 255), F, seed=7, light=(230, 250, 255))
    cv.alpha_composite(t1, (-30, -40)); cv.alpha_composite(t2, (-40, 175)); cv.alpha_composite(t3, (-40, 470))
    p = fx2.plate('vs対決', 50, F); cv.alpha_composite(p, (620, Ht - p.height - 90))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    return cv

cv = make(); pro.save(cv, '/tmp/kowa_zatsu_demo.jpg')
