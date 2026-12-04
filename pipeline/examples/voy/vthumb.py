import sys, math; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P='/home/claude/voy/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
def pagecut(name):
    im=Image.open(P+name).convert('RGB'); a=np.asarray(im).mean(2)
    m=(a>95); ys=np.where(m.mean(1)>0.5)[0]; xs=np.where(m.mean(0)>0.5)[0]
    return im.crop((xs[0]+6,ys[0]+6,xs[-1]-6,ys[-1]-6)).convert('RGBA')
cv=pro.background(P+'text1.jpg', blur=5, dark=0.32, tint=(10,30,40), tint_a=0.5, zoom=1.6)
pro.light(cv, W*0.68 if not VERT else W*0.5, H*0.5, 650, (90,220,200), 90)
pg=pro.grade(pagecut('herb4.jpg'),1.15,1.15,1.05)
pg=pro.rim(pg,(120,230,210),10,200,16)
if not VERT: pro.place(cv, pg, 1330, 560, h=1000, rot=-7)
else: pro.place(cv, pg, 540, 1130, h=1250, rot=-6)
# 虫めがね：文字を拡大
tx=pagecut('text1.jpg'); tw,th=tx.size; crop=tx.crop((int(tw*0.18),int(th*0.30),int(tw*0.18)+260,int(th*0.30)+260)).resize((520,520))
R=230 if not VERT else 250; lx,ly=(1560,780) if not VERT else (760,1560)
m=Image.new('L',(2*R,2*R),0); D.Draw(m).ellipse((0,0,2*R-1,2*R-1),fill=255)
lens=crop.resize((2*R,2*R)).convert('RGB'); lens=pro.grade(lens.convert('RGBA'),1.25,1.0,1.1)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); D.Draw(sh).ellipse((lx-R+10,ly-R+22,lx+R+10,ly+R+22),fill=(0,0,0,200)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
cv.paste(lens,(lx-R,ly-R),m)
d=D.Draw(cv); d.ellipse((lx-R,ly-R,lx+R,ly+R),outline=(230,235,240,255),width=18)
d.line((lx+R*0.72,ly+R*0.72,lx+R*1.25,ly+R*1.25),fill=(230,235,240,255),width=34)
pro.title(cv,(lx,ly-R-30) if not VERT else (lx,ly-R-30),'？',150 if not VERT else 170,anchor='ms',fill=(255,60,50),stroke=7)
if not VERT:
    g=np.zeros((H,W,4),np.uint8); g[...,3]=(np.clip(1-np.arange(W)/(W*0.58),0,1)**1.2*215)[None,:].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    pro.title(cv,(55,110),'3万8000語',190,fill=(255,255,255),stroke=8)
    pro.title(cv,(55,400),'1語も',190,fill=(255,60,50),stroke=8)
    pro.title(cv,(45,640),'読めない',230,fill=(255,60,50),stroke=9)
else:
    pro.title(cv,(540,330),'3万8000語',170,anchor='mm',fill=(255,255,255),stroke=7)
    pro.title(cv,(540,560),'1語も読めない',150,anchor='mm',fill=(255,60,50),stroke=8)
cv=pro.vignette(cv,0.45); cv=pro.grain(cv,3)
if not VERT: pro.save(cv,'/home/claude/voy/voy_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/voy/voy_cover.jpg',quality=92); cv.convert('RGB').resize((360,640)).save('/home/claude/voy/still/cover_s.jpg')
