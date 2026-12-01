import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/mvb/ph/'
cv=pro.background(P+'w_back.jpg', blur=22, dark=0.38, tint=(5,20,45), tint_a=0.6)
pro.light(cv, 470, 480, 560, (255,80,40), 110)
pro.light(cv, 1450, 480, 560, (40,140,255), 130)
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
jaw=pro.grade(pro.cutout(P+'jaw_t.jpg'),1.2,1.0,1.1); jaw=fadebottom(jaw,0.12); jaw=pro.rim(jaw,(255,120,80),12,255,14)
wh=pro.grade(pro.cutout(P+'w_fluke.jpg'),1.2,1.1,1.3); wh=fadebottom(wh,0.25); wh=pro.rim(wh,(120,200,255),12,255,14)
pro.place(cv, jaw, 480, 470, h=880)
pro.place(cv, wh, 1420, 520, w=1080)
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-640)/320,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(960,440),'VS',230,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
f=pro.BLACK(160)
parts=[('勝つのは ',(255,255,255)),('どっち',(255,60,50)),('？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,955),t,160,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/mvb/mvb_thumb.jpg')
