import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
import numpy as np
from PIL import Image, ImageDraw as D
P='/home/claude/tvb/ph/'
cv=pro.background(P+'f2.jpg', blur=26, dark=0.35, tint=(8,18,30), tint_a=0.55)
pro.light(cv, 540, 450, 480, (40,140,255), 120); pro.light(cv, 540, 1450, 480, (255,90,30), 120)
bear=pro.grade(pro.cutout(P+'b1.jpg'),1.2,1.05,1.25); bear=pro.rim(bear,(120,200,255),12,255,14)
tig=pro.grade(pro.cutout(P+'t4.jpg'),1.15,1.1,1.05); tig=pro.rim(tig,(255,130,60),12,255,14)
pro.place(cv, bear, 540, 470, h=760)
pro.place(cv, tig, 560, 1480, w=1100)
pro.title(cv,(540,950),'VS',200,anchor='mm',grad=((255,255,255),(185,200,215)),stroke=6,stroke_fill=(10,15,25))
pro.title(cv,(540,1800),'勝つのは',120,anchor='rm',fill=(255,255,255),stroke=5)
pro.title(cv,(560,1800),'どっち？',120,anchor='lm',fill=(255,60,50),stroke=5)
cv.convert('RGB').save('/home/claude/tvb/tvb_cover.jpg',quality=92)
