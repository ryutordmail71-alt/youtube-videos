# ダニング＝クルーガー（2026-12-24 15:00）のサムネ3案：赤ペンの「F」の実写を暗く敷き、上に金属の文字
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
from PIL import ImageFilter, ImageEnhance
OUT = '/home/claude/dk/'
def bg(src, dark=0.45, seed=1, cols=((255, 60, 60), (80, 140, 255))):
    im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(dark).filter(ImageFilter.GaussianBlur(2)).convert('RGBA')
    light(im, int(W*0.2), int(H*0.75), 420, cols[0], 110); light(im, int(W*0.82), int(H*0.7), 420, cols[1], 110)
    return im
def horses(img, h=470):
    Lh = horse('charumera', h, rim_col=(255, 140, 120), tint=(255, 140, 120), tint_a=0.06)
    Rh = horse('hakase', h, rim_col=(130, 170, 255), tint=(130, 170, 255), tint_a=0.06)
    place(img, Lh, -30, H - Lh.height + 30); place(img, Rh, W - Rh.width + 30, H - Rh.height + 30)
def put(img, t, y, maxw=1820):
    if t.width > maxw: t = t.resize((maxw, int(t.height*maxw/t.width)), Image.LANCZOS)
    img.alpha_composite(t, ((W - t.width) // 2, y))
BLUE = [(0, (235, 250, 255)), (0.3, (120, 190, 255)), (0.5, (20, 70, 170)), (0.56, (150, 210, 255)), (0.85, (40, 110, 220)), (1, (190, 230, 255))]
# A：88位なのに／自分は38位！？
img = bg(OUT+'f_bg.png'); horses(img); img = vignette(img, 0.3)
put(img, metal_text('88位なのに', 210, CHROME, rims=((10, 30, 50), (80, 160, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(80, 150, 255), depth=16, depth_col=(10, 40, 90), seed=1, font=DELA), 60)
put(img, metal_text('自分は38位！？', 250, RED, rims=((80, 10, 10), (255, 255, 255), (20, 5, 0)), rim_w=(6, 11, 18), glow=(255, 60, 60), depth=22, depth_col=(100, 20, 10), seed=2, font=DELA, tilt=-0.04), 330)
save(img, OUT + 'thumbA.jpg')
# B：できない人ほど／自信満々
img = bg(OUT+'thumbs_bg.png', 0.5, cols=((255, 180, 40), (80, 140, 255))); horses(img); img = vignette(img, 0.3)
put(img, metal_text('できない人ほど', 200, CHROME, rims=((10, 30, 50), (80, 160, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(80, 150, 255), depth=14, depth_col=(10, 40, 90), seed=3, font=DELA), 60)
put(img, metal_text('自信満々', 300, GOLD, rims=((70, 40, 0), (255, 60, 60), (20, 5, 0)), rim_w=(6, 12, 18), glow=(255, 90, 40), depth=22, depth_col=(100, 30, 0), seed=4, font=DELA, tilt=-0.04), 320)
save(img, OUT + 'thumbB.jpg')
# C：自分は天才？／それ、危険
img = bg(OUT+'f_bg.png', 0.4, cols=((255, 60, 60), (160, 80, 255))); horses(img); img = vignette(img, 0.3)
put(img, metal_text('自分は天才？', 220, BLUE, rims=((0, 20, 60), (255, 255, 255), (0, 5, 20)), rim_w=(6, 10, 16), glow=(80, 160, 255), depth=18, depth_col=(0, 40, 110), seed=5, font=DELA), 60)
put(img, metal_text('それ、危険', 290, RED, rims=((80, 10, 10), (255, 230, 120), (20, 5, 0)), rim_w=(6, 11, 18), glow=(255, 60, 60), depth=22, depth_col=(100, 20, 10), seed=6, font=DELA, tilt=-0.04), 330)
save(img, OUT + 'thumbC.jpg')
print('ok')
