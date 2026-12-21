import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/kowa')
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import pro, fx2
F = '/home/claude/youtube-videos/assets/fonts/DelaGothicOne-Regular.ttf'
Wd, Ht = 1920, 1080
SIL = ((245, 248, 250), (140, 155, 160), (40, 50, 55), (170, 230, 210), (255, 255, 255))
GRN = ((110, 235, 170), (10, 110, 70), (5, 35, 20), (20, 200, 120), (210, 255, 230))
RED = ((235, 45, 60), (110, 0, 25), (40, 0, 8), (230, 30, 50), (255, 160, 160))
def base():
    pro.W, pro.H = Wd, Ht
    y = np.linspace(0, 1, Ht)[:, None]; x = np.linspace(0, 1, Wd)[None, :]
    arr = np.zeros((Ht, Wd, 3))
    for c, (a, b) in enumerate(zip((6, 22, 18), (2, 8, 10))): arr[..., c] = a * (1 - y) + b * y + 0 * x
    cv = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    pro.light(cv, int(Wd * 0.72), int(Ht * 0.45), int(Ht * 0.7), (40, 200, 130), 120)
    pro.light(cv, int(Wd * 0.95), int(Ht * 0.85), int(Ht * 0.5), (220, 40, 60), 90)
    hero = Image.open('/home/claude/jb/hero/hero.jpg').convert('RGB').crop((100, 0, 1000, 760))
    hero = hero.resize((int(hero.width * 1.25), int(hero.height * 1.25)))
    hh, ww = hero.height, hero.width
    yy, xx = np.mgrid[0:hh, 0:ww]
    m = np.clip(1.6 - np.sqrt(((xx - ww / 2) / (ww * 0.5)) ** 2 + ((yy - hh * 0.5) / (hh * 0.55)) ** 2) * 1.6, 0, 1) ** 1.2
    hero = Image.blend(hero, Image.new('RGB', hero.size, (10, 60, 45)), 0.18)
    hl = hero.convert('RGBA'); hl.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    cv.alpha_composite(hl, (Wd - hl.width + 60, (Ht - hl.height) // 2))
    g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1100, 0, 1) ** 1.3 * 220; g[..., 3] = al[None, :].astype(np.uint8)
    cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    return cv
def make(lines, plate, out):
    cv = base(); y = -40
    for (txt, sz, st), dy in lines:
        t = fx2.marble(txt, sz, st[0], st[1], st[2], st[3], F, seed=len(txt) + sz, light=st[4])
        cv.alpha_composite(t, (-40, y)); y += dy
    p = fx2.plate(plate, 52, F); cv.alpha_composite(p, (1920 - p.width - 70, Ht - p.height - 60))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    pro.save(cv, out)
make([(('全部買っても', 150, SIL), 200), (('年末ジャンボ', 205, GRN), 260), (('半分消える', 250, RED), 0)], '60億円で検証', '/home/claude/jb/th/thumbA.jpg')
make([(('1等当てても', 150, SIL), 200), (('30億円', 270, GRN), 320), (('赤字', 300, RED), 0)], '年末ジャンボ全部', '/home/claude/jb/th/thumbB.jpg')
make([(('年末ジャンボ', 160, SIL), 210), (('300円が', 220, GRN), 280), (('最強？', 260, RED), 0)], '30億円の中身', '/home/claude/jb/th/thumbC.jpg')
