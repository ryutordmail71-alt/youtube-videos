import sys,glob,json
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',20,index=0)
keys=sys.argv[1].split(','); ims=[]
for k in keys: ims+=sorted(glob.glob(f'cand/{k}[0-9]*.jpg'),key=lambda p:(len(p),p))
ims=[p for p in ims if p.split('/')[-1].rstrip('.jpg').rstrip('0123456789') in keys]
cols=6; W=300; H=200; sh=Image.new('RGB',(cols*W,((len(ims)+cols-1)//cols)*(H+24)),'white'); d=ImageDraw.Draw(sh)
for i,p in enumerate(ims):
    try: im=Image.open(p).convert("RGB")
    except Exception: continue
    im.thumbnail((W,H)); x=(i%cols)*W; y=(i//cols)*(H+24); sh.paste(im,(x,y)); d.text((x+4,y+H+2),p.split('/')[-1],fill='black',font=f)
sh.save(sys.argv[2],quality=80); print(len(ims))
