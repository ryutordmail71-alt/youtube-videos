import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/rcf/ph/'
cv=pro.background(P+'drop.jpg', blur=20, dark=0.36, tint=(30,12,5), tint_a=0.5, cx=0.35)
pro.light(cv, 480, 430, 600, (255,110,40), 120); pro.light(cv, 1450, 430, 600, (40,140,255), 130)
from PIL import ImageEnhance
L=Image.open(P+'drop.jpg').convert('RGB'); sc=1080*1.1/L.height; L=L.resize((int(L.width*sc),int(L.height*sc))); L=L.crop((int(L.width*0.18),60,int(L.width*0.18)+1000,1140))
L=ImageEnhance.Contrast(ImageEnhance.Color(L).enhance(1.15)).enhance(1.15); L=ImageEnhance.Brightness(L).enhance(0.9)
m=np.clip((1000-np.arange(1000))/330,0,1)**1.2*255; mask=Image.fromarray(np.tile(m.astype(np.uint8),(1080,1)))
cv.paste(L.convert('RGBA'),(0,0),mask)
jt=pro.grade(pro.cutout(P+'jet_sky.jpg'),1.15,1.05,1.1); jt=pro.rim(jt,(120,200,255),10,255,14)
jt.save('still/jt_cut.png')
pro.place(cv, jt, 1430, 420, w=1050, rot=-18)
g=np.zeros((1080,1920,4),np.uint8); a=np.clip((np.arange(1080)-600)/330,0,1)**1.3*235; g[...,3]=a[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(960,430),'VS',220,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
f=pro.BLACK(160)
parts=[('力は ',(255,255,255)),('何倍',(255,60,50)),('ちがう？',(255,255,255))]
tw=sum(D.Draw(cv).textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,940),t,160,anchor='lm',fill=c,stroke=5,stroke_fill=(0,0,0)); x+=D.Draw(cv).textlength(t,font=f)
cv=pro.vignette(cv,0.55); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/rcf/rcf_thumb.jpg')
