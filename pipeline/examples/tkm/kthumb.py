import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/tkm/ph/'
cv=pro.background(P+'iss024e006136.jpg', blur=1, dark=0.9, tint=(5,15,35), tint_a=0.2, cy=0.45, zoom=1.05)
pro.light(cv, 1250, 520, 560, (40,200,220), 130)
pro.light(cv, 1650, 860, 360, (255,60,40), 70)
tg=pro.grade(pro.cutout(P+'t6.jpg'),1.35,1.25,1.15); tg=pro.rim(tg,(120,240,255),12,255,16)
pro.place(cv, tg, 1270, 640, w=1200)
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((900-np.arange(1920))/700,0,1)**1.2*215; g[...,3]=a[None,:].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(80,330),'クマムシ',210,anchor='lm',fill=(255,255,255),stroke=6,stroke_fill=(0,0,0))
f=pro.BLACK(165); x=80
for t,c in [('どこまで',(255,255,255)),('耐える',(255,60,50)),('？',(255,255,255))]:
    pro.title(cv,(x,600),t,165 if t!='どこまで' else 130,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=pro.BLACK(165 if t!='どこまで' else 130))
cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/tkm/tkm_thumb.jpg')
