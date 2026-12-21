import sys, base64, io; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs/neon')
from neon import *
from PIL import ImageEnhance
S = 2/3
O = '/home/claude/jb/express/'
bg = burst_bg(c_center=(255, 200, 60), c_edge=(150, 0, 200), c_rays=(255, 240, 180), center=(0.5, 0.30))
bg = neon_lines(bg, cols=((210, 80, 255), (40, 180, 255), (255, 60, 160)), n=14)
light(bg, 960, 300, 520, (255, 220, 110), 150); light(bg, 120, 300, 360, (255, 40, 200), 120); light(bg, 1800, 300, 360, (40, 120, 255), 130)
bg = vignette(bg, 0.18)
layers = []
def add(name, im, x, y):
    im = im.resize((max(1, int(im.width * S)), max(1, int(im.height * S))), Image.LANCZOS)
    layers.append((name, im, int(x * S), int(y * S)))
add('bg', bg, 0, 0)
def boost(L): return Image.merge('RGBA', (*ImageEnhance.Contrast(ImageEnhance.Brightness(L.convert('RGB')).enhance(1.08)).enhance(1.12).split(), L.getchannel('A')))
L = boost(horse('charumera', 760, rim_col=(255, 200, 120), tint=(255, 190, 110), tint_a=0.05))
R = boost(horse('hakase', 760, rim_col=(140, 200, 255), tint=(150, 170, 255), tint_a=0.05))
add('charumera', L, -40, -30); add('hakase', R, W - R.width + 40, -30)
t1 = metal_text('全部買っても', 175, CHROME, rims=((60, 20, 20), (235, 35, 35), (15, 5, 5)), rim_w=(5, 8, 14), glow=(255, 70, 70), depth=16, depth_col=(70, 10, 10), seed=1, font=DELA)
t2 = metal_text('年末ジャンボ', 215, GOLD, rims=((70, 40, 0), (40, 235, 110), (10, 20, 5)), rim_w=(5, 11, 15), glow=(40, 255, 120), depth=18, depth_col=(20, 70, 20), seed=2, font=DELA)
t3 = metal_text('半分消える', 330, RED, rims=((80, 10, 10), (255, 210, 90), (20, 5, 0)), rim_w=(7, 12, 18), glow=(255, 60, 40), depth=24, depth_col=(100, 25, 0), seed=3, font=DELA, tilt=-0.08)
add('t1', t1, (W - t1.width) // 2, -40); add('t2', t2, (W - t2.width) // 2, 185); add('t3', t3, (W - t3.width) // 2 - 10, 500)
parts = []
for name, im, x, y in layers:
    buf = io.BytesIO()
    if name == 'bg': im.convert('RGB').save(buf, 'JPEG', quality=88); mime = 'image/jpeg'
    else: im.save(buf, 'PNG', optimize=True); mime = 'image/png'
    b = base64.b64encode(buf.getvalue()).decode()
    parts.append(f'<img alt="{name}" src="data:{mime};base64,{b}" style="position:absolute;left:{x}px;top:{y}px;width:{im.width}px;height:{im.height}px;">')
html = f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="hz:slide-selector" content=".slide"><title>年末ジャンボ サムネ</title>
<style>html,body{{margin:0;padding:0;}} .slide{{position:relative;width:1280px;height:720px;overflow:hidden;background:#1a0630;}}</style></head>
<body><div class="slide" data-canvas-width="1280" data-canvas-height="720">{''.join(parts)}</div></body></html>'''
open(O + 'thumb.html', 'w').write(html)
print(len(html))
