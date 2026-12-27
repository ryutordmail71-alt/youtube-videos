import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/sru')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw, ImageFilter
def base(spec,sat=1.1,br=.6):
    im=LC.get(spec,0,W,H); im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=330):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
def panel(img,spec,x,y,w,h,col):
    im=LC.get(spec,0,w,h); im=ImageEnhance.Brightness(im).enhance(1.05).convert('RGBA')
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),28,fill=255); im.putalpha(m)
    light(img,x+w//2,y+h//2,int(w*0.7),col,110); img.alpha_composite(im,(x,y)); ImageDraw.Draw(img).rounded_rectangle((x,y,x+w,y+h),28,outline=(255,255,255),width=6)
BLUE_R=((20,30,60),(60,170,255),(5,10,25)); RED_R=((80,10,10),(255,240,220),(25,5,0)); GOLD_R=((60,30,0),(255,250,220),(25,10,0)); EM_R=((0,40,20),(200,255,220),(0,15,5))
v=sys.argv[1]
if v=='A':
    img=base(('rock',3.0,.5,.5,1.0,1),br=.3).filter(ImageFilter.GaussianBlur(14)); img=vignette(img,.4)
    panel(img,('rock',8.0,.5,.45,1.4,1),1060,90,620,440,(255,190,80)); panel(img,('boar',0,.22,.68,2.6,1),1240,470,620,400,(80,220,140))
    t1=metal_text('子ザルとイノシシ',120,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
    t2=metal_text('4日目に',210,GOLD,rims=GOLD_R,rim_w=(7,12,18),glow=(255,170,40),depth=22,depth_col=(110,60,0),font=DELA,seed=2)
    t3=metal_text('何が起きた？',130,RED,rims=RED_R,rim_w=(6,10,14),glow=(255,60,40),depth=16,depth_col=(100,15,0),font=DELA,seed=3)
    img.alpha_composite(t1,(40,50)); img.alpha_composite(t2,(30,220)); img.alpha_composite(t3,(40,470)); horses(img,300)
elif v=='B':
    img=base(('rock',6.0,.5,.5,1.0,1),br=.45); light(img,1400,500,560,(255,200,120),110); img=vignette(img,.4)
    panel(img,('boar',0,.22,.68,2.6,1),1100,330,740,420,(80,220,140))
    t1=metal_text('子ザルと',140,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
    t2=metal_text('イノシシ',220,EMERALD,rims=EM_R,rim_w=(7,12,18),glow=(40,255,150),depth=22,depth_col=(0,70,30),font=DELA,seed=2)
    t3=metal_text('なぜ仲良し？',140,RED,rims=RED_R,rim_w=(6,10,14),glow=(255,60,40),depth=16,depth_col=(100,15,0),font=DELA,seed=3)
    img.alpha_composite(t1,(40,40)); img.alpha_composite(t2,(30,200)); img.alpha_composite(t3,(40,460)); horses(img,300)
else:
    img=base(('mama',3.0,.5,.45,1.0,1),br=.4); light(img,1400,380,520,(120,180,255),110); img=vignette(img,.4)
    panel(img,('rock',8.0,.5,.45,1.4,1),1180,110,600,400,(120,180,255)); panel(img,('boar',0,.22,.68,2.6,1),1240,540,600,330,(120,180,255))
    t1=metal_text('2匹とも',150,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA)
    t2=metal_text('ひとりぼっち',190,RED,rims=RED_R,rim_w=(7,12,18),glow=(255,60,40),depth=22,depth_col=(100,15,0),font=DELA,seed=2)
    t3=metal_text('だった',140,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(60,170,255),depth=14,depth_col=(10,30,70),font=DELA,seed=3)
    img.alpha_composite(t1,(40,50)); img.alpha_composite(t2,(30,230)); img.alpha_composite(t3,(40,470)); horses(img,300)
save(img,f'/home/claude/sru/thumb_{v}.jpg')
