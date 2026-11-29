"""サムネ（インパクト型）と縦カバー：サクラの葉（Fermion, CC0）＋太陽（NASA/SDO）"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/thumbs')
from thumbkit import *
G = '/home/claude/pho'
leaf = Image.open(f'{G}/ph/leaf2.jpg').convert('RGB'); sun = Image.open(f'{G}/ph/sun2.jpg').convert('RGB')
def sundisk(im, cx, cy, r):
    s = sun.crop((int(sun.width * 0.5 - sun.height * 0.40), int(sun.height * 0.10), int(sun.width * 0.5 + sun.height * 0.40), int(sun.height * 0.90))).resize((2 * r, 2 * r), Image.LANCZOS)
    s = ImageEnhance.Brightness(ImageEnhance.Color(s).enhance(1.1)).enhance(1.6)
    m = Image.new('L', s.size, 0); ImageDraw.Draw(m).ellipse((4, 4, 2 * r - 4, 2 * r - 4), fill=255); m = m.filter(ImageFilter.GaussianBlur(3))
    glow(im, cx, cy, int(r * 1.9), (255, 200, 90), 170); im.paste(s.convert('RGBA'), (cx - r, cy - r), m)
def rays(im, cx, cy, n=9, L=900):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    import math
    for k in range(n):
        a = math.radians(110 + k * 9); d.line((cx, cy, cx + L * math.cos(a), cy + L * math.sin(a)), fill=(255, 230, 150, 70), width=26)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
im = grade(cover(leaf, cx=0.6, cy=0.5, zoom=1.15), 1.2, 1.25, 0.85)
rays(im, 1560, 250); sundisk(im, 1560, 250, 210)
im = left_shade(im, 0.92, 0.6); im = vignette(im, 0.45)
d = ImageDraw.Draw(im); d.line((70, 70, 140, 70), fill=GOLD, width=4); spaced(d, (160, 84), '実データでシミュレーション', SANS(38), GOLD, 5)
impact_lines(im, [[('光合成', 190, 'w'), ('の', 110, 'w'), ('皮膚', 190, 'w'), ('なら', 110, 'w')], [('ごはん', 300, 'r')], [('いらない？', 210, 'w')]], x=60, y0=120, gap=30, max_w=1080)
spaced(ImageDraw.Draw(im), (66, 1020), 'CAN PHOTOSYNTHETIC SKIN FEED YOU?', SANS(30), (235, 232, 225), 4)
save(im, f'{G}/pho_thumb.jpg')
v = grade(cover(leaf, 1080, 1920, cx=0.55, cy=0.5), 1.2, 1.25, 0.85)
rays(v, 540, 980, L=900); sundisk(v, 540, 980, 260)
yy = np.linspace(0, 1, 1920)[:, None]; a = (np.clip((0.36 - yy) / 0.36, 0, 1) + np.clip((yy - 0.7) / 0.3, 0, 1)) * 0.85
v.paste(Image.new('RGBA', (1080, 1920), (3, 6, 4, 255)), (0, 0), Image.fromarray((np.repeat(a, 1080, 1) * 255).astype(np.uint8)))
d = ImageDraw.Draw(v); d.text((540, 170), '実データでシミュレーション', font=SANS(46), fill=GOLD, anchor='mm')
for t, y, s, c in [('光合成の皮膚なら', 380, 110, WHITE), ('ごはん', 1560, 130, GOLD), ('いらない？', 1730, 140, WHITE)]:
    l = Image.new('RGBA', v.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((540, y + 8), t, font=MIN(s), fill=(0, 0, 0, 210), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 210))
    v.alpha_composite(l.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(v).text((540, y), t, font=MIN(s), fill=c, anchor='mm', stroke_width=2, stroke_fill=(10, 8, 6))
ImageDraw.Draw(v).text((540, 1860), 'CAN PHOTOSYNTHETIC SKIN FEED YOU?', font=SANS(32), fill=(230, 228, 222), anchor='mm')
v.convert('RGB').save(f'{G}/pho_short_cover.jpg', quality=92)
print('ok')
