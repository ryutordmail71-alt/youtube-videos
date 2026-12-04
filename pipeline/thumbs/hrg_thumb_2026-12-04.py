import sys, math; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P='/home/claude/hrg/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv=pro.background(P+'glare2.jpg', blur=10, dark=0.55, tint=(8,20,45), tint_a=0.5)
# 水面：下の帯に横向きの光のすじ
WY = int(H*0.66) if not VERT else int(H*0.58)
L=Image.new('RGBA',(W,H),(0,0,0,0)); d=D.Draw(L)
d.rectangle((0,WY,W,H),fill=(10,35,80,170))
rg=np.random.default_rng(2)
for i in range(70):
    y=WY+12+rg.uniform(0,H-WY-20); x=rg.uniform(-50,W); w=rg.uniform(60,260); a=int(rg.uniform(90,230)*(1-(y-WY)/(H-WY))**0.5)
    d.line((x,y,x+w,y),fill=(170,215,255,a),width=int(rg.uniform(3,7)))
L=L.filter(ImageFilter.GaussianBlur(1.5)); cv.alpha_composite(L)
pro.light(cv, W*0.62 if not VERT else W*0.5, WY+20, 520, (90,170,255), 150)
m=pro.rim(pro.grade(pro.cutout(P+'mant23.jpg'),1.15,1.2,1.08),(120,210,255),12,255,14)
if not VERT: pro.place(cv, m, 1250, 470, w=1250, rot=-28)
else: pro.place(cv, m, 560, 820, w=1050, rot=-35)
# 小さな波紋
d=D.Draw(cv,'RGBA'); cx,cy=(1540,WY+40) if not VERT else (800,WY+50)
for r in (40,85,140): d.ellipse((cx-r*2.2,cy-r*0.5,cx+r*2.2,cy+r*0.5),outline=(200,235,255,200-r),width=5)
if not VERT:
    pro.title(cv,(70,170),'カマキリが',150,fill=(255,255,255),stroke=6)
    pro.title(cv,(70,350),'水へ',190,fill=(255,255,255),stroke=6)
    pro.title(cv,(70,780),'なぜ？',230,fill=(255,60,50),stroke=7)
else:
    pro.title(cv,(540,230),'カマキリが 水へ',130,anchor='mm',fill=(255,255,255),stroke=6)
    pro.title(cv,(540,1620),'なぜ？',230,anchor='mm',fill=(255,60,50),stroke=7)
cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
if not VERT: pro.save(cv,'/home/claude/hrg/hrg_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/hrg/hrg_cover.jpg',quality=92); cv.convert('RGB').resize((360,640)).save('/home/claude/hrg/still/cover_s.jpg')
