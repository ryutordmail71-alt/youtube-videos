import numpy as np, math
RS=60268.; RE=6378.
RINGS=[('C',74658,92000,0.1),('B',92000,117580,2.0),('CD',117580,122170,0.1),('A',122170,136775,0.5)]
def tau(r):  # r in Earth radii
    rs=r*RS
    for n,a,b,t in RINGS:
        if a<=rs<b: return t
    return 0.0
def elev(phi):  # meridian elevation of ring inner/outer edges, degrees, from latitude phi
    out=[]
    for rr in (74658/RS,92000/RS,117580/RS,136775/RS):
        p=math.radians(phi); v=(rr-math.cos(p),-math.sin(p)); up=(math.cos(p),math.sin(p)); s=(math.sin(p),-math.cos(p))
        out.append(round(math.degrees(math.atan2(v[0]*up[0]+v[1]*up[1], v[0]*s[0]+v[1]*s[1])),1))
    return out
def insol(phi,day):  # daily insolation with and without rings
    p=math.radians(phi); d=math.radians(-23.44*math.cos(2*math.pi*(day+10)/365))
    obs=np.array([math.cos(p),0,math.sin(p)]); up=obs
    E0=E1=0; blocked=0
    for h in np.linspace(-math.pi,math.pi,1441):
        sun=np.array([math.cos(d)*math.cos(h),math.cos(d)*math.sin(h),math.sin(d)])
        mu=sun@up
        if mu<=0: continue
        E0+=mu; T=1.0
        if abs(sun[2])>1e-6:
            t=-obs[2]/sun[2]
            if t>0:
                q=obs+t*sun; r=math.hypot(q[0],q[1]); tt=tau(r)
                if tt>0: T=math.exp(-tt/abs(math.sin(d)))
        E1+=mu*T
    return E1/E0
if __name__=='__main__':
    for n,phi in [('Singapore',1.3),('Naha',26.2),('Tokyo',35.7),('Sapporo',43.1),('limit',63)]:
        print(n,elev(phi))
    print('ring alt km',[round(x/RS*RE-RE) for x in (74658,92000,117580,136775)], 'outer limit lat',round(math.degrees(math.acos(RS/136775)),1))
    import datetime
    for phi,name in [(35.7,'Tokyo'),(43.1,'Sapporo'),(26.2,'Naha')]:
        res=[(day,insol(phi,day)) for day in range(0,365,1)]
        low=[ (d,f) for d,f in res if f<0.9]
        mn=min(res,key=lambda x:x[1])
        dd=lambda d:(datetime.date(2026,1,1)+datetime.timedelta(d)).strftime('%m/%d')
        print(name,'min',dd(mn[0]),round(mn[1],2),'days<0.9:',len(low), dd(low[0][0]) if low else '', dd(low[-1][0]) if low else '', 'days<0.5', sum(1 for d,f in res if f<0.5))
        print('  monthly',[round(res[m*30+15][1],2) for m in range(12)])
