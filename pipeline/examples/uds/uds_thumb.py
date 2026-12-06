# 都市伝説 総集編（2026-12-06）のサムネ。pro 型：暗いトンネル＋奥の光＋霧、極太の白文字＋1語だけ赤
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
P='/home/claude/youtube-videos/assets/photos/'
src=Image.open(P+'maboroshi-eki/05.jpg').convert('RGB')
s=max(pro.W/src.width, pro.H/src.height)*1.12; im=src.resize((int(src.width*s),int(src.height*s)),Image.LANCZOS)
x=(im.width-pro.W)//2; y=(im.height-pro.H)//2+30; im=im.crop((x,y,x+pro.W,y+pro.H))
im=ImageEnhance.Contrast(im).enhance(1.25); im=ImageEnhance.Color(im).enhance(0.6); im=ImageEnhance.Brightness(im).enhance(0.55)
im=Image.blend(im, Image.new('RGB',im.size,(10,30,70)),0.35).convert('RGBA')
cv=im
# 奥の光（電車のライト）と霧
pro.light(cv, 960, 470, 260, (200,225,255), 150)
pro.light(cv, 960, 470, 90, (255,255,255), 200)
rng=np.random.default_rng(5); n=rng.normal(0,1,(68,120)).astype(np.float32)
fo=Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype(np.uint8)).resize((1920,1080),Image.BICUBIC).filter(ImageFilter.GaussianBlur(50))
a=np.clip((np.asarray(fo).astype(np.float32)/255-0.4)*1.6,0,1)*90
fl=np.zeros((1080,1920,4),np.uint8); fl[...,:3]=(170,190,215); fl[...,3]=a.astype(np.uint8); cv.alpha_composite(Image.fromarray(fl,'RGBA'))
# 上下を暗く（文字の場所）
g=np.zeros((1080,1920,4),np.uint8); yy=np.arange(1080)
al=np.maximum(np.clip(1-yy/330,0,1), np.clip((yy-700)/300,0,1))**1.2*220; g[...,3]=al[:,None].astype(np.uint8); cv.alpha_composite(Image.fromarray(g,'RGBA'))
pro.title(cv,(960,205),'都市伝説',250,anchor='mm',fill=(255,255,255),stroke=6,stroke_fill=(10,15,25))
f=pro.BLACK(190); dd=ImageDraw.Draw(cv)
parts=[('6話',(240,45,40)),('まとめ',(255,255,255))]
tw=sum(dd.textlength(t,font=f) for t,_ in parts); x=960-tw/2
for t,c in parts:
    pro.title(cv,(x,930),t,190,anchor='lm',fill=c,stroke=6,stroke_fill=(10,15,25) if c!=(240,45,40) else (255,255,255)); x+=dd.textlength(t,font=f)
# 小さなラベル（睡眠用・作業用）
lab=Image.new('RGBA',cv.size,(0,0,0,0)); d=ImageDraw.Draw(lab); fs=pro.BLACK(54)
w=d.textlength('睡眠用・作業用',font=fs); d.rounded_rectangle((960-w/2-28,368,960+w/2+28,446),18,fill=(0,0,0,150),outline=(255,255,255,170),width=3)
d.text((960,407),'睡眠用・作業用',font=fs,fill=(235,240,250,255),anchor='mm'); cv.alpha_composite(lab)
cv=pro.vignette(cv,0.5); cv=pro.grain(cv,3)
pro.save(cv,'/home/claude/sou/th/uds_thumb.jpg')
