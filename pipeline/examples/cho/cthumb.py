"""サムネ（プロ型）：本物のエベレストの写真（夜明け前の青）。その後ろから、山頂より高く星空まで突きぬける1万円札の束（無地・帯つき。お札のデザインはまねしない）。
文字「1兆円を 積むと どこまで？」"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
P = '/home/claude/cho/ph/'
def bg(W, H, pw, px, py):
    """上は星空のグラデーション。写真（エベレスト）を幅 pw で (px,py) に置き、上の辺を空へなじませる"""
    y = np.linspace(0, 1, H)[:, None]; top = np.array((3, 6, 22), np.float32); bot = np.array((14, 32, 70), np.float32)
    c = top + (bot - top) * y; cv = Image.fromarray(np.repeat(c[:, None, :], W, axis=1).astype(np.uint8)).convert('RGBA')
    rng = np.random.default_rng(2); d = ImageDraw.Draw(cv)
    for _ in range(int(W * H / 3000)):
        x, yy = rng.uniform(0, W), rng.uniform(0, H * 0.7); s_ = rng.uniform(0.8, 2.2); d.ellipse((x - s_, yy - s_, x + s_, yy + s_), fill=(255, 255, 255, int(70 + 160 * rng.random())))
    im = Image.open(P + 'ev.jpg').convert('RGB'); s_ = pw / im.width; im = im.resize((pw, int(im.height * s_)), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    a = np.zeros((im.height, im.width), np.float32); yy = np.arange(im.height)[:, None] / im.height; xx = np.arange(im.width)[None, :] / im.width
    a = np.clip(yy / 0.28, 0, 1) * np.clip(xx / 0.12, 0, 1) * np.clip((1 - xx) / 0.12, 0, 1)
    ph = im.convert('RGBA'); ph.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    cv.alpha_composite(ph, (int(px), int(py))); return cv
def stack(wb, wt, h, top_h=70):
    """下が広く上がせまい（見上げた形）札束。上面が見える"""
    pad = 40; L = Image.new('RGBA', (wb + 2 * pad, h + top_h + pad), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx = pad + wb / 2; y0 = top_h; y1 = top_h + h
    def X(y, side): w = wt + (wb - wt) * (y - y0) / h; return cx + side * w / 2
    front = [(X(y0, -1), y0), (X(y0, 1), y0), (X(y1, 1), y1), (X(y1, -1), y1)]
    d.polygon(front, fill=(210, 180, 128, 255))
    arr = np.asarray(L).astype(np.float32); xs = np.arange(L.width)
    sh = 0.72 + 0.4 * np.clip(1 - np.abs(xs - (cx - wb * 0.12)) / (wb * 0.55), 0, 1)
    arr[..., :3] *= sh[None, :, None]; L = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(L)
    k = 0; y = y0 + 6
    while y < y1:
        d.line((X(y, -1), y, X(y, 1), y), fill=(115, 88, 55, 255), width=2); k += 1; y += 9 + 10 * (y - y0) / h
    for side in (-1, 1): pass
    d.polygon([(cx - 22 - 6 * (0), y0), (cx + 22, y0), (cx + 22 + 10, y1), (cx - 22 - 10, y1)], fill=(248, 247, 238, 255))   # 帯
    tp = [(X(y0, -1), y0), (X(y0, 1), y0), (X(y0, 1) - wt * 0.12, y0 - top_h * 0.9), (X(y0, -1) + wt * 0.12, y0 - top_h * 0.9)]
    d.polygon(tp, fill=(236, 214, 170, 255), outline=(150, 120, 80, 255))
    d.ellipse((cx - wt * 0.12, y0 - top_h * 0.62, cx + wt * 0.12, y0 - top_h * 0.28), outline=(205, 180, 135, 255), width=3)
    return L
def clouds(cv, y, n, seed, a=200, W=1920):
    rng = np.random.default_rng(seed); g = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for _ in range(n):
        x = rng.uniform(-100, W); r = rng.uniform(50, 130); d.ellipse((x - r * 2, y - r * 0.5 + rng.uniform(-25, 25), x + r * 2, y + r * 0.5), fill=(225, 232, 248, int(a * rng.uniform(0.4, 1))))
    cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(24)))
def plane(cv, x, y, s):
    g = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g); c = (245, 245, 250, 255)
    d.polygon([(x - s, y), (x + s, y - s * 0.08), (x + s * 1.1, y), (x + s, y + s * 0.08)], fill=c)
    d.polygon([(x + s * 0.05, y), (x - s * 0.3, y - s * 0.55), (x - s * 0.15, y - s * 0.55), (x + s * 0.35, y)], fill=c)
    d.polygon([(x + s * 0.05, y), (x - s * 0.3, y + s * 0.55), (x - s * 0.15, y + s * 0.55), (x + s * 0.35, y)], fill=c)
    d.polygon([(x - s * 0.9, y), (x - s * 1.05, y - s * 0.3), (x - s * 0.95, y - s * 0.3), (x - s * 0.75, y)], fill=c)
    d.line((x - s * 1.1, y, x - s * 6, y + s * 0.4), fill=(255, 255, 255, 120), width=4)
    cv.alpha_composite(g)
def build(W, H, bgp, sx, wb, wt, top_y, base_y, cl_y, pl):
    pro.W, pro.H = W, H
    cv = bg(W, H, *bgp)
    pro.light(cv, sx, top_y + 40, int(W * 0.16), (255, 205, 140), 55)
    st = stack(wb, wt, base_y - top_y); st = pro.rim(st, (255, 200, 130), 10, 200, 14)
    ox = int(sx - st.width / 2); oy = int(top_y - 70 - 40 - 30)
    pro._paste_clip(cv, st, ox, oy)
    clouds(cv, cl_y, 16, 5, 190, W)
    plane(cv, pl[0], pl[1], pl[2])
    return cv
if __name__ == '__main__':
    cv = build(1920, 1080, (1500, 520, 300), 1690, 300, 210, 90, 1150, 1000, (1250, 230, 46))
    g = np.zeros((1080, 1920, 4), np.uint8); al = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.3 * 200; g[..., 3] = al[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.title(cv, (60, 300), '1兆円を', 230, anchor='ls', fill=(255, 255, 255), stroke=5)
    pro.title(cv, (60, 560), '積むと', 230, anchor='ls', fill=(255, 255, 255), stroke=5)
    pro.title(cv, (40, 860), 'どこまで？', 250, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
    cv = pro.vignette(cv, 0.35); cv = pro.grain(cv, 3)
    pro.save(cv, '/home/claude/cho/cho_thumb.jpg')
    V = build(1080, 1920, (1400, -380, 900), 850, 260, 180, 620, 1950, 1820, (420, 760, 40))
    pro.title(V, (540, 230), '1兆円を 積むと', 120, anchor='mm', fill=(255, 255, 255), stroke=5)
    pro.title(V, (540, 440), 'どこまで？', 200, anchor='mm', grad=((255, 90, 70), (210, 10, 10)), stroke=9, stroke_fill=(255, 255, 255))
    V = pro.vignette(V, 0.35); V.convert('RGB').save('/home/claude/cho/cho_cover.jpg', quality=92)
    print('ok')
