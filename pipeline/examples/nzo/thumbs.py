import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/nzo')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image, ImageDraw
def base(spec,sat=1.2,br=.9):
    im=LC.get(spec,0,W,H)
    im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=400):
    L=horse('charumera',h,rim_col=(140,220,255),tint=(140,180,255),tint_a=.04); R=horse('hakase',h,rim_col=(200,150,255),tint=(170,150,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
def plate(img,text,x,y):
    d=ImageDraw.Draw(img); f=F(FONT,64); w=d.textlength(text,font=f)
    d.rounded_rectangle((x,y,x+w+60,y+100),18,fill=(200,20,30,235),outline=(255,255,255),width=5); d.text((x+30,y+50),text,font=f,fill='white',anchor='lm')
BLUE_R=((10,30,60),(90,200,255),(5,10,25)); PURP_R=((40,0,60),(220,140,255),(15,0,25))
v=sys.argv[1]
if v=='A':
    img=base(('eye1',3.0,.5,.45,1.15,1),br=.75,sat=1.1); light(img,960,500,520,(60,120,255),70); img=vignette(img,.35)
    t1=metal_text('科学でも',200,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(80,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('解けない謎',250,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(7,12,18),glow=(255,50,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(W//2-t1.width//2,10)); img.alpha_composite(t2,(W//2-t2.width//2,560)); plate(img,'20選',1560,40); horses(img,360)
elif v=='B':
    img=base(('dogyawn2',8.8,.5,.40,1.0,1),br=.95); light(img,350,250,460,(150,80,255),110); img=vignette(img,.3)
    t1=metal_text('あくびの理由',170,CHROME,rims=PURP_R,rim_w=(5,9,14),glow=(200,120,255),depth=14,depth_col=(40,10,70),font=DELA)
    t2=metal_text('まだ不明',260,GOLD,rims=((90,50,0),(255,255,255),(30,15,0)),rim_w=(7,12,18),glow=(255,190,60),depth=22,depth_col=(110,60,0),font=DELA,seed=2)
    img.alpha_composite(t1,(30,20)); img.alpha_composite(t2,(30,250)); plate(img,'謎20選',1440,40); horses(img,380)
else:
    img=base(('giraffe1',4.0,.66,.30,1.5,1),br=.85); light(img,500,400,520,(255,60,60),90); light(img,1500,300,420,(60,200,255),100); img=vignette(img,.35)
    t1=metal_text('1位は',200,CHROME,rims=BLUE_R,rim_w=(5,9,14),glow=(80,170,255),depth=16,depth_col=(10,30,70),font=DELA)
    t2=metal_text('誰も知らない',210,EMERALD,rims=((0,50,20),(255,255,255),(5,20,10)),rim_w=(6,11,16),glow=(60,255,140),depth=20,depth_col=(0,70,30),font=DELA,seed=2)
    img.alpha_composite(t1,(40,20)); img.alpha_composite(t2,(40,280)); plate(img,'科学の謎20選',1220,40); horses(img,380)
save(img,f'/home/claude/nzo/thumb_{v}.jpg')
