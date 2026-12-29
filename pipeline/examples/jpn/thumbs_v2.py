"""日本だけの動物（本編 12/25）サムネのやり直し3案（2026-12-30、クリック率 3.1% を受けて）
写真：iNaturalist（CC BY）166252229 Mark Bolnik / 96104 Justin / 613253439 James H
使い方：python3 thumbs_v2.py <写真フォルダ> <出力フォルダ>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../thumbs/neon'))
import neon
from neon import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
neon.DELA = DELA2 = ROOT + '/assets/fonts/DelaGothicOne-Regular.ttf'
neon.BR = ROOT + '/assets/branding/'
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter
import numpy as np
PH, OUT = sys.argv[1], sys.argv[2]
BLUE_RIMS = ((20, 30, 60), (60, 170, 255), (5, 10, 25))
RED_RIMS = ((80, 10, 10), (255, 240, 220), (25, 5, 0))

def photo(name, cx=.5, cy=.5, z=1.0, br=1.0, sat=1.2):
    im = Image.open(f'{PH}/o{name}.jpg').convert('RGB')
    s = max(W / im.width, H / im.height) * z; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * cx); y = int((im.height - H) * cy); im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.12)
    return im.convert('RGBA')

def shade(img, x0, x1, a=0.75):
    """左から暗くする（文字を読ませる）"""
    g = np.zeros((H, W), np.float32); xs = np.arange(W)
    g[:] = np.clip((x1 - xs) / max(1, x1 - x0), 0, 1) * a
    L = Image.new('RGBA', (W, H), (5, 10, 25, 0)); L.putalpha(Image.fromarray((g * 255).astype(np.uint8))); img.alpha_composite(L)

def horses(img, h=330):
    L = horse('charumera', h, rim_col=(255, 200, 120), tint=(255, 190, 110), tint_a=.04)
    R = horse('hakase', h, rim_col=(140, 200, 255), tint=(150, 170, 255), tint_a=.04)
    place(img, L, -20, H - L.height + 30); place(img, R, W - R.width + 20, H - R.height + 30)

def put(img, t, x, y, center=False):
    img.alpha_composite(t, (max(0, int(x - (t.width // 2 if center else 0))), int(y)))

# A：問い型（イギリス0種 → 日本は？）。顔のアップを右に大きく
img = photo('166252229', cx=.0, cy=.45, z=1.3, br=1.05, sat=1.3)
shade(img, 0, 1150, .85); light(img, 350, 300, 420, (40, 150, 255), 70); img = vignette(img, .2)
put(img, metal_text('イギリス', 150, CHROME, rims=BLUE_RIMS, rim_w=(5, 9, 14), glow=(60, 170, 255), depth=14, depth_col=(10, 30, 70), font=DELA2), 40, 30)
put(img, metal_text('0種', 290, CHROME, rims=BLUE_RIMS, rim_w=(7, 12, 18), glow=(60, 170, 255), depth=22, depth_col=(10, 30, 70), font=DELA2, seed=3), 60, 195)
put(img, metal_text('日本は？', 215, RED, rims=RED_RIMS, rim_w=(7, 12, 18), glow=(255, 60, 40), depth=24, depth_col=(100, 15, 0), font=DELA2, seed=2), 30, 560)
horses(img, 300)
save(img, f'{OUT}/thumb_v2_A.jpg')

# B：対比型（左＝日本の温泉ザル、右＝英国の暗い面に0）
a = photo('96104', cx=.35, cy=.35, z=1.0, br=1.08, sat=1.3)
b = Image.new('RGBA', (W, H), (8, 16, 40, 255)); light(b, 1500, 450, 520, (40, 110, 230), 120)
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(1150, 0), (W, 0), (W, H), (950, H)], fill=255)
img = a; img.paste(b, (0, 0), m); ImageDraw.Draw(img).line([(1150, 0), (950, H)], fill=(255, 255, 255, 255), width=12)
light(img, 300, 120, 380, (255, 60, 60), 90); img = vignette(img, .25)
put(img, metal_text('日本', 170, CHROME, glow=(255, 80, 80), font=DELA2), 20, 20)
put(img, metal_text('？種', 300, RED, rims=RED_RIMS, rim_w=(7, 12, 18), glow=(255, 60, 40), depth=24, depth_col=(100, 15, 0), font=DELA2, seed=2), 470, 640, True)
put(img, metal_text('英国', 190, CHROME, rims=BLUE_RIMS, glow=(60, 170, 255), depth_col=(10, 30, 70), font=DELA2), 1500, 30, True)
put(img, metal_text('0種', 330, CHROME, rims=BLUE_RIMS, rim_w=(7, 12, 18), glow=(60, 170, 255), depth=24, depth_col=(10, 30, 70), font=DELA2, seed=4), 1530, 300, True)
R = horse('hakase', 330, rim_col=(140, 200, 255), tint=(150, 170, 255), tint_a=.04); place(img, R, W - R.width + 20, H - R.height + 30)
save(img, f'{OUT}/thumb_v2_B.jpg')

# C：割合型（雪の温泉、4割が日本だけ）
img = photo('613253439', cx=.75, cy=.4, z=1.15, br=1.0, sat=1.2)
shade(img, 0, 1100, .8); light(img, 400, 450, 450, (60, 230, 130), 60); img = vignette(img, .2)
put(img, metal_text('陸の哺乳類', 130, CHROME, rims=((10, 50, 30), (60, 240, 140), (5, 20, 10)), rim_w=(5, 8, 12), glow=(60, 240, 140), depth=12, depth_col=(10, 60, 30), font=DELA2), 40, 40)
put(img, metal_text('4割が', 280, GOLD, rims=((70, 40, 0), (255, 250, 220), (25, 15, 0)), rim_w=(7, 12, 18), glow=(255, 190, 40), depth=22, depth_col=(110, 60, 0), font=DELA2, seed=5), 40, 190)
put(img, metal_text('日本だけ', 220, RED, rims=RED_RIMS, rim_w=(7, 12, 18), glow=(255, 60, 40), depth=22, depth_col=(100, 15, 0), font=DELA2, seed=2), 30, 560)
horses(img, 300)
save(img, f'{OUT}/thumb_v2_C.jpg')
print('ok')
