"""時空のおっさん：サムネ（プロ型）と縦カバー。写真：神田駅の地下通路 Kirin7739（CC BY 4.0）。男は絵（イメージ）"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
sys.path.insert(0, '/home/claude/jko')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import jdraw as J
G = '/home/claude/jko'; RED = (255, 60, 50)
def bg(w, h, cx, cy, zoom=1.0, src='passage1.jpg', blur=2.5):
    im = Image.open(f'{G}/ph/{src}').convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS); x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    im = im.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(blur)); im = ImageEnhance.Color(im).enhance(0.35); im = ImageEnhance.Brightness(im).enhance(0.55)
    a = np.asarray(im).astype(np.float32); a = a * 0.72 + np.array((20, 45, 80), np.float32) * 0.28
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def man(cv, x, yb, h):
    L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); J.oji(L, x, yb, h, 1.0, 1.0, phone=True, lit=0.05, glow=False, blur=1.6)
    # ずらした重ね（この世のものではない感じ）
    for k, dx in ((0.28, -22), (0.18, 26)):
        G2 = Image.new('RGBA', cv.size, (0, 0, 0, 0)); J.oji(G2, x + dx, yb, h, 1.0, 1.0, phone=True, lit=0.05, glow=False, blur=6)
        G2.putalpha(G2.getchannel('A').point(lambda v: int(v * k))); L = Image.alpha_composite(G2, L)
    bb = L.getchannel('A').getbbox(); sub = pro.rim(L.crop(bb), (255, 170, 90), 12, 220, 16); pad = 36
    cv.alpha_composite(sub, (bb[0] - pad, bb[1] - pad))
# ---- 横サムネ ----
pro.W, pro.H = 1920, 1080
cv = bg(1920, 1080, 0.22, 0.5, 1.15).convert('RGBA')
pro.light(cv, 1400, 560, 560, (255, 200, 140), 150); pro.light(cv, 1400, 600, 260, (255, 230, 200), 160)
man(cv, 1400, 1000, 760)
g = np.zeros((1080, 1920, 4), np.uint8); xx = np.arange(1920); g[..., 3] = (np.clip(1 - xx / 1150, 0, 1) * 170)[None, :].astype(np.uint8); cv.alpha_composite(Image.fromarray(g, 'RGBA'))
pro.title(cv, (70, 470), '時空の', 190, anchor='ls', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
pro.title(cv, (70, 700), 'おっさん', 220, anchor='ls', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
pro.title(cv, (70, 950), '何者？', 230, anchor='ls', fill=RED, stroke=7, stroke_fill=(255, 255, 255))
cv = pro.vignette(cv, 0.55); cv = pro.grain(cv, 3)
pro.save(cv, f'{G}/jko_thumb.jpg')
# ---- 縦カバー ----
pro.W, pro.H = 1080, 1920
v = bg(1080, 1920, 0.2, 0.5, 1.0).convert('RGBA')
pro.light(v, 540, 1150, 560, (255, 200, 140), 150); pro.light(v, 540, 1180, 260, (255, 230, 200), 160)
man(v, 540, 1820, 1050)
yy = np.linspace(0, 1, 1920)[:, None]; m = (np.clip((0.42 - yy) / 0.42, 0, 1) * 0.8 * 255).astype(np.uint8)
v.alpha_composite(Image.fromarray(np.dstack([np.full((1920, 1080), 8, np.uint8)] * 3 + [np.repeat(m, 1080, 1)]), 'RGBA'))
pro.title(v, (540, 250), '時空のおっさん', 140, anchor='mm', fill=(255, 255, 255), stroke=6, stroke_fill=(10, 12, 18))
pro.title(v, (540, 470), '何者？', 200, anchor='mm', fill=RED, stroke=6, stroke_fill=(255, 255, 255))
v.convert('RGB').save(f'{G}/jko_short_cover.jpg', quality=92)
print('ok')
