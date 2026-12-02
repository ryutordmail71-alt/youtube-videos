import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
import numpy as np
from PIL import Image
P='/home/claude/svh/ph/'
cv=pro.background(P+'s4.jpg', blur=24, dark=0.34, tint=(5,20,45), tint_a=0.6)
pro.light(cv, 540, 500, 520, (40,140,255), 130); pro.light(cv, 540, 1350, 480, (255,110,30), 120)
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
sh=pro.grade(pro.cutout(P+'s2.jpg'),1.15,1.05,1.1); sh=fadebottom(sh,0.15); sh=pro.rim(sh,(120,200,255),12,255,14)
hb=pro.grade(pro.cutout(P+'h_fly.jpg'),1.2,1.15,1.15); hb=pro.rim(hb,(255,140,60),12,255,14)
pro.place(cv, sh, 470, 470, w=1250)
pro.place(cv, hb, 560, 1250, h=640)
pro.title(cv,(540,930),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
pro.title(cv,(540,1640),'本当に',130,anchor='mm',fill=(255,255,255),stroke=5)
pro.title(cv,(540,1800),'危ないのは？',130,anchor='mm',fill=(255,60,50),stroke=5)
cv.convert('RGB').save('/home/claude/svh/svh_cover.jpg',quality=92)
Image.open('/home/claude/svh/svh_cover.jpg').resize((360,640)).save('/home/claude/svh/still/cover_s.jpg')
