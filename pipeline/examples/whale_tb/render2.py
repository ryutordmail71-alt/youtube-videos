"""クジラに歯ブラシ v2（写真＋3D場面）縦1080x1920"""
import json, math, subprocess, sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/whl'); from nar import NAR

W, H, FPS = 1080, 1920, 30
GAP = 0.25
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
RED = (240, 60, 60); WHITE = (255, 255, 255); CYAN = (130, 215, 255)

dur = json.load(open('/home/claude/whl/dur.json'))
T = {}; t = 0.3
for k, _, _ in NAR:
    T[k] = (t, dur[k]); t += dur[k] + GAP
TOTAL = t + 0.5
CAP = {k: c for k, c, _ in NAR}

P = '/home/claude/youtube-videos/assets/photos/megalodon-vs-whale/'
def load(p): return Image.open(p).convert('RGB')
PH = {
    'fluke': load(P + 'w_fluke2.jpg'), 'back': load(P + 'w_back.jpg'), 'blow': load(P + 'w_blow.jpg'),
    'close': load(P + 'w_close.jpg'), 'back2': load(P + 'w_back2.jpg'),
    'bal2': load('/home/claude/whl/ph/baleen2.jpg'), 'bal3': load('/home/claude/whl/ph/baleen3.jpg'),
    'teeth': load('/home/claude/whl/ph/teeth2.jpg'),
}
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
        _seq[name] = sorted(glob.glob(f'/home/claude/b3d/out/{name}/*.png'))
    fs = _seq[name]; n = len(fs)
    x = max(0, min(n - 1, u * (n - 1))); i = int(x); a = x - i
    def ld(j):
        k = ('img', name, j)
        if k not in _pc:
            if len(_pc) > 40: _pc.clear()
            _pc[k] = Image.open(fs[j]).convert('RGB').resize((W, H), Image.LANCZOS)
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
    ImageDraw.Draw(im).text((W / 2, H - 60), '※実データをもとにした、単純化した空想のシミュレーションです', font=F(BOLD, 25), fill=(220, 226, 236), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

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

def frame(tt):
    k, lt, dd = scene_at(tt); p = lt / max(dd, 0.1)
    if k == 'q':
        im = photo('fluke', lt, dd, 1.12, 1.22, 0.5, 0.55, bright=0.75, contrast=1.15)
        text(im, (W / 2, 420), 'シロナガスクジラの\n歯をみがくなら', 78)
        text(im, (W / 2, 680), '歯ブラシは何m？', 112, fill=RED, stroke=6)
    elif k in ('k1', 'k1a'):
        s, e = span(['k1', 'k1a']); u = (tt - s) / (e - s)
        im = photo('back', tt - s, e - s, 1.0, 1.12, 0.42, 0.5, bright=0.85)
        tag(im, 1, '体の長さ')
        if k == 'k1a':
            measure(im, 90, 990, 1150, '約30m', min(1, p * 2.2))
            if p > 0.45: text(im, (W / 2, 700), '人の 約18倍', 104, fill=RED, a=min(1, (p - 0.45) * 4))
        caption(im, CAP[k] if k != 'k1' else '体の長さで比べる')
    elif k == 'k1b':
        im = seq('giant', p)
        tag(im, 1, '体の長さ')
        text(im, (W / 2, 520), '歯ブラシ 約3.4m', 96, fill=WHITE)
        small(im, '3D：いす・植木と並べた 3.4m の歯ブラシ（イメージ）', y=1650)
        caption(im, '18倍にすると 約3.4m', y=1500)
    elif k in ('k2', 'k2a', 'k2b'):
        s, e = span(['k2', 'k2a', 'k2b'])
        if k == 'k2':
            im = photo('blow', lt, dd, 1.0, 1.08, 0.55, 0.5, bright=0.8)
        else:
            s2, e2 = span(['k2a', 'k2b']); im = seq('tubs', min(1, (tt - s2) / (e2 - s2 - 0.5)))
        tag(im, 2, '口の大きさ')
        if k == 'k2a':
            v = min(1, p * 1.3)
            text(im, (W / 2, 520), f'ひと口 約{int(220 * ease(v))}トン', 96, fill=CYAN)
            text(im, (W / 2, 660), f'お風呂 {int(1100 * ease(v))}杯分', 80)
        if k == 'k2b':
            text(im, (W / 2, 520), 'お風呂 1100杯分', 90, fill=CYAN)
            stamp(im, '3.4mでも足りない', W / 2, 820, min(1, p * 3), size=84)
        caption(im, CAP[k] if k != 'k2' else '口の大きさで比べる')
        if k != 'k2': small(im, '3D：浴そう 1100こ（1杯 200L として計算・イメージ）', y=1650)
    elif k == 'k3':
        im = photo('bal2', lt, dd, 1.0, 1.3, 0.55, 0.15, bright=0.6)
        tag(im, 3, '口の中'); caption(im, '口の中を のぞくと…', size=64)
    elif k == 'k3a':
        im = photo('bal2', lt, dd, 1.25, 1.35, 0.55, 0.15, bright=0.85)
        tag(im, 3, '口の中')
        stamp(im, '歯 0本', W / 2, 560, min(1, p * 3), size=130)
        caption(im, '歯が 1本もない', size=66)
        small(im, 'ザトウクジラの頭の骨とヒゲ板（同じヒゲクジラの仲間）', y=1650)
    elif k in ('k3b', 'k3c'):
        s, e = span(['k3b', 'k3c'])
        im = photo('bal3', tt - s, e - s, 1.05, 1.3, 0.5, 0.5, bright=0.7)
        if k == 'k3b':
            text(im, (W / 2, 520), 'ヒゲ板', 120)
            text(im, (W / 2, 680), '最大400枚・長さ約1m', 70)
        else:
            krill(im, lt)
            text(im, (W / 2, 520), f'1日 約{int(16 * ease(min(1, p * 1.3)))}トン', 112, fill=(255, 140, 150))
            text(im, (W / 2, 660), 'オキアミをこしとって食べる', 58)
        small(im, 'ヒゲ板のアップ（ザトウクジラ）', y=1650)
    elif k == 'ans':
        im = photo('back2', lt, dd, 1.0, 1.08, 0.5, 0.5, bright=0.45)
        text(im, (W / 2, 640), '答え', 80)
        text(im, (W / 2, 880), '0m', int(300 * pop(min(1, p * 2.5))), fill=RED, stroke=8)
        caption(im, '歯ブラシは いらない', size=64)
    elif k in ('tw', 'st'):
        s, e = span(['tw', 'st'])
        im = photo('teeth', tt - s, e - s, 1.0, 1.15, 0.5, 0.45, bright=0.8, contrast=1.05)
        if k == 'tw':
            text(im, (W / 2, 420), '歯があるのは', 80)
            text(im, (W / 2, 560), 'あなたのほう', 116, fill=RED, a=min(1, p * 3))
        else:
            text(im, (W / 2, 400), '大人の歯は 28本', 86)
            dd2 = ImageDraw.Draw(im); nshow = int(28 * min(1, p / 0.45))
            if p > 0.5:
                q = (p - 0.5) / 0.45
                for j in range(10):
                    a = max(0, min(1, q * 10 - j * 0.5)); 
                    if a <= 0: continue
                    x = 105 + j * 87 + 20; y = 560
                    red = j < 5 and q > 0.5 + j * 0.08
                    col = (255, 110, 110, int(250 * a)) if red else (255, 255, 255, int(230 * a))
                    dd2.ellipse((x, y, x + 46, y + 46), fill=col)
                    dd2.rounded_rectangle((x - 8, y + 54, x + 54, y + 140), 22, fill=col)
                text(im, (W / 2, 790), '2人に1人以上', 64, fill=(255, 130, 130), a=min(1, max(0, (q - 0.55) * 4)))
                nshow = -1
            for j in range(28 if nshow >= 0 else 0):
                r, c = divmod(j, 14); x = 120 + c * 61; y = 520 + r * 84
                col = (255, 255, 255, 240) if j < nshow else (255, 255, 255, 60)
                dd2.rounded_rectangle((x, y, x + 46, y + 66), 14, fill=col)
            oy = 400 * (1 - ease((p - 0.25) * 5))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((80, 1150 + oy, 1000, 1480 + oy), 28, fill=(10, 14, 22, 200))
            im.alpha_composite(lay)
            text(im, (W / 2, 1240 + oy), '45歳以上の', 60, shadow=0)
            text(im, (W / 2, 1360 + oy), '半分以上に 歯周ポケット', 66, fill=(255, 120, 120), shadow=0)
            small(im, '出典：厚生労働省 e-ヘルスネット（歯科疾患実態調査より）', y=1650)
    elif k == 'pr':
        im = seq('prod', min(1, p * 0.9)); pr_badge(im)
        text(im, (W / 2, 380), '毎日の歯みがきは', 74)
        if p > 0.3: text(im, (W / 2, 1450), '歯ブラシ選びから', 96, fill=CYAN, a=min(1, (p - 0.3) * 4))
    elif k in ('f1', 'f2'):
        if k == 'f1': im = seq('head', min(1, p))
        else: im = seq('prod', min(1, 0.85 - 0.6 * p))
        pr_badge(im)
        if k == 'f1':
            text(im, (W / 2, 330), '奇跡の歯ブラシ', 80)
            if p > 0.25: text(im, (W / 2, 1380), '毛束がピラミッドの形', 78, fill=CYAN, a=min(1, (p - 0.25) * 4))
            if p > 0.5: text(im, (W / 2, 1500), '歯のすきま・歯ぐきの境目へ', 62, a=min(1, (p - 0.5) * 4))
        else:
            text(im, (W / 2, 1380), 'まん中と外側で', 66)
            text(im, (W / 2, 1490), 'かたさの違う毛', 84, fill=CYAN)
            if p > 0.55: text(im, (W / 2, 380), '日本製', 96, a=min(1, (p - 0.55) * 4))
        small(im, 'メーカー（HaRENO/）の説明より　3D はイメージで、実際の商品とは異なります', y=1650)
    else:  # end
        im = photo('fluke', lt, dd, 1.2, 1.3, 0.5, 0.55, bright=0.6)
        pr_badge(im)
        d = ImageDraw.Draw(im)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((120, 420, 960, 700), 28, fill=(10, 14, 22, 210)); im.alpha_composite(lay)
        text(im, (W / 2, 500), '商品リンクは', 64, shadow=0)
        text(im, (W / 2, 610), 'プロフィールから', 84, fill=CYAN, shadow=0)
        text(im, (W / 2, 800), '奇跡の歯ブラシ（HaRENO/）', 52)
        if p > 0.45:
            a = min(1, (p - 0.45) * 5)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.rounded_rectangle((250, 1120, 830, 1230), 50, fill=(255, 255, 255, int(240 * a)))
            dl.polygon([(600, 1228), (650, 1228), (640, 1290)], fill=(255, 255, 255, int(240 * a)))
            dl.text((540, 1175), 'ぼくはいらないけどね', font=F(BLACK, 46), fill=(20, 24, 36, int(255 * a)), anchor='mm')
            im.alpha_composite(lay)
    disclaimer(im)
    return im.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        ks = [k for k, _, _ in NAR]
        ims = []
        for k in ks:
            s, dd = T[k]; ims.append(frame(s + dd * 0.85).resize((270, 480)))
        sh = Image.new('RGB', (270 * 10, 480 * 2))
        for i, im in enumerate(ims): sh.paste(im, ((i % 10) * 270, (i // 10) * 480))
        sh.save('/home/claude/whl/stills_v2.jpg'); sys.exit()
    out = '/home/claude/whl/video2.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('video', TOTAL)
