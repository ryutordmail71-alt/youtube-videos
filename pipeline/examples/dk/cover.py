# 縦カバー（1080×1920）：サムネB と同じ文字・自信のあるポーズの実写を暗く敷く
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
from PIL import ImageEnhance, ImageFilter
CW, CH = 1080, 1920
im = Image.open('/home/claude/dk/thumbs_bg.png').convert('RGB'); h = CH; w = int(im.width*h/im.height)
im = im.resize((w, h), Image.LANCZOS); x0 = int(w*0.62 - CW/2); im = im.crop((x0, 0, x0+CW, CH))
img = ImageEnhance.Brightness(im).enhance(0.5).filter(ImageFilter.GaussianBlur(2)).convert('RGBA')
t1 = metal_text('できない人ほど', 170, CHROME, rims=((10, 30, 50), (80, 160, 255), (5, 10, 20)), rim_w=(5, 9, 14), glow=(80, 150, 255), depth=14, depth_col=(10, 40, 90), seed=3, font=DELA)
t2 = metal_text('自信満々', 260, GOLD, rims=((70, 40, 0), (255, 60, 60), (20, 5, 0)), rim_w=(6, 12, 18), glow=(255, 90, 40), depth=20, depth_col=(100, 30, 0), seed=4, font=DELA, tilt=-0.04)
t1.thumbnail((CW - 40, 400)); t2.thumbnail((CW - 30, 500))
img.alpha_composite(t1, ((CW - t1.width)//2, 300)); img.alpha_composite(t2, ((CW - t2.width)//2, 520))
Lh = horse('charumera', 480, rim_col=(255, 160, 100), tint=(255, 160, 100), tint_a=0.06)
Rh = horse('hakase', 480, rim_col=(130, 170, 255), tint=(130, 170, 255), tint_a=0.06)
place(img, Lh, 0, CH - Lh.height - 120); place(img, Rh, CW - Rh.width, CH - Rh.height - 120)
img.convert('RGB').save('/home/claude/dk/cover_vertical.jpg', quality=90); print('ok')
