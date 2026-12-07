import numpy as np, json
G=6.674e-11; M=5.972e24; Re=6.371e6; V=4/3*np.pi*Re**3; rho=M/V
R=2.0e7; h=V/(np.pi*R**2)
print('density',rho,'thick km',h/1e3)
# field at top surface (z=h) at radius r, by quadrature
nr,nphi,nz=500,720,10
rr=(np.arange(nr)+0.5)/nr*R; ph=(np.arange(nphi)+0.5)/nphi*2*np.pi; zz=(np.arange(nz)+0.5)/nz*h
dm=rho*(R/nr)*(2*np.pi/nphi)*(h/nz)
Rg,Pg=np.meshgrid(rr,ph,indexing='ij'); X=(Rg*np.cos(Pg)).ravel(); Y=(Rg*np.sin(Pg)).ravel(); W=(Rg*dm).ravel()
out={}
for rk in [0,2500,5000,10000,15000,18000,19500,20000]:
    x0=rk*1e3; gx=0; gz=0
    for z in zz:
        dx=X-x0; dy=Y; dz=z-h; d2=dx*dx+dy*dy+dz*dz+ (2e3)**2; inv=W/d2**1.5
        gx+=(G*inv*dx).sum(); gz+=(G*inv*dz).sum()
    g=np.hypot(gx,gz); ang=np.degrees(np.arctan2(abs(gx),abs(gz)))
    out[rk]=(g,ang); print(f'r={rk}km g={g:.2f} m/s2 ({g/9.81:.2f}G) tilt={ang:.1f}deg  gx={gx:.2f} gz={gz:.2f}')
# energies
Us=0.6*G*M**2/Re; Ud=8/(3*np.pi)*G*M**2/R
print('U sphere %.3e  U thin disk %.3e  dE %.3e'%(Us,Ud,Us-Ud))
dE=Us-Ud; print('vs chicxulub 4.2e23:',dE/4.2e23,' sun seconds',dE/3.828e26,'days',dE/3.828e26/86400,' dT(c=1000)',dE/M/1000)
tff=np.pi/2*np.sqrt(R**3/(2*G*M)); print('point-mass freefall from R: s',tff,'min',tff/60)
