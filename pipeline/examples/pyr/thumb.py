import sys, math; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D, ImageFilter
P='/home/claude/pyr/ph/'
VERT = len(sys.argv) > 1
if VERT: pro.W, pro.H = 1080, 1920
W, H = pro.W, pro.H
cv=pro.background(P+'sky0.jpg', blur=6, dark=0.5, tint=(10,10,40), tint_a=0.5)
pro.light(cv, W*0.66 if not VERT else W*0.5, H*0.45, 620, (120,90,255), 120)
pyr=pro.grade(pro.cutout(P+'gp4.jpg'),1.2,1.05,1.0)
pyr=pyr.crop(pyr.getbbox())
# 中に光る空間（斜めの帯）と、上から降る粒の線
pw,ph=pyr.size; L=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=D.Draw(L)
def P2(x,y): return (pw*x, ph*y)
band=[P2(0.36,0.62),P2(0.62,0.49),P2(0.62,0.55),P2(0.36,0.68)]
g=Image.new('RGBA',(pw,ph),(0,0,0,0)); D.Draw(g).polygon(band,fill=(80,220,255,255)); g=g.filter(ImageFilter.GaussianBlur(pw*0.03))
d.polygon(band,fill=(150,240,255,255))
mask=pyr.getchannel('A'); 
inner=Image.new('RGBA',(pw,ph),(0,0,0,0)); inner.alpha_composite(g); inner.alpha_composite(g); inner.alpha_composite(L)
a=np.minimum(np.asarray(inner.getchannel('A')),np.asarray(mask)); inner.putalpha(Image.fromarray(a))
pyr.alpha_composite(inner)
_a=np.asarray(pyr.getchannel('A')).astype(np.float32); _h=_a.shape[0]; _f=np.clip((_h-np.arange(_h))/(_h*0.10),0,1)[:,None]; pyr.putalpha(Image.fromarray((_a*_f).astype(np.uint8)))
pyr=pro.rim(pyr,(140,120,255),10,220,14)
if not VERT: pro.place(cv, pyr, 1330, 640, w=1150)
else: pro.place(cv, pyr, 540, 1080, w=1060)
rg=np.random.default_rng(3); St=Image.new('RGBA',(W,H),(0,0,0,0)); sd=D.Draw(St)
for i in range(22):
    x=rg.uniform(W*0.42 if not VERT else 0, W); y=rg.uniform(H*0.05,H*0.6); L_=rg.uniform(90,170)
    for k in range(10): sd.line((x+L_*0.12*(k/10),y-L_*(1-k/10),x+L_*0.12*((k+1)/10),y-L_*(1-(k+1)/10)),fill=(200,180,255,int(25*k)),width=4)
    sd.ellipse((x-6,y-6,x+6,y+6),fill=(240,230,255,255))
gl=St.filter(ImageFilter.GaussianBlur(6)); cv.alpha_composite(gl); cv.alpha_composite(St)
if not VERT:
    g=np.zeros((H,W,4),np.uint8); g[...,3]=(np.clip(1-np.arange(W)/(W*0.55),0,1)**1.2*200)[None,:].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    pro.title(cv,(70,230),'ピラミッドの中に',118,fill=(255,255,255),stroke=6)
    pro.title(cv,(60,560),'謎の空間',230,fill=(255,60,50),stroke=8)
    pro.title(cv,(80,860),'長さ30m以上',110,fill=(255,255,255),stroke=6)
else:
    pro.title(cv,(540,230),'ピラミッドの中に',110,anchor='mm',fill=(255,255,255),stroke=6)
    pro.title(cv,(540,420),'謎の空間',200,anchor='mm',fill=(255,60,50),stroke=8)
    pro.title(cv,(540,1680),'長さ30m以上',120,anchor='mm',fill=(255,255,255),stroke=6)
cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
if not VERT: pro.save(cv,'/home/claude/pyr/pyr_thumb.jpg')
else: cv.convert('RGB').save('/home/claude/pyr/pyr_cover.jpg',quality=92); cv.convert('RGB').resize((360,640)).save('/home/claude/pyr/still/cover_s.jpg')
