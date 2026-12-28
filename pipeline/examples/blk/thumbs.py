import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/blk')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
def base(spec,sat=1.15,br=.7):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=360):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0))
def crop(t): return t.crop(t.getbbox())
v=sys.argv[1]
if v=='A':
    img=base(('stare',5.0,.5,.36,1.0,1),br=.75); img=vignette(img,.3)
    t1=crop(metal_text('猫と目が合ったら',170,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('じっと見る？',330,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=22,depth_col=(100,15,0),font=DELA,seed=2))
    t1.thumbnail((1200,300)); t2.thumbnail((1200,320))
    img.alpha_composite(t1,(40,40)); img.alpha_composite(t2,(30,60+t1.height)); horses(img)
elif v=='B':
    img=base(('blink2',13.0,.62,.45,1.6,1),br=.8); img=vignette(img,.3)
    t1=crop(metal_text('猫に好かれる人は',160,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('ゆっくり',250,EMERALD if 'EMERALD' in globals() else CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,220,160),depth=14,depth_col=(10,50,40),font=DELA,seed=2))
    t3=crop(metal_text('まばたき',330,GOLD,rims=GOLD_R,rim_w=(7,12,18),glow=(255,170,40),depth=24,depth_col=(110,60,0),font=DELA,seed=3))
    for t in (t1,t2,t3): t.thumbnail((1200,330))
    img.alpha_composite(t1,(40,40)); img.alpha_composite(t2,(40,60+t1.height)); img.alpha_composite(t3,(250,80+t1.height+t2.height)); horses(img)
else:
    img=base(('stern',4.0,.5,.6,1.0,1),br=.75); img=vignette(img,.3)
    t1=crop(metal_text('猫が近づく',230,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA))
    t2=crop(metal_text('目の合わせ方',290,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2))
    for t in (t1,t2): t.thumbnail((1220,320))
    img.alpha_composite(t1,(40,50)); img.alpha_composite(t2,(30,80+t1.height)); horses(img)
save(img,f'/home/claude/blk/thumb_{v}.jpg')
