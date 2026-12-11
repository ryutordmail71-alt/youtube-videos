import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/ext/ph/'
mode=sys.argv[1] if len(sys.argv)>1 else 'h'
dino=pro.grade(pro.cutout(P+'ant0.jpg'),1.2,1.0,1.1); dino=pro.rim(dino,(255,140,70),10,230,14)
wh=pro.grade(pro.cutout(P+'w_fluke.jpg'),1.15,1.1,1.05); wh=pro.rim(wh,(110,200,255),12,240,14)
if mode=='h':
    cv=pro.background(P+'w_back.jpg', blur=22, dark=0.32, tint=(5,30,60), tint_a=0.55)
    pro.light(cv, 520, 560, 640, (255,110,40), 110); pro.light(cv, 1450, 520, 600, (40,140,255), 150)
    pro.place(cv, dino, 560, 600, w=1050)
    pro.place(cv, wh, 1510, 540, w=830)
    g=np.zeros((1080,1920,4),np.uint8); a=np.clip((420-np.arange(1080))/420,0,1)**1.2*200; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    pro.title(cv,(960,150),'史上最重の動物は',130,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(960,960),'恐竜じゃない',190,anchor='mm',fill=(255,60,50),stroke=6)
    cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
    pro.save(cv,'/home/claude/ext/ext_thumb.jpg')
else:
    pro.W,pro.H=1080,1920
    cv=pro.background(P+'w_back.jpg', blur=22, dark=0.32, tint=(5,30,60), tint_a=0.55)
    pro.light(cv, 540, 700, 600, (255,110,40), 110); pro.light(cv, 540, 1250, 520, (40,140,255), 150)
    pro.place(cv, dino, 540, 720, w=1000)
    pro.place(cv, wh, 560, 1230, h=560)
    pro.title(cv,(540,300),'史上いちばん',120,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,440),'重いのは？',120,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,1660),'恐竜じゃない',150,anchor='mm',fill=(255,60,50),stroke=5)
    cv.convert('RGB').save('/home/claude/ext/ext_cover.jpg',quality=92)
    Image.open('/home/claude/ext/ext_cover.jpg').resize((360,640)).save('/home/claude/ext/still/cover_s.jpg')
