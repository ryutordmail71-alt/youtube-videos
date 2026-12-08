import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); sys.path.insert(0, '/home/claude/tdj'); import pro
from PIL import Image, ImageDraw, ImageFilter
P = '/home/claude/tdj/ph/'
mode = sys.argv[1] if len(sys.argv) > 1 else 'h'
def sign(s):
    w, h = int(s * 2.2), int(s * 0.9); L = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(L); o = 40
    d.rectangle((o, o, o + w, o + h), fill=(240, 244, 242, 255), outline=(40, 40, 40, 255), width=6)
    d.rectangle((o, o + h * 0.62, o + w, o + h * 0.74), fill=(40, 90, 70, 255))
    d.text((o + w / 2, o + h * 0.32), 'きさらぎ', font=pro.BLACK(int(s * 0.36)), fill=(15, 15, 20, 255), anchor='mm')
    d.text((o + w * 0.1, o + h * 0.87), '← ？', font=pro.BLACK(int(s * 0.11)), fill=(15, 15, 20, 255), anchor='mm')
    d.text((o + w * 0.9, o + h * 0.87), '？ →', font=pro.BLACK(int(s * 0.11)), fill=(15, 15, 20, 255), anchor='mm')
    return L
def glowsign(cv, cx, cy, s, rot=-4):
    L = sign(s).rotate(rot, expand=True, resample=Image.BICUBIC)
    g = Image.new('RGBA', L.size, (170, 220, 255, 0)); g.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.45)))
    for im in (g, L): cv.alpha_composite(im, (int(cx - L.width / 2), int(cy - L.height / 2)))
if mode == 'h':
    cv = pro.background(P + 'ksr2.jpg', blur=2, dark=0.42, tint=(10, 25, 60), tint_a=0.55)
    pro.light(cv, 1500, 380, 520, (90, 160, 255), 120)
    glowsign(cv, 1480, 420, 300)
    pro.title(cv, (80, 260), '1位は', 130, anchor='lm', fill=(255, 255, 255), stroke=6)
    pro.title(cv, (80, 500), '地図にない', 200, anchor='lm', fill=(255, 55, 45), stroke=7)
    pro.title(cv, (80, 730), '駅', 230, anchor='lm', fill=(255, 255, 255), stroke=7)
    pro.title(cv, (86, 950), '日本の都市伝説 20選', 84, anchor='lm', fill=(170, 220, 255), stroke=4)
    cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
    pro.save(cv, '/home/claude/tdj/tdj_thumb.jpg')
else:
    pro.W, pro.H = 1080, 1920
    cv = pro.background(P + 'ksr2.jpg', blur=2, dark=0.42, tint=(10, 25, 60), tint_a=0.55)
    pro.light(cv, 540, 900, 600, (90, 160, 255), 150)
    glowsign(cv, 540, 900, 380)
    pro.title(cv, (540, 330), '1位は', 130, anchor='mm', fill=(255, 255, 255), stroke=6)
    pro.title(cv, (540, 520), '地図にない駅', 160, anchor='mm', fill=(255, 55, 45), stroke=7)
    pro.title(cv, (540, 1420), '日本の都市伝説', 120, anchor='mm', fill=(255, 255, 255), stroke=6)
    pro.title(cv, (540, 1580), '20選', 150, anchor='mm', fill=(170, 220, 255), stroke=6)
    cv.convert('RGB').save('/home/claude/tdj/tdj_cover.jpg', quality=92)
    Image.open('/home/claude/tdj/tdj_cover.jpg').resize((360, 640)).save('/home/claude/tdj/still/cover_s.jpg')
