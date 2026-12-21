exec(open('/home/claude/hb/th.py').read().split("make([(")[0])
Wd, Ht = 1080, 1920
pro.W, pro.H = Wd, Ht
cv = pro.background(PH + 'p3.jpg', blur=22, dark=0.35, tint=(8, 20, 45), tint_a=0.55, cx=0.5)
pro.light(cv, int(Wd * 0.6), int(Ht * 0.65), int(Ht * 0.45), (40, 150, 255), 130)
sub = pro.rim(pro.cutout(PH + 'p3.jpg'), (120, 200, 255), width=10)
pro.place(cv, sub, int(Wd * 0.55), int(Ht * 0.70), h=int(Ht * 0.58))
y = 120
for (txt, sz, st), dy in [(('全力の馬', 170, SIL), 220), (('鼻だけで', 200, AIR), 250), (('1800L', 240, RED), 0)]:
    t = fx2.marble(txt, sz, st[0], st[1], st[2], st[3], F, seed=len(txt) + sz, light=st[4])
    cv.alpha_composite(t, ((Wd - t.width) // 2, y)); y += dy
p = fx2.plate('1分で吸う空気', 56, F); cv.alpha_composite(p, ((Wd - p.width) // 2, Ht - p.height - 120))
cv = pro.vignette(cv, 0.4)
cv.convert('RGB').save('/home/claude/hb/th/cover.jpg', quality=90)
cv.convert('RGB').resize((270, 480)).save('/tmp/claude-0/cover_s.jpg')
