import ctypes as ct, numpy as np, math, os
from PIL import Image
D='/home/claude/bal/'; B='/home/claude/yvq/assets/branding/'
L=ct.CDLL(D+'r.so'); fp=ct.POINTER(ct.c_float)
def A(x): return np.ascontiguousarray(x,np.float32)
def P(a): return a.ctypes.data_as(fp)
PAL=np.array([(.86,.07,.07),(.95,.33,.03),(.97,.68,.04),(.20,.66,.16),(.05,.55,.80),(.10,.22,.80),(.50,.14,.72),(.93,.20,.48)],np.float32)
N=50000
if not os.path.exists(D+'pack.npy'):
    r=np.random.default_rng(3); R=.14*(N/.60)**(1/3); d=r.normal(size=(N,3)); d/=np.linalg.norm(d,axis=1)[:,None]
    p=A(d*(R*r.random(N)**(1/3))[:,None]); L.pack(P(p),N,90); p=p[np.argsort(np.linalg.norm(p,axis=1))]; np.save(D+'pack.npy',p)
PK=np.load(D+'pack.npy'); PR=np.linalg.norm(PK,axis=1)
r=np.random.default_rng(5); PC=PAL[r.integers(0,8,N)]*(.9+.2*r.random((N,1))).astype(np.float32); PH=r.random(N)*6.28
def tex(path,h):
    im=Image.open(path).convert('RGBA'); return np.asarray(im.resize((round(im.width*h/im.height),h),Image.LANCZOS)).astype(np.float32)
def pm(path):
    im=Image.open(path).convert('RGBA'); out={}
    for h in (895,450,225,112,56):
        a=np.asarray(im.convert('RGBa').resize((round(im.width*h/im.height),h),Image.LANCZOS)); out[h]=np.ascontiguousarray(a,np.uint8)
    return out
HZ=pm(B+'horse_cutout.png')
def cloud(cx,cy,cz,s,seed):
    r=np.random.default_rng(seed); o=[]
    for i in range(16):
        a=r.random()*6.28; q=r.random()**.6; x=math.cos(a)*q*2.1; z=math.sin(a)*q*1.1; rr=(1.25-q*.7)*(.75+.5*r.random()); o.append((cx+x*s,cy+max(0,(rr-.55))*s*.55+r.random()*.25*s,cz+z*s,rr*s,1,1,1,1))
    return o
def tree(x,z,s,seed):
    r=np.random.default_rng(seed); g=(.13+.08*r.random(),.33+.12*r.random(),.07)
    return [(x+(r.random()-.5)*1.1*s,(1.9+r.random()*1.5)*s,z+(r.random()-.5)*1.1*s,(.75+.4*r.random())*s,*g,3) for _ in range(9)],(x,.8*s,z,.13*s,.8*s,.13*s,0,0,4,0,0,0)
class R:
    def __init__(s,W,H,S=2):
        s.W,s.H=W,H; L.init(W,H,S,*[ct.c_float(x) for x in (-.55,.72,.48)]); s.out=np.zeros((H,W,3),np.uint8)
        s.scsph=[]; s.scbox=[]
        rg=np.random.default_rng(11)
        for i in range(46):
            a=rg.random()*6.28; d=24+rg.random()**1.3*150; x,z=math.cos(a)*d,math.sin(a)*d
            if z>8 and abs(x)<z*.55+5: continue
            t,b=tree(x,z,1+rg.random()*.8,i); s.scsph+=t; s.scbox.append(b)
        for x in np.arange(-21,21.1,3):  # さく
            for z in (-21,):
                s.scbox.append((x,.6,z,.08,.6,.08,0,0,3,0,0,0))
            if x<21: s.scbox+= [(x+1.5,.45,-21,1.5,.07,.03,0,0,3,0,0,0),(x+1.5,.9,-21,1.5,.07,.03,0,0,3,0,0,0)]
        for i in range(60): # 家
            a=rg.random()*6.28; d=70+rg.random()*330; x,z=math.cos(a)*d,math.sin(a)*d; h=2+rg.random()*2; c=[(.85,.8,.72),(.75,.45,.35),(.9,.9,.92)][i%3]
            s.scbox+=[(x,h,z,4+rg.random()*3,h,4,rg.random(),0,0,*c)]
        s.cl=[]
        for i in range(26):
            a=rg.random()*6.28; d=90+rg.random()*260; s.cl+=cloud(math.cos(a)*d,45+rg.random()*70,math.sin(a)*d,7+rg.random()*9,100+i)
    def draw(s,eye,tgt,fov,shc=None,shr=8,bal=None,clus=None,lines=None,boxes=(),sph=(),boards=(),haze=.0011,build=True,clouds=()):
        f=A(eye); g=A(tgt); L.cam(P(f),P(g),ct.c_float(math.radians(fov)),ct.c_float(haze))
        shc=A(shc if shc is not None else tgt); L.shbegin(P(shc),ct.c_float(shr))
        bx=list(s.scbox)+list(boxes)
        if build: bx.append((-13.5,6,-9,5.2,6,4,.25,0,2,0,0,0)); 
        if bal is not None and len(bal): bal=A(bal); L.shsph(P(bal),len(bal),9)
        S1=A(list(s.scsph)+list(sph)); L.shsph(P(S1),len(S1),8)
        for b in bx:
            if math.hypot(b[0]-shc[0],b[2]-shc[2])<shr*1.5+b[3]: q=A(b); L.shbox(P(q))
        L.bg(); c=A(list(s.cl)+list(clouds)); c=c[np.argsort(-((c[:,:3]-f)**2).sum(1))]; L.spheres(P(c),len(c)); L.spheres(P(S1),len(S1)); b=A(bx); L.boxes(P(b),len(b))
        cc=clus or (0,0,0,0); L.clus(*[ct.c_float(x) for x in cc])
        if bal is not None and len(bal):
            o=np.argsort(((bal[:,:3]-f)**2).sum(1)); bal=A(bal[o]); L.balloons(P(bal),len(bal))
        if lines is not None and len(lines): l=A(lines); L.lines(P(l),len(l))
        for q in boards:
            tx,px,py,pz,hh,rot,sx,sy=q; d=np.dot(np.array((px,py,pz))-f,(g-f)/np.linalg.norm(g-f)); need=hh/max(d,.1)*s.H/math.tan(math.radians(fov)/2)
            k=min([h for h in tx if h>=need*.8] or [max(tx)]); t=tx[k]; L.board(t.ctypes.data_as(ct.c_char_p),t.shape[1],t.shape[0],*[ct.c_float(x) for x in (px,py,pz,hh,rot,sx,sy)])
        L.resolve(s.out.ctypes.data_as(ct.c_char_p)); return s.out
