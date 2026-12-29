# 叱られた犬のあくび、眠いから？（E8-N1「今日使える」・上に題名をずっと出す）
# 研究：Vieira de Castro ほか（PLOS ONE 2020）・Deldalle & Gaunet（J Vet Behav 2014）。素材：Adobe Stock（/home/claude/ak/v）
import sys; sys.path.insert(0,'/home/claude/youtube-videos/pipeline/examples/short_base')
from short import *
O='/home/claude/ak/'
S=[
 dict(w=K,say='叱ったら、犬があくび。これって、眠いから？',sub='',c=('scold',0.5,1,.33,.5,1.)),
 dict(w=Z,say='眠いんだ！反省ゼロ！',sub='眠いんだ！\n反省ゼロ！',c=('yawnv',2.4,1,.55,.4,1.1)),
 dict(w=K,say='3秒で予想して。',sub='3秒で予想して',c=('pug',4.0,1,.5,.5,1.),gap=1.45,count=1),
 dict(w=K,say='と思うじゃん？緊張のサインかもしれない。',sub='緊張のサインかも\nしれない',c=('lick',0.4,1,.5,.45,1.15),pay=1.0),
 dict(w=Z,say='え、なんでわかるの！？',sub='え、なんでわかるの！？',c=('dach',0.0,1,.5,.4,1.)),
 dict(w=K,say='ポルトガルの、きゅうじゅうにひきの研究。',sub='ポルトガルの\n92匹の研究',c=('train',0.0,1,.5,.5,1.)),
 dict(w=K,say='怒鳴るなど、こわい教え方の教室の犬ほど、',sub='怒鳴るなど、怖い教え方の\n教室の犬ほど',c=('scold',2.5,1,.33,.5,1.1)),
 dict(w=K,say='あくびや口なめが、多かった。',sub='あくびや口なめが\n多かった',c=('pug',16.3,1,.52,.45,1.0),pay=.7,hit=1),
 dict(w=Z,say='ドキドキの、あくびなんだ！',sub='ドキドキの\nあくびなんだ！',c=('guilty',2.0,1,.4,.5,1.)),
 dict(w=K,say='だから、あくびが続いたら、いったん休む。',sub='あくびが続いたら\nいったん休む',c=('lick',3.6,1,.5,.45,1.),how=1),
 dict(w=K,say='怒鳴らずに、できたらほめる。',sub='怒鳴らずに\nできたらほめる',c=('couch',4.0,1,.5,.42,1.),how=2),
 dict(w=Z,say='ボクは、ニンジンでほめてほしい！',sub='ボクは\nニンジンで\nほめてほしい！',c=('couch',8.0,1,.5,.42,1.),horse=1),
 dict(w=K,say='ニンジンは関係ない。あなたの犬は、叱るとあくびする？',sub='ニンジンは関係ない\nあなたの犬は、叱るとあくびする？',c=('yawnv',1.2,1,.55,.4,1.1)),
]
def scene(L,lt,t):
    n,t0,sp,cx,cy,z=L['c']; return clip(O+'p/'+n+'.mkv',t0+lt*sp,cx,cy,z)
def over(d,L,lt,t,fr):
    if L.get('count'):
        u=t-L['t1']; txt(d,(W/2,600),str(3-min(2,int(u/.45))) if 0<=u<1.4 else '？',190,'white',16,f=FD)
    s=L['say']

    if s.startswith('と思うじゃん'):
        if lt<1.0: txt(d,(W/2,600),'と思うじゃん？',100*back(lt/.2),'white',13)
        else: big(d,(W/2,600),'緊張のサイン？',int(110*back((lt-1.0)/.2)))
    if s.startswith('ポルトガル'): big(d,(W/2,600),'92匹',int(150*back(lt/.2)))
    if s.startswith('あくびや口なめ'): lt>.7 and big(d,(W/2,600),'こわい教室ほど多い',int(96*back((lt-.7)/.2)))
    if L.get('how'):
        txt(d,(W/2,520),'① あくびが続いたら休む',62,'white' if L['how']==1 else (200,200,200),10)
        L['how']==2 and txt(d,(W/2,620),'② 怒鳴らず、ほめる',62,'white',10)
def cover(d,t): pass
if __name__=='__main__': run(S,scene,over,'akS',O,'/home/claude/bgm/Investigations_loop.wav','',['研究：Vieira de Castro ほか（PLOS ONE 2020）','Deldalle & Gaunet（J. Vet. Behav. 2014）','※個体差があります／映像：Adobe Stock（イメージ）'],cover,title=('叱られた犬のあくび','眠いから？'))
