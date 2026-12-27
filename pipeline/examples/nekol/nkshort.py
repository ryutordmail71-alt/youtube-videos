# 長尺「猫の『なぜ？』20選」の入口のショート（E8-N1「今日使える」・上に題名をずっと出す）
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/short_base')
from short import *
O='/home/claude/nekol/'; V=O+'v/'
S=[
 dict(w=K,say='猫がお腹を見せてきた。なでていい？',sub='',c=('belly',.5,1,.42,.5,1.)),
 dict(w=Z,say='もちろん！なでる！',sub='もちろん！なでる！',c=('belly',3.0,1,.45,.5,1.25)),
 dict(w=K,say='3秒で予想して。',sub='3秒で予想して',c=('bed',2.0,1,.45,.5,1.),gap=1.45,count=1),
 dict(w=K,say='と思うじゃん？お腹は、さわられるのが苦手な猫が多い。',sub='お腹は、さわられるのが\n苦手な猫が多い',c=('fight',1.0,1,.62,.5,1.),pay=1.0,hit=1),
 dict(w=Z,say='じゃあ、なんで見せるの！？',sub='じゃあ、なんで見せるの！？',c=('window',10.0,1,.62,.5,1.)),
 dict(w=K,say='あなたの前で、安心してるっていう、あいさつ。',sub='「あなたの前で安心してる」\nというあいさつ',c=('belly',8.5,1,.42,.5,1.),pay=1.2),
 dict(w=K,say='なでるなら、頭がおすすめ。',sub='なでるなら、頭がおすすめ',c=('fluffy',9.0,1,.5,.5,1.)),
 dict(w=K,say='お腹は、体の中でも弱い場所だからね。',sub='お腹は、体の中でも\n弱い場所だからね',c=('stroke',3.0,1,.45,.5,1.)),
 dict(w=K,say='しっぽをパタパタしだしたら、なでるのをやめよう。',sub='しっぽパタパタは\nなでるのをやめる合図',c=('stroke',14.0,1,.5,.5,1.),pay=1.3),
 dict(w=Z,say='ボクのお腹は、なでていいよ！',sub='ボクのお腹は\nなでていいよ！',c=('kits',3.0,1,.5,.5,1.),horse=1),
 dict(w=K,say='聞いてない。あなたの猫は、お腹をさわらせてくれる？',sub='聞いてない。あなたの猫は\nお腹をさわらせてくれる？',c=('hug',3.0,1,.42,.5,1.)),
]
def scene(L,lt,t):
    n,t0,sp,cx,cy,z=L['c']; return clip(V+n+'.mov',t0+lt*sp,cx,cy,z)
def over(d,L,lt,t,fr):
    if L.get('count'):
        u=t-L['t1']; txt(d,(W/2,560),str(3-min(2,int(u/.45))) if 0<=u<1.4 else '？',190,'white',16,f=FD)
    if L['say'].startswith('と思うじゃん'):
        if lt<1.0: txt(d,(W/2,560),'と思うじゃん？',100*back(lt/.2),'white',13)
        else: big(d,(W/2,560),'なでて、じゃない',int(118*back((lt-1.0)/.2)))
    if L['say'].startswith('あなたの前で') and lt>1.2: big(d,(W/2,560),'安心のあいさつ',int(120*back((lt-1.2)/.2)))
    if L['say'].startswith('なでるなら'): txt(d,(W/2,560),'頭をなでよう',90*back(lt/.2),'white',12)
def cover(d,t): pass
if __name__=='__main__': run(S,scene,over,'nkshort',O,'/home/claude/bgm/Investigations_loop.wav','',['資料：Cats Protection・VCA（説明欄）','※個体差があります／映像：Adobe Stock'],cover,title=('猫のお腹見せは','「なでて」？'))
