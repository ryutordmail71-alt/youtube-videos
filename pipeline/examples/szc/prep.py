"""写真から、大きさ比べ用の切り抜き（RGBA）を作る"""
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
C = 'cand/'; O = 'ph/'
def biggest(im, thr=40, keep=1):
    a = np.asarray(im.getchannel('A')); lab, n = ndimage.label(a > thr)
    if n == 0: return im
    sz = ndimage.sum(np.ones_like(a), lab, range(1, n + 1)); ids = np.argsort(sz)[::-1][:keep] + 1
    m = np.isin(lab, ids); m = ndimage.binary_dilation(m, iterations=2)
    out = np.asarray(im).copy(); out[..., 3] = (out[..., 3] * m).astype(np.uint8)
    o = Image.fromarray(out); return o.crop(o.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
def disk(path, thr=30, pad=0):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.float32).mean(2)
    ys, xs = np.where(a > thr); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = max(x1 - x0, y1 - y0) / 2 - pad
    im = im.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))); n = im.width
    yy, xx = np.mgrid[0:n, 0:n]; d = np.sqrt((xx - n / 2 + 0.5) ** 2 + (yy - n / 2 + 0.5) ** 2) / (n / 2)
    al = np.clip((1 - d) * n / 3, 0, 1) * 255; out = np.dstack([np.asarray(im), al.astype(np.uint8)])
    return Image.fromarray(out, 'RGBA')
def lumalpha(path, k=1.6, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    a = np.asarray(im).astype(np.float32); l = a.max(2)
    al = np.clip((l - 8) / 90 * k, 0, 1)
    n = im.width; yy, xx = np.mgrid[0:im.height, 0:im.width]
    e = np.clip(np.minimum(np.minimum(xx, im.width - 1 - xx), np.minimum(yy, im.height - 1 - yy)) / (0.08 * n), 0, 1)
    return Image.fromarray(np.dstack([a.astype(np.uint8), (al * e * 255).astype(np.uint8)]), 'RGBA')
if __name__ == '__main__':
    biggest(pro.cutout(C + 'ant2.jpg')).save(O + 'ant.png')
    biggest(pro.cutout(C + 'cat.jpg')).save(O + 'cat.png')
    biggest(pro.cutout(C + 'tt2.jpg')).save(O + 'tt.png')
    s = Image.open(C + 'sky.jpg').convert('RGB'); s.crop((0, 0, s.width, int(s.height * 0.87))).save(C + 'sky_crop.jpg', quality=95)
    biggest(pro.cutout(C + 'sky_crop.jpg')).save(O + 'sky.png')
    w = Image.open(C + 'whale.jpg').convert('RGB'); a = np.asarray(w).astype(np.float32); al = np.clip((245 - a.min(2)) / 40, 0, 1) * 255
    wi = Image.fromarray(np.dstack([a.astype(np.uint8), al.astype(np.uint8)]), 'RGBA'); biggest(wi, 60).save(O + 'whale.png')
    disk(C + 'moon.jpg').save(O + 'moon.png')
    disk(C + 'earth2.png', 25, 2).save(O + 'earth.png')
    disk(C + 'jup2.jpg', 25, 1).save(O + 'jup.png')
    sn = disk(C + 'sun.jpg', 25, 2); a = np.asarray(sn).astype(np.float32); l = a[..., :3].max(2) / 255
    l = np.clip(l * 1.5, 0, 1); rgb = np.dstack([255 * np.clip(0.55 + l * 0.6, 0, 1), 255 * np.clip(0.18 + l * 0.75, 0, 1), 255 * np.clip(0.02 + l * 0.5, 0, 1)])
    Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), 'RGBA').save(O + 'sun.png')
    lumalpha(C + 'mw.jpg', 1.4).save(O + 'mw.png')
    lumalpha(C + 'm31.jpg', 1.6).save(O + 'm31.png')
    h = Image.open(C + 'hudf.jpg').convert('RGB'); h.save(O + 'hudf.jpg', quality=92)
    for f in ['japan.jpg', 'fuji.jpg', 'ev.jpg', 'fuji2.jpg', 'ev2.jpg']: Image.open(C + f).convert('RGB').save(O + f, quality=92)
    print('ok')
