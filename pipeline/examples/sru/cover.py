import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/sru')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
CW,CH=1080,1920
img=LC.get(('rock',8.0,.5,.5,1.0,1),0,CW,CH); img=ImageEnhance.Brightness(img).enhance(0.45).convert('RGBA')
def panel(spec,x,y,w,h):
    im=LC.get(spec,0,w,h).convert('RGBA'); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),30,fill=255); im.putalpha(m)
    img.alpha_composite(im,(x,y)); ImageDraw.Draw(img).rounded_rectangle((x,y,x+w,y+h),30,outline=(255,255,255),width=6)
t1=metal_text('子ザルと',160,CHROME,rims=((20,30,60),(60,170,255),(5,10,25)),rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
t2=metal_text('イノシシ',220,EMERALD,rims=((0,40,20),(200,255,220),(0,15,5)),rim_w=(7,12,18),glow=(40,255,150),depth=20,depth_col=(0,70,30),font=DELA,seed=2)
t3=metal_text('なぜ仲良し？',150,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(6,10,14),glow=(255,60,40),depth=16,depth_col=(100,15,0),font=DELA,seed=3)
for t in (t1,t2,t3): t.thumbnail((CW-40,500))
img.alpha_composite(t1,((CW-t1.width)//2,170)); img.alpha_composite(t2,((CW-t2.width)//2,360)); img.alpha_composite(t3,((CW-t3.width)//2,600))
panel(('rock',8.0,.5,.45,1.2,1),60,820,960,400); panel(('boar',0,.22,.68,2.6,1),60,1250,960,380)
Lh=horse('charumera',320,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); Rh=horse('hakase',320,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
place(img,Lh,0,CH-Lh.height-20); place(img,Rh,CW-Rh.width,CH-Rh.height-20)
img.convert('RGB').save('/home/claude/sru/cover_vertical.jpg',quality=90); print('ok')
