# AIの発見候補の回の図：ふるい（funnel）・大きな数字（num）
def draw_custom(fr,Ln,lt,k):
    fx=Ln['fx']
    if fx=='funnel':
        fr.alpha_composite(Image.new('RGBA',(W,H),(8,12,24,int(185*k)))); d=ImageDraw.Draw(fr)
        n=Ln.get('fk',0); txt(d,(W//2,150),'230万件 → 4件 のふるい',52,st=8)
        for i,(num,lab) in enumerate(FUN):
            if i>=max(1,n): break
            u=1 if i<n-1 else ease((lt-0.1)/0.4)
            if n==0: u=ease((lt-0.1)/0.4)*0.35
            y=230+i*92; wd=int(1300-i*190); x0=W//2-wd//2
            col=(40,60,110) if i<n-1 else (200,40,55)
            if i==5: col=(200,40,55)
            d.rounded_rectangle((x0,y,x0+int(wd*max(u,.05)),y+76),18,fill=col+(int(235*max(u,.3)),),outline=(255,255,255,int(200*u)),width=3)
            if u>0.3:
                txt(d,(W//2-60,y+38),num,52,fill='white',st=7,anchor='rm'); txt(d,(W//2-30,y+38),lab,40,fill=(255,230,170),st=6,anchor='lm')
        if n==0:
            for i,(num,lab) in enumerate(FUN):
                y=230+i*92; wd=int(1300-i*190); x0=W//2-wd//2; u=ease((lt-0.1-i*0.12)/0.3)
                if u<=0: continue
                d.rounded_rectangle((x0,y,x0+wd,y+76),18,outline=(255,255,255,int(150*u)),width=3)
                txt(d,(W//2,y+38),'？' if i>0 else num,48,fill=(220,220,230),st=6)
    if fx=='num':
        fr.alpha_composite(Image.new('RGBA',(W,H),(8,12,24,int(150*k)))); d=ImageDraw.Draw(fr)
        big,lab=Ln['num']; s=back((lt-0.05)/0.35)
        txt(d,(W//2,400),big,int(190*min(1.08,s)),fill=RED,st=14); txt(d,(W//2,580),lab,56,st=8)
