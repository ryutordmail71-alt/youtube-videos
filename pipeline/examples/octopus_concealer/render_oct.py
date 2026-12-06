"""クジラに歯ブラシ v2（写真＋3D場面）縦1080x1920"""
import json, math, subprocess, sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/oct'); from nar import NAR

W, H, FPS = 1080, 1920, 30
GAP = 0.25
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
RED = (240, 60, 60); WHITE = (255, 255, 255); CYAN = (130, 215, 255)

dur = json.load(open('/home/claude/oct/dur.json'))
T = {}; t = 0.3
for k, _, _ in NAR:
    T[k] = (t, dur[k]); t += dur[k] + GAP
TOTAL = t + 0.5
CAP = {k: c for k, c, _ in NAR}

N = '/home/claude/oct/ph/'
def load(p): return Image.open(p).convert('RGB')
PH = {k: load(N + 'o' + v + '.jpg') for k, v in {
    'face': '148215492', 'skin': '121299917', 'cam1': '191190129', 'cam2': '159415099', 'eye': '175242771', 'red': '319018177', 'cam3': '183899201'}.items()}
_pc = {}
def cover(name, z, cx=0.5, cy=0.5):
    img = PH[name]; key = (name, round(z, 3), cx, cy)
    s = max(W / img.width, H / img.height) * z
    im = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.BILINEAR)
    x = int((im.width - W) * cx); y = int((im.height - H) * cy)
    return im.crop((x, y, x + W, y + H))

def grade(im, bright=0.8, contrast=1.1, sat=1.0, tint=None, ta=0.0):
    im = ImageEnhance.Brightness(im).enhance(bright); im = ImageEnhance.Contrast(im).enhance(contrast)
    if sat != 1: im = ImageEnhance.Color(im).enhance(sat)
    if tint: im = Image.blend(im, Image.new('RGB', im.size, tint), ta)
    return im

_vig = None
def vignette(im, k=0.55):
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _vig = Image.fromarray((np.clip(1 - k * np.clip(d - 0.45, 0, 1) ** 1.6, 0, 1) * 255).astype(np.uint8), 'L')
    black = Image.new('RGB', (W, H), (0, 0, 0))
    return Image.composite(im, black, _vig)

def photo(name, lt, dd, z0=1.05, z1=1.15, cx=0.5, cy=0.5, **g):
    z = z0 + (z1 - z0) * min(1, lt / max(dd, 0.1))
    return vignette(grade(cover(name, z, cx, cy), **g)).convert('RGBA')

# ---- 3D の連番（奇数フレームだけ描いてあるので、間はまぜる）
_seq = {}
def seq(name, u):
    """u: 0〜1 の位置"""
    if name not in _seq:
        _seq[name] = sorted(glob.glob(f'/home/claude/b3d/out/{name}/*.png')) or ['/home/claude/b3d/t_conc.png']
    fs = _seq[name]; n = len(fs)
    x = max(0, min(n - 1, u * (n - 1))); i = int(x); a = x - i
    def ld(j):
        k = ('img', name, j)
        if k not in _pc:
            if len(_pc) > 40: _pc.clear()
            _pc[k] = Image.open(fs[j]).convert('RGBA').resize((W, H), Image.LANCZOS)
        return _pc[k]
    im = ld(i) if a < 0.02 or i + 1 >= n else Image.blend(ld(i), ld(i + 1), a)
    return im.convert('RGBA')

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def pop(x):
    x = max(0, min(1, x)); return 1 + 0.18 * math.sin(x * math.pi) * (1 - x)

def text(im, xy, s, size, fill=WHITE, font=BLACK, anchor='mm', stroke=5, shadow=14, a=1.0):
    f = F(font, size)
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).multiline_text((xy[0] + 3, xy[1] + 6), s, font=f, fill=(0, 0, 0, int(190 * a)), anchor=anchor, align='center', spacing=16, stroke_width=stroke + 6, stroke_fill=(0, 0, 0, int(160 * a)))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).multiline_text(xy, s, font=f, fill=fill + (int(255 * a),), anchor=anchor, align='center', spacing=16, stroke_width=stroke, stroke_fill=(15, 18, 28, int(255 * a)))
    im.alpha_composite(lay)

