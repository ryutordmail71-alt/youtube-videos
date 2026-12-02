"""サムネ（プロ型）：光の差す海面から暗い深海へ、頭から潜っていく人。深い所にマッコウクジラ。「人間は どこまで 潜れる？」"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/dsh/ph/'
def sea(w, h):
    y = np.linspace(0, 1, h)[:, None]
    top = np.array((60, 170, 225), np.float32); mid = np.array((10, 50, 110), np.float32); bot = np.array((1, 4, 14), np.float32)
    c = np.where(y < 0.45, top + (mid - top) * (y / 0.45), mid + (bot - mid) * np.clip((y - 0.45) / 0.55, 0, 1) ** 0.8)
    a = np.broadcast_to(c[:, :, None].transpose(0, 2, 1) if False else c[:, None, :], (h, w, 3)) if c.ndim == 2 else None
    arr = np.repeat(c[:, None, :] if c.ndim == 2 else c, w, axis=1)
    im = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    ray = Image.new('L', (w, h), 0); d = ImageDraw.Draw(ray)
    for i, (x, ww) in enumerate(((0.45, 70), (0.6, 110), (0.75, 60), (0.88, 90), (0.33, 50))):
        X = x * w; d.polygon([(X - ww, 0), (X + ww, 0), (X + ww * 2.5 - w * 0.12, h * 0.85), (X - ww * 1.5 - w * 0.12, h * 0.85)], fill=60)
    im.paste((220, 245, 255, 255), (0, 0), ray.filter(ImageFilter.GaussianBlur(30)))
    rng = np.random.default_rng(4); dd = ImageDraw.Draw(im)
    for _ in range(int(w * h / 3000)):
        x, yy = rng.uniform(0, w), rng.uniform(0, h); s = rng.uniform(1, 3); dd.ellipse((x - s, yy - s, x + s, yy + s), fill=(210, 230, 250, int(60 + 90 * rng.random())))
    return im
def blue(s, k=0.6):
    a = np.asarray(s).astype(np.float32); g = a[..., :3].mean(2, keepdims=True); t = np.array((70, 120, 170), np.float32)
    a[..., :3] = np.clip((a[..., :3] * (1 - k) + (g / 128 * t) * k) * 1.15, 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')
def topcut(s, f0, f1):
    a = np.asarray(s.getchannel('A')).astype(np.float32); h = a.shape[0]; y = np.arange(h) / h; f = np.clip((y - f0) / (f1 - f0), 0, 1)[:, None]; s.putalpha(Image.fromarray((a * f).astype(np.uint8))); return s
def diver(): 
    dv = pro.cutout(P + 'fd3.jpg').rotate(180, expand=True); dv = pro.grade(blue(dv, 0.25), 1.15, 0.9, 1.2); return pro.rim(dv, (190, 235, 255), 10, 255, 14)
def whale():
    wh = pro.cutout(P + 'sw4.jpg'); wh = topcut(wh, 0.31, 0.37); wh = blue(wh, 0.75); wh = pro.grade(wh, 1.15, 0.9, 0.75); return pro.rim(wh, (90, 160, 255), 10, 200, 14)
if __name__ == '__main__':
    cv = sea(1920, 1080)
    pro.light(cv, 1250, 80, 520, (200, 240, 255), 120)
    wh = whale(); pro.place(cv, wh, 1420, 900, w=900)
    dv = diver(); pro.place(cv, dv, 1250, 420, h=760, rot=-12)
    # 右端の深さの目盛り（0m → 10,900m）
    d = ImageDraw.Draw(cv); d.line((1860, 40, 1860, 1040), fill=(230, 240, 255, 200), width=5)
    for k in range(11): y = 40 + k * 100; d.line((1835, y, 1860, y), fill=(230, 240, 255, 200), width=4)
    pro.title(cv, (1825, 70), '0m', 50, anchor='rm', fill=(255, 255, 255), stroke=3)
    pro.title(cv, (1825, 1010), '10,900m', 60, anchor='rm', fill=(255, 80, 70), stroke=4)
    g = np.zeros((1080, 1920, 4), np.uint8); al = np.clip(1 - np.arange(1920) / 1100, 0, 1) ** 1.2 * 200; g[..., 3] = al[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.title(cv, (70, 300), '人間は', 190, anchor='ls', fill=(255, 255, 255), stroke=5)
    pro.title(cv, (70, 540), 'どこまで', 190, anchor='ls', fill=(255, 255, 255), stroke=5)
    pro.title(cv, (50, 850), '潜れる？', 280, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    pro.save(cv, '/home/claude/dsh/dsh_thumb.jpg')
    # 縦カバー
    V = sea(1080, 1920); pro.W, pro.H = 1080, 1920
    pro.light(V, 640, 100, 500, (200, 240, 255), 120)
    pro.place(V, wh, 600, 1560, w=950); pro.place(V, dv, 560, 1000, h=720, rot=-10)
    pro.title(V, (540, 230), '人間は どこまで', 120, anchor='mm', fill=(255, 255, 255), stroke=5)
    pro.title(V, (540, 440), '潜れる？', 230, anchor='mm', grad=((255, 90, 70), (210, 10, 10)), stroke=9, stroke_fill=(255, 255, 255))
    pro.title(V, (540, 1820), '海の底まで 10,900m', 80, anchor='mm', fill=(200, 230, 255), stroke=4)
    V = pro.vignette(V, 0.4); V.convert('RGB').save('/home/claude/dsh/dsh_cover.jpg', quality=92)
    print('ok')
