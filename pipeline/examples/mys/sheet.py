import sys,glob,json
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',18)
for k in sys.argv[1:]:
    fs=sorted(glob.glob(f'cand/{k}_*.jpg'),key=lambda s:int(s.split('_')[-1][:-4]))
    S=Image.new('RGB',(4*300,2*240),(30,30,30));d=ImageDraw.Draw(S)
    for i,p in enumerate(fs[:8]):
        try: im=Image.open(p).convert('RGB')
        except Exception: continue
        im.thumbnail((296,210)); S.paste(im,((i%4)*300,(i//4)*240)); d.text(((i%4)*300+4,(i//4)*240+212),p.split('/')[-1],font=f,fill=(255,255,0))
    S.save(f'still/sheet_{k}.jpg')
