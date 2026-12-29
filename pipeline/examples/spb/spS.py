# 宇宙に半年いると、骨は何%へる？（E8-N3「結果が見える」・上に題名をずっと出す）
# 資料：NASA（ISS Benefits for Humanity／Bone and Mineral Evaluation and Analysis）・Gabel ほか（Sci Rep 2022）。素材：Adobe Stock（/home/claude/sp/p）
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/short_base')
from short import *
O='/home/claude/sp/s/'
sys.path.insert(0,'/home/claude/sp')
import numpy as np
S=[
 dict(w=K,say='宇宙に半年いたら、あなたの骨、何パーセントへる？',sub='',c=('iss',0.0,1,.55,.5,1.)),
 dict(w=Z,say='ゼロ！浮いてるだけだし！',sub='ゼロ！\n浮いてるだけだし！',c=('float',1.0,1,.5,.5,1.)),
 dict(w=K,say='3秒で予想して。',sub='3秒で予想して',c=('xray',2.0,1,.62,.45,1.),gap=1.45,count=1),
 dict(w=K,say='と思うじゃん？腰や背骨の骨は、ろくから、じゅっパーセントへる。',sub='腰や背骨の骨は\n6〜10%へる',c=('xray',6.0,1,.62,.45,1.),pay=1.2,bone=1),
 dict(w=Z,say='え、使ってないのに！？',sub='え、使ってないのに！？',c=('skel',0.5,1,.5,.5,1.1)),
 dict(w=K,say='使わないから、へる。重さを支えなくていいからだ。',sub='使わないから、へる\n重さを支えなくていいから',c=('float',6.0,1,.5,.5,1.)),
 dict(w=K,say='地球のお年寄りの、1年分以上が、たった1か月でへる。',sub='地球のお年寄りの1年分以上が\nたった1か月でへる',c=('rehab',1.0,1,.62,.45,1.),pay=1.6,hit=1,cmp=1),
 dict(w=Z,say='帰ったら、すぐ戻るよね？',sub='帰ったら、すぐ戻るよね？',c=('icy',3.0,1,.5,.6,1.)),
 dict(w=K,say='17人を調べたら、1年たっても、9人は戻りきらなかった。',sub='17人のうち9人は\n1年たっても戻りきらない',c=('night',8.0,1,.5,.5,1.),pay=1.9,ppl=1),
 dict(w=Z,say='ボク、ニンジンで骨を守る！',sub='ボク、ニンジンで\n骨を守る！',c=('tread',2.0,1,.5,.5,1.),horse=1),
 dict(w=K,say='ニンジンじゃ無理。あなたは、宇宙に半年、行ってみたい？',sub='ニンジンじゃ無理\n宇宙に半年、行ってみたい？',c=('earth',4.0,1,.6,.5,1.)),
]
def scene(L,lt,t):
    n,t0,sp,cx,cy,z=L['c']; return clip(O+'../p/'+n+'.mkv',t0+lt*sp,cx,cy,z)
_r=np.random.RandomState(7); NP=[(x,y) for x,y in zip(_r.uniform(-1,1,70),_r.uniform(-1,1,70)) if x*x+y*y<.92]
EG=sorted({(min(i,j),max(i,j)) for i,(x,y) in enumerate(NP) for _,j in sorted(((x-a)**2+(y-b)**2,j) for j,(a,b) in enumerate(NP) if j!=i)[:3]})
CUT=set(_r.choice(len(EG),int(len(EG)*.12),replace=False))
def lat(d,cx,cy,R,loss):
    d.ellipse((cx-R-10,cy-R-10,cx+R+10,cy+R+10),fill=(70,18,24,235),outline=(240,225,200),width=9)
    for k,(i,j) in enumerate(EG):
        if loss and k in CUT: continue
        (a,b),(c,e)=NP[i],NP[j]; d.line((cx+a*R,cy+b*R,cx+c*R,cy+e*R),fill=(245,232,205),width=7 if loss else 11)
def over(d,L,lt,t,fr):
    if L.get('count'):
        u=t-L['t1']; txt(d,(W/2,700),str(3-min(2,int(u/.45))) if 0<=u<1.4 else '？',190,'white',16,f=FD)
    if L.get('bone'):
        if lt<1.2: txt(d,(W/2,700),'と思うじゃん？',100*back(lt/.2),'white',13)
        else:
            lat(d,W/2-250,760,190,0); lat(d,W/2+250,760,190,1)
            txt(d,(W/2-250,990),'出発の前',48,'white',8); txt(d,(W/2+250,990),'半年後',48,RED,8); txt(d,(W/2,505),'骨の中（イメージ）',40,'white',7)
            big(d,(W/2+250,760),'-6〜10%',int(100*back((lt-1.2)/.2)))
    if L.get('cmp') and lt>.3:
        for i,(a,b,v,col) in enumerate((('宇宙 1か月','1〜2%',1.,RED),('地球のお年寄り 1年','0.5〜1%',.5,(210,215,230)))):
            y=560+i*170; u=ease((lt-.3-i*.4)/.5); txt(d,(90,y),a,48,'white',8,'la')
            d.rounded_rectangle((90,y+70,90+max(10,int(640*v*u)),y+130),14,fill=col); u>.3 and txt(d,(110+int(640*v*u),y+100),b,56,'white',8,'lm')
    if L.get('ppl'):
        for i in range(17):
            x=W/2-(8*58)+i*58; y=700; red=i<9 and lt>1.9+i*.05; col=RED if red else (225,228,238)
            d.ellipse((x-18,y-80,x+18,y-44),fill=col); d.rounded_rectangle((x-22,y-38,x+22,y+40),12,fill=col)
        lt>2.4 and big(d,(W/2,880),'9人／17人',110)
def cover(d,t): pass
if __name__=='__main__': run(S,scene,over,'spS',O,'/home/claude/bgm/Investigations_loop.wav','',['資料：NASA（ISS Benefits for Humanity ほか）','研究：Gabel ほか（Scientific Reports 2022）','映像：Adobe Stock（イメージ）'],cover,title=('宇宙に半年いると','骨は何%へる？'))
