import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
import numpy as np
from PIL import Image, ImageEnhance
P='/home/claude/rcf/ph/'
cv=pro.background(P+'jet_sky.jpg', blur=26, dark=0.3, tint=(5,20,45), tint_a=0.6)
L=Image.open(P+'drop.jpg').convert('RGB'); sc=1080/L.width*1.5; L=L.resize((int(L.width*sc),int(L.height*sc))); L=L.crop((250,0,1330,900))
L=ImageEnhance.Contrast(ImageEnhance.Color(L).enhance(1.15)).enhance(1.15)
m=np.clip((900-np.arange(900))/280,0,1)**1.2*255; cv.paste(L.convert('RGBA'),(0,0),Image.fromarray(np.tile(m.astype(np.uint8)[:,None],(1,1080))))
pro.light(cv, 540, 1250, 520, (40,140,255), 130)
jt=pro.rim(pro.grade(pro.cutout(P+'jet_sky.jpg'),1.15,1.05,1.1),(120,200,255),10,255,14)
pro.place(cv, jt, 560, 1180, w=1000, rot=-18)
pro.title(cv,(540,860),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
pro.title(cv,(540,1600),'体にかかる力',120,anchor='mm',fill=(255,255,255),stroke=5)
pro.title(cv,(540,1760),'何倍ちがう？',130,anchor='mm',fill=(255,60,50),stroke=5)
cv.convert('RGB').save('/home/claude/rcf/rcf_cover.jpg',quality=92)
Image.open('/home/claude/rcf/rcf_cover.jpg').resize((360,640)).save('/home/claude/rcf/still/cover_s.jpg')
