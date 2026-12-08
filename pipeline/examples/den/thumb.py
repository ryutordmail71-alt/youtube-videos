import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter, ImageEnhance
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
P='/home/claude/den/ph/'
cv = pro.background(P+'bulb.jpg', blur=26, dark=0.30, tint=(40,18,5), tint_a=0.55, cx=0.5, cy=0.6)
cv = cv.resize((W,H)) if cv.size!=(W,H) else cv
bx, by = (1400, 560) if not VERT else (560, 1180)
bulb = pro.cutout(P+'bulb.jpg'); bb = bulb.getbbox(); bulb = bulb.crop(bb)
bulb = pro.grade(bulb, 1.1, 1.1, 1.1); bulb = pro.rim(bulb,(255,210,140),10,220,16)
hh = (1250 if not VERT else 1350); s = hh / bulb.height; bulb = bulb.resize((int(bulb.width*s), hh), Image.LANCZOS)
gx = bx; gy = (H - hh*0.18) if False else None
top = -int(hh*0.30) if not VERT else int(820 - hh*0.35)
cx = bx - bulb.width//2
# 電球の光（ガラスの位置）
glass_y = top + int(hh*0.80)
pro.light(cv, bx, glass_y, 700 if not VERT else 650, (255,170,60), 200)
pro.light(cv, bx, glass_y, 260, (255,235,190), 230)
cv.alpha_composite(bulb, (cx, top))
pro.light(cv, bx, glass_y, 170, (255,245,220), 150)
if not VERT:
    gr=np.zeros((H,W,4),np.uint8); gr[...,3]=(np.clip(1-np.arange(W)/(W*0.62),0,1)**1.2*200)[None,:].astype(np.uint8); cv.alpha_composite(Image.fromarray(gr,'RGBA'))
    pro.title(cv,(70,300),'あなたの体の',120,anchor='ls',fill=(255,255,255),stroke=6)
    pro.title(cv,(60,520),'電気代',210,anchor='ls',fill=(255,255,255),stroke=8)
    f=pro.BLACK(190); x=60
    for t,c,s in (('1日',(255,255,255),150),('いくら',(255,55,45),190),('？',(255,255,255),170)):
        pro.title(cv,(x,760),t,s,anchor='ls',fill=c,stroke=8); x+=D.Draw(cv).textlength(t,font=pro.BLACK(s))
else:
    pro.title(cv,(540,260),'あなたの体の',110,anchor='mm',fill=(255,255,255),stroke=6)
    pro.title(cv,(540,450),'電気代',200,anchor='mm',fill=(255,255,255),stroke=8)
    pro.title(cv,(540,1700),'1日いくら？',170,anchor='mm',fill=(255,55,45),stroke=8)
cv=pro.vignette(cv,0.45); cv=pro.grain(cv,3)
if not VERT:
    pro.save(cv,'/home/claude/den/den_thumb.jpg')
else:
    cv.convert('RGB').save('/home/claude/den/den_cover.jpg',quality=92)
