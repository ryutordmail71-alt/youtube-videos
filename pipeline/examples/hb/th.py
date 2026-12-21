import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/kowa')
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import pro, fx2
F = '/home/claude/youtube-videos/assets/fonts/DelaGothicOne-Regular.ttf'
Wd, Ht = 1920, 1080
# 空気＝氷の水色、主役＝白銀、決め＝深紅
SIL = ((245, 248, 250), (140, 155, 170), (40, 50, 60), (150, 210, 255), (255, 255, 255))
AIR = ((200, 240, 255), (40, 140, 210), (5, 30, 60), (60, 170, 255), (230, 250, 255))
RED = ((235, 45, 60), (110, 0, 25), (40, 0, 8), (230, 30, 50), (255, 160, 160))
PH = '/home/claude/youtube-videos/assets/photos/uma-kokyu/'
def base(photo='p3.jpg', flip=False, px=0.74, ph=1.0):
    pro.W, pro.H = Wd, Ht
    cv = pro.background(PH + photo, blur=22, dark=0.35, tint=(8, 20, 45), tint_a=0.55)
    pro.light(cv, int(Wd * 0.70), int(Ht * 0.40), int(Ht * 0.7), (40, 150, 255), 130)
    pro.light(cv, int(Wd * 0.98), int(Ht * 0.90), int(Ht * 0.5), (220, 40, 60), 90)
    sub = pro.cutout(PH + photo)
    if flip: sub = sub.transpose(Image.FLIP_LEFT_RIGHT)
    sub = pro.rim(sub, (120, 200, 255), width=10)
    pro.place(cv, sub, int(Wd * px), int(Ht * 0.54), h=int(Ht * ph))
    # 鼻先の息
    d = ImageDraw.Draw(cv, 'RGBA')
    return cv
def make(lines, plate, out, photo='p3.jpg', flip=False, nose=None, px=0.74, ph=1.0):
    cv = base(photo, flip, px, ph)
    if nose:
        lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x, y = nose
        for j, r in enumerate((60, 110, 170)):
            d.ellipse((x - r * 1.3 - j * 60, y - r * 0.8, x + r * 1.3 - j * 60, y + r * 0.8), outline=(220, 240, 255, 200 - j * 50), width=12 - j * 3)
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1100, 0, 1) ** 1.3 * 200; g[..., 3] = al[None, :].astype(np.uint8)
    cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    y = -40
    for (txt, sz, st), dy in lines:
        t = fx2.marble(txt, sz, st[0], st[1], st[2], st[3], F, seed=len(txt) + sz, light=st[4])
        cv.alpha_composite(t, (-40, y)); y += dy
    p = fx2.plate(plate, 52, F); cv.alpha_composite(p, (1920 - p.width - 70, Ht - p.height - 60))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    pro.save(cv, out)
make([(('全力の馬', 160, SIL), 210), (('鼻だけで', 220, AIR), 270), (('1800L', 270, RED), 0)], '1分で吸う空気', '/home/claude/hb/th/thumbA.jpg', nose=(1085, 330))
make([(('馬は', 170, SIL), 220), (('口で息が', 230, AIR), 280), (('できない', 250, RED), 0)], '1分1800L', '/home/claude/hb/th/thumbB.jpg', nose=(1085, 330))
make([(('1分で', 170, SIL), 220), (('お風呂', 230, AIR), 280), (('9杯分', 270, RED), 0)], '全力の馬の呼吸', '/home/claude/hb/th/thumbC.jpg', photo='p4.jpg', nose=(1150, 470), px=0.80, ph=0.82)
