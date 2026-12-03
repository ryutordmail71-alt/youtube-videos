import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
import tmap as M
def build(W, H, cam, train_xy, train_w, walker_s, text_fn):
    pro.W, pro.H = W, H
    im = M.render(cam, W, H).convert('RGB')
    from PIL import ImageEnhance
    im = ImageEnhance.Brightness(im).enhance(0.75).convert('RGBA')
    # 道：光る赤い線（東京→大阪）
    pts = [cam.scr(lo, la, W, H) for _, lo, la, _ in M.ST]
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.line(pts, fill=(255, 60, 50, 255), width=34, joint='curve')
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im); d.line(pts, fill=(255, 90, 75, 255), width=14, joint='curve')
    for nm, (lo, la) in (('東京', (139.767, 35.681)), ('大阪', (135.496, 34.702))):
        x, y = cam.scr(lo, la, W, H); d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(255, 255, 255, 255), outline=(20, 20, 30, 255), width=6)
    x, y = cam.scr(*M.pos(300 if W > H else 330), W, H); M.walker(ImageDraw.Draw(im, "RGBA"), x, y, walker_s, 0.224, True)
    sh = Image.open('/home/claude/tko/ph/shin.jpg').convert('RGB'); y0 = int(853 * 0.45)
    band = sh.crop((210, y0 + 46, 1280, y0 + 124)); band = pro.grade(band.convert('RGBA'), 1.12, 1.05, 1.08)
    m = Image.new('L', band.size, 0); dm = ImageDraw.Draw(m); o = 210; yy = 46
    dm.polygon([(218 - o, 103 - yy), (240 - o, 90 - yy), (300 - o, 68 - yy), (335 - o, 57 - yy), (400 - o, 51 - yy), (1280 - o, 51 - yy), (1280 - o, 121 - yy), (300 - o, 121 - yy), (232 - o, 113 - yy)], fill=255)
    a = np.asarray(m).astype(np.float32); fx = np.clip((band.width - np.arange(band.width)) / (band.width * 0.18), 0, 1); a *= fx[None, :]
    band.putalpha(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))); tr = band
    tr = pro.rim(tr, (140, 210, 255), 10, 230, 14)
    pro.place(im, tr, train_xy[0], train_xy[1], w=train_w)
    text_fn(im)
    im = pro.vignette(im, 0.45); return pro.grain(im, 3)
def tH(im):
    g = np.zeros((1080, 1920, 4), np.uint8); al = np.clip(1 - np.arange(1920) / 1100, 0, 1) ** 1.2 * 170; g[..., 3] = al[None, :].astype(np.uint8); im.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.title(im, (60, 250), '東京→大阪', 190, anchor='ls', fill=(255, 255, 255), stroke=6)
    pro.title(im, (60, 480), '歩いて', 190, anchor='ls', fill=(255, 255, 255), stroke=6)
    pro.title(im, (40, 760), '何日？', 270, anchor='ls', grad=((255, 90, 70), (210, 10, 10)), stroke=10, stroke_fill=(255, 255, 255))
if __name__ == '__main__':
    cv = build(1920, 1080, M.Cam(137.2, 35.2, 0.5), (1250, 940), 1500, 105, tH)
    pro.save(cv, '/home/claude/tko/tko_thumb.jpg')
    def tV(im):
        g = np.zeros((1920, 1080, 4), np.uint8); al = np.clip(1 - np.arange(1920) / 1000, 0, 1) ** 1.2 * 200; g[..., 3] = al[:, None].astype(np.uint8); im.alpha_composite(Image.fromarray(g, 'RGBA'))
        pro.title(im, (540, 200), '東京→大阪', 150, anchor='mm', fill=(255, 255, 255), stroke=6)
        pro.title(im, (540, 380), '歩いて', 150, anchor='mm', fill=(255, 255, 255), stroke=6)
        pro.title(im, (540, 610), '何日？', 240, anchor='mm', grad=((255, 90, 70), (210, 10, 10)), stroke=9, stroke_fill=(255, 255, 255))
        pro.title(im, (540, 390), '歩いて', 150, anchor='rm', fill=(255, 255, 255), stroke=6) if False else None
    V = build(1080, 1920, M.Cam(137.3, 35.0, 0.62), (560, 1650), 1150, 90, tV)
    V.convert('RGB').save('/home/claude/tko/tko_cover.jpg', quality=92)
    Image.open('/home/claude/tko/tko_thumb.jpg').resize((320, 180)).save('/home/claude/tko/tko_thumb_small.png')
    print('ok')
