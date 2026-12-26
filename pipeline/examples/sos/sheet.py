import sys; sys.argv=['x','none']
exec(open('/home/claude/sos/sosmain.py').read().split("if __name__=='__main__':")[0])
body,tot=load_times()
from PIL import Image
ts=[x['t0']+(x['t1']-x['t0'])*0.7 for x in S]+[body+5]
cols=6; rows=(len(ts)+cols-1)//cols
for part in range(2):
    sub=ts[part*30:(part+1)*30]; r=(len(sub)+cols-1)//cols
    sh=Image.new('RGB',(cols*480,r*270))
    for i,t in enumerate(sub): sh.paste(frame(t,body,tot).resize((480,270)),(i%cols*480,i//cols*270))
    sh.save(f'/tmp/claude-0/msheet{part}.jpg',quality=85)
print([round(x['t0'],1) for x in S][:6])
