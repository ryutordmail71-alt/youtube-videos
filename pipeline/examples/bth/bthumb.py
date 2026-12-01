import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/bth/ph/'
cv=pro.background(P+'sw4.jpg', blur=26, dark=0.42, tint=(0,25,60), tint_a=0.65)
pro.light(cv, 1350, 330, 620, (60,170,255), 120)
pro.light(cv, 420, 650, 420, (255,120,70), 80)
def topcut(s,f0,f1):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; y=np.arange(h)/h; f=np.clip((y-f0)/(f1-f0),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
def blue(s,k=0.6):
    a=np.asarray(s).astype(np.float32); g=a[...,:3].mean(2,keepdims=True); t=np.array((70,120,170),np.float32)
    rgb=a[...,:3]*(1-k)+(g/128*t)*k; a[...,:3]=np.clip(rgb*1.15,0,255); return Image.fromarray(a.astype(np.uint8),'RGBA')
wh=pro.cutout(P+'sw4.jpg'); wh=topcut(wh,0.31,0.37); wh=blue(wh,0.7); wh=pro.grade(wh,1.2,1.0,1.4); wh=pro.rim(wh,(140,210,255),12,255,14)
pro.place(cv, wh, 1260, 470, w=1560)
dv=pro.grade(blue(pro.cutout(P+'fd3.jpg'),0.15),1.15,0.8,1.15); dv=pro.rim(dv,(255,150,100),10,255,12)
pro.place(cv, dv, 330, 700, h=640)
pro.title(cv,(560,470),'VS',170,anchor='mm',grad=((255,255,255),(190,205,220)),stroke=6,stroke_fill=(10,15,25))
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-700)/300,0,1)**1.3*225; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
f=pro.BLACK(170)
parts=[('息止め ',(255,255,255)),('何時間',(255,60,50)),('？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,950),t,170,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
pro.title(cv,(70,90),'人間',110,anchor='lm',fill=(255,255,255),stroke=5)
pro.title(cv,(1850,90),'クジラ',110,anchor='rm',fill=(255,255,255),stroke=5)
cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/bth/bth_thumb.jpg')
