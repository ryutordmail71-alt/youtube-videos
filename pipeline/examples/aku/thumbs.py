import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/ak')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
def base(spec,sat=1.15,br=.7):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=360):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0))
def crop(t):
    a=t.split()[-1].point(lambda v:255 if v>90 else 0); return t.crop(a.getbbox())
def fit(t,w,h):
    k=min(w/t.width,h/t.height); return t.resize((int(t.width*k),int(t.height*k)),Image.LANCZOS)
v=sys.argv[1]
if v=='A':
    img=base(('wolf',0.8,.45,.45,1.0,1),br=.8); img=vignette(img,.3)
    t1=crop(metal_text('叱ったら犬が',170,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('あくび',300,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=22,depth_col=(100,15,0),font=DELA,seed=2))
    t3=crop(metal_text('眠いから？',190,GOLD,rims=GOLD_R,rim_w=(6,10,16),glow=(255,170,40),depth=18,depth_col=(110,60,0),font=DELA,seed=3))
    t1=fit(t1,640,170); t2=fit(t2,600,230); t3=fit(t3,600,170)
    img.alpha_composite(t1,(40,40)); img.alpha_composite(t2,(50,50+t1.height)); img.alpha_composite(t3,(60,60+t1.height+t2.height)); horses(img,320)
elif v=='B':
    img=base(('pug',18.6,.5,.42,1.15,1),br=.8); img=vignette(img,.3)
    t1=crop(metal_text('犬のあくびは',170,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('緊張のサイン？',260,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=22,depth_col=(100,15,0),font=DELA,seed=2))
    t1=fit(t1,900,180); t2=fit(t2,1200,230)
    img.alpha_composite(t1,((W-t1.width)//2,30)); img.alpha_composite(t2,((W-t2.width)//2,H-t2.height-40)); horses(img,300)
else:
    img=base(('yawnv',2.2,.62,.3,1.0,1),br=.8); img=vignette(img,.3)
    t1=crop(metal_text('叱られた犬の',170,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('あくびの',220,EMERALD if 'EMERALD' in globals() else CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,220,160),depth=14,depth_col=(10,50,40),font=DELA,seed=2))
    t3=crop(metal_text('正体',300,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=22,depth_col=(100,15,0),font=DELA,seed=3))
    t1=fit(t1,640,170); t2=fit(t2,560,190); t3=fit(t3,520,260)
    img.alpha_composite(t1,(40,40)); img.alpha_composite(t2,(50,50+t1.height)); img.alpha_composite(t3,(80,60+t1.height+t2.height)); horses(img,320)
save(img,f'/home/claude/ak/thumb_{v}.jpg')
