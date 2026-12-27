# 猫の「なぜ？」20選 サムネ3案（ちゃるめら専属サムネの型：neon.py）
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
O = '/home/claude/nekol/'
def bg_photo(f, cx=.5, cy=.5, z=1.0, dark=0.78, tx=.72, flip=False):
    # cx,cy＝主役（猫の顔）の位置（元の写真の割合）。主役が横の tx（右寄り）に来るように切る
    im = Image.open(O + f).convert('RGB'); w, h = im.size
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); cx = 1 - cx
    cw, ch = w / z, w / z * H / W
    if ch > h: ch = h; cw = h * W / H
    x = min(max(cx * w - tx * cw, 0), w - cw); y = min(max(cy * h - ch / 2, 0), h - ch)
    im = im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Brightness(im).enhance(dark)
    return im.convert('RGBA')
def horses(img, h=430):
    L = horse('charumera', h, rim_col=(255, 200, 120), tint=(255, 190, 110), tint_a=0.05)
    R = horse('hakase', h, rim_col=(140, 200, 255), tint=(150, 170, 255), tint_a=0.05)
    place(img, L, -20, H - L.height + 30); place(img, R, W - R.width + 20, H - R.height + 30)
def shade_left(img, k=0.62, frac=0.62):
    g = Image.new('L', (W, H), 0); px = g.load()
    for x in range(W):
        a = int(255 * k * max(0, 1 - x / (W * frac)) ** 1.2)
        for y in range(0, H, 1): px[x, y] = a
    img.alpha_composite(Image.merge('RGBA', (Image.new('L', (W, H), 5), Image.new('L', (W, H), 5), Image.new('L', (W, H), 15), g)))
which = sys.argv[1]
if which == 'A':   # お腹見せは「なでて」じゃない
    img = bg_photo('fr_belly.jpg', cx=.33, cy=.45, z=1.15, tx=.66, flip=True); shade_left(img)
    light(img, 1350, 520, 420, (255, 200, 140), 90)
    t1 = metal_text('お腹見せは', 150, CHROME, rims=((30, 30, 40), (90, 200, 255), (5, 5, 15)), rim_w=(5, 9, 14), glow=(60, 170, 255), depth=14, depth_col=(20, 40, 80), seed=1, font=DELA)
    t2 = metal_text('「なでて」', 200, GOLD, rims=((70, 40, 0), (255, 255, 255), (15, 10, 0)), rim_w=(5, 9, 15), glow=(255, 200, 80), depth=18, depth_col=(90, 50, 0), seed=2, font=DELA)
    t3 = metal_text('じゃない', 235, RED, rims=((80, 10, 10), (255, 255, 255), (20, 5, 5)), rim_w=(6, 10, 16), glow=(255, 50, 50), depth=22, depth_col=(100, 10, 10), seed=3, font=DELA, tilt=-0.06)
    img.alpha_composite(t1, (30, -20)); img.alpha_composite(t2, (10, 200)); img.alpha_composite(t3, (40, 460))
elif which == 'B':  # 猫の本音 20選
    img = bg_photo('fr_hug.jpg', cx=.52, cy=.38, z=1.6); shade_left(img, .55, .55)
    light(img, 1300, 420, 460, (255, 180, 120), 80)
    t1 = metal_text('研究でわかった', 105, CHROME, rims=((30, 30, 40), (255, 255, 255), (5, 5, 15)), rim_w=(4, 7, 12), glow=(255, 255, 255), depth=10, depth_col=(40, 40, 50), seed=1, font=DELA)
    t2 = metal_text('猫の本音', 245, RED, rims=((80, 10, 10), (255, 220, 100), (20, 5, 5)), rim_w=(6, 11, 17), glow=(255, 60, 50), depth=24, depth_col=(100, 10, 10), seed=2, font=DELA)
    t3 = metal_text('20選', 210, GOLD, rims=((70, 40, 0), (40, 235, 110), (10, 20, 5)), rim_w=(5, 10, 15), glow=(40, 255, 120), depth=18, depth_col=(20, 70, 20), seed=3, font=DELA)
    img.alpha_composite(t1, (40, 10)); img.alpha_composite(t2, (10, 150)); img.alpha_composite(t3, (60, 470))
else:               # ニャーは人間専用
    src = Image.open(O + 'fr_black.jpg').convert('RGB')
    img = src.resize((W, int(W * src.height / src.width))).crop((0, 300, W, 300 + H)).filter(ImageFilter.GaussianBlur(30)).convert('RGBA')
    img = Image.blend(img, Image.new('RGBA', (W, H), (10, 40, 40, 255)), .35)
    cat = src.crop((0, 380, 1080, 1460)).resize((1000, 1000), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', cat.size, 0); ImageDraw.Draw(m).ellipse((60, 40, 940, 960), fill=255); m = m.filter(ImageFilter.GaussianBlur(60))
    cat.putalpha(m); img.alpha_composite(cat, (W - 1000 + 40, 60)); shade_left(img, .45, .5)
    light(img, 1400, 380, 420, (90, 255, 220), 90)
    t1 = metal_text('猫の「ニャー」は', 115, CHROME, rims=((30, 30, 40), (90, 255, 200), (5, 5, 15)), rim_w=(4, 8, 13), glow=(60, 255, 190), depth=12, depth_col=(10, 60, 40), seed=1, font=DELA)
    t2 = metal_text('人間専用', 245, EMERALD, rims=((0, 50, 20), (255, 255, 255), (0, 15, 5)), rim_w=(6, 11, 17), glow=(40, 255, 140), depth=24, depth_col=(0, 70, 30), seed=2, font=DELA)
    t3 = metal_text('だった', 180, RED, rims=((80, 10, 10), (255, 255, 255), (20, 5, 5)), rim_w=(6, 9, 15), glow=(255, 50, 50), depth=18, depth_col=(100, 10, 10), seed=3, font=DELA, tilt=-0.06)
    img.alpha_composite(t1, (30, 0)); img.alpha_composite(t2, (10, 170)); img.alpha_composite(t3, (60, 500))
horses(img)
img = vignette(img, 0.2)
save(img, O + f'thumb_{which}.jpg')
