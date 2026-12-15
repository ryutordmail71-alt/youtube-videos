import sys, glob
from PIL import Image, ImageDraw
fs = sys.argv[2:]; out = sys.argv[1]
W = 4; tw = 480
ims = [Image.open(f) for f in fs]
th = int(tw * ims[0].height / ims[0].width)
s = Image.new('RGB', (W * tw, ((len(ims) + W - 1) // W) * (th + 20)), 'black'); d = ImageDraw.Draw(s)
for i, im in enumerate(ims):
    im = im.resize((tw, th)); x = (i % W) * tw; y = (i // W) * (th + 20); s.paste(im, (x, y)); d.text((x + 4, y + th + 2), fs[i].split('/')[-1], fill='white')
s.save(out, quality=85)
