# 古代の小さな生き物の「イメージの絵」（論文の記述をもとに単純化。本物そっくりではない）
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
def _ss(w,h,fn,s=3):
    im=Image.new('RGBA',(w*s,h*s),(0,0,0,0)); fn(ImageDraw.Draw(im),w*s,h*s,s); return im.resize((w,h),Image.LANCZOS)
def _shade(im,col_hi,col_lo):
    """不透明部分に上→下のグラデーションをのせる"""
    a=np.array(im).astype(np.float32); h=a.shape[0]
    g=np.linspace(0,1,h)[:,None,None]; c=np.array(col_hi)[None,None,:]*(1-g)+np.array(col_lo)[None,None,:]*g
    m=a[...,3:4]/255; a[...,:3]=a[...,:3]*0.45+c*0.55*m+a[...,:3]*0.0
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def sacco(w=520):
    """サッコリタス：しわのある袋の体・大きな口・口のまわりのトゲ"""
    def fn(d,W,H,s):
        cx,cy,R=W/2,H*0.55,W*0.33
        for k in range(14):  # トゲ
            an=math.pi*(1.08+0.84*k/13); x0=cx+math.cos(an)*R*0.55; y0=cy-R*0.62+math.sin(an)*R*0.12
            d.polygon([(x0-6*s,y0),(x0+6*s,y0),(x0+math.cos(an)*R*0.5,y0+math.sin(an)*R*0.55)],fill=(190,160,120,255))
        d.ellipse((cx-R,cy-R*0.85,cx+R,cy+R*0.95),fill=(205,175,135,255),outline=(120,90,60,255),width=4*s)
        for k in range(7):  # しわ
            yy=cy-R*0.4+k*R*0.2; d.arc((cx-R*0.85,yy-R*0.2,cx+R*0.85,yy+R*0.25),200,340,fill=(150,115,80,255),width=3*s)
        for k in range(8):  # 体の小さな穴の列
            an=math.pi*(0.15+0.7*k/7); d.ellipse((cx+math.cos(an)*R*0.78-7*s,cy+math.sin(an)*R*0.5-7*s,cx+math.cos(an)*R*0.78+7*s,cy+math.sin(an)*R*0.5+7*s),fill=(110,80,55,255))
        d.ellipse((cx-R*0.42,cy-R*0.95,cx+R*0.42,cy-R*0.45),fill=(60,35,30,255),outline=(240,215,180,255),width=5*s)  # 口
    return _ss(w,int(w*0.95),fn)
def ikaria(w=620,t=0.0):
    """イカリア：米粒ほどの細長い体・前と後ろ・横すじ（筋肉）。t で少しうねる"""
    def fn(d,W,H,s):
        n=60; pts_u=[]; pts_d=[]
        for i in range(n+1):
            u=i/n; x=W*0.08+u*W*0.84; th=math.sin(math.pi*u)**0.6*H*0.30; y=H/2+math.sin(u*6+t*5)*H*0.04
            pts_u.append((x,y-th)); pts_d.append((x,y+th*0.9))
        d.polygon(pts_u+pts_d[::-1],fill=(225,205,170,255),outline=(130,100,70,255))
        d.line(pts_u,fill=(130,100,70,255),width=4*s); d.line(pts_d,fill=(130,100,70,255),width=4*s)
        for i in range(4,n-3,4):  # 横すじ
            d.line((pts_u[i][0],pts_u[i][1]+5*s,pts_d[i][0]+6*s,pts_d[i][1]-5*s),fill=(175,145,110,255),width=3*s)
        hx,hy=pts_u[n][0]-W*0.05,(pts_u[n-3][1]+pts_d[n-3][1])/2; d.ellipse((hx-9*s,hy-9*s,hx+9*s,hy+9*s),fill=(90,60,45,255))  # 口（前）
    return _ss(w,int(w*0.36),fn)
