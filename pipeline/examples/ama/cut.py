from rembg import remove,new_session
from PIL import Image
s=new_session('isnet-general-use')
def c(src,out,box=None,mx=1500):
    im=Image.open(src).convert('RGB')
    if box: im=im.crop([int(b*(im.width if i%2==0 else im.height)) for i,b in enumerate(box)])
    im.thumbnail((mx,mx)); r=remove(im,session=s); r.save(out); print(out,r.size,r.getbbox())
c('p/L00.jpg','c_ray0.png'); c('p/L10.jpg','c_ray10.png'); c('p/L01.jpg','c_ray1.png',(.32,.25,.72,.72))
c('p/L04.jpg','c_ray4.png'); c('p/L23.jpg','c_pira.png'); c('p/L06.jpg','c_ray6.png',(.2,.38,.95,.75))
c('f_1.2.png','c_foot.png',(.45,0,.85,.46)); c('p/L07.jpg','c_ray7.png')
