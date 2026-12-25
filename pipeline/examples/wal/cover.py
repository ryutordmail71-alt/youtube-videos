import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/wal')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance
CW,CH=1080,1920
img=LC.get(('wal1',1.0,.33,.5,1.0,1),0,CW,CH); img=ImageEnhance.Brightness(img).enhance(0.85).convert('RGBA')
t1=metal_text('4万2000年前',150,CHROME,rims=((20,30,60),(60,170,255),(5,10,25)),rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
t2=metal_text('舟に乗った',220,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(7,12,18),glow=(255,60,40),depth=20,depth_col=(100,15,0),font=DELA,seed=2)
t1.thumbnail((CW-40,400)); t2.thumbnail((CW-30,500))
img.alpha_composite(t1,((CW-t1.width)//2,200)); img.alpha_composite(t2,((CW-t2.width)//2,400))
Lh=horse('charumera',460,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); Rh=horse('hakase',460,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
place(img,Lh,0,CH-Lh.height-120); place(img,Rh,CW-Rh.width,CH-Rh.height-120)
img.convert('RGB').save('/home/claude/wal/cover_vertical.jpg',quality=90); print('ok')
