import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs')
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import pro
def base(Wd, Ht, ox=0.5, oy=0.6):
    im = Image.open('/home/claude/gb/thumb/hero.png').convert('RGB')
    s = max(Wd / im.width, Ht / im.height) * 1.0
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - Wd) * ox); y = int((im.height - Ht) * oy)
    im = im.crop((x, y, x + Wd, y + Ht))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    return im.convert('RGBA')
def make():
    Wd, Ht = 1920, 1080; pro.W, pro.H = Wd, Ht
    cv = base(Wd, Ht, 0.5, 0.7)
    pro.light(cv, 1500, 700, 520, (40, 200, 150), 70)
    g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Wd) / 1250, 0, 1) ** 1.2 * 225; g[..., 3] = a[None, :].astype(np.uint8)
    cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.spaced(cv, 88, 250, '100万円を', 150)
    pro.spaced(cv, 88, 430, '賭け続けたら…', 120)
    pro.deep_red(cv, (60, 870), '400円', 420)
    pro.sub_note(cv, 92, 990, '宝くじ1万回の平均（目安）', 58)
    cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
    pro.save(cv, '/home/claude/gb/thumb/thumb2.jpg')
def cover():
    Wd, Ht = 1080, 1920; pro.W, pro.H = Wd, Ht
    cv = base(Wd, Ht, 0.82, 0.5)
    g = np.zeros((Ht, Wd, 4), np.uint8); a = np.clip(1 - np.arange(Ht) / 1100, 0, 1) ** 1.1 * 225; g[..., 3] = a[:, None].astype(np.uint8)
    cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.spaced(cv, 80, 300, '100万円を', 150)
    pro.spaced(cv, 80, 470, '賭け続けたら…', 120)
    pro.deep_red(cv, (50, 860), '400円', 380)
    pro.sub_note(cv, 84, 980, '宝くじ1万回の平均（目安）', 52)
    cv = pro.vignette(cv, 0.45); cv = pro.grain(cv, 3)
    cv.convert('RGB').save('/home/claude/gb/thumb/cover2.jpg', quality=92)
make(); cover()
