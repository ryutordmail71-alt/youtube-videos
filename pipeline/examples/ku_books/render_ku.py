"""クジラに歯ブラシ v2（写真＋3D場面）縦1080x1920"""
import json, math, subprocess, sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/ku'); from nar import NAR

W, H, FPS = 1080, 1920, 30
GAP = 0.25
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
RED = (240, 60, 60); WHITE = (255, 255, 255); CYAN = (130, 215, 255)

dur = json.load(open('/home/claude/ku/dur.json'))
T = {}; t = 0.3
for k, _, _ in NAR:
    T[k] = (t, dur[k]); t += dur[k] + GAP
TOTAL = t + 0.5
CAP = {k: c for k, c, _ in NAR}

N = '/home/claude/ku/ph/'
def load(p): return Image.open(p).convert('RGB')
PH = {k: load(N + k + '.jpg') for k in ('library', 'tower', 'earth', 'iss')}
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
        _seq[name] = sorted(glob.glob(f'/home/claude/b3d/out/{name}/*.png')) or ['/home/claude/b3d/t_juice.png']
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
    ImageDraw.Draw(im).text((W / 2, H - 60), '※資料をもとにした、単純化した紹介です（数字は目安）', font=F(BOLD, 25), fill=(220, 226, 236), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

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


import wave
# 声の大きさ（口パクのかわりに頭をゆらす）
ENV = np.zeros(int((TOTAL + 1) * FPS))
for k, _, _ in NAR:
    with wave.open(f'/home/claude/ku/voice/{k}.wav') as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: a = a[::2]
    hop = sr // FPS; s0 = int(T[k][0] * FPS)
    for i in range(len(a) // hop):
        if s0 + i < len(ENV): ENV[s0 + i] = np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2))
ENV = np.clip(ENV / (ENV.max() + 1e-6) * 1.6, 0, 1)
ENV = np.convolve(ENV, np.ones(3) / 3, 'same')

HORSE = Image.open('/home/claude/uma/horse.png').convert('RGBA')
_a = np.asarray(HORSE.getchannel('A')).astype(np.float32); _h = _a.shape[0]
HORSE.putalpha(Image.fromarray((_a * np.clip((_h * 0.97 - np.arange(_h)) / (_h * 0.15), 0, 1)[:, None]).astype(np.uint8)))
_hc = {}
def horse(im, tt, cx, by, h, rot=0, sx=1.0, sy=1.0):
    f = int(tt * FPS); e = ENV[min(f, len(ENV) - 1)]
    sy = sy * (1 + 0.06 * e); sx = sx * (1 - 0.025 * e)
    bob = -18 * e
    key = (int(h * sx / 4), int(h * sy / 4), int(rot))
    if key not in _hc:
        if len(_hc) > 60: _hc.clear()
        w0 = int(HORSE.width * h / HORSE.height * sx); h0 = int(h * sy)
        _hc[key] = HORSE.resize((max(1, w0), max(1, h0)), Image.BILINEAR).rotate(rot, resample=Image.BICUBIC, expand=True)
    hs = _hc[key]
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - h * 0.35, by - 30, cx + h * 0.35, by + 30), fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    im.alpha_composite(hs, (int(cx - hs.width / 2), int(by - hs.height + bob)))

def bubble(im, x, y, s, size=64, a=1.0, tail=(0, 1), fill=(255, 255, 255), col=(20, 24, 36)):
    f = F(BLACK, size); d0 = ImageDraw.Draw(im)
    bb = d0.multiline_textbbox((0, 0), s, font=f, spacing=10, align='center')
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 60
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 40, fill=fill + (int(245 * a),))
    tx, ty = x + tail[0] * w * 0.25, y + h / 2
    d.polygon([(tx - 26, ty - 4), (tx + 26, ty - 4), (tx + tail[0] * 30, ty + 60)], fill=fill + (int(245 * a),))
    d.multiline_text((x, y), s, font=f, fill=col + (int(255 * a),), anchor='mm', align='center', spacing=10)
    sh = lay.filter(ImageFilter.GaussianBlur(10)); sh2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh2.putalpha(sh.getchannel('A').point(lambda v: v * 0.4))
    im.alpha_composite(sh2, (0, 8)); im.alpha_composite(lay)

