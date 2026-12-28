import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/blk')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
CW,CH=1080,1920
img=LC.get(('stare',5.0,.5,.4,1.0,1),0,CW,CH); img=ImageEnhance.Brightness(img).enhance(0.45).convert('RGBA')
light(img,540,1000,600,(60,170,255),120)
B=((20,30,60),(60,170,255),(5,10,25)); Rr=((80,10,10),(255,240,220),(25,5,0))
t1=metal_text('猫と目が',170,CHROME,rims=B,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
t2=metal_text('合ったら',170,CHROME,rims=B,rim_w=(6,10,16),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA,seed=2)
t3=metal_text('じっと見る？',200,RED,rims=B,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA,seed=3)
t4=metal_text('正解はまばたき',140,GOLD,rims=Rr,rim_w=(8,13,20),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=4)
y=200
for t in (t1,t2,t3,t4):
    t.thumbnail((CW-40,600)); img.alpha_composite(t,((CW-t.width)//2,y)); y+=t.height+20
Lh=horse('charumera',360,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); Rh=horse('hakase',360,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
place(img,Lh,0,CH-Lh.height-30); place(img,Rh,CW-Rh.width,CH-Rh.height-30)
img.convert('RGB').save('/home/claude/blk/cover_vertical.jpg',quality=90); print('ok')
