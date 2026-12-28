# 猫と目が合ったら、じっと見る？（E8-N1「今日使える」・上に題名をずっと出す）
# 研究：Humphrey ほか（Scientific Reports 2020、サセックス大学）。素材：Adobe Stock（/home/claude/blk/v）
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/short_base')
from short import *
O='/home/claude/blk/'; V=O+'v/'
S=[
 dict(w=K,say='猫と目が合った。じっと見つめ返す？',sub='',c=('stare',4.6,1,.5,.42,1.)),
 dict(w=Z,say='見つめ返す！愛をこめて！',sub='見つめ返す！\n愛を込めて！',c=('stare',7.6,1,.5,.42,1.1)),
 dict(w=K,say='3秒で予想して。',sub='3秒で予想して',c=('cage',1.0,1,.5,.45,1.),gap=1.45,count=1),
 dict(w=K,say='と思うじゃん？じっと見られると、猫はこわいかも。',sub='じっと見られると\n猫は怖いかも',c=('cage',6.0,1,.5,.45,1.15),pay=1.0),
 dict(w=Z,say='じゃあ、どうするの！？',sub='じゃあ、どうするの！？',c=('calico',1.2,1,.5,.4,1.)),
 dict(w=K,say='正解は、ゆっくりまばたき。',sub='正解は、ゆっくりまばたき',c=('blink2',2.0,1,.6,.48,1.9),pay=.9,hit=1),
 dict(w=K,say='イギリスの実験。飼い主が、ゆっくりまばたきすると、',sub='イギリスの実験。飼い主が\nゆっくりまばたきすると',c=('blink',3.0,1,.25,.55,1.25)),
 dict(w=K,say='猫も、目を細めて返した。',sub='猫も、目を細めて返した',c=('purr',6.5,1,.5,.42,1.),pay=.6),
 dict(w=Z,say='知らない人でも、いける？',sub='知らない人でも、いける？',c=('hand',14.5,1,.4,.5,1.0)),
 dict(w=K,say='いける。知らない人の手にも、近づきやすくなった。',sub='知らない人の手にも\n近づきやすくなった',c=('hand',17.5,1,.45,.5,1.0),pay=1.6),
 dict(w=K,say='やり方。目を細めて、ほほえむ顔で、',sub='やり方：目を細めて\nほほえむ顔で',c=('stern',1.0,1,.5,.6,1.15),how=1),
 dict(w=K,say='ゆっくり目を閉じて、ゆっくり開ける。',sub='ゆっくり目を閉じて\nゆっくり開ける',c=('stern',4.5,1,.5,.6,1.15),how=2),
 dict(w=Z,say='ボクもやる！…ニンジンの前だと、目が全開になっちゃう。',sub='ボクもやる！\nニンジンの前だと\n目が全開！',c=('calico',6.0,1,.5,.4,1.),horse=1),
 dict(w=K,say='ニンジンは見なくていい。あなたの猫は、まばたき返した？',sub='ニンジンは見なくていい\nあなたの猫は、まばたき返した？',c=('blink2',12.0,1,.6,.48,1.9)),
]
def scene(L,lt,t):
    n,t0,sp,cx,cy,z=L['c']; return clip(O+'p/'+n+'.mkv',t0+lt*sp,cx,cy,z)
def over(d,L,lt,t,fr):
    if L.get('count'):
        u=t-L['t1']; txt(d,(W/2,600),str(3-min(2,int(u/.45))) if 0<=u<1.4 else '？',190,'white',16,f=FD)
    s=L['say']
    if s.startswith('猫と目が'): txt(d,(W/2,560),'じーっ…',int(96*back(lt/.25)),'white',13)
    if s.startswith('と思うじゃん'):
        if lt<1.0: txt(d,(W/2,600),'と思うじゃん？',100*back(lt/.2),'white',13)
        else: big(d,(W/2,600),'じっと見る＝こわい',int(104*back((lt-1.0)/.2)))
    if s.startswith('正解は'): big(d,(W/2,600),'ゆっくりまばたき',int(118*back((lt-.9)/.2))) if lt>.9 else None
    if s.startswith('猫も、目を'): lt>.6 and big(d,(W/2,600),'猫も返した',int(120*back((lt-.6)/.2)))
    if s.startswith('いける'): lt>1.6 and big(d,(W/2,600),'近づきやすく',int(118*back((lt-1.6)/.2)))
    if L.get('how'):
        txt(d,(W/2,520),'① 目を細めて ほほえむ',62,'white' if L['how']==1 else (200,200,200),10)
        L['how']==2 and txt(d,(W/2,620),'② ゆっくり閉じて、開ける',62,'white',10)
def cover(d,t): pass
if __name__=='__main__': run(S,scene,over,'blkS',O,'/home/claude/bgm/Investigations_loop.wav','',['研究：Humphrey ほか（Scientific Reports 2020・サセックス大学）','※個体差があります／映像：Adobe Stock（イメージ）'],cover,title=('猫と目が合ったら','じっと見る？'))
