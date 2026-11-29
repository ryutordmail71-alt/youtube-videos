"""サムネ（インパクト型）と縦カバー：部屋の写真 Shixart1985（CC BY 2.0）"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs')
from thumbkit import *
from PIL import Image, ImageDraw, ImageFilter
G = '/home/claude/shd'
src = Image.open(f'{G}/ph/lr2.jpg').convert('RGB')
im = cover(src, cx=0.62, cy=0.55, zoom=1.12)
# 揺れのぶれ（横に二重写し）
sh = im.copy(); im = Image.blend(im, sh.transform(sh.size, Image.AFFINE, (1, 0, -26, 0, 1, 0)), 0.35).convert('RGBA')
im = grade(im, contrast=1.15, sat=1.05, bright=0.9)
im = left_shade(im, strength=0.92, end=0.6); im = vignette(im, 0.5)
d = ImageDraw.Draw(im); d.text((72, 52), '実データでシミュレーション', font=SANS(40), fill=GOLD, anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0))
y = impact_lines(im, [[('震度7', 250, 'r')], [('あなたの部屋', 130, 'w'), ('は', 80, 'w')], [('どうなる？', 170, 'w')]], x=60, y0=110, gap=10, max_w=1000)
# 震度1 と 7 の揺れの強さの棒
X0 = 80; f = SANS(44); d = ImageDraw.Draw(im)
for yy, L, col, lab in [(y + 50, 0.06, (120, 190, 255), '震度1'), (y + 125, 1.0, (232, 60, 70), '震度7＝約1000倍')]:
    d.rounded_rectangle((X0, yy - 16, X0 + max(30, L * 760), yy + 16), 16, fill=col + (255,))
    d.text((X0 + max(30, L * 760) + 20, yy + 16), lab, font=f, fill=col, anchor='ls', stroke_width=5, stroke_fill=(0, 0, 0))
d.text((80, 1050), 'SEISMIC INTENSITY 1 TO 7 IN YOUR ROOM', font=SANS(30), fill=(230, 228, 222), anchor='ls', stroke_width=3, stroke_fill=(0, 0, 0))
save(im, f'{G}/shd_thumb.jpg'); print('y', y)
# 縦カバー
v = grade(cover(src, 1080, 1920, cx=0.55, cy=0.6, zoom=1.0), 1.12, 1.05, 0.95)
yy = np.linspace(0, 1, 1920)[:, None]; a = (np.clip((0.4 - yy) / 0.4, 0, 1) + np.clip((yy - 0.72) / 0.28, 0, 1)) * 0.9
v.paste(Image.new('RGBA', (1080, 1920), (6, 6, 12, 255)), (0, 0), Image.fromarray((np.repeat(a, 1080, 1) * 255).astype(np.uint8)))
d = ImageDraw.Draw(v); d.text((540, 150), '実データでシミュレーション', font=SANS(46), fill=GOLD, anchor='mm')
for t, y_, s, c in [('震度1から震度7まで', 320, 92, WHITE), ('あなたの部屋は どうなる？', 470, 84, GOLD), ('気象庁の解説表で 一段ずつ', 1700, 60, WHITE)]:
    l = Image.new('RGBA', v.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((540, y_ + 8), t, font=MIN(s), fill=(0, 0, 0, 210), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 210))
    v.alpha_composite(l.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(v).text((540, y_), t, font=MIN(s), fill=c, anchor='mm', stroke_width=2, stroke_fill=(10, 8, 6))
ImageDraw.Draw(v).text((540, 1830), 'SEISMIC INTENSITY 1 TO 7 IN YOUR ROOM', font=SANS(30), fill=(230, 228, 222), anchor='mm')
v.convert('RGB').save(f'{G}/shd_short_cover.jpg', quality=92); print('done')