def caption(im, s, y=1500, size=56):
    text(im, (W / 2, y), s, size, stroke=6, shadow=10)

def tag(im, n, label, y=230):
    d = ImageDraw.Draw(im); f = F(BLACK, 40)
    w1 = d.textlength(f'検証{n}', font=f) + 44; w2 = d.textlength(label, font=f) + 44
    x0 = W / 2 - (w1 + w2 + 8) / 2
    d.rounded_rectangle((x0, y - 36, x0 + w1, y + 36), 10, fill=RED)
    d.rounded_rectangle((x0 + w1 + 8, y - 36, x0 + w1 + 8 + w2, y + 36), 10, fill=(255, 255, 255, 235))
    d.text((x0 + w1 / 2, y), f'検証{n}', font=f, fill=WHITE, anchor='mm')
    d.text((x0 + w1 + 8 + w2 / 2, y), label, font=f, fill=(20, 24, 36), anchor='mm')

def stamp(im, s, x, y, prog, col=RED, size=110, rot=-7):
    if prog <= 0: return
    sc = pop(prog); f = F(BLACK, int(size * sc)); d0 = ImageDraw.Draw(im); tw = d0.textlength(s, font=f)
    lay = Image.new('RGBA', (int(tw + 110), int(size * sc * 1.8)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 6, lay.width - 6, lay.height - 6), 18, outline=col + (255,), width=9, fill=(255, 255, 255, 40))
    d.text((lay.width / 2, lay.height / 2), s, font=f, fill=col, anchor='mm')
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def small(im, s, y=1760, fill=(225, 230, 240)):
    ImageDraw.Draw(im).text((W / 2, y), s, font=F(BOLD, 28), fill=fill, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

def disclaimer(im):
    ImageDraw.Draw(im).text((W / 2, H - 60), '※研究データをもとにした、単純化した紹介です', font=F(BOLD, 25), fill=(220, 226, 236), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

def pr_badge(im, y0=None):
    """PR表示（細い白枠の「PR」）2026-12-06 ユーザー選択 B"""
    y0 = (140 if H > W else 40) if y0 is None else y0
    x0 = 44
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0 + 6, x0 + 80, y0 + 56), 10, outline=(255, 255, 255, 220), width=3, fill=(0, 0, 0, 60))
    d.text((x0 + 40, y0 + 31), 'PR', font=F(BOLD, 30), fill=(255, 255, 255, 255), anchor='mm')
    im.alpha_composite(lay)

def measure(im, x0, x1, y, label, prog):
    """細い白い線で長さを示す"""
    d = ImageDraw.Draw(im); xe = x0 + (x1 - x0) * ease(prog)
    d.line((x0, y, xe, y), fill=(255, 255, 255, 230), width=4)
    d.line((x0, y - 16, x0, y + 16), fill=(255, 255, 255, 230), width=4)
    if prog > 0.95: d.line((x1, y - 16, x1, y + 16), fill=(255, 255, 255, 230), width=4)
    if prog > 0.6: text(im, ((x0 + x1) / 2, y - 60), label, 64, a=min(1, (prog - 0.6) * 3))

def krill(im, lt, n=110, seed=5):
    d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for i in range(n):
        x = (rng.uniform(-300, W) + lt * rng.uniform(120, 260)) % (W + 300) - 150
        y = rng.uniform(650, 1250) + 18 * math.sin(lt * 2 + i)
        if x > W * 0.66: x = W * 0.66 - rng.uniform(0, 50)
        d.ellipse((x - 9, y - 4, x + 9, y + 4), fill=(255, 150, 160, 220))

def scene_at(tt):
    k0 = NAR[0][0]
    if tt < T[k0][0]: return k0, 0.0, T[k0][1]
    for k, _, _ in NAR:
        s, dd = T[k]
        if s - 0.001 <= tt < s + dd + GAP: return k, tt - s, dd
    k = NAR[-1][0]; s, dd = T[k]; return k, tt - s, dd

