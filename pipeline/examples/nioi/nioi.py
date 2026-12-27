import sys; sys.path.insert(0,'/home/claude')
from short import *
WT=1.0; O='/home/claude/nioi/'; V=O+'v/'
S=[
 dict(w=K,say='こたつのアレ、猫は大嫌いかも。',sub='',c=('grump',10.2,1,.5,.5,1.)),
 dict(w=Z,say='え、ボクの足！？',sub='え、ボクの足！？',c=('wow',4.6,1,.55,.5,1.)),
 dict(w=K,say='足じゃない。ヒントは、丸い、冬の食べ物。',sub='足じゃない。ヒントは\n丸い、冬の食べ物',c=('black',.6,1,.5,.5,1.),gap=1.4,count=1),
 dict(w=K,say='正解は、みかん。',sub='正解は、みかん',c=('wash',WT,1,.5,.5,1.),pay=.1,hit=1,two=1),
 dict(w=Z,say='あんなにいい匂いなのに！？',sub='あんなに\nいい匂いなのに！？',c=('wow',5.9,.8,.5,.5,1.)),
 dict(w=K,say='猫の鼻は、人間よりずっと敏感。',sub='猫の鼻は\n人間よりずっと敏感',c=('nose',3,1,.68,.5,1.)),
 dict(w=K,say='みかんやレモンの匂いは、苦手な猫が多い。',sub='みかんやレモンの匂いは\n苦手な猫が多い',c=('lemon',12,1.,.5,.5,1.)),
 dict(w=Z,say='じゃあ、イタズラ防止に使える！',sub='じゃあ\nイタズラ防止に使える！',c=('flower',7.4,1,.42,.5,1.)),
 dict(w=K,say='待って！アロマオイルは、絶対ダメ。',sub='待って！アロマオイルは\n絶対ダメ',c=('mist',2,1,.5,.5,1.),pay=.55,hit=1),
 dict(w=K,say='柑橘の精油は、猫には毒になる。',sub='柑橘の精油は\n猫には毒になる',c=('mist',6,1,.5,.5,1.3)),
 dict(w=Z,say='こわっ！じゃあ、どうするの？',sub='こわっ！\nじゃあ、どうするの？',c=('tabby',.9,1,.5,.5,1.)),
 dict(w=K,say='みかんは、猫から離れてむく。皮は、すぐ捨てる。',sub='みかんは、猫から離れてむく。\n皮は、すぐ捨てる',c=('calico',6,.6,.5,.5,1.),pay=.05),
 dict(w=Z,say='ボクは、皮ごと食べる！',sub='ボクは\n皮ごと食べる！',c=('grump',2.2,1,.5,.5,1.),horse=1),
 dict(w=K,say='聞いてない。あなたの猫は、逃げる？平気？',sub='聞いてない。\nあなたの猫は、逃げる？平気？',c=('calico',1.6,.8,.5,.5,1.)),
]
def scene(L,lt,t):
    n,t0,sp,cx,cy,z=L['c']; return clip(V+n+'.mov',t0+lt*sp,cx,cy,z)
# モザイクの丸いもの（答えは隠す）
def ball(sz=440,n=9):
    a=np.zeros((n,n,4),np.uint8)
    for y in range(n):
        for x in range(n):
            u,v=(x+.5)/n*2-1,(y+.5)/n*2-1; r=u*u+v*v
            if r<1.02: s=1.12-.42*((u+.4)**2+(v+.45)**2)**.5; a[y,x]=(min(255,int(255*s)),min(255,int(150*s)),int(34*s),255)
    return Image.fromarray(np.repeat(np.repeat(a,sz//n,0),sz//n,1),'RGBA')
BL=ball(405)
MK=Image.open(V+'mikan.png').convert('RGBA'); MK=MK.resize((620,int(MK.height*620/MK.width)),Image.LANCZOS)
def over(d,L,lt,t,fr):
    if L is S[0]:
        fr.alpha_composite(BL,(337,int(880+math.sin(t*3)*8))); txt(ImageDraw.Draw(fr),(537,1080),'？',220,'white',18,f=FD); return
    if L.get('count'):
        fr.alpha_composite(BL.resize((300,300),0),(390,300)); u=t-L['t1']; d=ImageDraw.Draw(fr)
        txt(d,(538,450),str(3-min(2,int(u/.45))) if 0<=u else '？',170,'white',16,f=FD)
    if L['say'].startswith('正解'): big(d,(W/2,420),'みかん',int(230*back(lt/.2)))
    if L['say'].startswith('待って') and lt>.5: k=back((lt-.5)/.2); big(d,(W/2,430),'精油は危険',int(165*k))
    if L['say'].startswith('柑橘'): txt(d,(W/2,400),'猫は、精油を体で分解しにくい',58,'white',10)
    if L['say'].startswith('みかんは、猫'):
        x=230+1000*ease((lt-.5)/1.1)**1.6
        if x<W-10: q=MK.crop((0,0,min(MK.width,int(W-x)),MK.height)); fr.alpha_composite(q,(int(x),760))
        d=ImageDraw.Draw(fr); txt(d,(W/2,400),'食べさせるのもNG',84*back(lt/.2),'white',12)
def cover(d,t):
    txt(d,(W/2,240),'猫が逃げる',150,st=16); big(d,(W/2,1400),'こたつのアレ',int(158*(1+.08*max(0,math.sin((t-.1)*4.2))*(.1<t<1.))))
if __name__=='__main__': run(S,scene,over,'nioi',O,'/home/claude/bgm/Investigations_loop.wav','猫が逃げる、こたつのアレ',['参考：Pet Poison Helpline・VCA・Agria（説明欄）','※好みには個体差があります／映像：Adobe Stock'],cover)
