import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
from PIL import ImageEnhance
def base(photo,dx=0,bright=0.8):
    im=Image.open(photo).convert('RGB').resize((W,H))
    im=ImageEnhance.Brightness(im).enhance(bright); im=ImageEnhance.Contrast(im).enhance(1.15)
    img=im.convert('RGBA')
    return img
def horses(img,col=(120,220,255)):
    Lh=horse('charumera',430,rim_col=(255,200,120),tint=(255,190,110),tint_a=0.04)
    Rh=horse('hakase',430,rim_col=(140,200,255),tint=(150,170,255),tint_a=0.04)
    place(img,Lh,-20,H-Lh.height+20); place(img,Rh,W-Rh.width+20,H-Rh.height+20)
def shade_left(img,w=1100,a=200):
    g=np.zeros((H,W,4),np.uint8); g[...,3]=(np.clip(1-np.arange(W)/w,0,1)**1.3*a)[None,:].astype(np.uint8); img.alpha_composite(Image.fromarray(g,'RGBA'))
v=sys.argv[1]; out=f'/home/claude/stockv/th/thumb_{v}.jpg'
if v=='A':
    ph=base('/home/claude/stockv/th/puppy.jpg',bright=0.9); img=Image.new('RGBA',(W,H),(150,70,90,255)); img.alpha_composite(ph,(380,0)); shade_left(img,1250,225)
    light(img,1350,380,420,(60,200,255),90)
    horses(img)
    t1=metal_text('犬の脳は',150,CHROME,rims=((20,30,60),(40,180,255),(5,10,20)),rim_w=(5,8,12),glow=(40,170,255),depth=12,depth_col=(10,30,70),seed=1,font=DELA)
    t2=metal_text('0.2秒',330,RED,rims=((80,10,10),(255,255,255),(20,5,0)),rim_w=(7,10,16),glow=(255,60,40),depth=22,depth_col=(100,10,10),seed=3,font=DELA,tilt=-0.06)
    t3=metal_text('で表情に反応',140,EMERALD,rims=((5,40,20),(255,255,255),(0,15,5)),rim_w=(5,8,12),glow=(40,255,140),depth=12,depth_col=(0,60,30),seed=2,font=DELA)
    img.alpha_composite(t1,(40,10)); img.alpha_composite(t2,(10,180)); img.alpha_composite(t3,(40,560))
elif v=='B':
    ph=base('/home/claude/stockv/th/lab.jpg',bright=0.95); img=Image.new('RGBA',(W,H),(20,90,160,255)); img.alpha_composite(ph,(420,0))
    shade_left(img,1250,225)
    horses(img)
    t1=metal_text('犬には',150,CHROME,rims=((40,30,10),(255,210,90),(10,5,0)),rim_w=(5,8,12),glow=(255,200,80),depth=12,depth_col=(60,40,0),seed=1,font=DELA)
    t2=metal_text('顔の半分で',200,GOLD,rims=((70,40,0),(255,255,255),(15,10,0)),rim_w=(6,9,14),glow=(255,200,60),depth=16,depth_col=(90,50,0),seed=2,font=DELA)
    t3=metal_text('バレてる',260,RED,rims=((80,10,10),(255,255,255),(20,5,0)),rim_w=(7,10,16),glow=(255,60,40),depth=20,depth_col=(100,10,10),seed=3,font=DELA,tilt=-0.06)
    img.alpha_composite(t1,(40,0)); img.alpha_composite(t2,(20,200)); img.alpha_composite(t3,(20,470))
elif v=='C':
    img=base('/home/claude/stockv/th/brown.jpg',bright=0.8); shade_left(img,1200,215)
    light(img,1400,400,450,(180,90,255),80)
    horses(img)
    t1=metal_text('犬は何秒で',170,CHROME,rims=((40,10,60),(190,90,255),(10,0,20)),rim_w=(5,8,12),glow=(180,80,255),depth=12,depth_col=(40,10,70),seed=1,font=DELA)
    t2=metal_text('気持ちが',190,EMERALD,rims=((5,40,20),(255,255,255),(0,15,5)),rim_w=(5,9,13),glow=(40,255,140),depth=14,depth_col=(0,60,30),seed=2,font=DELA)
    t3=metal_text('わかる？',270,RED,rims=((80,10,10),(255,255,255),(20,5,0)),rim_w=(7,10,16),glow=(255,60,40),depth=20,depth_col=(100,10,10),seed=3,font=DELA,tilt=-0.05)
    img.alpha_composite(t1,(30,10)); img.alpha_composite(t2,(40,240)); img.alpha_composite(t3,(30,500))
img=vignette(img,0.15); save(img,out); print(out)