def span(keys):
    s = T[keys[0]][0]; e = T[keys[-1]][0] + T[keys[-1]][1] + GAP; return s, e


_rng = np.random.default_rng(3)
CH = [(_rng.uniform(40, W - 40), _rng.uniform(560, 1360), _rng.uniform(0, 6.28), [(120, 50, 30), (200, 90, 40), (230, 170, 60)][_rng.integers(0, 3)]) for _ in range(70)]
def chromato(im, lt, grow, muscles):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, ph, col in CH:
        r = 6 + grow * (16 + 10 * math.sin(lt * 3 + ph))
        if muscles > 0:
            n = 18
            for k in range(n):
                a = k / n * 6.283
                L = (r + 22) * muscles
                d.line((x + r * math.cos(a), y + r * math.sin(a), x + (r + L * 0.7) * math.cos(a), y + (r + L * 0.7) * math.sin(a)), fill=(255, 220, 210, 120), width=2)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (230,))
    im.alpha_composite(lay)

def stopwatch(im, cx, cy, R, minutes):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(10, 14, 22, 220), outline=(255, 255, 255, 230), width=10)
    d.rectangle((cx - 22, cy - R - 50, cx + 22, cy - R), fill=(255, 255, 255, 230))
    ang = minutes / 60 * 360
    d.pieslice((cx - R + 24, cy - R + 24, cx + R - 24, cy + R - 24), -90, -90 + ang, fill=(240, 60, 60, 200))
    im.alpha_composite(lay)
    text(im, (cx, cy), f'{int(minutes)}分', 120, shadow=0)