def rad(n): return .14*(max(n,1)/.62)**(1/3)
def rig(n,by=0.0,t=0,rope=None,tilt=0,fresh=0,hs=(1,1),dx=0,hrot=0,basket=True,hy=0):
    """n個の風船＋かご＋ちゃるめら。by=かごの底の高さ"""
    R=rad(n); sw=math.sin(t*1.1)*.06; tie=np.array((dx,by+2.75,0)); rope=rope if rope is not None else (1.0+R*.35 if n<3000 else 2.2+R*.12)
    c=tie+np.array((sw*(1+R*.3),rope+R,0)); m=int(n); p=PK[:m]*np.array((1,1.0,1),np.float32)
    keep=PR[:m]>PR[m-1]-1.1 if m>4000 else np.ones(m,bool)
    q=p[keep]; b=np.zeros((len(q),9),np.float32); j=PH[:m][keep]; am=.012
    b[:,0]=c[0]+q[:,0]+np.sin(t*2+j)*am; b[:,1]=c[1]+q[:,1]+np.sin(t*2.6+j*1.7)*am; b[:,2]=c[2]+q[:,2]; b[:,3]=1; b[:,4:7]=PC[:m][keep]
    dv=b[:,:3]-tie; dv/=np.linalg.norm(dv,axis=1)[:,None]; b[:,7]=dv[:,0]*.8; b[:,8]=dv[:,2]*.8
    if fresh>0:
        i=np.arange(m)[keep]; age=(n-i)/fresh; b[:,3]=np.clip(age,0,1)**.5
    ln=[]
    idx=np.where((q[:,1]<-R*.1)&(PR[:m][keep]>R*.8))[0] if m>1200 else np.arange(len(q))
    if len(idx)>150: idx=idx[::len(idx)//150+1]
    for i in idx:
        e=b[i,:3]-np.array((b[i,7],1,b[i,8]))/math.sqrt(1+b[i,7]**2+b[i,8]**2)*.21*b[i,3]; ln.append((*tie,*e,.004,.93,.93,.9))
    bx=[];bd=[]
    if basket:
        hx,hh,hz=.72,.42,.55; bc=(dx,by+hh,0); bx.append((*bc,hx,hh,hz,0,tilt,1,0,0,0))
        for sx in (-1,1):
            for sz in (-1,1): ln.append((dx+sx*hx*.94-tilt*hh*sx*0,by+2*hh+sx*tilt*hx,sz*hz*.92,*tie,.016,.60,.40,.20))
        ln.append((*(tie-np.array((0,.10,0))),*(tie+np.array((0,.12,0))),.05,.75,.55,.25))
        bd.append((HZ,dx-tilt*.5,by+1.32+hy,-.05,1.62,-tilt+hrot,*hs))
    return dict(bal=b,lines=ln,boxes=bx,boards=bd,clus=(*c,R if m>300 else 0),c=c,R=R,tie=tie)
