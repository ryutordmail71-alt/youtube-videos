# 実写クリップ（前向きだけに再生・開始秒と切り取りを指定）と、写真（奥行きのある動き）
import cv2, numpy as np, os, json
from PIL import Image, ImageFilter
J='/home/claude/jpn/'
VID={'snow1':'snow1.mov','snow2':'snow2.mov','deer1':'deer1.mov','deer2':'deer2.mov','forest':'forest.mov','shibuya':'shibuya.mov','uk':'uk.mov','musasabi':'musasabi.webm','tanukiv':'tanuki.ogv','kuinav':'kuina.ogv','catv':'cat2.webm','cat0':'cat1.ogv','serowv':'serow.webm','newtv':'newt1.webm','newt2':'newt2.webm'}
class V:
    def __init__(s,f):
        s.c=cv2.VideoCapture(J+'p/'+f); s.fps=s.c.get(5) or 30; s.n=int(s.c.get(7)); s.i=-9; s.im=None
    def at(s,t):
        i=int(max(0,t)*s.fps)%max(1,s.n-1)
        if i==s.i: return s.im
        if i!=s.i+1: s.c.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,f=s.c.read()
        if ok: s.im=f
        s.i=i; return s.im
_v={}; _p={}
def have(n): return os.path.exists(J+'p/'+n+'.mkv')
def crop(f,W,H,cx,cy,z):
    h,w=f.shape[:2]; ch=min(h,w*H/W)/z; cw=ch*W/H
    x=min(max(cx*w-cw/2,0),w-cw); y=min(max(cy*h-ch/2,0),h-ch)
    M=np.float32([[W/cw,0,-x*W/cw],[0,H/ch,-y*H/ch]])
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR if cw>W*0.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def get(spec,lt,W,H):
    """spec=(名前,開始秒,cx,cy,拡大,速さ)"""
    n,st,cx,cy,z,sp=spec
    if n.startswith('@'):
        if n not in _p: _p[n]=cv2.imread(J+'ph/L_'+n[1:]+'.jpg')
        k=min(1,lt/9.0); d=1 if (sum(map(ord,n))%2) else -1
        r=crop(_p[n],W,H,cx+d*0.05*(k-0.5),cy,z*(1.02+0.10*k))
    else:
        if n not in _v: _v[n]=V(n+'.mkv')
        r=crop(_v[n].at(st+lt*sp),W,H,cx,cy,z)
    return Image.fromarray(cv2.cvtColor(r,cv2.COLOR_BGR2RGB))
