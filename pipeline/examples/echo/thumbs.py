# 音で見る人間（2026-12-23 00:00）のサムネ3案：暗い青の背景に、舌打ちの音の波紋（同心円）が広がる
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
OUT = '/home/claude/echo/'
ICE = [(0, (235, 255, 255)), (0.3, (90, 230, 255)), (0.5, (0, 110, 170)), (0.56, (130, 240, 255)), (0.85, (20, 160, 220)), (1, (170, 245, 255))]

def bg(cx, cy, seed=1):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    base = np.array((4, 10, 28))[None, None] + np.array((10, 50, 90))[None, None] * np.clip(1 - r / 1300, 0, 1)[..., None] ** 2
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, R in enumerate(range(90, 1700, 150)):
        a = int(230 * max(0.15, 1 - R / 1700)); c = (120, 235, 255) if i % 3 else (255, 190, 90)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=c + (a,), width=6)
    g = L.filter(ImageFilter.GaussianBlur(9)); img.alpha_composite(g); img.alpha_composite(g); img.alpha_composite(L)
    light(img, cx, cy, 160, (200, 250, 255), 200)
    return img

def horses(img):
    Lh = horse('charumera', 520, rim_col=(120, 220, 255), tint=(120, 200, 255), tint_a=0.06)
    Rh = horse('hakase', 520, rim_col=(120, 220, 255), tint=(120, 200, 255), tint_a=0.06)
    place(img, Lh, -30, H - Lh.height + 20); place(img, Rh, W - Rh.width + 30, H - Rh.height + 20)

def put(img, t, y, x=None):
    img.alpha_composite(t, (((W - t.width) // 2) if x is None else x, y))

# A：舌打ち1回で／壁が見える
img = bg(W // 2, 600); horses(img); img = vignette(img, 0.25)
put(img, metal_text('舌打ち1回で', 190, CHROME, rims=((10, 30, 50), (60, 200, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(60, 200, 255), depth=16, depth_col=(10, 50, 80), seed=1, font=DELA), 30)
put(img, metal_text('壁が見える', 300, GOLD, rims=((70, 40, 0), (255, 60, 60), (20, 5, 0)), rim_w=(6, 12, 18), glow=(255, 90, 40), depth=22, depth_col=(100, 30, 0), seed=2, font=DELA, tilt=-0.05), 300)
save(img, OUT + 'thumbA.jpg')

# B：音で見る／人間がいる
img = bg(W // 2, 470, 2); horses(img); img = vignette(img, 0.25)
put(img, metal_text('音で見る', 330, ICE, rims=((0, 30, 50), (255, 255, 255), (0, 10, 20)), rim_w=(6, 10, 18), glow=(60, 220, 255), depth=22, depth_col=(0, 60, 100), seed=3, font=DELA), 60)
put(img, metal_text('人間がいる', 230, RED, rims=((80, 10, 10), (255, 210, 90), (20, 5, 0)), rim_w=(6, 11, 16), glow=(255, 60, 40), depth=20, depth_col=(100, 25, 0), seed=4, font=DELA, tilt=-0.04), 430)
save(img, OUT + 'thumbB.jpg')

# C：目じゃなく／耳で見る
img = bg(W // 2, 560, 3); horses(img); img = vignette(img, 0.25)
put(img, metal_text('目じゃなく', 200, CHROME, rims=((10, 30, 50), (60, 200, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(60, 200, 255), depth=16, depth_col=(10, 50, 80), seed=5, font=DELA), 40)
put(img, metal_text('耳で見る', 330, EMERALD, rims=((0, 40, 20), (255, 255, 255), (0, 15, 5)), rim_w=(6, 11, 18), glow=(40, 255, 150), depth=22, depth_col=(0, 70, 30), seed=6, font=DELA, tilt=-0.05), 300)
save(img, OUT + 'thumbC.jpg')
print('ok')
