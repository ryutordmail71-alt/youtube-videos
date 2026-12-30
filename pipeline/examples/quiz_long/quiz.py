# 本編「生き残りクイズ」冒頭サンプル（2026-12-30・横1920x1080）
import sys; sys.path.insert(0,'/home/claude')
import short; short.W,short.H=1920,1080
from short import *
import eng
W,H=1920,1080; O='/home/claude/honpen/'; HV='/home/claude/hebi/v/'; KV='/home/claude/kurage/v/'; V=O+'v/'
_i=Image.open(HV+'viper.jpg').convert('RGB'); VP=np.array(_i)
g_=cv2.cvtColor(VP,cv2.COLOR_RGB2GRAY); m=np.zeros((g_.shape[0]+2,g_.shape[1]+2),np.uint8); a_=cv2.GaussianBlur(VP,(0,0),1.5)
for p in ((5,5),(1560,5),(1560,2300),(1560,1200),(5,900)): cv2.floodFill(a_,m,p,(0,0,0),(3,)*3,(3,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE)
A=255-m[1:-1,1:-1]; A=cv2.morphologyEx(cv2.morphologyEx(A,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((25,25))); A=cv2.GaussianBlur(cv2.erode(A,np.ones((9,9))),(0,0),1.6); VR=np.dstack([VP,A])
dim=lambda a,k: cv2.convertScaleAbs(a,alpha=k)
def viper(lt,t0=.12,x1=-60,y1=200,s1=.60):
    bg=dim(clip(V+'trail.mov',3+lt*.5,.42,.62,1.35),.85); u=back((lt-t0)/.3,1.2) if lt>t0 else 0; s=s1*(.86+.14*u)+.012*max(0,lt-.5)
    sp=cv2.warpAffine(VR.astype(np.float32),np.float32([[s,0,x1-420*(1-u)],[0,s,y1+260*(1-u)]]),(W,H)); put(bg,np.clip(sp,0,255).astype(np.uint8),0,0); return bg
def cutv(cx,cy,z):
    a=VP; h,w=a.shape[:2]; cw=w/z; ch=cw*H/W; x=int(min(max(cx*w-cw/2,0),w-cw)); y=int(min(max(cy*h-ch/2,0),h-ch)); return cv2.resize(a[y:y+int(ch),x:x+int(cw)],(W,H),interpolation=cv2.INTER_CUBIC)
Q1=dict(n=1,opt=['口で、毒を吸う','ひもで、強く縛る','離れて、119番'],ok=2); Q2=dict(n=2,opt=['水道の水','海の水','砂でこする'],ok=1)
S=[
 dict(w=K,say='足元に、毒ヘビ。',sub='足元に、毒ヘビ。',sc='viper',snap=[.3]),
 dict(w=K,say='水の中に、ワニ。',sub='水の中に、ワニ。',sc='croc'),
 dict(w=K,say='海には、サメ。',sub='海には、サメ。',sc='shark'),
 dict(w=K,say='襲われた、その時。あなたなら、どうする？',sub='襲われた、その時\nあなたなら、どうする？',sc='ask',gap=.15),
 dict(w=Z,say='ボクは、死んだふり！',sub='ボクは、死んだふり！',sc='horse',horse=1),
 dict(w=K,say='はい、ライフが1つ減りました。',sub='はい、ライフが1つ減りました',sc='horse2',horse=1,lose=.35),
 dict(w=Z,say='えー！まだ始まってないよ！',sub='えー！\nまだ始まってないよ！',sc='horse',horse=1,gap=.15),
 dict(w=K,say='ルールは1つ。ハズレたら、ライフが1つ減る。',sub='ハズレたら\nライフが1つ減る',sc='rule'),
 dict(w=K,say='ライフは3つ。10問、生き残れたら勝ち。',sub='10問、生き残れたら勝ち',sc='rule2',gap=.2),
 dict(w=K,say='第1問。山道で、毒ヘビに足を噛まれた。',sub='山道で\n毒ヘビに足を噛まれた',sc='q1',q=Q1,show=0,snap=[1.5]),
 dict(w=K,say='最初にやるのは、どれ？',sub='最初にやるのは、どれ？',sc='q1b',q=Q1,show=0),
 dict(w=K,say='A、口で、毒を吸う。',sub='',sc='q1b',q=Q1,show=1),
 dict(w=K,say='B、ひもで、強く縛る。',sub='',sc='q1b',q=Q1,show=2),
 dict(w=K,say='C、離れて、119番。',sub='',sc='q1b',q=Q1,show=3),
 dict(w=K,say='3秒で、決めて。',sub='3秒で決めて！',sc='q1b',q=Q1,show=3,count=1,gap=3.05),
 dict(w=Z,say='Aでしょ！映画で見たもん！',sub='Aでしょ！\n映画で見たもん！',sc='pain',q=Q1,show=3,pick=0),
 dict(w=K,say='Aは、ハズレ。',sub='Aは、ハズレ',sc='pain2',q=Q1,show=3,pick=0,ng=[0],lose=.5,gap=.12),
 dict(w=K,say='専用の吸引器で、試した実験がある。',sub='専用の吸引器で\n試した実験がある',sc='pct'),
 dict(w=K,say='15分吸って、取れたのは、たったの、0.04パーセント。',sub='15分吸って\n取れたのは…',sc='pct2',pay=2.6,px=960,py=400,gap=.25),
 dict(w=Z,say='ほぼゼロじゃん！じゃあ、B？',sub='ほぼゼロじゃん！\nじゃあ、B？',sc='ank',q=Q1,show=3,ng=[0],pick=1),
 dict(w=K,say='と、思うじゃん？それも、ハズレ。',sub='と、思うじゃん？',sub2=(1.1,'それも、ハズレ'),sc='ank',q=Q1,show=3,ng0=[0],ng=[0,1],ngt=1.2,pick=1),
 dict(w=K,say='血が止まると、手足が、もっと危なくなる。',sub='血が止まると\n手足がもっと危なくなる',sc='ank2'),
 dict(w=K,say='正解は、C。まず、ヘビから離れて、119番。',sub='まず、ヘビから離れて\n119番',sc='phone',q=Q1,show=3,ng=[0,1],good=1,pay=.75,hit=1,px=1480,py=640,gap=.15),
 dict(w=Z,say='待ってる間は、何するの？',sub='待ってる間は\n何するの？',sc='phone2'),
 dict(w=K,say='動かない。そして、指輪と時計を外す。',sub='動かない',sub2=(1.05,'指輪と時計を外す'),sc='ring',pay=1.05,px=960,py=430),
 dict(w=K,say='腫れると、抜けなくなるから。',sub='腫れると\n抜けなくなるから',sc='ring2',gap=.2),
 dict(w=Z,say='あぶな。ライフ、あと2つだ。',sub='あぶな…\nライフ、あと2つだ',sc='horse3',horse=1),
 dict(w=K,say='ちなみに次は、もっと間違えやすい。',sub='次は\nもっと間違えやすい',sc='next',gap=.2),
 dict(w=K,say='第2問。海で、クラゲに刺された。',sub='海で\nクラゲに刺された',sc='jel',q=Q2,show=0),
 dict(w=K,say='洗うなら、どれ？',sub='洗うなら、どれ？',sc='jel2',q=Q2,show=3,count=1,gap=3.05),
 dict(w=Z,say='水道の水！これは、自信ある！',sub='水道の水！\nこれは、自信ある！',sc='jel2',q=Q2,show=3,pick=0,gap=.1),
 dict(w=K,say='本当に、それでいい？',sub='本当に、それでいい？',sc='jel3',q=Q2,show=3,pick=0,gap=.6),
]
def scene(L,lt,t):
    s=L['sc']; q=lt+(L['t0']-L.get('g0',L['t0']))
    if s=='viper': return viper(lt)
    if s=='croc': return clip(V+'croc.mov',2+lt,.62,.55,1.25+.16*lt)
    if s=='shark': return clip(V+'shark.mov',3.4+lt*1.1,.5,.5,1.)
    if s=='ask': return cutv(.55,.36,1.0+.05*lt)
    if s.startswith('horse'): return dim(cv2.GaussianBlur(clip(V+'trail.mov',8+lt,.5,.5,1.),(0,0),14),.7)
    if s=='rule': return dim(clip(V+'croc.mov',6+lt,.6,.5,1.1),.55)
    if s=='rule2': return dim(clip(V+'shark.mov',7+lt,.5,.5,1.),.6)
    if s=='q1': return viper(lt,1.35,-40,230,.56) if lt>1.2 else clip(V+'trail.mov',14+lt,.42,.55,1.15)
    if s=='q1b': return dim(clip(HV+'both.mov',.5+q%10,.60,.52,1.25),1.45)
    if s=='pain': return clip(HV+'pain.mov',4.6+lt,.5,.30,1.)
    if s=='pain2': return clip(HV+'pain.mov',6.4+lt,.5,.30,1.)
    if s=='pct': return cutv(.55,.36,1.15+.05*lt)
    if s=='pct2': return cutv(.60,.36,1.45+.04*lt)
    if s=='ank': return clip(HV+'ank.mov',.5+q,.45,.83,1.)
    if s=='ank2': return clip(HV+'ank.mov',7+lt,.48,.30,1.)
    if s=='phone': return clip(HV+'phone.mov',.4+lt,.62,.5,1.)
    if s=='phone2': return clip(HV+'phone.mov',15+lt,.6,.5,1.15)
    if s=='ring': return clip(HV+'ring.mov',(1 if lt<1.05 else 7)+lt,.5,.5,1.)
    if s=='ring2': return clip(HV+'ring.mov',11.2+lt,.5,.5,1.1)
    if s=='next': return clip(KV+'swarm.mov',12+lt,.5,.5,1.+.05*lt)[::-1].copy()
    if s=='jel': return clip(KV+'feet.mov',4.4+lt,.5,.55,1.) if lt<1.7 else clip(KV+'swarm.mov',3+lt,.6,.5,1.3)[::-1].copy()
    if s=='jel2': return clip(KV+'swarm.mov',6+q,.3,.5,1.2)[::-1].copy()
    return clip(KV+'tap.mov',4.6+lt,.5,.5,1.)
def heart(sz,on=True):
    im=Image.new('RGBA',(sz*2,sz*2),(0,0,0,0)); d=ImageDraw.Draw(im); T=np.linspace(0,2*math.pi,80); x=16*np.sin(T)**3; y=-(13*np.cos(T)-5*np.cos(2*T)-2*np.cos(3*T)-np.cos(4*T)); k=sz*.048
    d.polygon([(sz+a*k,sz+b*k) for a,b in zip(x,y)],fill=(255,62,72,255) if on else (60,60,68,220),outline='white',width=max(3,sz//14)); return im
HO,HX=heart(46),heart(46,False)
def panel(d,b,fill,ol=None,r=26,w=6): d.rounded_rectangle(b,r,fill=fill,outline=ol,width=w)
def hud(fr,t,n):
    d=ImageDraw.Draw(fr)
    if n: panel(d,(44,34,364,122),(14,16,24,215),'white',22,4); txt(d,(204,78),f'第{n}問 / 10',46,'white',0)
    panel(d,(1500,34,1876,122),(14,16,24,215),'white',22,4)
    fr.alpha_composite(HI_S,(1514,40)); lost=[x for x in LOSE if t>=x]
    for i in range(3):
        k=i>=3-len(lost); x=1592+i*88; fr.alpha_composite(HX if k else HO,(x-14,32))
    if lost and t-lost[-1]<.7:
        u=(t-lost[-1])/.7; j=3-len(lost); b=heart(int(46+90*ease(u))); b.putalpha(b.getchannel('A').point(lambda v:int(v*(1-u)))); fr.alpha_composite(b,(max(0,min(W-b.width,1592+j*88+32-b.width//2)),max(0,78-b.height//2)))
HI_S=HI[Z].resize((int(HI[Z].width*76/HI[Z].height),76),Image.LANCZOS)
def cards(fr,L,lt):
    q=L['q']; d=ImageDraw.Draw(fr); X0,X1=1090,1870; ng=L.get('ng',[]) if lt>=L.get('ngt',.25) else L.get('ng0',[])
    for i in range(L['show']):
        new=i==L['show']-1 and L['sc']=='q1b' and not L.get('count') or (L.get('count') and L['q'] is Q2)
        u=back((lt-(.12*i if L['q'] is Q2 else 0))/.25) if new else 1
        x=int(X0+(1-u)*860); y=190+i*172; bad=i in ng; good=L.get('good') and i==q['ok'] and lt>.7; pick=L.get('pick')==i
        col=(22,120,60,240) if good else ((52,52,58,215) if bad else (18,22,38,228)); ol=(120,255,150,255) if good else ((255,214,90,255) if pick and not bad else (255,255,255,235))
        panel(d,(x,y,x+X1-X0,y+148),col,ol,28,10 if good or pick else 5)
        d.ellipse((x+22,y+22,x+126,y+126),fill=(255,255,255,255) if not bad else (120,120,126,255)); d.text((x+74,y+74),'ABC'[i],font=F(70,FD),fill=(20,22,36),anchor='mm')
        d.text((x+156,y+76),q['opt'][i],font=F(64),fill='white' if not bad else (165,165,170),anchor='lm')
        if bad: d.line((x+34,y+34,x+114,y+114),fill=RED+(255,),width=18); d.line((x+114,y+34,x+34,y+114),fill=RED+(255,),width=18)
_y=np.arange(H); _g=np.zeros((H,W,4),np.uint8); _g[...,3]=np.maximum(np.clip((_y-640)/380,0,1)*175,np.clip((170-_y)/170,0,1)*110)[:,None].astype(np.uint8); SHD=Image.fromarray(_g,'RGBA')
HM={k:v.resize((int(v.width*215/v.height),215),Image.LANCZOS) for k,v in HI.items()}; HG=HI[Z].resize((int(HI[Z].width*690/HI[Z].height),690),Image.LANCZOS)
SRC='※映像はイメージ・合成あり：Adobe Stock　資料：Alberts ほか 2004（毒の代わりの液で実験）・CDC・Mayo Clinic'
def frame(t):
    L=S[0]
    for M in S:
        if t>=M['t0']-.04: L=M
    lt=t if L is S[0] else max(0,t-L['t0']+.04); fr=Image.fromarray(np.ascontiguousarray(scene(L,lt,t))).convert('RGBA'); fr.alpha_composite(SHD); d=ImageDraw.Draw(fr); q=L.get('q'); s=L['sc']
    if 'pay' in L:
        P=Image.new('RGBA',(W,H),(0,0,0,0)); ring(ImageDraw.Draw(P),L['px'],L['py'],(lt-L['pay'])/.6,3 if L.get('hit') else 2); fr.alpha_composite(P); d=ImageDraw.Draw(fr)
    if s=='rule' or s=='rule2':
        for i in range(3):
            u=back((lt-.15*i)/.25) if s=='rule' else 1; b=heart(max(8,int(135*u)),not(s=='rule' and i==2 and lt>2.0)); fr.alpha_composite(b,(960-360+i*360-b.width//2,400-b.height//2))
        d=ImageDraw.Draw(fr)
    if q and L['show']: cards(fr,L,lt); d=ImageDraw.Draw(fr)
    if L['t0']>=QS: hud(fr,t,q['n'] if q else (1 if L['t0']<S[28]['t0'] else 2)); d=ImageDraw.Draw(fr)
    elif s in('horse','horse2'): hud(fr,t,0); d=ImageDraw.Draw(fr)
    if L.get('count'):
        n=lt-(L['t1']-L['t0'])
        if n>0: big(d,(545,470),str(max(1,3-int(n))),int(330*(1+.15*max(0,1-(n%1)/.15)))); d.rectangle((0,H-14,int(W*max(0,1-n/3)),H),fill=RED+(255,))
    if s=='pct2' and lt>2.55: big(d,(960,400),'0.04%',int(300*back((lt-2.55)/.22)))
    if s=='ask': pass
    sub=L['sub']
    if L.get('sub2') and lt>=L['sub2'][0]: sub=L['sub2'][1]
    ls=sub.split('\n') if sub else []; col=GREEN if L['w']==Z else 'white'; k=.86+.14*back(lt/.18); sz=min(88,int(1180/max([sum(1 if ord(c)>255 else .6 for c in x) for x in ls] or [1])))
    if L.get('horse'):
        u=back(lt/.4) if s=='horse' or s=='horse3' else 1; im=(HG if L['w']==Z else HG).rotate(math.sin(lt*7)*5*(L['w']==Z),resample=Image.BICUBIC); fr.alpha_composite(im,(230,int(1090-im.height*min(u,1.04)))); d=ImageDraw.Draw(fr)
        for j,x in enumerate(ls): txt(d,(1250,560+(j-(len(ls)-1)/2)*130),x,min(104,int(1060/max(1,len(x))))*k,fill=col)
    else:
        for j,x in enumerate(ls): txt(d,(960,(900 if len(ls)<2 else 850)+j*108),x,sz*k,fill=col)
        for w,x in ((Z,50),(K,W-50-HM[K].width)):
            sp=L['w']==w and L['t0']<=t<L['t1']; fr.alpha_composite(HM[w],(x,int(812-abs(math.sin(lt*9))*24*sp)))
        d=ImageDraw.Draw(fr); txt(d,(50+HM[Z].width//2,1042),'ちゃるめら',27,GREEN,6); txt(d,(W-50-HM[K].width//2,1042),'博士',27,BLUE,6)
    txt(d,(W/2,1062),SRC,19,(225,225,232),3,'mm'); return fr.convert('RGB')
def build():
    sr=24000; t=.05; ch=[]
    for i,L in enumerate(S):
        f=f'/tmp/hp_{i}.wav'; dd=eng.tts(L['say'],13 if L['w']==K else 3,f,1.2 if L['w']==K else 1.25)
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)
        L['t0']=t; L['t1']=t+dd; ch.append((t,a)); t+=dd+L.get('gap',.08)
        if i and S[i-1]['sc']==L['sc']: L['g0']=S[i-1].get('g0',S[i-1]['t0'])
    tot=t+.3; b=np.zeros(int(tot*sr)+sr,np.int32)
    for t0,a in ch: i=int(t0*sr); b[i:i+len(a)]+=a
    with wave.open('/tmp/hp_voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(b,-32768,32767).astype(np.int16).tobytes())
    return tot
tot=build(); QS=S[9]['t0']; LOSE_=[L['t0']+L['lose'] for L in S if 'lose' in L]
class _L(list): pass
LOSE=[x for x in LOSE_ if x>=QS]; PRE=[x for x in LOSE_ if x<QS]
_h=hud
def hud(fr,t,n):
    global LOSE
    keep=LOSE; LOSE=PRE if n==0 else keep
    try: _h(fr,t,n)
    finally: LOSE=keep
def sfx():
    sr=48000; b=np.zeros(int((tot+1)*sr),np.float32)
    def tone(t0,fq,a=.09,k=15): x=np.arange(int(.3*sr))/sr; s=np.sin(2*np.pi*fq*x)*np.exp(-x*k)*np.minimum(1,x/.004)*a; i=int(t0*sr); b[i:i+len(s)]+=s
    tone(.02,523)
    for L in S:
        if L.get('count'): [tone(L['t1']+i,587) for i in range(3)]
        for o in L.get('snap',[]): tone(L['t0']+o,150,.32,24); tone(L['t0']+o,220,.2,30)
        if 'lose' in L: tone(L['t0']+L['lose'],392); tone(L['t0']+L['lose']+.14,294)
        if L['sc']=='q1b' and L.get('show') and not L.get('count'): tone(L['t0'],587,.06)
        if 'pay' in L: o=L['t0']+L['pay']; tone(o,523); tone(o+.12,784); L.get('hit') and tone(o+.24,1046,.07)
    with wave.open('/tmp/hp_sfx.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes())
mo=sys.argv[1] if sys.argv[1:] else ''; print('tot',round(tot,1),[round(L['t0'],1) for L in S])
if mo=='kana': [print(kana(L['say'],13)) for L in S]
elif mo=='sheet':
    n=(len(S)+4)//5; sh=Image.new('RGB',(5*400,n*225))
    for i,L in enumerate(S): sh.paste(frame(L['t0']+(L['t1']-L['t0'])*.8+(1.2 if L.get('count') else 0)).resize((400,225)),(i%5*400,i//5*225))
    sh.save(O+'sheet.jpg',quality=88)
elif mo=='at': [frame(float(x)).save(f'{O}at_{x}.jpg') for x in sys.argv[2:]]
else:
    sfx(); eng.mix('hp',tot,'/home/claude/bgm/Volatile_Reaction_loop.wav','/tmp/hp_mix.m4a')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/hp_mix.m4a','-af','volume=-1.4dB,alimiter=limit=0.8:level=disabled','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',O+'part.mp4'],stdin=subprocess.PIPE)
    for i in range(int(tot*30)): p.stdin.write(frame(i/30).tobytes())
    p.stdin.close(); p.wait()==0 and os.replace(O+'part.mp4',O+'ikinokori_quiz_sample.mp4')
