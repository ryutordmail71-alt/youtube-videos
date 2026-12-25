import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/wal')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image
def base(spec,sat=1.25,br=.95):
    im=LC.get(spec,0,W,H)
    im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=400):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
v=sys.argv[1]
BLUE_R=((20,30,60),(60,170,255),(5,10,25))
if v=='A':
    img=base(('wal1',1.0,.45,.5,1.0,1),br=1.05,sat=1.3); light(img,1500,200,520,(40,150,255),90); img=vignette(img,.25)
    t1=metal_text('4万2000年前',120,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('舟に乗った',205,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(W-t1.width-20,40)); img.alpha_composite(t2,(W-t2.width,260)); horses(img,380)
elif v=='B':
    img=base(('wal1',1.0,.45,.5,1.0,1),br=1.0,sat=1.2); light(img,1500,250,520,(255,60,60),110); light(img,1700,700,420,(60,120,255),90); img=vignette(img,.3)
    t1=metal_text('生きた',210,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=18,depth_col=(10,30,70),font=DELA)
    t2=metal_text('冷蔵庫！？',215,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(W-t1.width-40,30)); img.alpha_composite(t2,(W-t2.width,290)); horses(img,380)
else:
    img=base(('@agile_11',0,.62,.42,1.0,1),br=1.05,sat=1.25); light(img,1500,250,520,(60,230,130),100); img=vignette(img,.3)
    t1=metal_text('人類初の',200,CHROME,rims=((10,50,30),(60,240,140),(5,20,10)),rim_w=(5,9,14),glow=(60,240,140),depth=16,depth_col=(10,60,30),font=DELA)
    t2=metal_text('船客',300,EMERALD,rims=((0,50,20),(255,255,255),(5,20,10)),rim_w=(7,12,18),glow=(60,255,140),depth=24,depth_col=(0,70,30),font=DELA,seed=2)
    img.alpha_composite(t1,(W-t1.width-40,40)); img.alpha_composite(t2,(W-t2.width-60,280)); horses(img,380)
save(img,f'/home/claude/wal/thumb_{v}.jpg')
