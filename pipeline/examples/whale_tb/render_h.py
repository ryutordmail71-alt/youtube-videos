"""クジラに歯ブラシ v2（写真＋3D場面）縦1080x1920"""
import json, math, subprocess, sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/whl'); from nar import NAR

W, H, FPS = 1920, 1080, 30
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
        _seq[name] = sorted(glob.glob(f'/home/claude/b3d/out/{name}_h/*.png')) or sorted(glob.glob(f'/home/claude/b3d/testh_{name}*.png'))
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

def caption(im, s, y=900, size=54):
    text(im, (W / 2, y), s, size, stroke=6, shadow=10)

def tag(im, n, label, y=80):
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

def small(im, s, y=985, fill=(225, 230, 240)):
    ImageDraw.Draw(im).text((W / 2, y), s, font=F(BOLD, 28), fill=fill, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

def disclaimer(im):
    ImageDraw.Draw(im).text((W / 2, H - 32), '※実データをもとにした、単純化した空想のシミュレーションです', font=F(BOLD, 25), fill=(220, 226, 236), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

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
        y = rng.uniform(380, 820) + 18 * math.sin(lt * 2 + i)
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


ES = 12.0
END0 = TOTAL
TOTAL_H = TOTAL + ES

def endscreen(tt):
    lt = tt - END0
    im = photo('fluke', lt, ES, 1.15, 1.2, 0.5, 0.55, bright=0.4)
    im = im.filter(ImageFilter.GaussianBlur(10)).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fw, fh = int(W * 0.45), int(W * 0.45 * 9 / 16); fx, fy = int(W * 0.42 - fw / 2) - 60, int(H / 2 - fh / 2)
    d.rounded_rectangle((fx - 6, fy - 6, fx + fw + 6, fy + fh + 6), 16, outline=(255, 255, 255, 200), width=5, fill=(0, 0, 0, 90))
    r = int(H * 0.25 / 2); cx, cy = int(W * 0.76), int(H / 2)
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), outline=(255, 255, 255, 200), width=5, fill=(0, 0, 0, 90))
    im.alpha_composite(lay)
    a = min(1, lt / 0.6)
    text(im, (fx + fw / 2, fy - 60), '次に見るならコレ ▶', 54, a=a)
    text(im, (cx, cy + r + 60), 'チャンネル登録', 50, a=a)
    # 少しずつ動く光（止まりすぎないように）
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    x = (lt / ES) * W * 1.2 - W * 0.1
    dg.ellipse((x - 300, -200, x + 300, 300), fill=(120, 180, 255, 40))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    ImageDraw.Draw(im).text((W / 2, H - 32), '紹介した商品のリンクは 説明欄から', font=F(BOLD, 28), fill=(225, 230, 240), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    return im.convert('RGB')

def frame(tt):
    if tt >= END0: return endscreen(tt)
    k, lt, dd = scene_at(tt); p = lt / max(dd, 0.1)
    if k == 'q':
        im = photo('fluke', lt, dd, 1.05, 1.15, 0.5, 0.55, bright=0.75, contrast=1.15)
        text(im, (W / 2, 280), 'シロナガスクジラの 歯をみがくなら', 84)
        text(im, (W / 2, 450), '歯ブラシは何m？', 140, fill=RED, stroke=7)
    elif k in ('k1', 'k1a'):
        s, e = span(['k1', 'k1a'])
        im = photo('back', tt - s, e - s, 1.0, 1.12, 0.42, 0.5, bright=0.85)
        tag(im, 1, '体の長さ')
        if k == 'k1a':
            measure(im, 200, 1720, 760, '約30m', min(1, p * 2.2))
            if p > 0.45: text(im, (W / 2, 300), '人の 約18倍', 120, fill=RED, a=min(1, (p - 0.45) * 4))
        caption(im, CAP[k] if k != 'k1' else '体の長さで比べる')
    elif k == 'k1b':
        im = seq('giant', p)
        tag(im, 1, '体の長さ')
        text(im, (W / 2, 210), '歯ブラシ 約3.4m', 100)
        small(im, '3D：いす・植木と並べた 3.4m の歯ブラシ（イメージ）')
        caption(im, '18倍にすると 約3.4m', y=900)
    elif k in ('k2', 'k2a', 'k2b'):
        if k == 'k2':
            im = photo('blow', lt, dd, 1.0, 1.08, 0.55, 0.5, bright=0.8)
        else:
            s2, e2 = span(['k2a', 'k2b']); im = seq('tubs', min(1, (tt - s2) / (e2 - s2 - 0.5)))
        tag(im, 2, '口の大きさ')
        if k == 'k2a':
            v = min(1, p * 1.3)
            text(im, (W / 2, 230), f'ひと口 約{int(220 * ease(v))}トン', 100, fill=CYAN)
            text(im, (W / 2, 360), f'お風呂 {int(1100 * ease(v))}杯分', 84)
        if k == 'k2b':
            text(im, (W / 2, 230), 'お風呂 1100杯分', 96, fill=CYAN)
            stamp(im, '3.4mでも足りない', W / 2, 500, min(1, p * 3), size=90)
        caption(im, CAP[k] if k != 'k2' else '口の大きさで比べる')
        if k != 'k2': small(im, '3D：浴そう 1100こ（1杯 200L として計算・イメージ）')
    elif k == 'k3':
        im = photo('bal2', lt, dd, 1.0, 1.3, 0.2, 0.3, bright=0.6)
        tag(im, 3, '口の中'); caption(im, '口の中を のぞくと…', size=64)
    elif k == 'k3a':
        im = photo('bal2', lt, dd, 1.25, 1.35, 0.2, 0.3, bright=0.85)
        tag(im, 3, '口の中')
        stamp(im, '歯 0本', W / 2, 330, min(1, p * 3), size=140)
        caption(im, '歯が 1本もない', size=66)
        small(im, 'ザトウクジラの頭の骨とヒゲ板（同じヒゲクジラの仲間）')
    elif k in ('k3b', 'k3c'):
        s, e = span(['k3b', 'k3c'])
        im = photo('bal3', tt - s, e - s, 1.05, 1.3, 0.5, 0.5, bright=0.7)
        if k == 'k3b':
            text(im, (W / 2, 280), 'ヒゲ板', 130)
            text(im, (W / 2, 430), '最大400枚・長さ約1m', 76)
        else:
            krill(im, lt)
            text(im, (W / 2, 240), f'1日 約{int(16 * ease(min(1, p * 1.3)))}トン', 120, fill=(255, 140, 150))
            text(im, (W / 2, 380), 'オキアミをこしとって食べる', 62)
        small(im, 'ヒゲ板のアップ（ザトウクジラ）')
    elif k == 'ans':
        im = photo('back2', lt, dd, 1.0, 1.08, 0.5, 0.5, bright=0.45)
        text(im, (W / 2, 250), '答え', 84)
        text(im, (W / 2, 500), '0m', int(300 * pop(min(1, p * 2.5))), fill=RED, stroke=8)
        caption(im, '歯ブラシは いらない', size=64)
    elif k in ('tw', 'st'):
        s, e = span(['tw', 'st'])
        im = photo('teeth', tt - s, e - s, 1.0, 1.15, 0.5, 0.45, bright=0.8, contrast=1.05)
        if k == 'tw':
            text(im, (W / 2, 300), '歯があるのは', 84)
            text(im, (W / 2, 450), 'あなたのほう', 130, fill=RED, a=min(1, p * 3))
        else:
            text(im, (W / 2, 120), '大人の歯は 28本', 86)
            dd2 = ImageDraw.Draw(im); nshow = int(28 * min(1, p / 0.45))
            if p > 0.5:
                q = (p - 0.5) / 0.45
                for j in range(10):
                    a = max(0, min(1, q * 10 - j * 0.5))
                    if a <= 0: continue
                    x = (W - 870) / 2 + j * 87 + 20; y = 230
                    red = j < 5 and q > 0.5 + j * 0.08
                    col = (255, 110, 110, int(250 * a)) if red else (255, 255, 255, int(230 * a))
                    dd2.ellipse((x, y, x + 46, y + 46), fill=col)
                    dd2.rounded_rectangle((x - 8, y + 54, x + 54, y + 140), 22, fill=col)
                text(im, (W / 2, 450), '2人に1人以上', 64, fill=(255, 130, 130), a=min(1, max(0, (q - 0.55) * 4)))
                nshow = -1
            for j in range(28 if nshow >= 0 else 0):
                r, c = divmod(j, 14); x = (W - 14 * 61) / 2 + c * 61; y = 220 + r * 84
                col = (255, 255, 255, 240) if j < nshow else (255, 255, 255, 60)
                dd2.rounded_rectangle((x, y, x + 46, y + 66), 14, fill=col)
            oy = 300 * (1 - ease((p - 0.25) * 5))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((460, 620 + oy, 1460, 900 + oy), 28, fill=(10, 14, 22, 200))
            im.alpha_composite(lay)
            text(im, (W / 2, 700 + oy), '45歳以上の', 60, shadow=0)
            text(im, (W / 2, 815 + oy), '半分以上に 歯周ポケット', 66, fill=(255, 120, 120), shadow=0)
            small(im, '出典：厚生労働省 e-ヘルスネット（歯科疾患実態調査より）', y=960)
    elif k == 'pr':
        im = seq('prod', min(1, p * 0.9)); pr_badge(im)
        text(im, (W / 2, 140), '毎日の歯みがきは', 74)
        if p > 0.3: text(im, (W / 2, 880), '歯ブラシ選びから', 100, fill=CYAN, a=min(1, (p - 0.3) * 4))
    elif k in ('f1', 'f2'):
        if k == 'f1': im = seq('head', min(1, p))
        else: im = seq('prod', min(1, 0.85 - 0.6 * p))
        pr_badge(im)
        if k == 'f1':
            text(im, (W / 2, 120), '奇跡の歯ブラシ', 84)
            if p > 0.25: text(im, (W / 2, 800), '毛束がピラミッドの形', 78, fill=CYAN, a=min(1, (p - 0.25) * 4))
            if p > 0.5: text(im, (W / 2, 905), '歯のすきま・歯ぐきの境目へ', 60, a=min(1, (p - 0.5) * 4))
        else:
            text(im, (W / 2, 790), 'まん中と外側で', 66)
            text(im, (W / 2, 895), 'かたさの違う毛', 84, fill=CYAN)
            if p > 0.55: text(im, (W / 2, 140), '日本製', 100, a=min(1, (p - 0.55) * 4))
        small(im, 'メーカー（HaRENO/）の説明より　3D はイメージで、実際の商品とは異なります', y=985)
    else:  # end
        im = photo('fluke', lt, dd, 1.1, 1.18, 0.5, 0.55, bright=0.6)
        pr_badge(im)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((560, 170, 1360, 430), 28, fill=(10, 14, 22, 210)); im.alpha_composite(lay)
        text(im, (W / 2, 245), '商品リンクは', 64, shadow=0)
        text(im, (W / 2, 355), '説明欄から', 84, fill=CYAN, shadow=0)
        text(im, (W / 2, 520), '奇跡の歯ブラシ（HaRENO/）', 54)
        if p > 0.45:
            a = min(1, (p - 0.45) * 5)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.rounded_rectangle((1150, 640, 1730, 750), 50, fill=(255, 255, 255, int(240 * a)))
            dl.polygon([(1300, 748), (1350, 748), (1290, 810)], fill=(255, 255, 255, int(240 * a)))
            dl.text((1440, 695), 'ぼくはいらないけどね', font=F(BLACK, 46), fill=(20, 24, 36, int(255 * a)), anchor='mm')
            im.alpha_composite(lay)
    disclaimer(im)
    return im.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        ks = [k for k, _, _ in NAR]
        ims = []
        for k in ks:
            s, dd = T[k]; ims.append(frame(s + dd * 0.85).resize((384, 216)))
        ims.append(frame(END0 + 6).resize((384, 216)))
        sh = Image.new('RGB', (384 * 5, 216 * 4))
        for i, im in enumerate(ims): sh.paste(im, ((i % 5) * 384, (i // 5) * 216))
        sh.save('/home/claude/whl/stills_h.jpg'); sys.exit()
    out = '/home/claude/whl/video_h.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-b:v', '3000k', '-maxrate', '4500k', '-bufsize', '9000k', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL_H * FPS)):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('video', TOTAL_H)
