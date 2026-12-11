import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/wvt/ph/'
cover = len(sys.argv) > 1
if cover: pro.W, pro.H = 1080, 1920
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
cv=pro.background(P+'w4.jpg', blur=26, dark=0.35, tint=(8,18,30), tint_a=0.55)
eag=pro.grade(pro.cutout(P+'w3.jpg'),1.2,1.1,1.15); eag=fadebottom(eag,0.62); eag=pro.rim(eag,(255,150,80),12,255,14)
hwk=pro.grade(pro.cutout(P+'t1.jpg'),1.2,1.05,1.2); hwk=fadebottom(hwk,0.42); hwk=pro.rim(hwk,(110,190,255),12,255,14)
if not cover:
    pro.light(cv, 470, 480, 520, (255,110,40), 120); pro.light(cv, 1470, 480, 520, (40,140,255), 120)
    pro.place(cv, eag, 480, 470, h=900)
    pro.place(cv, hwk, 1450, 520, h=1000, flip=True)
    g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-640)/320,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    pro.title(cv,(960,440),'VS',230,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
    f=pro.BLACK(160); parts=[('ワシとタカ ',(255,255,255)),('どっち',(255,60,50)),('？',(255,255,255))]
    tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
    for t,c in parts:
        pro.title(cv,(x,955),t,160,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
    cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
    pro.save(cv,'/home/claude/wvt/wvt_thumb.jpg')
else:
    pro.light(cv, 540, 450, 480, (255,110,40), 120); pro.light(cv, 540, 1450, 480, (40,140,255), 120)
    pro.place(cv, eag, 540, 470, h=900)
    pro.place(cv, hwk, 560, 1360, h=1050, flip=True)
    pro.title(cv,(540,950),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
    pro.title(cv,(540,1810),'ワシとタカ',110,anchor='rm',fill=(255,255,255),stroke=5)
    pro.title(cv,(560,1810),'どっち？',110,anchor='lm',fill=(255,60,50),stroke=5)
    cv.convert('RGB').save('/home/claude/wvt/wvt_cover.jpg',quality=92)
