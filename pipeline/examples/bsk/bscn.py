"""ブラック・シャック：本編の場面（python3 yscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/bsk/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import ddraw as S
import pcont as C
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
G = '/home/claude/bsk'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE1 = '※言い伝え・うわさをもとにした紹介です'
NOTE2 = '実在の場所の立ち入り禁止区域には入らないでください'
WHITE = (255, 255, 255); TEAL = (110, 220, 200); RED2 = (255, 80, 70); BLUE = (120, 180, 255); SILVER = (205, 212, 225)
PEACH = (255, 165, 120); GREEN = (140, 230, 160)
META = json.load(open(f'{G}/ph/meta.json'))
def cap(n):
    m = META[n]; a = m['artist'].split('\n')[0].strip()
    return f"写真：{a}（{m['lic']}）" + ('　イメージ' if m['image'] else '')
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 66), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 38), NOTE1, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE2, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.3); kw.setdefault('sat', 0.6); return kb(name + '.jpg', W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def dark(col=(10, 14, 26)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=SILVER, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=SILVER, center=False, cx=None):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def title(im, no, txt, t, sub='言い伝え'):
    alpha_text(im, (W / 2, 170), f'{sub}{no}', Mi(64), GREY, appear(t, 0.05), sw=3)
    alpha_text(im, (W / 2, 310), txt, Mi(120), RED2, appear(t, 0.3), sw=6)
# ---- 人の絵（1000人を数える）----
def people(im, n, x0, y0, cols=50, step=26, a=1.0, col=(230, 235, 245), k=1.0):
    if a <= 0.01 or n <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(235 * a)
    for i in range(int(n)):
        cx = x0 + (i % cols) * step; cy = y0 + (i // cols) * step * 1.25
        d.ellipse((cx - 4 * k, cy - 11 * k, cx + 4 * k, cy - 3 * k), fill=col + (A,)); d.rounded_rectangle((cx - 6 * k, cy - 2 * k, cx + 6 * k, cy + 12 * k), max(1, int(4 * k)), fill=col + (A,))
# ---- 岩（イメージの絵）----
_ROCK = {}
def rock(s):
    if s not in _ROCK:
        L = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(L); rng = np.random.default_rng(5)
        pts = []
        for k in range(22):
            th = 2 * math.pi * k / 22; r = s * (0.42 + 0.05 * rng.random()) * (1.0 if math.sin(th) < 0.3 else 0.95)
            pts.append((s / 2 + r * math.cos(th) * 1.08, s * 0.55 + r * math.sin(th) * 0.82))
        d.polygon(pts, fill=(78, 80, 86, 255))
        hl = Image.new('L', (s, s), 0); ImageDraw.Draw(hl).ellipse((s * 0.18, s * 0.18, s * 0.6, s * 0.5), fill=120)
        hl = hl.filter(ImageFilter.GaussianBlur(s * 0.08)); m = Image.fromarray(np.minimum(np.asarray(hl), np.asarray(L.getchannel('A'))))
        L.paste((150, 152, 160, 255), (0, 0), m)
        sh = Image.new('L', (s, s), 0); ImageDraw.Draw(sh).ellipse((s * 0.4, s * 0.55, s * 0.95, s * 0.95), fill=140)
        sh = sh.filter(ImageFilter.GaussianBlur(s * 0.08)); m2 = Image.fromarray(np.minimum(np.asarray(sh), np.asarray(L.getchannel('A'))))
        L.paste((30, 30, 36, 255), (0, 0), m2)
        n = Image.fromarray((rng.random((s, s)) * 40).astype(np.uint8)); L.paste((0, 0, 0, 255), (0, 0), Image.fromarray(np.minimum(np.asarray(n), np.asarray(L.getchannel('A')))))
        _ROCK[s] = L
    return _ROCK[s]
# ---- 古い書物の札（引用）----
def scroll(im, a, lines, cx=W / 2, cy=520, w=1400, size=62, head=None, col=(60, 40, 25)):
    if a <= 0.01: return
    h = len(lines) * size * 1.55 + (110 if head else 60)
    L = Image.new('RGBA', (int(w) + 40, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 14, fill=(214, 198, 160, 240), outline=(120, 90, 50, 255), width=5)
    y = 20 + 50
    if head: d.text((w / 2 + 20, y), head, font=Fb(38), fill=(120, 60, 40, 255), anchor='mm'); y += 70
    for i, l in enumerate(lines):
        d.text((w / 2 + 20, y + size * 0.6), l, font=Mi(size), fill=col + (255,), anchor='mm'); y += size * 1.55
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (int(cx - w / 2 - 20), int(cy - h / 2 - 20 + (1 - a) * 30)), L)
# ---- 明かり ----
def torch(im, x, y, r, a, gt):
    if a <= 0.01: return
    fl = 1 + 0.08 * math.sin(gt * 13) + 0.05 * math.sin(gt * 7.3)
    R.glow(im, x, y, int(r * fl), (255, 170, 80), int(150 * a)); R.glow(im, x, y, int(r * 0.35 * fl), (255, 230, 170), int(220 * a))
def shadows(im, gt, a, x0, n=6):
    """黒い影がゆらぐ（追っ手のイメージ）"""
    if a <= 0.01: return
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L)
    for k in range(n):
        x = x0 + k * 110 + 20 * math.sin(gt * 1.3 + k); y = 640 + 40 * math.sin(gt * 0.9 + k * 1.7); s = 120 + 30 * (k % 3)
        d.ellipse((x - s * 0.5, y - s * 1.3, x + s * 0.5, y + s * 0.9), fill=int(200 * a))
    L = L.filter(ImageFilter.GaussianBlur(28)); im.paste((0, 0, 0), (0, 0), L)
    for k in range(n):
        x = x0 + k * 110 + 20 * math.sin(gt * 1.3 + k); y = 640 + 40 * math.sin(gt * 0.9 + k * 1.7) - 50
        b = a * (0.5 + 0.5 * math.sin(gt * 2 + k)); d2 = ImageDraw.Draw(im, 'RGBA')
        d2.ellipse((x - 18, y - 4, x - 8, y + 4), fill=(255, 90, 70, int(150 * b))); d2.ellipse((x + 8, y - 4, x + 18, y + 4), fill=(255, 90, 70, int(150 * b)))
def ring(im, x, y, r, a, col=RED2):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(255 * a),), width=6)
# ---------- ブラック・シャック 固有 ----------
AMBER = (255, 160, 90)
# ---- 地図（イギリス）----
_WM = None
def wpolys():
    global _WM
    if _WM is None:
        g = json.load(open('/home/claude/dl/world.geojson')); _WM = []
        for f in g['features']:
            geo = f['geometry']; P_ = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
            gb = f['properties'].get('ADM0_A3') == 'GBR'
            for p in P_:
                a = np.array(p[0])
                if a[:, 0].max() < -30 or a[:, 0].min() > 40 or a[:, 1].max() < 35 or a[:, 1].min() > 70: continue
                if len(a) > 3: _WM.append((a, gb))
    return _WM
LATC = 52.5
def MP(lo, la, view):
    lo0, la0, s = view; return W / 2 + (lo - lo0) * s * math.cos(math.radians(LATC)), H / 2 - (la - la0) * s
_MC = {}
def wmap(view):
    k = tuple(round(v, 2) for v in view)
    if k not in _MC:
        im = Image.new('RGB', (W, H), (8, 13, 26)); d = ImageDraw.Draw(im)
        for a, gb in wpolys():
            xs = W / 2 + (a[:, 0] - view[0]) * view[2] * math.cos(math.radians(LATC)); ys = H / 2 - (a[:, 1] - view[1]) * view[2]
            if xs.max() < -20 or xs.min() > W + 20 or ys.max() < -20 or ys.min() > H + 20: continue
            step = max(1, int(len(xs) / 600)); pts = list(zip(xs[::step].tolist(), ys[::step].tolist()))
            if len(pts) < 3: continue
            d.polygon(pts, fill=(70, 86, 116) if gb else (34, 42, 56), outline=(150, 170, 205) if gb else (66, 76, 92))
        if len(_MC) > 40: _MC.clear()
        _MC[k] = im
    return _MC[k].copy()
BLY = (1.597, 52.321); BUN = (1.437, 52.456); LON = (-0.128, 51.507)
def mpin(im, ll, view, a, name, col=RED2, dx=30, dy=0, anchor='lm', size=44, ring=True, gt=0):
    if a <= 0.01: return
    x, y = MP(*ll, view); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col + (int(255 * a),), outline=WHITE + (int(255 * a),), width=3)
    if ring:
        u = (gt * 0.8) % 1.0; r = 20 + 46 * u; d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(220 * a * (1 - u)),), width=4)
    if name: alpha_text(im, (x + dx, y + dy), name, Fb(size), WHITE, a, anchor=anchor, sw=3)
def lerpv(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
# ---- 黒い犬のシルエット（本物の写真から切り抜き → 黒く塗る。イメージ）----
_DOG = {}
def dogsil(h, flip=False):
    k = (h, flip)
    if k not in _DOG:
        if 'base' not in _DOG:
            src = Image.open(f'{G}/dog_cut.png').convert('RGBA'); bb = src.getchannel('A').point(lambda v: 255 if v > 100 else 0).getbbox(); _DOG['base'] = src.crop(bb)
        b = _DOG['base']; w = int(b.width * h / b.height); L = b.resize((w, h), Image.LANCZOS)
        if flip: L = L.transpose(Image.FLIP_LEFT_RIGHT)
        A = L.getchannel('A'); pad = max(8, h // 12)
        S = Image.new('RGBA', (L.width + 2 * pad, L.height + 2 * pad), (0, 0, 0, 0))
        rim = Image.new('L', S.size, 0); rim.paste(A, (pad, pad)); rim = rim.filter(ImageFilter.GaussianBlur(pad / 2.5)).point(lambda v: min(255, int(v * 1.6)))
        S.paste((140, 170, 230, 255), (0, 0), rim)
        body = Image.new('RGBA', L.size, (6, 6, 10, 255)); body.putalpha(A); S.alpha_composite(body, (pad, pad))
        _DOG[k] = (S, pad)
    return _DOG[k]
EYE = [(0.79, 0.115), (0.905, 0.10)]
def dog(im, cx, by, h, a, gt, flip=False, eyes=True, glow=True):
    if a <= 0.01: return
    S, pad = dogsil(h, flip)
    if a < 1: S = S.copy(); S.putalpha(S.getchannel('A').point(lambda v: int(v * a)))
    x0 = int(cx - S.width / 2); y0 = int(by - S.height + pad)
    if glow: R.glow(im, cx, by - h * 0.5, int(h * 0.9), (60, 80, 130), int(70 * a))
    im.paste(S, (x0, y0), S)
    if eyes and EYE:
        fl = 0.8 + 0.2 * math.sin(gt * 5)
        for ex, ey in EYE:
            ex = (1 - ex) if flip else ex
            X = x0 + pad + (S.width - 2 * pad) * ex; Y = y0 + pad + (S.height - 2 * pad) * ey
            R.glow(im, X, Y, int(h * 0.06), (255, 40, 30), int(230 * a * fl)); R.glow(im, X, Y, max(3, int(h * 0.015)), (255, 200, 160), int(255 * a))
def flash(im, t, t0, k=0.7):
    """雷の光（短く2回）"""
    u = t - t0
    if 0 <= u < 0.6:
        v = max(0, 1 - u / 0.12) + (0.6 * max(0, 1 - abs(u - 0.3) / 0.08))
        if v > 0.01: im.paste((230, 235, 255), (0, 0), Image.new('L', im.size, int(255 * min(1, v) * k)))
def bolt(im, x0, y0, y1, a, seed=1):
    if a <= 0.01: return
    rng = np.random.default_rng(seed); pts = [(x0, y0)]; y = y0; x = x0
    while y < y1: y += rng.uniform(40, 90); x += rng.uniform(-50, 50); pts.append((x, y))
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.line(pts, fill=(200, 210, 255, int(255 * a)), width=14)
    L = L.filter(ImageFilter.GaussianBlur(10)); im.paste(L, (0, 0), L); d = ImageDraw.Draw(im, 'RGBA'); d.line(pts, fill=(255, 255, 255, int(255 * a)), width=4)
# ---------- 場面 ----------
DOOR_MARKS = [(470, 520), (560, 470), (600, 640)]   # 扉の写真（door.jpg）の焼けあとの位置（写真の座標、目安）
def s_hook(t, Tt, gt, pre):
    t1 = at('hook', '嵐の日', pre); t2 = at('hook', 'それは', pre); t3 = at('hook', 'イギリスで', pre)
    if t < t1:
        im = base('door', t, t1, 0.62, z0=1.05, z1=1.3, cx0=0.5, cx1=0.55, cy0=0.5, cy1=0.5, blue=0.2, sat=0.7); im = fog(im, gt, 0.14, (90, 110, 150))
        alpha_text(im, (W / 2, 150), 'イギリスの 古い教会の扉', Mi(84), WHITE, 1.0 if t < 0.3 else appear(t, 0.0), sw=6)
        alpha_text(im, (W / 2, 290), '黒い焼けあと', Mi(130), RED2, 1.0 if t < 0.3 else appear(t, 0.0), sw=7)
        return finish(im, cap('door'), src='ブライスバラの教会（イギリス・サフォーク）の北の扉')
    if t < t2:
        im = base('storm', t - t1, t2 - t1, 0.42, z0=1.7, z1=1.85, cx0=0.2, cx1=0.25, cy0=0.2, cy1=0.2); flash(im, t, t1 + 0.4); flash(im, t, t1 + 3.2, 0.5)
        bolt(im, 1400, 0, 520, max(0, 1 - abs(t - t1 - 0.45) / 0.25))
        u = ease((t - t1 - 0.8) / 3.5); dog(im, 1700 - 1500 * u, 1000, 420, appear(t, t1 + 0.5), gt, flip=True)
        alpha_text(im, (W / 2, 160), '嵐の日 教会に 飛びこんだ', Mi(80), WHITE, appear(t, t1), sw=5)
        alpha_text(im, (W / 2, 300), '大きな 黒い犬', Mi(120), RED2, appear(t, at('hook', '大きな', pre)), sw=7)
        return finish(im, cap('storm'), src='犬のシルエットと雷はイメージ')
    if t < t3:
        im = dark((14, 12, 20)); a = appear(t, t2); d = ImageDraw.Draw(im, 'RGBA')
        y = 560; x0, x1 = 260, 1660; u = ease((t - t2 - 0.3) / 1.6)
        d.line((x0, y, x0 + (x1 - x0) * u, y), fill=GREY + (int(255 * a),), width=6)
        d.ellipse((x0 - 16, y - 16, x0 + 16, y + 16), fill=RED2 + (int(255 * a),)); alpha_text(im, (x0, y - 80), '1577年', Mi(70), RED2, a, sw=3)
        b = appear(t, t2 + 1.6); d.ellipse((x1 - 16, y - 16, x1 + 16, y + 16), fill=WHITE + (int(255 * b),)); alpha_text(im, (x1, y - 80), '2026年', Mi(70), WHITE, b, sw=3)
        n = int(449 * u); alpha_text(im, ((x0 + x1) / 2, y + 140), f'約{n}年' if n < 449 else '約450年前', Mi(130), RED2 if n >= 449 else WHITE, a, sw=5)
        return finish(im, src='1577年8月4日の言い伝え（2026年から数えて約450年）')
    im = base('dog1', t - t3, Tt - t3, 0.3, z0=1.1, z1=1.25, blue=0.4, sat=0.3); im = fog(im, gt, 0.22, (80, 100, 140))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 70))
    alpha_text(im, (W / 2, 420), 'ブラック・シャック', Mi(170), WHITE, appear(t, t3 + 0.6), sw=7)
    alpha_text(im, (W / 2, 590), 'Black Shuck', Fb(70), PALE, appear(t, t3 + 1.0), sw=3)
    alpha_text(im, (W / 2, 760), 'イギリスの 黒い犬の言い伝え', Mi(70), RED2, appear(t, t3 + 1.4), sw=4)
    return finish(im, cap('dog1') + '（写真はふつうの犬）')
_HOOKLAST = {}
def s_sting(t, Tt, gt, pre):
    if 'bg' not in _HOOKLAST:
        k, fn, pr, off, T0 = next(p for p in PLAN if p[0] == 'hook'); _HOOKLAST['bg'] = fn(T0 - 0.02, T0, off + T0 - 0.02, pr).convert('RGB')
    return ST.sting(min(t, ST.DUR - 1e-3), _HOOKLAST['bg'], W, H)
VW = (-2.0, 54.0, 50); VE = (0.75, 52.0, 400)
def s_where(t, Tt, gt, pre):
    t1 = at('where', '首都', pre); t2 = at('where', '平らな', pre); t3 = at('where', '名前の', pre)
    if t < t2:
        u = ease((t - 0.3) / 3.0); view = lerpv(VW, VE, u); view = (round(view[0], 2), round(view[1], 2), round(view[2]))
        im = wmap(view); a = appear(t, 0.2)
        alpha_text(im, (W / 2, 110), 'イギリスの 東がわ', Mi(84), WHITE, a, sw=5)
        b = appear(t, 2.6)
        for nm, ll in (('ノーフォーク', (1.0, 52.72)), ('サフォーク', (0.95, 52.25)), ('エセックス', (0.55, 51.8))):
            x, y = MP(*ll, view); alpha_text(im, (x, y), nm, Fb(46), (200, 215, 240), b * (1 - 0.75 * appear(t, t1)), sw=3)
        if t > t1:
            c = appear(t, t1); x0, y0 = MP(*LON, view); x1, y1 = MP(*BLY, view); v = ease((t - t1 - 0.3) / 1.5)
            d = ImageDraw.Draw(im, 'RGBA'); d.line((x0, y0, x0 + (x1 - x0) * v, y0 + (y1 - y0) * v), fill=AMBER + (int(255 * c),), width=8)
            mpin(im, LON, view, c, 'ロンドン', col=GREY, ring=False, dx=-30, anchor='rm', size=44)
            mpin(im, BLY, view, appear(t, t1 + 1.6), 'ブライスバラ', gt=gt, dx=34, dy=0, anchor='lm', size=48)
            alpha_text(im, ((x0 + x1) / 2 + 90, (y0 + y1) / 2 + 60), '約150km', Mi(64), AMBER, appear(t, t1 + 1.0), sw=4)
        return finish(im, src='地図：Natural Earth。距離は目安（直線）')
    if t < t3:
        im = base('river', t - t2, t3 - t2, 0.6, z0=1.0, z1=1.15, cx0=0.4, cx1=0.6, blue=0.25, sat=0.6); im = fog(im, gt, 0.2, (100, 120, 160))
        fact(im, '平らな湿地と 海ぞいの道', appear(t, t2), 0, 150, 66, WHITE, SILVER, center=True)
        alpha_text(im, (W / 2, 300), '古い教会が 点々と', Mi(64), PALE, appear(t, at('where', '古い教会', pre)), sw=4)
        return finish(im, cap('river'), src='ブライスバラの川と、遠くの教会')
    im = dark((14, 12, 20)); a = appear(t, t3)
    alpha_text(im, (W / 2, 200), '名前の「シャック」は どこから？', Mi(70), PALE, a, sw=3)
    box(im, 330, 330, 560, 300, appear(t, t3 + 0.6), SILVER); alpha_text(im, (610, 440), 'Shuck', Fb(110), WHITE, appear(t, t3 + 0.6), sw=0); alpha_text(im, (610, 560), 'シャック', Mi(50), PALE, appear(t, t3 + 0.6), sw=0)
    b = appear(t, at('where', '悪魔', pre)); alpha_text(im, (W / 2, 480), '←', Mi(100), GREY, b, sw=0)
    box(im, 1030, 330, 560, 300, b, RED2); alpha_text(im, (1310, 440), 'scucca', Fb(110), RED2, b, sw=0); alpha_text(im, (1310, 560), 'スッカ＝悪魔（古い英語）', Mi(42), PALE, b, sw=0)
    fact(im, 'という説がある', appear(t, at('where', 'という説', pre)), 0, 800, 60, WHITE, GREY, center=True)
    return finish(im, src='オックスフォード英語辞典による説（Wikipedia「Black Shuck」より）')
def s_leg1(t, Tt, gt, pre):
    t1 = at('leg1', 'ブラック', pre); t2 = at('leg1', 'その大きさ', pre); t3 = at('leg1', '目は', pre); t4 = at('leg1', '話によっては、目', pre)
    if t < t2:
        im = base('dog2', t, t2, 0.32, z0=1.05, z1=1.25, cy0=0.45, cy1=0.4, blue=0.45, sat=0.25); im = fog(im, gt, 0.22, (80, 100, 140))
        title(im, '①', '赤く燃える目', t)
        if t > t1: fact(im, '黒く 長い毛の 大きな犬', appear(t, t1), 0, 880, 60, WHITE, SILVER, center=True)
        return finish(im, cap('dog2') + '（写真はふつうの犬）')
    if t < t3:
        im = dark((10, 12, 22)); d = ImageDraw.Draw(im, 'RGBA'); gy = 900; px = 300 / 1.0   # 1m = 300px
        d.line((80, gy, W - 80, gy), fill=GREY + (255,), width=4)
        for m in (1, 2):
            d.line((80, gy - m * px, W - 80, gy - m * px), fill=(70, 80, 100, 255), width=2); alpha_text(im, (110, gy - m * px - 26), f'{m}m', Fb(34), GREY, 1.0, anchor='lm', sw=0)
        rows = [('大きな犬', 0.75, 520, t2 + 0.3), ('子牛', 1.0, 1000, at('leg1', '子牛', pre)), ('馬', 1.6, 1520, at('leg1', '馬ほど', pre))]
        for nm, hm, x, tt in rows:
            a = appear(t, tt); hh = int(hm * px * ease((t - tt) / 0.8) + 1)
            if hh > 10: dog(im, x, gy, hh, a, gt, glow=False)
            alpha_text(im, (x, gy + 60), nm, Mi(54), WHITE, a, sw=0); alpha_text(im, (x, gy - hm * px - 40), f'肩の高さ 約{hm}m', Fb(36), AMBER, a, sw=2)
        alpha_text(im, (W / 2, 120), '大きさは 話によって ちがう', Mi(76), WHITE, appear(t, t2), sw=4)
        return finish(im, src='高さは目安（ふつうの大型犬・子牛・馬の肩の高さ）。シルエットはイメージ')
    im = base('dog2', 6, 8, 0.18, z0=1.4, z1=1.4, cy0=0.4, blue=0.5, sat=0.2, blur=1); a = appear(t, t3)
    if t < t4:
        for x in (800, 1120):
            fl = 0.8 + 0.2 * math.sin(gt * 4 + x); R.glow(im, x, 560, int(120 * a), (255, 40, 30), int(220 * a * fl)); R.glow(im, x, 560, int(30 * a), (255, 210, 170), int(255 * a))
        alpha_text(im, (W / 2, 220), '目は 赤く 燃えるよう', Mi(96), RED2, a, sw=5)
        return finish(im, src='赤い目はイメージ')
    b = appear(t, t4)
    for x in (800, 1120):
        R.glow(im, x, 560, int(120 * (1 - b)), (255, 40, 30), int(220 * (1 - b)))
    R.glow(im, 960, 520, int(170 * b), (255, 40, 30), int(240 * b)); R.glow(im, 960, 520, int(45 * b), (255, 220, 180), int(255 * b))
    alpha_text(im, (W / 2, 220), '目が ひとつしかない とも', Mi(96), RED2, b, sw=5)
    return finish(im, src='1901年の本の記述（Wikipedia「Black Shuck」より）。赤い目はイメージ')
def s_leg2(t, Tt, gt, pre):
    t1 = at('leg2', '夜の道', pre); t2 = at('leg2', 'ところが', pre); t3 = at('leg2', 'こわい犬', pre)
    if t < t2:
        im = base('heath', t, t2, 0.25, z0=1.6, z1=1.8, cx0=0.15, cx1=0.2, cy0=0.65, cy1=0.65, blue=0.55, sat=0.3); im = fog(im, gt, 0.28, (80, 100, 140))
        title(im, '②', '出会ってしまったら', t)
        if t > t1:
            dog(im, 1500, 900, 300, appear(t, t1, 1.5) * 0.9, gt, flip=True)
            fact(im, 'その年のうちに 命を落とす', appear(t, at('leg2', 'その年', pre)), 0, 560, 70, RED2, RED2, center=True)
            alpha_text(im, (W / 2, 700), '＝ 不吉なしるし', Mi(60), WHITE, appear(t, at('leg2', '不吉', pre)), sw=4)
        return finish(im, cap('heath'), src='犬のシルエットはイメージ')
    im = dark((10, 12, 22)); d = ImageDraw.Draw(im, 'RGBA')
    a = appear(t, t2); b = appear(t, t2 + 1.2)
    box(im, 120, 260, 800, 560, a, RED2); box(im, 1000, 260, 800, 560, b, TEAL)
    dog(im, 520, 620, 260, a, gt); dog(im, 1400, 620, 260, b, gt, flip=True, eyes=False)
    alpha_text(im, (520, 700), '不吉な犬', Mi(70), RED2, a, sw=0); alpha_text(im, (520, 775), '出会うと 命を落とす', Fb(40), PALE, a, sw=0)
    alpha_text(im, (1400, 700), '守ってくれる犬', Mi(70), TEAL, b, sw=0); alpha_text(im, (1400, 775), '迷った旅人・ひとりで歩く人を', Fb(40), PALE, b, sw=0)
    alpha_text(im, (W / 2, 150), '土地によって 話が 正反対', Mi(80), WHITE, appear(t, t3), sw=4)
    alpha_text(im, (W / 2, 540), 'vs', Fb(90), GREY, b, sw=0)
    return finish(im, src='言い伝え（Wikipedia・英国国立公園のサイトより）。シルエットはイメージ')
def s_leg3(t, Tt, gt, pre):
    t1 = at('leg3', '千五百', pre); t2 = at('leg3', 'ブライスバラ', pre); t3 = at('leg3', '塔の先', pre); t4 = at('leg3', 'そして、犬', pre)
    t5 = at('leg3', '人々は', pre); t6 = at('leg3', '同じ日', pre)
    if t < t2:
        im = base('storm', t, t2, 0.35, z0=1.7, z1=1.85, cx0=0.25, cx1=0.2, cy0=0.2, cy1=0.2); flash(im, t, t1 + 1.5); flash(im, t, t1 + 4.2, 0.5)
        bolt(im, 600, 0, 600, max(0, 1 - abs(t - t1 - 1.55) / 0.25), 3)
        title(im, '③', '嵐の日曜日', t)
        if t > t1:
            fact(im, '1577年 8月4日', appear(t, t1), 0, 560, 90, WHITE, RED2, center=True)
            alpha_text(im, (W / 2, 720), 'はげしい 雷の嵐', Mi(66), PALE, appear(t, at('leg3', 'はげしい', pre)), sw=4)
        return finish(im, cap('storm'), src='雷はイメージ')
    if t < t3:
        im = base('ext1', t - t2, t3 - t2, 0.55, z0=1.25, z1=1.4, cx0=0.35, cx1=0.4, cy0=0.42, cy1=0.42, blue=0.4, sat=0.5); flash(im, t, t2 + 0.6, 0.6)
        bolt(im, 1250, 0, 380, max(0, 1 - abs(t - t2 - 0.65) / 0.25), 5)
        u = ease((t - at('leg3', '黒い犬が', pre)) / 3.0); dog(im, 200 + 1500 * u, 1000, 300, appear(t, at('leg3', '黒い犬が', pre)) * (1 - appear(t, t3 + 0.5)), gt)
        alpha_text(im, (W / 2, 150), 'ブライスバラ村の 教会', Mi(76), WHITE, appear(t, t2), sw=5)
        return finish(im, cap('ext1'), src='ブライスバラのホーリー・トリニティ教会。言い伝え（Wikipedia・Atlas Obscura より）。犬と雷はイメージ')
    if t < t4:
        im = base('cock', t - t3, t4 - t3, 0.5, z0=1.0, z1=1.15, cx0=0.42, cx1=0.42, cy0=0.5, cy1=0.45, blue=0.3)
        fact(im, '塔の先が くずれ落ち 屋根をつきやぶった', appear(t, t3), 0, 150, 58, WHITE, RED2, center=True)
        alpha_text(im, (W / 2, 900), 'そのとき落ちた 塔の風見鶏が いまも教会に', Mi(54), WHITE, appear(t, t3 + 1.0), sw=4)
        return finish(im, cap('cock'), src='ブライスバラの教会に残る古い風見鶏（写真の説明より）')
    if t < t6:
        im = base('door', t - t4, t6 - t4, 0.6, z0=1.2, z1=1.45, cx0=0.5, cx1=0.52, cy0=0.5, cy1=0.55, blue=0.2, sat=0.7)
        alpha_text(im, (W / 2, 140), '犬が出ていった 北の扉に', Mi(76), WHITE, appear(t, t4), sw=5)
        alpha_text(im, (W / 2, 270), '黒い焼けあと', Mi(110), RED2, appear(t, at('leg3', '黒い焼け', pre)), sw=6)
        if t > t5:
            fact(im, '悪魔の指のあと', appear(t, t5), 0, 900, 90, RED2, RED2, center=True)
        return finish(im, cap('door'), src='ブライスバラの教会の北の扉（15世紀）')
    VB = (1.45, 52.4, 700); im = wmap(VB)
    mpin(im, BLY, VB, appear(t, t6), 'ブライスバラ', col=GREY, ring=False, dx=34, size=44)
    mpin(im, BUN, VB, appear(t, t6 + 0.6), 'バンゲイ', gt=gt, dx=-34, anchor='rm', size=52)
    fact(im, '同じ日 となり町 バンゲイの教会にも', appear(t, t6), 0, 150, 58, WHITE, SILVER, center=True)
    if t > at('leg3', '当時', pre):
        scroll(im, appear(t, at('leg3', '当時', pre)), ['A Straunge and', 'Terrible Wunder'], cx=1350, cy=780, w=820, size=66, head='1577年 ロンドンで出された小さな本')
        alpha_text(im, (1350, 1010), '（おそろしい ふしぎ）', Mi(48), PALE, appear(t, at('leg3', '当時', pre) + 0.6), sw=3)
    return finish(im, src='地図：Natural Earth。位置は目安')
def s_rh(t, Tt, gt, pre):
    im = base('door2', t, Tt, 0.5 + 0.1 * appear(t, 0.5, 2.0), z0=1.1, z1=1.4, cy0=0.6, cy1=0.62, blue=0.25, sat=0.6); im = fog(im, gt, 0.16, (80, 100, 140))
    alpha_text(im, (W / 2, 420), 'その焼けあとは いまも', Mi(96), WHITE, appear(t, 0.1), sw=5)
    alpha_text(im, (W / 2, 600), '扉に', Mi(170), RED2, appear(t, at('rh', '扉に', pre)), sw=7)
    return finish(im, cap('door2'))
def s_now(t, Tt, gt, pre):
    t1 = at('now', 'ブライスバラの', pre); t2 = at('now', '北の扉', pre); t3 = at('now', 'ただ', pre); t4 = at('now', 'となり町', pre); t5 = at('now', 'そして毎年', pre)
    if t < t2:
        im = base('river', t, t2, 0.7, z0=1.1, z1=1.35, cx0=0.6, cx1=0.85, cy0=0.3, cy1=0.3, blue=0.15, sat=0.8)
        if t < t1 + 0.2:
            d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 100)); alpha_text(im, (W / 2, 470), 'いま その場所は？', Mi(120), WHITE, appear(t, 0.1), sw=6)
            return finish(im, cap('river'))
        if t < t1 + 3.5:
            fact(im, 'ブライスバラの教会：いまも 湿地を見わたす村に', appear(t, t1), 0, 150, 58, WHITE, SILVER, center=True)
            return finish(im, cap('river'), src='川の向こうに見えるのが ホーリー・トリニティ教会（ブライスバラ）')
        im = base('ext2', t - t1 - 3.5, t2 - t1 - 3.5, 0.75, z0=1.15, z1=1.25, cx0=0.45, cx1=0.55, cy0=0.38, cy1=0.38, blue=0.15, sat=0.8)
        fact(im, 'ホーリー・トリニティ教会（15世紀）', appear(t, t1 + 3.5), 0, 150, 58, WHITE, SILVER, center=True)
        return finish(im, cap('ext2'))
    if t < t3:
        im = base('door', t - t2, t3 - t2, 0.75, z0=1.0, z1=1.1, blue=0.1, sat=0.85)
        fact(im, '北の扉の 焼けあとも 見られる', appear(t, t2), 0, 150, 60, WHITE, SILVER, center=True)
        return finish(im, cap('door'))
    if t < t4:
        im = base('door', 4, 6, 0.4, z0=1.3, z1=1.3, blue=0.2, sat=0.6, blur=1); a = appear(t, t3)
        torch(im, 960, 640, 230, a, gt); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((935, 650, 985, 860), 10, fill=(235, 225, 200, int(255 * a)))
        fact(im, '魔よけのために ろうそくの火で つけた しるし？', a, 0, 170, 58, WHITE, AMBER, center=True)
        alpha_text(im, (W / 2, 320), 'という説もある', Mi(56), PALE, appear(t, t3 + 1.0), sw=3)
        return finish(im, cap('door'), src='Atlas Obscura（Fortean Times 2020年の記事を紹介）。ろうそくはイメージ')
    if t < t5:
        if os.path.exists(f'{G}/ph/bunair.jpg'):
            im = base('bunair', t - t4, t5 - t4, 0.6, z0=1.0, z1=1.15, blue=0.2, sat=0.7); cp = cap('bunair'); src = 'バンゲイの町（上空から。中央の塔が聖メアリー教会）'
        else:
            VB = (1.45, 52.4, 700); im = wmap(VB); mpin(im, BUN, VB, appear(t, t4), 'バンゲイ', gt=gt, dx=-34, anchor='rm', size=56); cp = None; src = '地図：Natural Earth'
        fact(im, 'バンゲイ：黒い犬が 町の紋章や 風見に', appear(t, t4), 0, 150, 58, WHITE, SILVER, center=True)
        return finish(im, cp, src=src)
    im = base('lab', t - t5, Tt - t5, 0.4, z0=1.0, z1=1.15, cx0=0.6, cx1=0.6, blue=0.3, sat=0.5)
    fact(im, '毎年 8月のはじめに ブラック・シャックのお祭り', appear(t, t5), 0, 150, 56, WHITE, AMBER, center=True)
    box(im, 560, 760, 800, 150, appear(t, t5 + 0.8), AMBER); alpha_text(im, (960, 835), '8月 はじめの週末に 3日間', Mi(58), WHITE, appear(t, t5 + 0.8), sw=0)
    return finish(im, cap('lab') + '（写真はふつうの犬）', src='英国国立公園のサイトより')
def s_ana(t, Tt, gt, pre):
    t1 = at('ana', 'その目は', pre); t2 = at('ana', 'これが', pre); t3 = at('ana', 'そしていまも', pre)
    if t < t2:
        im = base('heath', t, t2, 0.2, z0=1.6, z1=1.8, cx0=0.2, cx1=0.1, cy0=0.65, cy1=0.65, blue=0.6, sat=0.2); im = fog(im, gt, 0.3, (70, 90, 130))
        u = ease((t - 2.0) / 7.0)
        for k in range(4): dog(im, 1900 - 2200 * u + k * 230, 980 - (k % 2) * 40, 170, appear(t, 2.0) * (1 - appear(t, t2 - 0.6)), gt + k, flip=True)
        scroll(im, appear(t, 0.3), ['夜の森を 黒く大きな', '猟犬の群れが かけぬけた'], cy=330, w=1250, size=64, head='1127年の年代記（ピーターバラ年代記）より　やさしい言葉にした意味')
        if t > t1: fact(im, 'その目は お皿のようだった', appear(t, t1), 0, 640, 66, RED2, RED2, center=True)
        return finish(im, cap('heath'), src='Wikipedia「Black Shuck」より。犬の群れはイメージ')
    if t < t3:
        im = dark((14, 12, 20)); a = appear(t, t2); d = ImageDraw.Draw(im, 'RGBA')
        y = 520; x0, x1, xm = 260, 1660, 260 + 1400 * (1577 - 1127) / (2026 - 1127)
        d.line((x0, y, x1, y), fill=GREY + (int(255 * a),), width=6)
        for x, lab, col, tt in ((x0, '1127年 年代記', GREY, t2), (xm, '1577年 嵐の日曜日', RED2, t2 + 0.8), (x1, '2026年', WHITE, t2 + 1.6)):
            b = appear(t, tt); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=col + (int(255 * b),)); alpha_text(im, (x, y - 80), lab, Mi(48), col, b, sw=3)
        fact(im, '黒い犬の話の もとのひとつ？ という説', appear(t, t2 + 1.0), 0, 760, 60, WHITE, SILVER, center=True)
        return finish(im, src='年表は目安')
    im = base('church', 6, 8, 0.25, z0=1.2, z1=1.2, blue=0.5, sat=0.3, blur=3); im = fog(im, gt, 0.2, (80, 100, 140))
    scroll(im, appear(t, t3 + 0.3), ['炎のなかを 教会の奥へ', '地獄の怪物が 飛んでいった'], cy=520, w=1300, size=70, head='この地方に伝わる歌　やさしい言葉にした意味')
    return finish(im, cap('church'), src='原文："All down the church in midst of fire, the hellish monster flew"')
def s_outro(t, Tt, gt, pre):
    im = base('door', t, Tt, 0.3, blur=2, z0=1.2, z1=1.3); im = fog(im, gt, 0.2, (80, 100, 140))
    alpha_text(im, (W / 2, 110), '嵐の日の 黒い犬', Mi(66), PALE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 220), '約450年たった いまも 扉に', Mi(62), RED2, appear(t, at('outro', '四百五十年', pre)), sw=4)
    a = appear(t, at('outro', '訪れる', pre)) * (1 - appear(t, at('outro', 'あなたは', pre)))
    fact(im, '訪れるときは 教会と 地元の暮らしを 大切に', a, 0, 560, 56, WHITE, TEAL, center=True)
    alpha_text(im, (W / 2, 400), '夜の海ぞいの道で この犬に出会ったら？', Mi(66), BLUE, appear(t, at('outro', 'あなたは', pre)), sw=4)
    S.card(im, 460, 520, 1000, 130, 1, 'にげる', appear(t, at('outro', 'にげるなら', pre), 0.4), col=TEAL)
    S.card(im, 460, 690, 1000, 130, 2, 'ついていく', appear(t, at('outro', 'ついていく', pre), 0.4), col=RED2)
    alpha_text(im, (W / 2, 930), '番号で コメントしてね', Mi(52), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, cap('door'))
def s_end(t, Tt, gt, pre):
    im = base('church', t, Tt, 0.3, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('sting', s_sting, 0.0, 0.0), ('where', s_where, 0.3, 1.3), ('leg1', s_leg1, 0.4, 1.5), ('leg2', s_leg2, 0.4, 1.5), ('leg3', s_leg3, 0.4, 1.8),
         ('rh', s_rh, 0.3, 0.9), ('now', s_now, 0.3, 1.5), ('ana', s_ana, 0.3, 1.5), ('outro', s_outro, 0.3, 1.4)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k, fn, pre, post in ORDER:
        Tt = ST.DUR if k == 'sting' else pre + D[k] + post; out.append((k, fn, pre, off, Tt)); off += Tt
    out.append(('end', s_end, 0.5, off, ENDT)); off += ENDT
    return out, off
PLAN, TOTAL = plan()
if __name__ == '__main__':
    P, total = PLAN, TOTAL
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        only = sys.argv[3] if len(sys.argv) > 3 else None
        for k, fn, pre, off, Tt in P:
            if only and k != only: continue
            us = (0.0, 0.03, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9) if k != 'end' else (0.5,)
            for j, u in enumerate(us):
                fn(Tt * u, Tt, off + Tt * u, pre).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', total); sys.exit()
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    json.dump({'scenes': [(k, off, Tt, pre) for k, fn, pre, off, Tt in P], 'total': total}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(total * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
    for i in rng_:
        gt = i / 30
        while idx + 1 < len(P) and gt >= P[idx + 1][3]: idx += 1
        k, fn, pre, off, Tt = P[idx]
        p.stdin.write(fn(gt - off, Tt, gt, pre).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', total)
