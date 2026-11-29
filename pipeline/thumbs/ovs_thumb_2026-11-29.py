"""サムネ（インパクト型）と縦カバー：シャチ（Mike Baird CC BY 2.0）、ホホジロザメ（Sharkcrew CC BY-SA 4.0）"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs')
from thumbkit import *
import thumbkit as tk
from PIL import Image, ImageDraw, ImageFilter
G = '/home/claude/ovs'
im = cover(Image.open(f'{G}/ph/o2.jpg'), cx=0.38, cy=0.45, zoom=1.15)
im = grade(im, contrast=1.2, sat=1.15, bright=1.0)
im = left_shade(im, strength=0.9, end=0.58); im = vignette(im, 0.5)
# 右下にサメの小窓
sk = cover(Image.open(f'{G}/ph/s2.jpg'), 560, 380, cx=0.6, cy=0.5, zoom=1.0).convert('RGBA')
m = Image.new('L', sk.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 559, 379), 30, fill=255)
d = ImageDraw.Draw(im); d.rounded_rectangle((1316, 556, 1884, 944), 34, fill=(255, 255, 255, 255)); im.paste(sk, (1320, 560), m)
d.text((1600, 1010), 'ホホジロザメ', font=SANS(54), fill=(255, 255, 255), anchor='ms', stroke_width=6, stroke_fill=(0, 0, 0))
d.text((1180, 160), 'シャチ', font=SANS(64), fill=(255, 255, 255), anchor='ms', stroke_width=6, stroke_fill=(0, 0, 0))
dd = ImageDraw.Draw(im); dd.text((72, 52), '実データでシミュレーション', font=SANS(40), fill=GOLD, anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0))
y = impact_lines(im, [[('シャチ', 170, 'w'), ('vs', 110, 'y')], [('ホホジロザメ', 150, 'w')], [('勝つのは？', 230, 'r')]], x=60, y0=120, gap=12, max_w=1050)
# 長さの棒
X0 = 80; f = SANS(46)
for yy, L, col, lab in [(y + 60, 9.8, (120, 190, 255), 'シャチ 9.8m'), (y + 140, 6.0, (255, 150, 110), 'サメ 6m')]:
    ImageDraw.Draw(im).rounded_rectangle((X0, yy - 16, X0 + L * 70, yy + 16), 16, fill=col + (255,))
    ImageDraw.Draw(im).text((X0 + L * 70 + 20, yy + 16), lab, font=f, fill=col, anchor='ls', stroke_width=5, stroke_fill=(0, 0, 0))
ImageDraw.Draw(im).text((80, 1050), 'ORCA VS GREAT WHITE SHARK', font=SANS(30), fill=(230, 228, 222), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0))
save(im, f'{G}/ovs_thumb.jpg'); print('y', y)
# 縦カバー
v = grade(cover(Image.open(f'{G}/ph/o2.jpg'), 1080, 1920, cx=0.45, cy=0.5, zoom=1.0), 1.15, 1.1, 1.0)
yy = np.linspace(0, 1, 1920)[:, None]; a = (np.clip((0.36 - yy) / 0.36, 0, 1) + np.clip((yy - 0.72) / 0.28, 0, 1)) * 0.9
v.paste(Image.new('RGBA', (1080, 1920), (2, 4, 12, 255)), (0, 0), Image.fromarray((np.repeat(a, 1080, 1) * 255).astype(np.uint8)))
d = ImageDraw.Draw(v); d.text((540, 150), '実データでシミュレーション', font=SANS(46), fill=GOLD, anchor='mm')
for t, y_, s, c in [('シャチ vs ホホジロザメ', 320, 96, WHITE), ('勝つのはどっち？', 480, 120, GOLD), ('本物の記録で わかった答え', 1700, 64, WHITE)]:
    l = Image.new('RGBA', v.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((540, y_ + 8), t, font=MIN(s), fill=(0, 0, 0, 210), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 210))
    v.alpha_composite(l.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(v).text((540, y_), t, font=MIN(s), fill=c, anchor='mm', stroke_width=2, stroke_fill=(10, 8, 6))
ImageDraw.Draw(v).text((540, 1830), 'ORCA VS GREAT WHITE SHARK', font=SANS(30), fill=(230, 228, 222), anchor='mm')
v.convert('RGB').save(f'{G}/ovs_short_cover.jpg', quality=92); print('done')
