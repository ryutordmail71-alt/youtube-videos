"""クジラに歯ブラシ v2（写真＋3D場面）縦1080x1920"""
import json, math, subprocess, sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/sic'); from nar import NAR

W, H, FPS = 1080, 1920, 30
GAP = 0.25
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
RED = (240, 60, 60); WHITE = (255, 255, 255); CYAN = (130, 215, 255)

dur = json.load(open('/home/claude/sic/dur.json'))
T = {}; t = 0.3
for k, _, _ in NAR:
    T[k] = (t, dur[k]); t += dur[k] + GAP
TOTAL = t + 0.5
CAP = {k: c for k, c, _ in NAR}

N = '/home/claude/sic/ph/'
def load(p): return Image.open(p).convert('RGB')
PH = {k: load(N + v + '.jpg') for k, v in {
    'iss': 'iss019e017618', 'cup_in': 'iss042e099123', 'cupola': 'iss038e013587', 'food': 's65-24899',
    'aurora': 'iss062e148363', 'earth': 'iss040e080833', 'earth2': 'iss026e021530'}.items()}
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
        _seq[name] = sorted(glob.glob(f'/home/claude/b3d/out/{name}/*.png')) or ['/home/claude/b3d/t_' + name.split('_')[1] + '.png']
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
    ImageDraw.Draw(im).text((W / 2, H - 60), '※実データをもとにした、単純化した紹介です', font=F(BOLD, 25), fill=(220, 226, 236), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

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


def icon_card(im, x, y, label, kind, a=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 210, y - 170, x + 210, y + 170), 34, fill=(10, 16, 28, int(215 * a)), outline=(130, 215, 255, int(200 * a)), width=4)
    c = (255, 255, 255, int(255 * a))
    if kind == 'water':
        d.rounded_rectangle((x - 60, y - 120, x + 60, y - 10), 14, outline=c, width=8)
        d.rectangle((x - 12, y - 10, x + 12, y + 20), fill=c)
        d.polygon([(x, y + 30), (x - 22, y + 70), (x + 22, y + 70)], fill=(130, 215, 255, int(255 * a)))
        d.ellipse((x - 22, y + 50, x + 22, y + 94), fill=(130, 215, 255, int(255 * a)))
    else:
        d.rounded_rectangle((x - 90, y - 100, x + 90, y + 30), 16, outline=c, width=8)
        for k in range(3):
            xx = x - 40 + k * 40
            d.arc((xx - 14, y - 160, xx + 14, y - 120), 270, 90, fill=(255, 120, 90, int(255 * a)), width=6)
    d.text((x, y + 120), label, font=F(BLACK, 40), fill=c, anchor='mm')
    im.alpha_composite(lay)