def bars(im, p):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((70, 1080, 1010, 1520), 28, fill=(8, 12, 22, 210)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    v1 = 237 * ease(min(1, p * 2)); v2 = 219 * ease(min(1, max(0, p * 2 - 0.5)))
    for i, (lab, v, col) in enumerate([('休んでいるとき', v1, (200, 210, 225)), ('色を変える', v2, (240, 70, 70))]):
        y = 1180 + i * 170
        d.text((110, y), lab, font=F(BLACK, 44), fill=WHITE, anchor='lm')
        d.rounded_rectangle((110, y + 40, 110 + 3.3 * v, y + 100), 12, fill=col)
        d.text((130 + 3.3 * v, y + 70), f'{int(v)}', font=F(BLACK, 44), fill=WHITE, anchor='lm')
    d.text((W / 2, 1490), '酸素の量（体重100gのタコ・1時間あたり、マイクロモル）', font=F(BOLD, 26), fill=(220, 226, 236), anchor='mm')

def frame(tt):
    k, lt, dd = scene_at(tt); p = lt / max(dd, 0.1)
    if k == 'q':
        im = photo('face', lt, dd, 1.0, 1.12, 0.6, 0.5, bright=0.85)
        text(im, (W / 2, 380), 'タコが 色を変えると', 84)
        text(im, (W / 2, 540), '人間なら 何分走った分？', 92, fill=RED, stroke=6)
        small(im, 'ワモンダコ（写真：iNaturalist）', y=1650)
    elif k in ('k1', 'k2'):
        s, e = span(['k1', 'k2']); u = (tt - s) / (e - s)
        im = photo('skin', tt - s, e - s, 1.1, 1.5, 0.5, 0.45, bright=0.45)
        chromato(im, tt, ease(min(1, u * 1.6)) if k == 'k2' else 0.1 + 0.2 * p, ease(min(1, p * 2)) if k == 'k2' else 0)
        if k == 'k1':
            text(im, (W / 2, 330), '色素胞（しきそほう）', 86, fill=CYAN)
            text(im, (W / 2, 460), '色の入った 小さな袋', 64)
        else:
            text(im, (W / 2, 330), 'まわりに 15〜25本の筋肉', 74)
            text(im, (W / 2, 460), '引っぱると 色が広がる', 70, fill=CYAN)
        small(im, '色素胞のしくみ（図）', y=1650)
    elif k == 'k3':
        nm = 'cam1' if p < 0.5 else 'cam2'
        im = photo(nm, lt, dd, 1.05, 1.15, 0.5, 0.5, bright=0.85)
        text(im, (W / 2, 330), 'まわりに とけこむ', 92)
        text(im, (W / 2, 1450), 'この中に タコがいる', 66, fill=CYAN)
        small(im, 'ワモンダコ（写真：iNaturalist）', y=1650)
    elif k == 'k4':
        im = photo('eye', lt, dd, 1.0, 1.1, 0.5, 0.4, bright=0.7)
        text(im, (W / 2, 330), 'でも 重労働', 110, fill=RED)
        bars(im, p)
        small(im, '出典：Sonner & Onthank（2024）PNAS／Forbes JAPAN', y=1650)
    elif k == 'ans':
        im = photo('red', lt, dd, 1.0, 1.1, 0.5, 0.5, bright=0.55)
        text(im, (W / 2, 330), '人間なら', 84)
        stopwatch(im, W / 2, 900, 300, 23 * ease(min(1, p * 1.4)))
        if p > 0.7: text(im, (W / 2, 1360), 'ランニング 23分', 100, fill=RED, a=min(1, (p - 0.7) * 4))
        small(im, '出典：Forbes JAPAN（2024年12月11日）', y=1650)
    elif k == 'tw':
        im = photo('cam3', lt, dd, 1.0, 1.1, 0.5, 0.5, bright=0.7)
        text(im, (W / 2, 420), 'かくすのが 大変なのは', 74)
        text(im, (W / 2, 570), 'あなたのほう？', 120, fill=RED, a=min(1, p * 3))
    elif k in ('pr', 'f1', 'f2'):
        s, e = span(['pr', 'f1', 'f2']); im = seq('conc', min(1, (tt - s) / (e - s))); pr_badge(im)
        if k == 'pr':
            text(im, (W / 2, 300), 'ディオールスキン', 76)
            text(im, (W / 2, 420), 'フォーエヴァー スキン コレクト', 58)
            text(im, (W / 2, 540), 'コンシーラー', 100, fill=CYAN)
        elif k == 'f1':
            text(im, (W / 2, 300), 'クリーミーな テクスチャー', 66)
            text(im, (W / 2, 1420), 'クマ・赤み・色ムラを', 70)
            text(im, (W / 2, 1530), 'カバー', 100, fill=CYAN)
        else:
            text(im, (W / 2, 300), '色移りしにくく 崩れにくい', 66, fill=CYAN)
            text(im, (W / 2, 1440), '単品でも ファンデと重ねても', 62)
        small(im, 'メーカーの説明より　3Dはイメージで、実際の商品とは異なります', y=1640)
        small(im, '※リンク先は並行輸入品（パッケージ・成分が国内正規品と異なる場合あり）', y=1690)
    else:
        im = photo('face', lt, dd, 1.1, 1.18, 0.6, 0.5, bright=0.5); pr_badge(im)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((120, 420, 960, 700), 28, fill=(10, 14, 22, 210)); im.alpha_composite(lay)
        text(im, (W / 2, 500), '商品リンクは', 64, shadow=0)
        text(im, (W / 2, 610), 'プロフィールから', 84, fill=CYAN, shadow=0)
        if p > 0.45: text(im, (W / 2, 1150), 'タコより らくに かくそう', 76, a=min(1, (p - 0.45) * 4))
    disclaimer(im)
    return im.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        ims = []
        for k, _, _ in NAR:
            s, dd = T[k]; ims.append(frame(s + dd * 0.85).resize((270, 480)))
        sh = Image.new('RGB', (270 * 6, 480 * 2))
        for i, im in enumerate(ims): sh.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sh.save('/home/claude/oct/stills.jpg'); sys.exit()
    out = '/home/claude/oct/video.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('video', TOTAL)
