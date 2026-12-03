import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
import numpy as np
from PIL import Image
P='/home/claude/prh/ph/'
cv=pro.background(P+'gobi.jpg', blur=26, dark=0.3, tint=(10,18,40), tint_a=0.6)
pro.light(cv, 540, 560, 560, (255,120,40), 120); pro.light(cv, 600, 1250, 480, (40,140,255), 120)
pa=pro.rim(pro.grade(pro.cutout(P+'para_art.jpg'),1.2,1.05,0.95),(255,140,60),10,255,14)
el=pro.rim(pro.grade(pro.cutout(P+'ele0.jpg'),1.15,1.1,1.05),(120,200,255),10,255,14)
pro.place(cv, pa, 540, 560, w=1060)
pro.place(cv, el, 620, 1230, w=700)
pro.title(cv,(540,950),'VS',180,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
pro.title(cv,(540,1600),'大きいのは',130,anchor='mm',fill=(255,255,255),stroke=5)
pro.title(cv,(540,1770),'どっち？',150,anchor='mm',fill=(255,60,50),stroke=5)
cv=pro.vignette(cv,0.5)
cv.convert('RGB').save('/home/claude/prh/prh_cover.jpg',quality=92)
cv.convert('RGB').resize((360,640)).save('/home/claude/prh/still/cover_s.jpg')
