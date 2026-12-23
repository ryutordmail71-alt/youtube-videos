# 風船（2026-12-24 00:00）のサムネ3案：3Dの大小の風船（赤＝小・青＝大）を中央に、上に金属の文字
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
OUT = '/home/claude/fusen/'
SRC = '/home/claude/fusen/r3d/f0001.png'
def bg(seed=1):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt((xx - W/2) ** 2 + (yy - H*0.62) ** 2)
    base = np.array((6, 8, 26))[None, None] + np.array((30, 40, 110))[None, None] * np.clip(1 - r / 1400, 0, 1)[..., None] ** 2
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    light(img, int(W*0.3), int(H*0.62), 260, (255, 80, 80), 120); light(img, int(W*0.68), int(H*0.62), 340, (80, 140, 255), 130)
    return img
def balloons(img, y, h):
    s = Image.open(SRC).convert('RGBA'); w0 = s.width
    s = s.crop((40, int(w0*0.27), w0-40, int(w0*0.71)))   # 風船の帯だけ
    s = s.resize((int(s.width*h/s.height), h), Image.LANCZOS)
    a = np.zeros((s.height, s.width), np.float32)
    yy, xx = np.mgrid[0:s.height, 0:s.width]
    a = np.clip(1.6 - np.sqrt(((xx - s.width/2)/(s.width*0.5))**2 + ((yy - s.height/2)/(s.height*0.5))**2) * 1.25, 0, 1)
    s.putalpha(Image.fromarray((a*255).astype(np.uint8)))
    img.alpha_composite(s, ((W - s.width)//2, y))
def horses(img):
    Lh = horse('charumera', 470, rim_col=(255, 130, 130), tint=(255, 140, 140), tint_a=0.06)
    Rh = horse('hakase', 470, rim_col=(130, 170, 255), tint=(130, 170, 255), tint_a=0.06)
    place(img, Lh, -40, H - Lh.height + 30); place(img, Rh, W - Rh.width + 40, H - Rh.height + 30)
def put(img, t, y): img.alpha_composite(t, ((W - t.width) // 2, y))
BLUE = [(0, (235, 250, 255)), (0.3, (120, 190, 255)), (0.5, (20, 70, 170)), (0.56, (150, 210, 255)), (0.85, (40, 110, 220)), (1, (190, 230, 255))]
# A：小さい方が／しぼむ
img = bg(); balloons(img, 520, 580); horses(img); img = vignette(img, 0.25)
put(img, metal_text('小さい方が', 200, CHROME, rims=((10, 30, 50), (80, 160, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(80, 150, 255), depth=16, depth_col=(10, 40, 90), seed=1, font=DELA), 30)
put(img, metal_text('しぼむ！？', 270, RED, rims=((80, 10, 10), (255, 255, 255), (20, 5, 0)), rim_w=(6, 11, 18), glow=(255, 60, 60), depth=22, depth_col=(100, 20, 10), seed=2, font=DELA, tilt=-0.04), 230)
save(img, OUT + 'thumbA.jpg')
# B：風船をつなぐと／小が負ける
img = bg(2); balloons(img, 520, 580); horses(img); img = vignette(img, 0.25)
put(img, metal_text('風船をつなぐと', 190, CHROME, rims=((10, 30, 50), (80, 160, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(80, 150, 255), depth=14, depth_col=(10, 40, 90), seed=3, font=DELA), 40)
put(img, metal_text('小が負ける', 270, GOLD, rims=((70, 40, 0), (255, 60, 60), (20, 5, 0)), rim_w=(6, 12, 18), glow=(255, 90, 40), depth=22, depth_col=(100, 30, 0), seed=4, font=DELA, tilt=-0.04), 230)
save(img, OUT + 'thumbB.jpg')
# C：どっちが／しぼむ？
img = bg(3); balloons(img, 520, 580); horses(img); img = vignette(img, 0.25)
put(img, metal_text('どっちが', 210, BLUE, rims=((0, 20, 60), (255, 255, 255), (0, 5, 20)), rim_w=(6, 10, 16), glow=(80, 160, 255), depth=18, depth_col=(0, 40, 110), seed=5, font=DELA), 30)
put(img, metal_text('しぼむ？', 280, RED, rims=((80, 10, 10), (255, 230, 120), (20, 5, 0)), rim_w=(6, 11, 18), glow=(255, 60, 60), depth=22, depth_col=(100, 20, 10), seed=6, font=DELA, tilt=-0.04), 230)
save(img, OUT + 'thumbC.jpg')
print('ok')
