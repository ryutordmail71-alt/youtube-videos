# サルとイノシシの回の図：2つの実写を左右に並べる（split）・見つめ合いの輪（loop）
def draw_custom(fr,Ln,lt,k):
    fx=Ln['fx']; d=ImageDraw.Draw(fr)
    if fx=='split':
        a,b=Ln['sp']; la,lb=Ln.get('labs',('',''))
        pw,ph=900,540; y=200
        for i,(spec,lab) in enumerate(((a,la),(b,lb))):
            u=1 if Ln.get('cont') else ease((lt-i*0.2)/0.4)
            if u<=0: continue
            im=LC.get(spec,lt+0.05,pw,ph).convert('RGBA')
            m=Image.new('L',(pw,ph),0); ImageDraw.Draw(m).rounded_rectangle((0,0,pw-1,ph-1),26,fill=int(255*u)); im.putalpha(m)
            x=40+i*(W-80-pw)+int((1-u)*(-80 if i==0 else 80))
            fr.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,0)),(0,0))
            fr.alpha_composite(im,(x,y)); d=ImageDraw.Draw(fr)
            d.rounded_rectangle((x,y,x+pw,y+ph),26,outline=(255,255,255,int(220*u)),width=4)
            txt(d,(x+pw//2,y+ph-50),lab,48,st=8)
        # まん中のハート形の代わりに「＋」
        txt(d,(W//2,y+ph//2),'＋',90,fill=(255,230,150),st=10)
    if fx=='loop':
        fr.alpha_composite(Image.new('RGBA',(W,H),(10,14,26,int(150*k)))); d=ImageDraw.Draw(fr)
        step=Ln.get('lk',0); cx,cy,R=W//2,440,230
        txt(d,(W//2,150),'見つめ合う → オキシトシン（イメージ）',50,st=8)
        # 左＝犬、右＝飼い主の丸
        for i,(lab,col) in enumerate((('犬',(255,200,120)),('飼い主',(150,200,255)))):
            x=cx-380+i*760
            d.ellipse((x-120,cy-120,x+120,cy+120),fill=(25,30,48,235),outline=col,width=6)
            txt(d,(x,cy),lab,64,fill=col,st=8)
        # 見つめる矢印（犬→人）は lk>=0 で動く
        u=ease(lt/0.8) if not Ln.get('cont') else 1
        x0,x1=cx-240,cx-240+int(480*u)
        d.line((x0,cy-40,x1,cy-40),fill=(255,255,255),width=8)
        if u>0.95: d.polygon([(x1+10,cy-40),(x1-22,cy-58),(x1-22,cy-22)],fill='white')
        txt(d,(cx,cy-90),'見つめる',40,st=6)
        if step>=1:
            v=ease((lt-0.2)/0.6) if step==1 else 1
            hx=cx+380; bh=int(200*v)
            d.rounded_rectangle((hx+150,cy+120-bh,hx+200,cy+120),10,fill=RED)
            txt(d,(hx+175,cy+170),'↑',60,fill=RED,st=6)
        if step>=2:
            v=ease((lt-0.2)/0.6)
            hx=cx-380; bh=int(170*v)
            d.rounded_rectangle((hx-200,cy+120-bh,hx-150,cy+120),10,fill=RED)
            txt(d,(hx-175,cy+170),'↑',60,fill=RED,st=6)
            d.line((cx+240,cy+40,cx-240+int(480*(1-v)),cy+40),fill=(255,255,255),width=8)
            txt(d,(cx,cy+90),'見つめ返す',40,st=6)
        d.text((28,112),'※図はイメージ（増えた量は単純化）',font=F(24),fill=(230,230,236),anchor='la',stroke_width=4,stroke_fill='black')