def frame(tt):
    k, lt, dd = scene_at(tt); p = lt / max(dd, 0.1)
    if k == 'q':
        im = photo('iss', lt, dd, 1.0, 1.12, 0.45, 0.5, bright=0.8)
        text(im, (W / 2, 430), '宇宙で', 96)
        text(im, (W / 2, 600), 'アイスを食べるには？', 100, fill=RED, stroke=6)
        small(im, '国際宇宙ステーション（NASA）', y=1650)
    elif k == 'k1':
        im = photo('cup_in', lt, dd, 1.05, 1.15, 0.5, 0.5, bright=0.55)
        text(im, (W / 2, 330), '宇宙ステーションの キッチン', 64)
        icon_card(im, 300, 760, '水・お湯を入れる', 'water', min(1, p * 4))
        icon_card(im, 780, 760, '温める', 'heat', min(1, max(0, p - 0.35) * 4))
        if p > 0.7: stamp(im, 'これだけ', W / 2, 1120, min(1, (p - 0.7) * 4), size=100)
        small(im, '出典：宇宙技術開発（株）「宇宙食の動向」（2022）', y=1650)
    elif k == 'k2':
        im = photo('cupola', lt, dd, 1.1, 1.2, 0.5, 0.5, bright=0.45).filter(ImageFilter.GaussianBlur(6)).convert('RGBA')
        f = seq('sic_float', p); im.alpha_composite(f)
        text(im, (W / 2, 330), '無重力', 110, fill=CYAN)
        caption(im, 'しずくが うかんで 機械の中へ', y=1480, size=60)
        small(im, '3D：うかぶアイス（イメージ）', y=1650)
    elif k == 'k3':
        im = photo('food', lt, dd, 1.0, 1.1, 0.5, 0.5, bright=0.75)
        v = int(10000 * ease(min(1, p * 1.5)))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((80, 260, 1000, 720), 30, fill=(8, 12, 22, 205)); im.alpha_composite(lay)
        text(im, (W / 2, 350), '食べ物の 菌の数', 64, shadow=0)
        text(im, (W / 2, 500), f'1gあたり {v:,}個', 92, fill=CYAN, shadow=0)
        text(im, (W / 2, 640), '以下と 決まっている', 60, shadow=0)
        small(im, '1965年 ジェミニ4号の宇宙食（NASA）', y=1600)
        small(im, '出典：宇宙技術開発（株）「宇宙食の動向」（2022）', y=1650)
    elif k == 'ans':
        im = photo('aurora', lt, dd, 1.0, 1.1, 0.5, 0.5, bright=0.7)
        text(im, (W / 2, 620), '答え', 84)
        text(im, (W / 2, 820), 'フリーズドライ', int(130 * pop(min(1, p * 2.5))), fill=CYAN, stroke=7)
        text(im, (W / 2, 980), '＝ 水をぬく', 70)
    elif k in ('fd1', 'fd2'):
        s, e = span(['fd1', 'fd2']); im = seq('sic_fd', min(1, (tt - s) / (e - s)))
        if k == 'fd1':
            text(im, (W / 2, 300), '凍らせて 真空に', 86)
            if p > 0.4: text(im, (W / 2, 1420), '氷が 水にならずに', 70, a=min(1, (p - 0.4) * 4))
            if p > 0.6: text(im, (W / 2, 1530), 'そのまま 水蒸気に', 80, fill=CYAN, a=min(1, (p - 0.6) * 4))
        else:
            text(im, (W / 2, 300), '水分が もどると', 86)
            text(im, (W / 2, 1450), 'もとの食感・風味に 近く', 74, fill=CYAN, a=min(1, p * 4))
        small(im, '3D：フリーズドライのイメージ　出典：食品安全委員会「キッズボックス」', y=1650)
    elif k == 'tw':
        im = photo('earth', lt, dd, 1.0, 1.1, 0.5, 0.5, bright=0.75)
        text(im, (W / 2, 450), '宇宙に行けないのは', 80)
        text(im, (W / 2, 600), 'あなたのほう', 120, fill=RED, a=min(1, p * 3))
        if p > 0.5: text(im, (W / 2, 1300), 'でも 同じフリーズドライのアイスなら', 54, a=min(1, (p - 0.5) * 4))
    elif k in ('pr', 'f1'):
        s, e = span(['pr', 'f1']); im = seq('sic_pack', min(1, (tt - s) / (e - s))); pr_badge(im)
        if k == 'pr':
            text(im, (W / 2, 330), 'SPACE FOOD', 96)
            text(im, (W / 2, 470), 'バニラアイス', 110, fill=CYAN)
            if p > 0.45: text(im, (W / 2, 1420), '本物のバニラアイスを', 62, a=min(1, (p - 0.45) * 4))
            if p > 0.6: text(im, (W / 2, 1520), 'そのままの形でフリーズドライ', 62, a=min(1, (p - 0.6) * 4))
        else:
            text(im, (W / 2, 330), '冷蔵いらず', 100, fill=CYAN)
            text(im, (W / 2, 470), '常温で保存', 80)
            if p > 0.45: text(im, (W / 2, 1460), '口の中で ふわっと とける', 70, a=min(1, (p - 0.45) * 4))
        small(im, '販売元の説明より　3Dはイメージで、実際の商品とは異なります', y=1650)
        small(im, '※実際に宇宙で食べられている宇宙食とは別の商品です', y=1700)
    else:  # end
        im = photo('earth2', lt, dd, 1.05, 1.12, 0.5, 0.5, bright=0.55); pr_badge(im)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((120, 420, 960, 700), 28, fill=(10, 14, 22, 210)); im.alpha_composite(lay)
        text(im, (W / 2, 500), '商品リンクは', 64, shadow=0)
        text(im, (W / 2, 610), 'プロフィールから', 84, fill=CYAN, shadow=0)
        text(im, (W / 2, 800), 'SPACE FOOD バニラアイス', 54)
        if p > 0.5: text(im, (W / 2, 1150), '冷やさないアイス', 90, a=min(1, (p - 0.5) * 4))
    disclaimer(im)
    return im.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        ims = []
        for k, _, _ in NAR:
            s, dd = T[k]; ims.append(frame(s + dd * 0.85).resize((270, 480)))
        sh = Image.new('RGB', (270 * 6, 480 * 2))
        for i, im in enumerate(ims): sh.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sh.save('/home/claude/sic/stills.jpg'); sys.exit()
    out = '/home/claude/sic/video.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('video', TOTAL)
