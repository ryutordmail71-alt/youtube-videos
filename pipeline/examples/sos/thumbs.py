import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/sos')
from neon import *
import lib_clip as LC, creat
from PIL import ImageEnhance, Image
def base(spec,sat=1.1,br=.6):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=330):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0))
v=sys.argv[1]
if v=='A':
    img=base(('rice2',2.0,.5,.5,1.0,1),br=.5); light(img,1350,560,520,(255,190,80),120); light(img,350,250,500,(60,150,255),90); img=vignette(img,.35)
    r=creat.rice(520); place(img,r,1180,520); ik=creat.ikaria(560); place(img,ik,1150,680)
    t1=metal_text('人類の祖先は',150,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('米粒サイズ',200,GOLD,rims=GOLD_R,rim_w=(7,12,18),glow=(255,170,40),depth=24,depth_col=(110,60,0),font=DELA,seed=2)
    img.alpha_composite(t1,(50,50)); img.alpha_composite(t2,(30,250)); horses(img,320)
elif v=='B':
    img=base(('fish2',4.0,.5,.5,1.0,1),br=.45); light(img,1350,420,560,(255,210,110),130); light(img,300,300,480,(60,160,255),90); img=vignette(img,.4)
    hd=creat.head_top(820,eyes=4,glow=1); place(img,hd,1060,260)
    t1=metal_text('人類の祖先',160,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('目が4つ',230,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(50,60)); img.alpha_composite(t2,(40,280)); horses(img,320)
else:
    img=base(('ruler',4.0,.5,.5,1.0,1),br=.45); light(img,1400,400,520,(255,60,60),110); img=vignette(img,.35)
    r=creat.rice(420); place(img,r,1250,430)
    t1=metal_text('人類の祖先',160,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('何mm？',240,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(50,60)); img.alpha_composite(t2,(40,280)); horses(img,320)
save(img,f'/home/claude/sos/thumb_{v}.jpg')
