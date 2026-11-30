import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/tvb/ph/'
cv=pro.background(P+'f2.jpg', blur=26, dark=0.35, tint=(8,18,30), tint_a=0.55)
pro.light(cv, 430, 520, 520, (40,140,255), 120)
pro.light(cv, 1500, 520, 520, (255,90,30), 120)
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
bear=pro.grade(pro.cutout(P+'b1.jpg'),1.2,1.05,1.25); bear=fadebottom(bear,0.18); bear=pro.rim(bear,(120,200,255),12,255,14)
tig=pro.grade(pro.cutout(P+'t4.jpg'),1.15,1.1,1.05); tig=fadebottom(tig,0.15); tig=pro.rim(tig,(255,130,60),12,255,14)
pro.place(cv, bear, 470, 470, h=860)
pro.place(cv, tig, 1430, 500, w=1050)
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-640)/320,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(960,440),'VS',230,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
f=pro.BLACK(160)
parts=[('勝つのは ',(255,255,255)),('どっち',(255,60,50)),('？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,955),t,160,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/tvb/tvb_thumb.jpg')
