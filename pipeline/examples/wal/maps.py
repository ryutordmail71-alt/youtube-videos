_G=json.load(open('/home/claude/wal/ne.json')); POL=[]
for f in _G['features']:
    g=f['geometry']; ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for p in ps:
        a=np.array(p[0])
        if a[:,0].max()>110 and a[:,0].min()<152 and a[:,1].max()>-25 and a[:,1].min()<10: POL.append(a)
def proj(lo,la): return 1000+(lo-131.8)*78, 280+(-7.0-la)*78
MAPI=None
def mapimg():
    global MAPI
    if MAPI is None:
        im=Image.new('RGB',(W*2,H*2),(16,40,66)); q=ImageDraw.Draw(im)
        for a in POL:
            P=[tuple(2*v for v in proj(x,y)) for x,y in a]
            if len(P)>2: q.polygon(P,fill=(214,222,210))
        MAPI=im.resize((W,H),Image.LANCZOS).convert('RGBA'); d=ImageDraw.Draw(MAPI)
        for nm,lo,la in (('ニューギニア島',139.0,-4.3),('オーストラリア',134.0,-13.0),('インドネシア',121.5,-3.0),('ティモール島',125.0,-9.6)):
            x,y=proj(lo,la); d.text((x,y),nm,font=F(40),fill='white',anchor='mm',stroke_width=6,stroke_fill=(20,30,40))
    return MAPI
def draw_map(fr,Ln,lt,k):
    m=mapimg(); fr.alpha_composite(Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),m,0.96*k)); d=ImageDraw.Draw(fr)
    for i,(nm,lo,la,sub) in enumerate(Ln.get('pts',[])):
        u=ease((lt-0.35-i*0.45)/0.35)
        if u<=0: continue
        x,y=proj(lo,la); r=16*u; pr=(lt*1.1)%1; R=20+pr*60
        d.ellipse((x-R,y-R,x+R,y+R),outline=(255,90,90),width=max(1,int(6*(1-pr)))); d.ellipse((x-r,y-r,x+r,y+r),fill=RED,outline='white',width=4)
        d.text((x-50,y-10),nm,font=F(46*u),fill='white',anchor='rm',stroke_width=6,stroke_fill='black')
        if sub: d.text((x-50,y+58),sub,font=F(62*u),fill=RED,anchor='rm',stroke_width=9,stroke_fill='black')
    if Ln.get('arrow'):
        x0,y0=proj(131.8,-7.0); u=ease((lt-0.4)/1.0); x1=x0+30; x2=x0+330
        xs=x2-(x2-x1)*u
        for xx in range(int(xs),int(x2),36): d.line((xx,y0,min(xx+20,x2),y0),fill=(255,220,120),width=10)
        if u>0.05: d.polygon([(xs-8,y0),(xs+22,y0-18),(xs+22,y0+18)],fill=(255,220,120))
        if u>0.6:
            d.text(((x1+x2)//2+20,y0-70),'約100km',font=F(80),fill=(255,220,120),anchor='mm',stroke_width=10,stroke_fill='black')
            d.text(((x1+x2)//2+20,y0+70),'当時の陸地から（目安）',font=F(36),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
def draw_grid(fr,Ln,lt,k):
    fr.alpha_composite(Image.new('RGBA',(W,H),(10,14,26,int(200*k)))); d=ImageDraw.Draw(fr)
    n=Ln['grid'][1]; x0,x1,y=260,1660,420
    def X(yr): return x0+(45000-yr)/45000*(x1-x0)
    d.line((x0,y,x1+40,y),fill='white',width=8); d.polygon([(x1+70,y),(x1+30,y-22),(x1+30,y+22)],fill='white')
    for yr,lab in ((40000,'4万年前'),(30000,'3万年前'),(20000,'2万年前'),(10000,'1万年前'),(0,'今')):
        x=X(yr); d.line((x,y-14,x,y+14),fill='white',width=5); d.text((x,y+48),lab,font=F(34),fill=(220,220,230),anchor='mm',stroke_width=5,stroke_fill='black')
    d.text((W//2,150),'海をこえて動物を運んだ記録',font=F(54),fill='white',anchor='mm',stroke_width=7,stroke_fill='black')
    for i,(yr,lab,col) in enumerate(TL[:n]):
        u=ease((lt-0.1)/0.5) if i==n-1 and not (Ln.get('gprev_same')) else 1
        x=X(yr); up=(i%2==0); yy=y-150 if up else y+150
        d.line((x,y,x,y+(yy-y)*u),fill=col,width=6); r=18; d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline='white',width=3)
        if u>0.5:
            d.text((x,yy-(30 if up else -30)),lab,font=F(48),fill=col,anchor='mm',stroke_width=7,stroke_fill='black')
            d.text((x,yy+(30 if up else -30)),{20000:'約2万年前',42000:'約4万2000年前',38000:'約3万8000年前'}[yr],font=F(38),fill='white',anchor='mm',stroke_width=6,stroke_fill='black')
