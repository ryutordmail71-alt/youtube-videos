import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/kgs/ph/'
mode=sys.argv[1] if len(sys.argv)>1 else 'h'
def fadebottom(s, k=0.25):
    a=np.asarray(s.getchannel('A')).astype(np.float32); h=a.shape[0]; f=np.clip((h-np.arange(h))/(h*k),0,1)[:,None]; s.putalpha(Image.fromarray((a*f).astype(np.uint8))); return s
bear=pro.grade(pro.cutout(P+'hb1.jpg'),1.15,1.05,1.1); bear=fadebottom(bear,0.12); bear=pro.rim(bear,(120,190,255),12,240,14)
hb=pro.grade(pro.cutout(P+'hfly.jpg'),1.2,1.15,1.15); hb=pro.rim(hb,(255,120,60),12,255,14)
f=pro.BLACK
if mode=='h':
    cv=pro.background(P+'tki5.jpg', blur=26, dark=0.3, tint=(10,25,40), tint_a=0.55)
    pro.light(cv, 520, 420, 620, (40,120,255), 120); pro.light(cv, 1480, 380, 520, (255,90,30), 140)
    pro.place(cv, bear, 560, 470, h=900)
    pro.place(cv, hb, 1450, 400, h=760)
    g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-600)/330,0,1)**1.3*240; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    parts=[('クマより',(255,255,255)),('危ない',(255,60,50))]
    sz=165; tw=sum(D.Draw(cv).textlength(t,font=f(sz)) for t,_ in parts); x=960-tw/2
    for t,c in parts: pro.title(cv,(x,820),t,sz,anchor='lm',fill=c,stroke=5); x+=D.Draw(cv).textlength(t,font=f(sz))
    pro.title(cv,(960,975),'1位は？',120,anchor='mm',fill=(255,255,255),stroke=5)
    cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
    pro.save(cv,'/home/claude/kgs/kgs_thumb.jpg')
else:
    pro.W,pro.H=1080,1920
    cv=pro.background(P+'tki5.jpg', blur=26, dark=0.3, tint=(10,25,40), tint_a=0.55)
    pro.light(cv, 540, 560, 600, (40,120,255), 120); pro.light(cv, 600, 1250, 480, (255,90,30), 130)
    pro.place(cv, bear, 540, 620, h=1000)
    pro.place(cv, hb, 560, 1270, h=560)
    pro.title(cv,(540,1610),'クマより危ない',120,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,1770),'1位は？',150,anchor='mm',fill=(255,60,50),stroke=5)
    cv.convert('RGB').save('/home/claude/kgs/kgs_cover.jpg',quality=92)
    Image.open('/home/claude/kgs/kgs_cover.jpg').resize((360,640)).save('/home/claude/kgs/still/cover_s.jpg')
