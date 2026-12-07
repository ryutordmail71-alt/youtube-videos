import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter, ImageEnhance
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
sys.path.insert(0, '/home/claude/sat'); import ringsky
if not VERT:
    bg = ringsky.tokyo_night(W, H, sun=(-22.5, 97.0), yh=760, ppd=19.0)
else:
    bg = ringsky.tokyo_night(1920 * 2, 2160 // 1 if False else 1920, sun=(-22.5, 97.0), yh=1350, ppd=34.0)
    bg = bg.crop((1920 - 540, 0, 1920 + 540, 1920)) if bg.width >= 3840 else bg
cv = ImageEnhance.Contrast(bg).enhance(1.1).convert('RGBA')
_im = Image.open('/home/claude/sat/ph/PIA06193.jpg').convert('RGB'); _a = np.asarray(_im.convert('L')).astype(np.float32)
_al = Image.fromarray(np.clip((_a - 10) * 8, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)); sat = _im.convert('RGBA'); sat.putalpha(_al); sat = sat.crop(_al.point(lambda v: 255 if v > 40 else 0).getbbox()); sat = pro.grade(sat, 1.15, 1.2, 1.1); sat = pro.rim(sat, (255, 200, 150), 8, 160, 14)
sw = 620 if not VERT else 560; sat = sat.resize((sw, int(sat.height * sw / sat.width)), Image.LANCZOS)
if not VERT:
    pro.light(cv, 1560, 230, 330, (255, 170, 90), 70)
    cv.alpha_composite(sat, (1560 - sw // 2, 230 - sat.height // 2))
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.62), 0, 1) ** 1.2 * 200)[None, :].astype(np.uint8)
    g2 = np.zeros((H, W, 4), np.uint8); g2[..., 3] = np.minimum(g[..., 3], (np.clip(1 - np.arange(H) / (H * 0.6), 0, 1) * 255)[:, None].astype(np.uint8))
    cv.alpha_composite(Image.fromarray(g2, 'RGBA'))
    pro.title(cv, (70, 250), '東京に土星の輪', 160, anchor='ls', fill=(255, 255, 255), stroke=7)
    f = pro.BLACK(190); x = 70
    for t, c in (('本当に', (255, 255, 255)), ('怖い', (255, 50, 40)), ('のは？', (255, 255, 255))):
        s = 190 if c != (255, 255, 255) else 150
        pro.title(cv, (x, 480), t, s, anchor='ls', fill=c, stroke=8); x += D.Draw(cv).textlength(t, font=pro.BLACK(s))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3); pro.save(cv, '/home/claude/sat/sat_thumb.jpg')
else:
    pro.light(cv, 760, 760, 300, (255, 170, 90), 70)
    cv.alpha_composite(sat, (760 - sw // 2, 760 - sat.height // 2))
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (np.clip(1 - np.arange(H) / (H * 0.36), 0, 1) * 210)[:, None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
    pro.title(cv, (540, 200), '東京に土星の輪', 130, anchor='mm', fill=(255, 255, 255), stroke=7)
    parts = (('本当に', (255, 255, 255), 120), ('怖い', (255, 50, 40), 160), ('のは？', (255, 255, 255), 120))
    tw_ = sum(D.Draw(cv).textlength(t, font=pro.BLACK(s)) for t, _, s in parts); x = 540 - tw_ / 2
    for t, c, s in parts:
        pro.title(cv, (x, 400), t, s, anchor='lm', fill=c, stroke=8); x += D.Draw(cv).textlength(t, font=pro.BLACK(s))
    cv = pro.vignette(cv, 0.4); cv = pro.grain(cv, 3)
    cv.convert('RGB').save('/home/claude/sat/sat_cover.jpg', quality=92); cv.convert('RGB').resize((360, 640)).save('/home/claude/sat/still/cover_s.jpg')
