# 縦カバー（1080×1920）：サムネA と同じ文字・3Dの風船
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
CW, CH = 1080, 1920
yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
r = np.sqrt((xx - CW/2) ** 2 + (yy - CH*0.55) ** 2)
base = np.array((6, 8, 26))[None, None] + np.array((30, 40, 110))[None, None] * np.clip(1 - r / 1500, 0, 1)[..., None] ** 2
img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
s = Image.open('/home/claude/fusen/r3d/f0001.png').convert('RGBA'); w0 = s.width
s = s.crop((0, int(w0*0.25), w0, int(w0*0.73))).resize((CW, int(CW*0.48)), Image.LANCZOS)
yy2, xx2 = np.mgrid[0:s.height, 0:s.width]
a = np.clip(1.6 - np.sqrt(((xx2 - s.width/2)/(s.width*0.5))**2 + ((yy2 - s.height/2)/(s.height*0.5))**2) * 1.25, 0, 1)
s.putalpha(Image.fromarray((a*255).astype(np.uint8))); img.alpha_composite(s, (0, 820))
t1 = metal_text('小さい方が', 170, CHROME, rims=((10, 30, 50), (80, 160, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(80, 150, 255), depth=14, depth_col=(10, 40, 90), seed=1, font=DELA)
t2 = metal_text('しぼむ！？', 220, RED, rims=((80, 10, 10), (255, 255, 255), (20, 5, 0)), rim_w=(6, 11, 18), glow=(255, 60, 60), depth=20, depth_col=(100, 20, 10), seed=2, font=DELA, tilt=-0.04)
t1.thumbnail((CW - 40, 400)); t2.thumbnail((CW - 30, 500))
img.alpha_composite(t1, ((CW - t1.width)//2, 300)); img.alpha_composite(t2, ((CW - t2.width)//2, 520))
Lh = horse('charumera', 480, rim_col=(255, 130, 130), tint=(255, 140, 140), tint_a=0.06)
Rh = horse('hakase', 480, rim_col=(130, 170, 255), tint=(130, 170, 255), tint_a=0.06)
place(img, Lh, 0, CH - Lh.height - 120); place(img, Rh, CW - Rh.width, CH - Rh.height - 120)
img.convert('RGB').save('/home/claude/fusen/cover_vertical.jpg', quality=90); print('ok')
