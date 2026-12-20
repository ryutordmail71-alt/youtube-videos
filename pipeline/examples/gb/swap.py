import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
SRC = '/root/.claude/uploads/6aa3939b-9602-5381-9226-3441d7b3416b/0970d809-image.png'
im = Image.open(SRC).convert('RGB'); W, H = im.size
L_poly = [(0, 200), (210, 200), (250, 300), (335, 420), (335, 560), (270, 600), (230, 680), (180, 760), (130, 830), (0, 840)]
R_poly = [(1290, 150), (1420, 50), (1560, 20), (1672, 20), (1672, 560), (1600, 572), (1450, 568), (1405, 550), (1230, 568), (1225, 330)]
mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
d.polygon(L_poly, fill=255); d.polygon(R_poly, fill=255)
m = np.asarray(mask)
inp = cv2.inpaint(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR), m, 25, cv2.INPAINT_TELEA)
inp = Image.fromarray(cv2.cvtColor(inp, cv2.COLOR_BGR2RGB))
# 塗りつぶしの跡をぼかして光の色に
blur = inp.filter(ImageFilter.GaussianBlur(25))
base = im.copy(); base.paste(blur, (0, 0), mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(14)))
base.save('/tmp/swap_base.jpg')
def horse(path, h, flip):
    hs = Image.open(path).convert('RGBA'); hs = hs.resize((int(hs.width * h / hs.height), h), Image.LANCZOS)
    if flip: hs = hs.transpose(Image.FLIP_LEFT_RIGHT)
    a = hs.getchannel('A')
    g = np.clip((hs.height - np.arange(hs.height)) / (hs.height * 0.16), 0, 1)[:, None]
    a = Image.fromarray((np.asarray(a) * g).astype(np.uint8)); hs.putalpha(a)
    # 白いふち（細い）＋暗い影
    rim = a.filter(ImageFilter.MaxFilter(9)).point(lambda v: 255 if v > 200 else v // 3)
    out = Image.new('RGBA', (hs.width + 40, hs.height + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); sha = Image.new('L', out.size, 0); sha.paste(rim, (28, 30)); sh.putalpha(sha.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.7)); out.alpha_composite(sh)
    w_ = Image.new('RGBA', out.size, (255, 255, 255, 0)); wa = Image.new('L', out.size, 0); wa.paste(rim, (20, 20)); w_.putalpha(wa); out.alpha_composite(w_)
    out.alpha_composite(hs, (20, 20))
    return out
import sys
cfg = dict(lh=600, lx=-55, ly=225, rh=600, rx=1225, ry=-30)
L = horse('/home/claude/youtube-videos/assets/branding/horse_cutout.png', cfg['lh'], False)
R = horse('/home/claude/youtube-videos/assets/branding/horse_hakase.png', cfg['rh'], True)
cv = base.convert('RGBA')
# 文字の上に馬がかぶらないよう、もとの馬の場所（＋少し外）だけに出す
allow = mask.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(12))
for img, x, y in ((L, cfg['lx'], cfg['ly']), (R, cfg['rx'], cfg['ry'])):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(img, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    a = np.minimum(np.asarray(lay.getchannel('A')), np.asarray(allow)); lay.putalpha(Image.fromarray(a))
    cv.alpha_composite(lay)
cv = cv.convert('RGB'); cv.save('/home/claude/gb/thumb/user2_full.png')
cv.resize((1280, 720), Image.LANCZOS).save('/home/claude/gb/thumb/kake1000_thumb_user2.jpg', quality=93)
cv.resize((1254, 706)).save('/tmp/swap.jpg', quality=85)
