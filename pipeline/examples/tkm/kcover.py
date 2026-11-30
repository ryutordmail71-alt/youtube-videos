import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
pro.W, pro.H = 1080, 1920
from PIL import ImageDraw as D
P='/home/claude/tkm/ph/'
cv=pro.background(P+'iss024e006136.jpg', blur=1, dark=0.9, tint=(5,15,35), tint_a=0.2, cy=0.45, zoom=1.0)
pro.light(cv, 540, 1000, 560, (40,200,220), 130)
tg=pro.grade(pro.cutout(P+'t6.jpg'),1.35,1.25,1.15); tg=pro.rim(tg,(120,240,255),12,255,16)
pro.place(cv, tg, 560, 1050, w=1150)
pro.title(cv,(540,380),'クマムシ',200,anchor='mm',fill=(255,255,255),stroke=6,stroke_fill=(0,0,0))
pro.title(cv,(540,1560),'どこまで',140,anchor='mm',fill=(255,255,255),stroke=5)
pro.title(cv,(540,1740),'耐える？',170,anchor='mm',fill=(255,60,50),stroke=5)
cv=pro.vignette(cv,0.5)
cv.convert('RGB').save('/home/claude/tkm/tkm_cover.jpg',quality=92)
