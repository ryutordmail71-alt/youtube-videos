import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
import numpy as np
from PIL import Image
P='/home/claude/mvb/ph/'
cv=pro.background(P+'w_back.jpg', blur=22, dark=0.38, tint=(5,20,45), tint_a=0.6)
pro.light(cv, 540, 480, 480, (255,80,40), 110); pro.light(cv, 540, 1400, 480, (40,140,255), 130)
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
jaw=pro.grade(pro.cutout(P+'jaw_t.jpg'),1.2,1.0,1.1); jaw=fadebottom(jaw,0.12); jaw=pro.rim(jaw,(255,120,80),12,255,14)
wh=pro.grade(pro.cutout(P+'w_fluke.jpg'),1.2,1.1,1.3); wh=fadebottom(wh,0.25); wh=pro.rim(wh,(120,200,255),12,255,14)
pro.place(cv, jaw, 540, 500, w=900)
pro.place(cv, wh, 560, 1420, w=1060)
pro.title(cv,(540,960),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
pro.title(cv,(540,1780),'勝つのは',120,anchor='rm',fill=(255,255,255),stroke=5)
pro.title(cv,(560,1780),'どっち？',120,anchor='lm',fill=(255,60,50),stroke=5)
cv.convert('RGB').save('/home/claude/mvb/mvb_cover.jpg',quality=92)
