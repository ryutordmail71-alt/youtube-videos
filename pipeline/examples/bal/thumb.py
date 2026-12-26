import sys; sys.argv=['x','main']
import show; from show import *; import world
show.W,show.H=1280,720; r=R(1280,720,2)
D_=[f for f in os.listdir('/home/claude/yvq/assets/fonts') if 'Dela' in f]; FN='/home/claude/yvq/assets/fonts/'+(D_[0] if D_ else 'MPLUSRounded1c-ExtraBold.ttf')
def T(im,xy,s,sz,fill,a='la'):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FN,sz); x,y=xy
    for k in range(9,0,-1): d.text((x+k,y+k),s,font=f,fill=(70,6,12),stroke_width=16,stroke_fill=(70,6,12),anchor=a)
    d.text(xy,s,font=f,fill=fill,stroke_width=16,stroke_fill='white',anchor=a); d.text(xy,s,font=f,fill=fill,anchor=a)
CR=(178,16,34)
def shot(n,by,eye,tgt,fov,hs=1.62,sph=(),rot=0,**k):
    g=rig(n,by,.4,hrot=rot); return Image.fromarray(r.draw(eye,tgt,fov,bal=g['bal'],clus=g['clus'],lines=g['lines'],boxes=g['boxes'],boards=g['boards'],shc=(0,by+3,0),shr=9,sph=sph,haze=.0008,**k).copy())
a=shot(50000,62,(1.6,60.9,9.6),(-1.9,64.7,0),52); T(a,(52,70),'何個で',150,CR); T(a,(52,262),'飛ぶ？',190,CR); a.save('thumb_A.jpg',quality=93)
b=shot(10,0,(.5,1.3,6.0),(-1.45,1.75,0),36); T(b,(48,60),'10個',150,(30,60,170)); T(b,(48,250),'→ 無理',150,CR); T(b,(48,470),'何個いる？',118,CR); b.save('thumb_B.jpg',quality=93)
c=shot(50000,34,(1.0,37.6,6.6),(-1.35,34.8,0),42,sph=carrot(-1.05,34.95,.75,3.4,math.pi+.35,.25),rot=-.16); T(c,(48,60),'ニンジン',138,CR); T(c,(48,236),'1本で落ちた',112,CR); c.save('thumb_C.jpg',quality=93)
o=Image.new('RGB',(1920,360)); [o.paste(x.resize((640,360)),(640*i,0)) for i,x in enumerate((a,b,c))]; o.save('/tmp/th.jpg',quality=90)
