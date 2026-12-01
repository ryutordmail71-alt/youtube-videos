import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
import numpy as np
from PIL import Image
P='/home/claude/bth/ph/'
exec(open('bthumb.py').read().split("cv=pro.background")[0].split("P='/home/claude/bth/ph/'")[1]) if False else None
def topcut(s,f0,f1):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; y=np.arange(h)/h; f=np.clip((y-f0)/(f1-f0),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
def blue(s,k=0.6):
    a=np.asarray(s).astype(np.float32); g=a[...,:3].mean(2,keepdims=True); t=np.array((70,120,170),np.float32)
    rgb=a[...,:3]*(1-k)+(g/128*t)*k; a[...,:3]=np.clip(rgb*1.15,0,255); return Image.fromarray(a.astype(np.uint8),'RGBA')
cv=pro.background(P+'sw4.jpg', blur=26, dark=0.42, tint=(0,25,60), tint_a=0.65)
pro.light(cv, 540, 1250, 560, (60,170,255), 120); pro.light(cv, 540, 520, 380, (255,120,70), 80)
wh=pro.cutout(P+'sw4.jpg'); wh=topcut(wh,0.31,0.37); wh=blue(wh,0.7); wh=pro.grade(wh,1.2,1.0,1.4); wh=pro.rim(wh,(140,210,255),12,255,14)
pro.place(cv, wh, 560, 1250, w=1250)
dv=pro.grade(blue(pro.cutout(P+'fd3.jpg'),0.15),1.15,0.8,1.15); dv=pro.rim(dv,(255,150,100),10,255,12)
pro.place(cv, dv, 540, 560, h=620)
pro.title(cv,(540,950),'VS',170,anchor='mm',grad=((255,255,255),(190,205,220)),stroke=6,stroke_fill=(10,15,25))
pro.title(cv,(540,140),'人間 vs クジラ',100,anchor='mm',fill=(255,255,255),stroke=5)
pro.title(cv,(540,1650),'息止め',140,anchor='mm',fill=(255,255,255),stroke=5)
pro.title(cv,(540,1800),'何時間？',150,anchor='mm',fill=(255,60,50),stroke=5)
cv=pro.vignette(cv,0.5)
cv.convert('RGB').save('/home/claude/bth/bth_cover.jpg',quality=92)
