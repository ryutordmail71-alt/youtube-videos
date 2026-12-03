import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/prh/ph/'
cv=pro.background(P+'gobi.jpg', blur=24, dark=0.3, tint=(10,18,40), tint_a=0.6)
pro.light(cv, 560, 430, 620, (255,120,40), 120)
pro.light(cv, 1450, 520, 520, (40,140,255), 120)
def fadebottom(s, k=0.12):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
pa=pro.grade(pro.cutout(P+'para_art.jpg'),1.2,1.05,0.95); pa=fadebottom(pa); pa=pro.rim(pa,(255,140,60),12,255,14)
el=pro.grade(pro.cutout(P+'ele0.jpg'),1.15,1.1,1.05); el=fadebottom(el); el=pro.rim(el,(120,200,255),12,255,14)
# 肩の高さの比（4.8:3.2）に合わせる
pro.place(cv, pa, 600, 470, h=860)
pro.place(cv, el, 1470, 600, h=600*663/600*0.72*1.0)
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-700)/300,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(1080,330),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
f=pro.BLACK(160)
parts=[('大きいのは ',(255,255,255)),('どっち',(255,60,50)),('？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,955),t,160,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/prh/prh_thumb.jpg')
