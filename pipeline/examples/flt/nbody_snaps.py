import numpy as np, json
G=6.674e-11; M=5.972e24; R=2.0e7; h=861.99e3
N=1500; rng=np.random.default_rng(1)
r=R*np.sqrt(rng.random(N)); p=rng.random(N)*2*np.pi; z=(rng.random(N)-0.5)*h
x=np.stack([r*np.cos(p),r*np.sin(p),z],1); v=np.zeros_like(x); m=M/N; eps=5e5
def acc(x):
    d=x[None,:,:]-x[:,None,:]; d2=(d**2).sum(2)+eps**2; inv=d2**-1.5; np.fill_diagonal(inv,0)
    return G*m*(d*inv[...,None]).sum(1)
edge=r>0.95*R; mid=(r>0.45*R)&(r<0.55*R); dt=15.0; t=0; a=acc(x); hist=[]
first_edge=None; first_mid=None
snaps=[]
while t<4800:
    v+=0.5*dt*a; x+=dt*v; a=acc(x); v+=0.5*dt*a; t+=dt
    rr=np.hypot(x[:,0],x[:,1]); re=np.median(rr[edge]); rm=np.median(rr[mid])
    zs=np.std(x[:,2]); rs=np.sqrt(np.mean(rr**2))
    if int(t)%60==0: snaps.append((t,(x[:,:2]/1e3).astype(np.float32).tolist()))
    if int(t)%300==0: hist.append((t,re/1e3,rm/1e3,zs/1e3,rs/1e3)); print(f't={t:.0f}s edge_med={re/1e3:.0f}km mid={rm/1e3:.0f}km zstd={zs/1e3:.0f} rms={rs/1e3:.0f}',flush=True)
    if first_edge is None and re<0.12*R: first_edge=t
    if first_mid is None and rm<0.1*R: first_mid=t
print('edge reaches 10%R at',first_edge,'mid at',first_mid)
json.dump(snaps,open('/home/claude/flt/snaps.json','w'))
