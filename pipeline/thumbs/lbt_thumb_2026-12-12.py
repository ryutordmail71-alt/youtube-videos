import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image
P='/home/claude/lbt/ph/'
mode=sys.argv[1] if len(sys.argv)>1 else 'h'
ele=pro.cutout(P+'ele2.jpg'); ele=ele.crop((0,0,int(ele.width*0.74),ele.height)); a_=np.array(ele); h_=a_.shape[0]; f_=np.clip((h_-np.arange(h_))/(h_*0.18),0,1); a_[...,3]=(a_[...,3]*f_[:,None]).astype(np.uint8); ele=pro.grade(Image.fromarray(a_,'RGBA'),1.2,1.05,1.08); ele=pro.rim(ele,(255,140,70),10,230,14)
bea=pro.cutout(P+'hok1.jpg'); a_=np.array(bea); h_=a_.shape[0]; f_=np.clip((h_-np.arange(h_))/(h_*0.12),0,1); a_[...,3]=(a_[...,3]*f_[:,None]).astype(np.uint8); bea=pro.grade(Image.fromarray(a_,'RGBA'),1.25,1.05,1.25); bea=pro.rim(bea,(110,200,255),12,240,14)
if mode=='h':
    cv=pro.background(P+'gir2.jpg', blur=22, dark=0.3, tint=(30,20,10), tint_a=0.5)
    pro.light(cv, 520, 600, 640, (255,110,40), 120); pro.light(cv, 1450, 600, 600, (40,140,255), 150)
    pro.place(cv, ele, 520, 620, w=900)
    pro.place(cv, bea, 1480, 650, h=820, flip=True)
    g=np.zeros((1080,1920,4),np.uint8); a=np.clip((380-np.arange(1080))/380,0,1)**1.2*210; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
    pro.title(cv,(960,560),'VS',230,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
    pro.title(cv,(960,150),'猛獣16頭で決定戦',130,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(960,960),'最強はどっち？',180,anchor='mm',fill=(255,60,50),stroke=6)
    cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
    pro.save(cv,'/home/claude/lbt/lbt_thumb.jpg')
else:
    pro.W,pro.H=1080,1920
    cv=pro.background(P+'gir2.jpg', blur=22, dark=0.3, tint=(30,20,10), tint_a=0.5)
    pro.light(cv, 540, 760, 600, (255,110,40), 120); pro.light(cv, 540, 1300, 520, (40,140,255), 150)
    pro.place(cv, ele, 540, 760, w=980)
    pro.place(cv, bea, 560, 1300, h=600, flip=True)
    pro.title(cv,(540,300),'猛獣16頭',130,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,450),'トーナメント',120,anchor='mm',fill=(255,255,255),stroke=5)
    pro.title(cv,(540,1680),'最強はどっち？',130,anchor='mm',fill=(255,60,50),stroke=5)
    cv.convert('RGB').save('/home/claude/lbt/lbt_cover.jpg',quality=92)
