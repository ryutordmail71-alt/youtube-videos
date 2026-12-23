import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
OUT='/home/claude/w147/'
E0=Image.open(OUT+'th/eagle_cut.png'); E0=E0.crop(E0.getbbox()).transpose(Image.FLIP_LEFT_RIGHT)
F0=Image.open(OUT+'th/fox1_cut.png'); F0=F0.crop(F0.getbbox()).transpose(Image.FLIP_LEFT_RIGHT)
def sky(seed=1):
    yy=np.linspace(0,1,H)[:,None,None]
    top=np.array((10,20,60)); mid=np.array((120,50,110)); bot=np.array((255,140,50))
    c=np.where(yy<0.55, top+(mid-top)*(yy/0.55), mid+(bot-mid)*((yy-0.55)/0.45))
    img=Image.fromarray(np.broadcast_to(c,(H,W,3)).astype(np.uint8)).convert('RGBA')
    light(img,1350,820,330,(255,200,110),200); light(img,300,200,260,(80,120,255),110)
    neon_lines(img,cols=((255,120,60),(120,90,255)),n=4,seed=seed)
    light(img,1300,330,420,(255,225,170),150)
    return img
def cut(im,w,rim=(255,200,120)):
    s=w/im.width; im=im.resize((w,int(im.height*s)),Image.LANCZOS)
    a=im.getchannel('A'); edge=ImageChops.subtract(a,a.filter(ImageFilter.MinFilter(9))).filter(ImageFilter.GaussianBlur(5))
    rl=Image.new('RGBA',im.size,rim+(0,)); rl.putalpha(edge.point(lambda v:int(v*0.8))); im.alpha_composite(rl); return im
def fade_bottom(im,k=0.25):
    A=np.asarray(im.getchannel('A')).astype(np.float32); hh=A.shape[0]; A*=np.clip((hh-np.arange(hh)[:,None])/(hh*k),0,1); im.putalpha(Image.fromarray(A.astype(np.uint8))); return im
def scene(img, ew=1250, ex=720, ey=110, fw=560, fx=1060, fy=500):
    e=cut(E0,ew,(255,210,140)); f=fade_bottom(cut(F0,fw,(255,170,90)),0.3)
    place(img,f,fx,fy); place(img,e,ex,ey)
def horses(img):
    Lh=horse('charumera',440,rim_col=(255,190,120),tint=(255,170,100),tint_a=0.06)
    Rh=horse('hakase',440,rim_col=(140,170,255),tint=(160,150,255),tint_a=0.06)
    place(img,Lh,-20,H-Lh.height+20); place(img,Rh,W-Rh.width+20,H-Rh.height+20)
def put(img,t,x,y): img.alpha_composite(t,(x,y))
# A
img=sky(1); scene(img); horses(img); img=vignette(img,0.25)
put(img,metal_text('キツネごと',200,CHROME,rims=((20,20,40),(120,160,255),(5,5,15)),rim_w=(5,9,14),glow=(120,150,255),depth=16,depth_col=(30,30,70),seed=1,font=DELA),40,40)
put(img,metal_text('空へ!?',330,RED,rims=((80,10,10),(255,220,120),(20,5,0)),rim_w=(6,12,18),glow=(255,80,40),depth=22,depth_col=(100,20,0),seed=2,font=DELA,tilt=-0.05),60,300)
save(img,OUT+'thumbA.jpg')
# B
img=sky(2); scene(img); horses(img); img=vignette(img,0.25)
put(img,metal_text('ワシvsキツネ',170,GOLD,rims=((70,40,0),(255,255,255),(20,5,0)),rim_w=(5,9,14),glow=(255,170,60),depth=16,depth_col=(100,50,0),seed=3,font=DELA),40,50)
put(img,metal_text('勝つのは？',250,RED,rims=((80,10,10),(255,255,255),(20,5,0)),rim_w=(6,12,18),glow=(255,60,40),depth=22,depth_col=(100,20,0),seed=4,font=DELA,tilt=-0.04),50,300)
save(img,OUT+'thumbB.jpg')
# C
img=sky(3); scene(img); horses(img); img=vignette(img,0.25)
put(img,metal_text('空中で',200,CHROME,rims=((20,20,40),(120,160,255),(5,5,15)),rim_w=(5,9,14),glow=(120,150,255),depth=16,depth_col=(30,30,70),seed=5,font=DELA),60,40)
put(img,metal_text('8秒',420,GOLD,rims=((70,40,0),(255,60,60),(20,5,0)),rim_w=(7,13,20),glow=(255,120,40),depth=24,depth_col=(100,40,0),seed=6,font=DELA,tilt=-0.05),80,260)
save(img,OUT+'thumbC.jpg')
print('ok')
