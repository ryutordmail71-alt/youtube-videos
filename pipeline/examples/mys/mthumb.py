import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P = '/home/claude/mys/ph/'
mode = sys.argv[1] if len(sys.argv) > 1 else 'h'
def earth(d):
    im = Image.open(P + 'earth.jpg').convert('RGB'); w, h = im.size
    a = np.asarray(im).astype(np.float32).mean(2); ys, xs = np.where(a > 25)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); im = im.crop((x0, y0, x1, y1)).resize((d, d), Image.LANCZOS)
    m = Image.new('L', (d, d), 0); D.Draw(m).ellipse((2, 2, d - 2, d - 2), fill=255)
    e = pro.grade(im.convert('RGBA'), 1.15, 1.2, 1.05); e.putalpha(m.filter(ImageFilter.GaussianBlur(1.5))); return e
def ring(cv, cx, cy, r, g=1.0):
    """95% の暗い輪（ほぼ全周）＋ 5% の明るい切れ目"""
    L = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = D.Draw(L)
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 342, fill=(120, 90, 230, 235), width=int(r * 0.2))
    d.arc((cx - r, cy - r, cx + r, cy + r), -90 + 342, 270, fill=(255, 220, 160, 255), width=int(r * 0.2))
    gl = L.filter(ImageFilter.GaussianBlur(28)); cv.alpha_composite(gl); cv.alpha_composite(L)
f = pro.BLACK
if mode == 'h':
    cv = pro.background(P + 'xdf.jpg', blur=10, dark=0.35, tint=(20, 10, 50), tint_a=0.5)
    pro.light(cv, 1420, 470, 560, (110, 80, 255), 150); pro.light(cv, 1500, 300, 300, (255, 200, 140), 90)
    ring(cv, 1420, 480, 360)
    pro.place(cv, earth(330), 1420, 480, h=330, shadow=False)
    pro.title(cv, (1420, 480 - 360 - 10), '5%', 70, anchor='mm', fill=(255, 225, 170), stroke=4)
    sz = 190; x = 90
    pro.title(cv, (x, 300), '宇宙の', 150, anchor='lm', fill=(255, 255, 255), stroke=6)
    pro.title(cv, (x, 520), '95%は', 250, anchor='lm', fill=(255, 60, 50), stroke=7)
    pro.title(cv, (x, 770), '正体不明', 180, anchor='lm', fill=(255, 255, 255), stroke=6)
    pro.title(cv, (x + 6, 950), '今も解けない謎 20選', 70, anchor='lm', fill=(170, 220, 255), stroke=4)
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    pro.save(cv, '/home/claude/mys/mys_thumb.jpg')
else:
    pro.W, pro.H = 1080, 1920
    cv = pro.background(P + 'xdf.jpg', blur=10, dark=0.35, tint=(20, 10, 50), tint_a=0.5)
    pro.light(cv, 540, 820, 600, (110, 80, 255), 150)
    ring(cv, 540, 820, 380)
    pro.place(cv, earth(350), 540, 820, h=350, shadow=False)
    pro.title(cv, (540, 330), '宇宙の 95%は', 130, anchor='mm', fill=(255, 255, 255), stroke=6)
    pro.title(cv, (540, 1400), '正体不明', 190, anchor='mm', fill=(255, 60, 50), stroke=7)
    pro.title(cv, (540, 1600), '今も解けない謎 20選', 80, anchor='mm', fill=(170, 220, 255), stroke=4)
    cv.convert('RGB').save('/home/claude/mys/mys_cover.jpg', quality=92)
    Image.open('/home/claude/mys/mys_cover.jpg').resize((360, 640)).save('/home/claude/mys/still/cover_s.jpg')
