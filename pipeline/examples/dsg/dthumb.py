"""サムネ（上品型）と縦カバー：プラヤ・ドゥビアの写真（C. Munro ほか CC BY 4.0）／クダクラゲの仲間（NOAA）"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs')
from thumbkit import *
from thumbkit import _shadow_text
G = '/home/claude/dsg'
photo = Image.open(f'{G}/ph/pr1.jpg').convert('RGB')
bg = Image.new('RGBA', (W, H), (4, 8, 20, 255))
ph = photo.resize((int(photo.width * H * 1.25 / photo.height), int(H * 1.25)), Image.LANCZOS)
bg.paste(ph.convert("RGBA"), (W - ph.width + 650, -40))
im = grade(bg, 1.25, 0.9, 1.15)
glow(im, 1450, 420, 300, (120, 200, 255), 40)
im = left_shade(im, 0.97, 0.62); im = vignette(im, 0.5)
x, y1, y2 = 100, 520, 760
d = ImageDraw.Draw(im); ky = y1 - 170; d.line((x, ky - 12, x + 70, ky - 12), fill=GOLD, width=4)
spaced(d, (x + 92, ky), '実データでシミュレーション', SANS(40), GOLD, 8)
_shadow_text(im, (x, y1), '深海でいちばん長いのは', MIN(100), WHITE, stroke=2)
_shadow_text(im, (x, y2), 'クジラより長い', MIN(168), GOLD, stroke=2, glowcol=(255, 170, 40))
spaced(ImageDraw.Draw(im), (x + 4, y2 + 100), 'DEEP SEA GIANTS RANKING', SANS(32), (230, 228, 222, 210), 4)
save(im, f'{G}/dsg_thumb.jpg')
p2 = Image.open(f'{G}/ph/pr3.jpg').convert('RGB')
v = grade(cover(p2, 1080, 1920, cx=0.85, cy=0.5, zoom=1.0), 1.2, 0.9, 1.1)
yy = np.linspace(0, 1, 1920)[:, None]; a = (np.clip((0.34 - yy) / 0.34, 0, 1) + np.clip((yy - 0.8) / 0.2, 0, 1)) * 0.9
v.paste(Image.new('RGBA', (1080, 1920), (2, 4, 12, 255)), (0, 0), Image.fromarray((np.repeat(a, 1080, 1) * 255).astype(np.uint8)))
d = ImageDraw.Draw(v); d.text((540, 150), '実データでシミュレーション', font=SANS(46), fill=GOLD, anchor='mm')
for t, y, s, c in [('深海でいちばん長いのは', 310, 84, WHITE), ('クジラより長い？', 470, 116, GOLD), ('深海の超巨大生物ランキング', 1700, 64, WHITE)]:
    l = Image.new('RGBA', v.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((540, y + 8), t, font=MIN(s), fill=(0, 0, 0, 210), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 210))
    v.alpha_composite(l.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(v).text((540, y), t, font=MIN(s), fill=c, anchor='mm', stroke_width=2, stroke_fill=(10, 8, 6))
ImageDraw.Draw(v).text((540, 1830), 'DEEP SEA GIANTS RANKING', font=SANS(30), fill=(230, 228, 222), anchor='mm')
v.convert('RGB').save(f'{G}/dsg_short_cover.jpg', quality=92)
print('thumb done')
