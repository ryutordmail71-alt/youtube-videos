import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/th2')
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import fx, pro
P = '/home/claude/youtube-videos/assets/photos/dartmoor-te/'
HAND = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/th2/gh1.jpg'
W, H = 1920, 1080

def cover(im, w, h, cx=0.5, cy=0.5, z=1.0):
    s = max(w / im.width, h / im.height) * z
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def tone(im, mul, add, sat=0.25):
    a = np.asarray(im.convert('RGB')).astype(np.float32); lum = a.mean(axis=2, keepdims=True)
    a = a * sat + lum * (1 - sat)
    a = a * np.array(mul) + np.array(add)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def radial(w, h, cx, cy, rx, ry, p=2.0):
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    return Image.fromarray((np.clip(1 - d, 0, 1) ** (1 / p) * 255).astype(np.uint8))

def make(Wd, Ht, vertical=False):
    pro.W, pro.H = Wd, Ht
    # 背景：夜の B3212（青く沈める）＋霧
    bg = cover(Image.open(P + 'road.jpg'), Wd, Ht, 0.5, 0.4, 1.05).filter(ImageFilter.GaussianBlur(3))
    cv = tone(bg, (0.42, 0.55, 0.95), (2, 6, 22), 0.3).convert('RGBA')
    # 車内（ハンドル）を右側に大きく、ふちを溶かす
    car = Image.open(P + 'car3.jpg').convert('RGB')
    cw, ch = (int(Wd * 0.72), int(Ht * 0.95)) if not vertical else (Wd, int(Ht * 0.55))
    car = cover(car, cw, ch, 0.42, 0.35, 1.25)
    car = ImageEnhance.Contrast(tone(car, (0.75, 0.85, 1.25), (0, 4, 18), 0.55)).enhance(1.35)
    cx0, cy0 = (Wd - cw + int(Wd * 0.05), (Ht - ch) // 2) if not vertical else (0, int(Ht * 0.36))
    m = radial(cw, ch, cw * 0.5, ch * 0.48, cw * 0.55, ch * 0.58, 1.6)
    cr = car.convert('RGBA'); cr.putalpha(m); cv.alpha_composite(cr, (cx0, cy0))
    # 赤い光（右上から）
    pro.light(cv, int(Wd * 0.86), int(Ht * 0.12), int(Ht * 0.55), (255, 40, 30), 120)
    pro.light(cv, int(Wd * 0.55), int(Ht * 0.55), int(Ht * 0.45), (80, 120, 255), 70)
    # 毛むくじゃらの手（ゴリラの手の写真を切り抜き・加工したイメージ）
    hand = pro.cutout(HAND)
    a = np.asarray(hand).astype(np.float32)
    lum = a[..., :3].mean(axis=2, keepdims=True)
    a[..., :3] = np.clip((lum - 30) * 1.35 + 30, 0, 255) * np.array([0.62, 0.58, 0.72])
    hand = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    hand = pro.rim(hand, (255, 70, 50), 8, 240, 14)
    # 写真の切れ目（右と下）をぼかして消す
    al = np.asarray(hand.getchannel('A')).astype(np.float32)
    hh, ww = al.shape; xs = np.arange(ww)[None, :]; ys = np.arange(hh)[:, None]
    al *= np.clip((ww - xs) / (ww * 0.18), 0, 1) * np.clip((hh - ys) / (hh * 0.25), 0, 1)
    hand.putalpha(Image.fromarray(al.astype(np.uint8)))
    if not vertical:
        hs = int(Wd * 0.62)   # 右から伸びる大きな手（指先がハンドルの右へ）
        pro.place(cv, hand, int(Wd * 0.93), int(Ht * 0.47), w=hs, rot=8)
        h2 = hand.rotate(-90, expand=True)   # 上から下りてくる手
        pro.place(cv, h2, int(Wd * 0.58), int(Ht * 0.12), h=int(Ht * 0.62), flip=True)
    else:
        pro.place(cv, hand, int(Wd * 0.80), int(Ht * 0.64), w=int(Wd * 0.95), rot=8)
        h2 = hand.rotate(-90, expand=True)
        pro.place(cv, h2, int(Wd * 0.32), int(Ht * 0.44), h=int(Ht * 0.30), flip=True)
    # 左を暗く
    if not vertical:
        g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Wd) / 1100, 0, 1) ** 1.3 * 220; g[..., 3] = al[None, :].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    else:
        g = np.zeros((Ht, Wd, 4), np.uint8); al = np.clip(1 - np.arange(Ht) / 900, 0, 1) ** 1.2 * 220; g[..., 3] = al[:, None].astype(np.uint8)
        cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    BL = [(0, (140, 215, 255)), (0.5, (90, 115, 255)), (1, (175, 70, 235))]
    RD = [(0, (255, 140, 70)), (0.42, (235, 35, 30)), (1, (130, 0, 20))]
    if not vertical:
        t1 = fx.fancy('夜道で', 150, BL, (60, 110, 255), seed=2)
        t2 = fx.fancy('ハンドルをつかむ', 150, BL, (60, 110, 255), seed=3)
        t3 = fx.fancy('見えない手', 300, RD, (255, 60, 20), seed=5)
        cv.alpha_composite(t1, (30, 10)); cv.alpha_composite(t2, (30, 190))
        cv.alpha_composite(t3, (0, Ht - t3.height + 10 - 110))
        p = fx.plate('イギリス・100年のうわさ', 58); cv.alpha_composite(p, (70, Ht - p.height - 40))
    else:
        t1 = fx.fancy('夜道で', 140, BL, (60, 110, 255), seed=2)
        t2 = fx.fancy('ハンドルを', 150, BL, (60, 110, 255), seed=3)
        t2b = fx.fancy('つかむ', 150, BL, (60, 110, 255), seed=4)
        t3 = fx.fancy('見えない手', 210, RD, (255, 60, 20), seed=5)
        cv.alpha_composite(t1, (40, 60)); cv.alpha_composite(t2, (40, 230)); cv.alpha_composite(t2b, (40, 410))
        cv.alpha_composite(t3, ((Wd - t3.width) // 2, Ht - t3.height - 200))
        p = fx.plate('イギリス・100年のうわさ', 54); cv.alpha_composite(p, ((Wd - p.width) // 2, Ht - p.height - 90))
    cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
    return cv

if __name__ == '__main__':
    cv = make(W, H)
    pro.W, pro.H = W, H
    out = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/th2/thumb.jpg'
    pro.save(cv, out)
    if len(sys.argv) > 3:
        make(1080, 1920, True).convert('RGB').save(sys.argv[3], quality=92)
