import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/grp/ph/'
cover = len(sys.argv) > 1
if cover: pro.W, pro.H = 1080, 1920
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
cv=pro.background(P+'g10.jpg', blur=26, dark=0.35, tint=(10,16,28), tint_a=0.55)
gor=pro.grade(pro.cutout(P+'g4.jpg'),1.2,1.05,1.15); gor=fadebottom(gor,0.35); gor=pro.rim(gor,(255,140,70),12,255,14)
hand=pro.grade(pro.cutout(P+'a13.jpg'),1.2,1.15,1.15); hand=fadebottom(hand,0.3); hand=pro.rim(hand,(110,190,255),12,255,14)
if not cover:
    pro.light(cv, 470, 470, 520, (40,140,255), 120); pro.light(cv, 1450, 470, 560, (255,110,40), 130)
    pro.place(cv, hand, 470, 480, h=820)
    pro.place(cv, gor, 1430, 470, h=980)
    g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-640)/320,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    pro.title(cv,(960,430),'VS',230,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
    f=pro.BLACK(150); parts=[('リンゴ握りつぶせる',(255,255,255)),('？',(255,60,50))]
    pro.title(cv,(960,800),'人間とゴリラ',120,anchor='mm',fill=(255,255,255),stroke=5,stroke_fill=(0,0,0))
    tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
    pro.title(cv,(960,955),'握力',150,anchor='rm',fill=(255,255,255),stroke=5,stroke_fill=(0,0,0))
    pro.title(cv,(980,955),'どっち？',150,anchor='lm',fill=(255,60,50),stroke=5,stroke_fill=(0,0,0))
    cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
    pro.save(cv,'/home/claude/grp/grp_thumb.jpg')
else:
    pro.light(cv, 540, 1400, 480, (255,110,40), 130); pro.light(cv, 540, 500, 480, (40,140,255), 120)
    pro.place(cv, hand, 540, 480, h=820)
    pro.place(cv, gor, 540, 1380, h=1000)
    pro.title(cv,(540,950),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
    pro.title(cv,(540,1700),'人間とゴリラ',110,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(520,1830),'握力',110,anchor='rm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,1830),'どっち？',110,anchor='lm',fill=(255,60,50),stroke=5)
    cv.convert('RGB').save('/home/claude/grp/grp_cover.jpg',quality=92)
