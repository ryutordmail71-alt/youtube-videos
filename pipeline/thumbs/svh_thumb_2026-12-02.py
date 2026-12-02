import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/svh/ph/'
cv=pro.background(P+'s4.jpg', blur=24, dark=0.34, tint=(5,20,45), tint_a=0.6)
pro.light(cv, 470, 470, 600, (40,140,255), 130)
pro.light(cv, 1450, 470, 560, (255,110,30), 120)
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
sh=pro.grade(pro.cutout(P+'s2.jpg'),1.15,1.05,1.1); sh=fadebottom(sh,0.15); sh=pro.rim(sh,(120,200,255),12,255,14)
hb=pro.grade(pro.cutout(P+'h_fly.jpg'),1.2,1.15,1.15); hb=pro.rim(hb,(255,140,60),12,255,14)
pro.place(cv, sh, 440, 400, w=1220)
pro.place(cv, hb, 1450, 440, h=820)
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-620)/330,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(960,450),'VS',220,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
f=pro.BLACK(150)
parts=[('本当に',(255,255,255)),('危ない',(255,60,50)),('のは？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,950),t,150,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/svh/svh_thumb.jpg')
