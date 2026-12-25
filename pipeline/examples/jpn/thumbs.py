import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs/neon'); sys.path.insert(0,'/home/claude/jpn')
from neon import *
import lib_clip as LC
from PIL import ImageEnhance, Image
def base(spec,flip=False,sat=1.25,br=.95):
    im=LC.get(spec,0,W,H)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(br)).enhance(sat)).enhance(1.15); return im.convert('RGBA')
def horses(img,h=430):
    L=horse('charumera',h,rim_col=(255,200,120),tint=(255,190,110),tint_a=.04); R=horse('hakase',h,rim_col=(140,200,255),tint=(150,170,255),tint_a=.04)
    place(img,L,-20,H-L.height+30); place(img,R,W-R.width+20,H-R.height+30)
v=sys.argv[1]; T={'A':15.6}
if v=='A':
    img=base(('snow1',float(sys.argv[2]) if len(sys.argv)>2 else 15.4,.60,.33,1.32,1),br=1.12,sat=1.45); light(img,1550,250,480,(40,150,255),90); img=vignette(img,.15)
    t1=metal_text('世界で',230,CHROME,rims=((20,30,60),(60,170,255),(5,10,25)),rim_w=(5,9,14),glow=(60,170,255),depth=18,depth_col=(10,30,70),font=DELA)
    t2=metal_text('日本だけ',262,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(7,12,18),glow=(255,60,40),depth=24,depth_col=(100,15,0),font=DELA,seed=2)
    img.alpha_composite(t1,(1370-t1.width//2,50)); img.alpha_composite(t2,(W-t2.width+14,320)); horses(img,400)
elif v=='B':
    img=base(('@musasabi_1',0,.40,.52,1.5,1),br=1.1); light(img,350,300,480,(60,230,130),110); light(img,1600,300,420,(150,80,255),110); img=vignette(img,.35)
    t1=metal_text('日本にしか',185,CHROME,rims=((10,50,30),(60,240,140),(5,20,10)),rim_w=(5,9,14),glow=(60,240,140),depth=16,depth_col=(10,60,30),font=DELA)
    t2=metal_text('いない顔',235,EMERALD,rims=((0,50,20),(255,255,255),(5,20,10)),rim_w=(6,11,16),glow=(60,255,140),depth=20,depth_col=(0,70,30),font=DELA,seed=2)
    img.alpha_composite(t1,(0,10)); img.alpha_composite(t2,(0,230)); horses(img,400)
else:
    a=base(('snow1',15.4,.45,.36,1.1,1)); b=base(('uk',3,.5,.5,1.0,1),sat=1.0,br=.6); m=Image.new('L',(W,H),0)
    from PIL import ImageDraw, ImageFilter
    ImageDraw.Draw(m).polygon([(1060,0),(W,0),(W,H),(860,H)],fill=255); img=a; img.paste(b,(0,0),m); ImageDraw.Draw(img).line([(1060,0),(860,H)],fill=(255,255,255,255),width=14); light(img,300,700,480,(255,60,60),130); light(img,1500,500,460,(60,120,255),120); img=vignette(img,.3)
    t1=metal_text('日本',200,CHROME,glow=(255,80,80),font=DELA); t2=metal_text('39種',300,RED,rims=((80,10,10),(255,240,220),(25,5,0)),rim_w=(7,12,18),glow=(255,60,40),depth=24,font=DELA,seed=2)
    t3=metal_text('英国',200,CHROME,rims=((20,30,60),(60,170,255),(5,10,25)),glow=(60,170,255),depth_col=(10,30,70),font=DELA); t4=metal_text('0種',330,CHROME,rims=((20,30,60),(60,170,255),(5,10,25)),rim_w=(7,12,18),glow=(60,170,255),depth=24,depth_col=(10,30,70),font=DELA)
    for t,x,y in ((t1,480,20),(t2,480,330),(t3,1440,20),(t4,1440,310)): img.alpha_composite(t,(max(0,x-t.width//2),y))
    horses(img,360)
save(img,f'/home/claude/jpn/thumb_{v}.jpg')
