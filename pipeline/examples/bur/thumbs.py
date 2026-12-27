import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/bur')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
def base(spec,sat=1.15,br=.7):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=300):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0))
def crop(t): return t.crop(t.getbbox())
v=sys.argv[1]
if v=='A':
    img=base(('shake1',4.0,.32,.5,1.1,1)); img=vignette(img,.3)
    t1=crop(metal_text('犬のブルブル',120,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('1秒に何回？',190,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=22,depth_col=(100,15,0),font=DELA,seed=2))
    img.alpha_composite(t1,(50,60)); img.alpha_composite(t2,(40,60+t1.height+30)); horses(img)
elif v=='B':
    img=base(('hamster',4.0,.5,.5,1.0,1),br=.75); img=vignette(img,.3)
    t1=crop(metal_text('ネズミの',130,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('ブルブル',150,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA,seed=2))
    t3=crop(metal_text('1秒29回',220,GOLD,rims=GOLD_R,rim_w=(7,12,18),glow=(255,170,40),depth=24,depth_col=(110,60,0),font=DELA,seed=3))
    img.alpha_composite(t1,(50,50)); img.alpha_composite(t2,(50,60+t1.height)); img.alpha_composite(t3,(40,90+t1.height+t2.height)); horses(img)
else:
    img=base(('shake1',4.0,.45,.5,1.1,1)); img=vignette(img,.3)
    t1=crop(metal_text('小さいほど',140,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('速い！',230,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2))
    t3=crop(metal_text('クマ4回→ネズミ29回',90,GOLD,rims=GOLD_R,rim_w=(4,7,11),glow=(255,170,40),depth=10,depth_col=(110,60,0),font=DELA,seed=3))
    img.alpha_composite(t1,(50,60)); img.alpha_composite(t2,(40,80+t1.height)); t3.thumbnail((1250,200)); img.alpha_composite(t3,(330,H-t3.height-40)); horses(img)
save(img,f'/home/claude/bur/thumb_{v}.jpg')