def carrot(im, x, y, L, rot, a=1.0):
    lay = Image.new('RGBA', (int(L * 1.6), int(L * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = L * 0.8
    d.polygon([(c - L * 0.13, c - L * 0.35), (c + L * 0.13, c - L * 0.35), (c, c + L * 0.55)], fill=(245, 120, 30, int(255 * a)))
    for k in range(5): d.line((c - L * 0.1 + k * L * 0.05, c - L * 0.3 + k % 2 * 8, c + L * 0.05, c - L * 0.3 + k % 2 * 8), fill=(200, 90, 20, int(255 * a)), width=4)
    for dx in (-0.08, 0, 0.08):
        d.ellipse((c + dx * L - L * 0.05, c - L * 0.62, c + dx * L + L * 0.05, c - L * 0.33), fill=(70, 160, 60, int(255 * a)))
    lay = lay.rotate(rot, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))


BOOKC = [(200, 70, 60), (60, 110, 180), (230, 180, 70), (70, 150, 100), (150, 80, 160), (230, 120, 60), (90, 90, 100)]
def panel(im, box, a=215):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle(box, 28, fill=(8, 12, 22, a)); im.alpha_composite(lay)

def frame(tt):
    k, lt, dd = scene_at(tt); p = lt / max(dd, 0.1)
    if k == 'q':
        im = photo('library', lt, dd, 1.05, 1.2, 0.5, 0.5, bright=0.75)
        jump = abs(math.sin(min(lt, 1.2) * math.pi / 0.6)) * 70 * (1 - min(1, lt / 1.2))
        horse(im, tt, W / 2, 1920 - jump, 860, rot=5 * math.sin(lt * 4))
        text(im, (W / 2, 300), '読み放題の500万冊', 84)
        text(im, (W / 2, 450), '全部読むのに何年？', 108, fill=RED, stroke=6)
        bubble(im, 300, 760, '毎日1冊ずつね', 54, a=min(1, p * 5), tail=(1, 1))
    elif k == 'k1':
        im = photo('library', lt, dd, 1.2, 1.3, 0.5, 0.5, bright=0.35).filter(ImageFilter.GaussianBlur(8)).convert('RGBA')
        n = int(365 * ease(min(1, p * 1.3)))
        d = ImageDraw.Draw(im)
        for i in range(n):
            r, c = divmod(i, 25); x = 115 + c * 34; y = 560 + r * 40
            d.rounded_rectangle((x, y, x + 26, y + 34), 4, fill=BOOKC[i % 7])
        text(im, (W / 2, 280), '1日1冊なら', 80)
        text(im, (W / 2, 420), f'1年で {n}冊', 110, fill=CYAN)
        horse(im, tt, 870, 1920, 520, rot=-10)
    elif k in ('k2', 'k3'):
        s, e = span(['k2', 'k3'])
        im = photo('library', tt - s, e - s, 1.3, 1.6, 0.5, 0.5, bright=0.3).filter(ImageFilter.GaussianBlur(6)).convert('RGBA')
        panel(im, (80, 220, 1000, 820))
        text(im, (W / 2, 330), '500万冊 ÷ 365冊', 66, shadow=0)
        y = int(13699 * ease(min(1, (tt - s) / 3.0)))
        text(im, (W / 2, 500), '約1万3700年' if y >= 13699 else f'約{y:,}年', 140, fill=RED, stroke=7, shadow=0)
        if k == 'k3':
            yr = 2026 + int(13699 * ease(min(1, p * 1.4)))
            text(im, (W / 2, 700), f'読み終わるのは 西暦{yr:,}年', 58, fill=CYAN, shadow=0)
        horse(im, tt, W / 2, 1920, 800, rot=(14 * math.sin(lt * 9) if k == 'k3' and p > 0.6 else -6))
        if k == 'k3' and p > 0.6: bubble(im, 300, 1000, 'さすがに\n生きてないよ', 54, a=min(1, (p - 0.6) * 5), tail=(1, 1))
    elif k == 'k4':
        u = ease(min(1, p * 1.2))
        a = Image.blend(cover('tower', 1.05 + 0.2 * u, 0.5, 0.6), cover('earth', 1.1, 0.5, 0.5), min(1, max(0, (u - 0.35) * 2.5)))
        im = vignette(grade(a, bright=0.7)).convert('RGBA')
        d = ImageDraw.Draw(im)
        hh = int(1300 * u); x0 = 120
        for i in range(0, hh, 14):
            d.rectangle((x0, 1750 - i - 12, x0 + 70, 1750 - i), fill=BOOKC[(i // 14) % 7])
        km = 100 * u
        text(im, (W / 2 + 80, 300), '1冊2cmで 積み上げると', 64)
        text(im, (W / 2 + 80, 450), f'約{km:.0f}km' if km >= 1 else f'約{km * 1000:.0f}m', 140, fill=CYAN, stroke=7)
        if u > 0.12 and u < 0.5: text(im, (W / 2 + 80, 620), '東京タワー（333m）の 約300倍', 52)
        if u > 0.6: text(im, (W / 2 + 80, 620), '宇宙の入り口（高度100km）', 60, fill=(255, 200, 200))
        small(im, '1冊の厚さ2cmとした目安　写真：東京タワー（Mustang Joe, CC0）・地球（NASA）', y=1800)
    elif k == 'k5':
        im = photo('iss', lt, dd, 1.0, 1.1, 0.5, 0.5, bright=0.35).filter(ImageFilter.GaussianBlur(5)).convert('RGBA')
        panel(im, (80, 200, 1000, 1180))
        text(im, (W / 2, 290), '80年 毎日読んでも 2万9千冊', 54, shadow=0)
        d = ImageDraw.Draw(im)
        hi = int(6 * ease(min(1, max(0, p - 0.2) * 3)))
        for i in range(1000):
            r, c = divmod(i, 40); x = 130 + c * 21; y = 380 + r * 21
            col = (240, 70, 70) if i < hi else (90, 100, 120)
            d.rectangle((x, y, x + 16, y + 16), fill=col)
        text(im, (W / 2, 1060), f'全体の {0.6 * ease(min(1, p * 1.5)):.1f}%', 100, fill=RED, shadow=0)
        horse(im, tt, 860, 1920, 560, rot=-12)
    elif k == 'tw':
        im = photo('library', lt, dd, 1.0, 1.12, 0.5, 0.5, bright=0.7)
        horse(im, tt, W / 2, 1920, 860, rot=6 * math.sin(lt * 3))
        text(im, (W / 2, 320), '全部はムリ', 120, fill=RED, stroke=6)
        if p > 0.3: bubble(im, W / 2, 760, 'だから 気になる1冊を\n読み放題で', 58, a=min(1, (p - 0.3) * 5), tail=(0, 1))
    elif k in ('pr', 'f1'):
        s, e = span(['pr', 'f1']); u = (tt - s) / (e - s)
        im = Image.new('RGBA', (W, H), (12, 18, 30, 255))
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((140, 500, 940, 1300), fill=(40, 120, 200, 90)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
        # スマホの中で本の表紙（色の板）が流れる
        px0, py0, px1, py1 = 290, 520, 790, 1480
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((px0 - 18, py0 - 18, px1 + 18, py1 + 18), 60, fill=(20, 20, 24, 255), outline=(120, 130, 150, 255), width=4)
        d.rounded_rectangle((px0, py0, px1, py1), 44, fill=(245, 246, 248, 255))
        off = (u * 900) % 180
        for r in range(-1, 7):
            for c in range(3):
                x = px0 + 28 + c * 152; y = py0 + 30 + r * 180 - off
                if y + 150 < py0 + 10 or y > py1 - 20: continue
                d.rounded_rectangle((x, max(py0 + 10, y), x + 128, min(py1 - 10, y + 160)), 8, fill=BOOKC[(r * 3 + c + int(u * 5)) % 7] + (255,))
        im.alpha_composite(lay)
        pr_badge(im)
        if k == 'pr':
            text(im, (W / 2, 250), 'Kindle Unlimited', 92)
            text(im, (W / 2, 390), '500万冊以上が 読み放題', 64, fill=CYAN)
        else:
            text(im, (W / 2, 250), 'スマホのアプリで読める', 64)
            text(im, (W / 2, 390), '初回30日間 無料体験', 80, fill=CYAN)
        horse(im, tt, 900, 1920, 400, rot=-12)
        small(im, '無料期間のあとは 月額980円（自動更新）・期間内の解約なら料金なし', y=1535)
        small(im, '冊数・料金はAmazonの案内より（2026年）　画面はイメージ', y=1580)
    else:
        im = photo('library', lt, dd, 1.1, 1.18, 0.5, 0.5, bright=0.5); pr_badge(im)
        panel(im, (120, 300, 960, 580), 210)
        text(im, (W / 2, 380), '登録リンクは', 64, shadow=0)
        text(im, (W / 2, 490), 'プロフィールから', 84, fill=CYAN, shadow=0)
        horse(im, tt, W / 2, 1920, 860, rot=8 * math.sin(lt * 2))
        if p > 0.4: bubble(im, 300, 900, 'ぼくは\n牧草の図鑑を探すよ', 52, a=min(1, (p - 0.4) * 5), tail=(1, 1))
    disclaimer(im)
    return im.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        ims = []
        for k, _, _ in NAR:
            s, dd = T[k]; ims.append(frame(s + dd * 0.85).resize((270, 480)))
        sh = Image.new('RGB', (270 * 5, 480 * 2))
        for i, im in enumerate(ims): sh.paste(im, ((i % 5) * 270, (i // 5) * 480))
        sh.save('/home/claude/ku/stills.jpg'); sys.exit()
    out = '/home/claude/ku/video.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('video', TOTAL)
