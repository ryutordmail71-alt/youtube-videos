# 単品ショート11本：データ（scripts.py）から作る共通の描画（2026-12-31）
import sys,re,os; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/tan')
from common import *
import common
V='/home/claude/v/'; EXT={'phone':'/home/claude/hebi/v/phone.mov','both':'/home/claude/hebi/v/both.mov'}
_p={}
def shot(s,lt):
    # "名前@開始秒:cx,cy,z"（写真は開始秒なし。ゆっくり寄る）
    m=re.match(r'(\w+)(?:@([\d.]+))?(?::([\d.,]+))?(~?)$',s); n,t0,c,bl=m.groups(); c=[float(x) for x in (c or '.5,.5,1').split(',')]; cx,cy=c[0],c[1]; z=c[2] if len(c)>2 else 1.; dk=c[3] if len(c)>3 else 1.
    j=V+n+'.jpg'
    if os.path.exists(j):
        if n not in _p: _p[n]=np.array(Image.open(j).convert('RGB'))
        a=cut(_p[n],cx+.012*lt,cy,z*(1+.07*lt))
    else: a=clip(EXT.get(n,V+n+'.mov'),float(t0 or 0)+lt,cx,cy,z)
    if bl: a=dim(cv2.GaussianBlur(cv2.resize(a,(270,480)),(0,0),5),.75); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
    return a if dk==1 else dim(a,dk)
BGM={'v':'/home/claude/bgm/Volatile_Reaction_loop.wav','i':'/home/claude/bgm/Investigations_loop.wav','s':'/home/claude/bgm/Inspired.mp3'}
def lines(raw):
    S=[]
    for r in raw:
        w,say,sub,sc=r[:4]; L=dict(w=w,say=say,sub=sub,sc=sc); L.update(r[4] if len(r)>4 else {})
        m=re.match(r'(それもハズレ。|ハズレ。)',say)
        if m: L['hz']=1.15 if m[1][0]=='そ' else .72; L['sub']=''; L['sub2']=(L['hz'],sub)
        if L.get('count'): L['gap']=1.35
        S.append(L)
    return S
def scene(L,lt,t):
    sub2(L,lt)
    s=L['sc']
    if isinstance(s,tuple): s=s[1] if lt>=s[2] else s[0]; 
    q=lt-(L['sc'][2] if isinstance(L['sc'],tuple) and lt>=L['sc'][2] else 0)
    return shot(s,q)
def over(d,L,lt,t,fr):
    if L.get('hz') and lt<L['hz']: hazure(d,lt,y=700)
    if L.get('count'): count(d,L,lt)
    for b in L.get('big',[]):
        tx,t0,y,sz,col=b
        sz=min(sz,int(sz*900/max(1,F(sz,FD).getlength(tx))))
        if lt>=t0: big(d,(W/2,y),tx,int(sz*back((lt-t0)/.2)),col)
    if L.get('end'):
        k=back((lt-.2)/.3) if lt>.2 else 0
        if k>0: d.rounded_rectangle((130,1100,950,1200),50,fill=(255,255,255,240)); d.text((540,1150),L['end'],font=F(46),fill=(20,22,36),anchor='mm')
def make(key):
    import scripts; T=scripts.T[key]; O=f'/home/claude/tan/{key}/'; os.makedirs(O,exist_ok=True)
    run(lines(T['S']),scene,over,key,O,BGM[T.get('bgm','v')],'',T['src'],cover,title=T['title'])
if __name__=='__main__':
    k=sys.argv.pop(1); make(k)
