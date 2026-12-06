import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W,H=1080,1920
src=Image.open('/home/claude/youtube-videos/assets/photos/maboroshi-eki/05.jpg').convert('RGB')
s=max(W/src.width,H/src.height)*1.05; im=src.resize((int(src.width*s),int(src.height*s)),Image.LANCZOS)
x=(im.width-W)//2; im=im.crop((x,0,x+W,H))
im=ImageEnhance.Contrast(im).enhance(1.25); im=ImageEnhance.Color(im).enhance(0.6); im=ImageEnhance.Brightness(im).enhance(0.5)
cv=Image.blend(im,Image.new('RGB',im.size,(10,30,70)),0.35).convert('RGBA')
def light(x,y,r,col,a):
    g=Image.new('RGBA',cv.size,(0,0,0,0)); ImageDraw.Draw(g).ellipse((x-r,y-r,x+r,y+r),fill=col+(a,)); cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(r*0.6)))
light(540,820,240,(200,225,255),140); light(540,820,80,(255,255,255),190)
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H); al=np.maximum(np.clip(1-yy/700,0,1),np.clip((yy-1250)/500,0,1))**1.2*220; g[...,3]=al[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
def T(xy,t,sz,fill=(255,255,255),st=(10,15,25)):
    f=pro.BLACK(sz); l=Image.new('RGBA',cv.size,(0,0,0,0)); sh=Image.new('RGBA',cv.size,(0,0,0,0))
    ImageDraw.Draw(sh).text((xy[0]+5,xy[1]+8),t,font=f,fill=(0,0,0,230),anchor='mm',stroke_width=14,stroke_fill=(0,0,0,230)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(l).text(xy,t,font=f,fill=fill,anchor='mm',stroke_width=5,stroke_fill=st); cv.alpha_composite(l)
T((540,300),'東京の地下の',96); T((540,470),'幻のホーム',160,fill=(240,45,40),st=(255,255,255)); T((540,1450),'使われたのは',100); T((540,1620),'何か月？',150)
cv.convert('RGB').save('/home/claude/sou/out/uds_cover.jpg',quality=92)
