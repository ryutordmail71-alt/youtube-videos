import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/aic')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw, ImageFilter
def base(spec,sat=1.1,br=.6):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=300):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0))
v=sys.argv[1]
if v=='A':
    img=base(('servers',4.0,.5,.5,1.0,1),br=.45); light(img,1350,420,560,(60,170,255),130); img=vignette(img,.35)
    t1=metal_text('AIの発見230万件',120,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
    t2=metal_text('本物は',150,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA,seed=2)
    t3=metal_text('何件？',260,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=3)
    img.alpha_composite(t1,(40,50)); img.alpha_composite(t2,(40,250)); img.alpha_composite(t3,(520,200)); horses(img)
elif v=='B':
    img=base(('lab2',4.0,.5,.5,1.0,1),br=.4); light(img,1400,500,560,(255,70,70),120); img=vignette(img,.4)
    t1=metal_text('230万件',190,CHROME,rims=BLUE_R,rim_w=(6,10,16),glow=(60,170,255),depth=18,depth_col=(10,30,70),font=DELA)
    t2=metal_text('→',150,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=12,depth_col=(10,30,70),font=DELA,seed=2)
    t3=metal_text('4件',300,RED,rims=RED_R,rim_w=(8,13,20),glow=(255,60,40),depth=26,depth_col=(100,15,0),font=DELA,seed=3)
    t4=metal_text('AIの発見、実験したら…',90,GOLD,rims=GOLD_R,rim_w=(4,7,11),glow=(255,170,40),depth=10,depth_col=(110,60,0),font=DELA,seed=4)
    t1,t2,t3=[t.crop(t.getbbox()) for t in (t1,t2,t3)]
    img.alpha_composite(t4,(40,40)); x=60; img.alpha_composite(t1,(x,260)); x+=t1.width+20; img.alpha_composite(t2,(x,300)); x+=t2.width+20; img.alpha_composite(t3,(min(x,W-t3.width-20),180)); horses(img)
else:
    img=base(('shark1',12.0,.5,.5,1.0,1),br=.5); light(img,1400,420,520,(60,200,255),120); img=vignette(img,.35)
    t1=metal_text('AIが見つけた',130,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
    t2=metal_text('サメの鼻',210,GOLD,rims=GOLD_R,rim_w=(7,12,18),glow=(255,170,40),depth=22,depth_col=(110,60,0),font=DELA,seed=2)
    t3=metal_text('の謎',150,RED,rims=RED_R,rim_w=(6,10,14),glow=(255,60,40),depth=16,depth_col=(100,15,0),font=DELA,seed=3)
    img.alpha_composite(t1,(40,50)); img.alpha_composite(t2,(30,220)); img.alpha_composite(t3,(60,470)); horses(img)
save(img,f'/home/claude/aic/thumb_{v}.jpg')