def haiko(w=760,eyes=2,glow=0.0,t=0.0):
    """ハイコウイクチスの仲間：細長い魚・背びれ・えらのすじ。eyes=4 で頭の上に小さな目を2つ（2026年の研究）"""
    def fn(d,W,H,s):
        n=80; up=[]; dn=[]
        for i in range(n+1):
            u=i/n; x=W*0.05+u*W*0.88
            th=H*0.17*(u**0.55)
            if u>0.86: th*=math.sqrt(max(0,1-((u-0.86)/0.14)**2))
            y=H*0.58+math.sin(u*5-t*6)*H*0.035*(1-u)**1.5
            up.append((x,y-th)); dn.append((x,y+th*0.85))
        m=int(n*0.75); fin=[(up[i][0],up[i][1]-H*0.13*math.sin(math.pi*i/m)) for i in range(m+1)]
        d.polygon(fin+up[:m+1][::-1],fill=(150,185,205,210))
        d.polygon(up+dn[::-1],fill=(170,205,220,255),outline=(70,100,120,255))
        for i in range(int(n*0.62),int(n*0.8),2): d.line((up[i][0],up[i][1]+6*s,dn[i][0],dn[i][1]-6*s),fill=(120,150,170,255),width=3*s)
        for i in range(8,int(n*0.58),4): d.line((up[i][0],up[i][1]+6*s,up[i][0]+10*s,dn[i][1]-6*s),fill=(140,175,195,255),width=2*s)
        k=int(n*0.92); hx=up[k][0]; hy=(up[k][1]+dn[k][1])/2; R=H*0.055
        d.ellipse((hx-R,hy-R*1.5,hx+R,hy+R*0.5),fill=(25,25,35,255),outline=(240,240,250,255),width=3*s)
        if eyes==4:
            r=R*0.5
            for dx in (-R*1.6,-R*0.2):
                c=(255,230,140,255) if glow>0 else (25,25,35,255)
                yy=up[min(n,int(n*0.92+dx/W*n/0.88))][1]+r*1.3
                d.ellipse((hx+dx-r,yy-r,hx+dx+r,yy+r),fill=c,outline=(240,240,250,255),width=3*s)
    im=_ss(w,int(w*0.42),fn)
    if eyes==4 and glow>0:
        a=np.array(im); m=(a[...,0]>230)&(a[...,1]>200)&(a[...,2]<180); g=np.zeros_like(a); g[m]=(255,220,120,255)
        G=Image.fromarray(g).filter(ImageFilter.GaussianBlur(14)); G.putalpha(G.split()[3].point(lambda v:int(min(255,v*3*glow))))
        out=Image.new('RGBA',im.size,(0,0,0,0)); out.alpha_composite(G); out.alpha_composite(im); return out
    return im
def rice(w=300):
    def fn(d,W,H,s):
        d.ellipse((W*0.05,H*0.12,W*0.95,H*0.88),fill=(250,248,238,255),outline=(190,185,170,255),width=3*s)
        d.ellipse((W*0.2,H*0.25,W*0.55,H*0.45),fill=(255,255,255,255))
    return _ss(w,int(w*0.42),fn)
def head_top(w=700,eyes=4,glow=0.0):
    """上から見た頭（2つの横の目と、真ん中の小さな2つの目）"""
    def fn(d,W,H,s):
        d.ellipse((W*0.08,H*0.05,W*0.92,H*0.97),fill=(170,205,220,255),outline=(70,100,120,255),width=5*s)
        for x in (0.2,0.8): d.ellipse((W*x-W*0.09,H*0.32,W*x+W*0.09,H*0.62),fill=(25,25,35,255),outline=(245,245,255,255),width=4*s)
        if eyes==4:
            for x in (0.43,0.57):
                c=(255,225,130,255) if glow>0 else (40,40,50,255)
                d.ellipse((W*x-W*0.04,H*0.2,W*x+W*0.04,H*0.36),fill=c,outline=(245,245,255,255),width=3*s)
    im=_ss(w,int(w*0.62),fn)
    if glow>0:
        g=im.filter(ImageFilter.GaussianBlur(18)); a=np.array(g); a[...,:3]=(255,215,110); a[...,3]=(a[...,3]*0.0).astype(np.uint8)
    return im
