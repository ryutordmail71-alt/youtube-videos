"""恐竜をほろぼした隕石が落ちた日、地上の24時間：本編の場面（python3 dscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/mvb'); sys.path.insert(0, '/home/claude/dno')
import prnd as R
R.PH = '/home/claude/dno/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, CYAN, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/dno'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（研究による推定・計算。数値は目安）'
FIRE = (255, 120, 60); RED = (255, 70, 60); WHITE = (255, 255, 255); SEA = (90, 180, 255); GRN = (120, 220, 140)
CAP = json.load(open(f'{G}/cap.json'))
EARTH_YUC = (1262, 925)   # PIA18033 でのチクシュルーブの位置（目安）
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def cap(*names): return '／'.join(CAP[n] if i == 0 else CAP[n].replace('写真：', '') for i, n in enumerate(names))
def finish(im, gt, caption=None, src=None, fogk=0.0):
    if fogk: fog(im, gt, fogk, col=(70, 70, 80))
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=WHITE):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 8, 14, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=FIRE, anchor='l'):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    if anchor == 'c': x = x - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
# ---- 時計（衝突からの時間）と、時間の帯 ----
STEPS = ['0秒', '10分', '1時間', '24時間', '48時間', '620日']
def clock(im, label, idx, a=1.0, sub='衝突から'):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((28, 24, 560, 150), 24, fill=(0, 0, 0, int(170 * a)), outline=FIRE + (int(255 * a),), width=4)
    cx, cy, r = 92, 87, 42; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE + (int(255 * a),), width=5)
    ang = {0: 0, 1: 60, 2: 360, 3: 720, 4: 1080, 5: 2000}.get(idx, 0)
    for L, aa, wd in ((r * 0.55, ang / 12, 6), (r * 0.8, ang, 4)):
        th = math.radians(aa - 90); d.line((cx, cy, cx + L * math.cos(th), cy + L * math.sin(th)), fill=WHITE + (int(255 * a),), width=wd)
    alpha_text(im, (150, 62), sub, Fb(30), GREY, a, anchor='lm', sw=0); alpha_text(im, (150, 112), label, Fo(58), WHITE, a, anchor='lm', sw=2)
    # 右上：時間の帯
    x0, y0, step = 620, 70, 95
    for i, s in enumerate(STEPS):
        x = x0 + i * step; on = i <= idx; col = FIRE if i == idx else ((230, 230, 235) if on else (110, 115, 125))
        if i: d.line((x - step + 14, y0, x - 14, y0), fill=col + (int(200 * a),), width=4)
        rr = 13 if i == idx else 9; d.ellipse((x - rr, y0 - rr, x + rr, y0 + rr), fill=col + (int(255 * a),))
        alpha_text(im, (x, y0 + 42), s, Fb(24), col, a, sw=2)
# ---- 隕石（小惑星エロスの写真を、暗い背景に明るさで重ねる）----
_AST = {}
def asteroid(size, angle=0):
    k = (int(size), int(angle))
    if k not in _AST:
        if len(_AST) > 30: _AST.clear()
        a = Image.open(f'{G}/ph/PIA02467.jpg').convert('RGB'); bb = a.convert('L').point(lambda v: 255 if v > 25 else 0).getbbox(); a = a.crop(bb)
        a = a.rotate(angle, expand=True, resample=Image.BICUBIC); s = size / max(a.size); _AST[k] = a.resize((max(1, int(a.width * s)), max(1, int(a.height * s))), Image.LANCZOS)
    return _AST[k]
def put_ast(im, x, y, size, angle=-25, trail=0.0):
    if trail > 0:   # 大気に入って光る尾（右上へ）
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for i in range(12):
            u = i / 12; gd.ellipse((x + u * size * 2.2 - size * (0.55 - u * 0.4), y - u * size * 1.3 - size * (0.55 - u * 0.4), x + u * size * 2.2 + size * (0.55 - u * 0.4), y - u * size * 1.3 + size * (0.55 - u * 0.4)), fill=FIRE + (int(150 * trail * (1 - u)),))
        g = g.filter(ImageFilter.GaussianBlur(size * 0.25)); im.paste(g, (0, 0), g)
    a = asteroid(size, angle); px, py = int(x - a.width / 2), int(y - a.height / 2)
    m = a.convert('L').point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(1.5)); im.paste(a, (px, py), m); return im
def glowc(im, x, y, r, col, a=200):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=col + (int(a),)); g = g.filter(ImageFilter.GaussianBlur(r * 0.5)); im.paste(g, (0, 0), g); return im
def earth_zoom(u, dark=0.9, z0=1.0, z1=2.6):
    """PIA18033 を、ユカタン半島に向かって寄る"""
    fx, fy = EARTH_YUC[0] / 1920, EARTH_YUC[1] / 1920; uu = ease(u)
    im = kb('PIA18033.jpg', W, H, uu, z0=z0, z1=z1, cx0=0.5, cy0=0.5, cx1=fx, cy1=fy, bright=dark, blue=0.0, over=1.0).copy()
    return im
def earth_xy(u, z0=1.0, z1=2.6):
    """earth_zoom の中で、ユカタンが画面のどこに来るか"""
    src_w = max(W * 1.0 / 1920, H * 1.0 / 1920) * 1920; s = src_w / 1920
    uu = ease(u); uu = ease(uu) * 0.5 + uu * 0.5; z = z0 + (z1 - z0) * uu
    cx = 0.5 + (EARTH_YUC[0] / 1920 - 0.5) * uu; cy = 0.5 + (EARTH_YUC[1] / 1920 - 0.5) * uu
    bw = min(src_w, src_w * W / H) / z; bh = bw * H / W
    x0 = min(max(0, src_w * cx - bw / 2), src_w - bw); y0 = min(max(0, src_w * cy - bh / 2), src_w - bh)
    return (EARTH_YUC[0] * s - x0) * W / bw, (EARTH_YUC[1] * s - y0) * H / bh
def stars(im, n=220, seed=1):
    rng = np.random.default_rng(seed); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(n):
        x, y = rng.random() * W, rng.random() * H; r = rng.random() * 1.8 + 0.4; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rng.random() * 170 + 60)))
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ：暗くなった地球
        im = earth_zoom(0.0, 0.35); alpha_text(im, (W / 2, 540), '本当にこわいのは？', Fo(130), WHITE, 1.0, sw=4); return finish(im, gt)
    tF = at('hook', '富士山', pre); tT = at('hook', '東京から', pre); t66 = at('hook', '六千六百万年前', pre); tB = at('hook', 'でも', pre)
    u = min(1, t / (tB + 0.5)); im = earth_zoom(u * 0.55, 0.95, 1.0, 1.6)
    ex, ey = earth_xy(u * 0.55, 1.0, 1.6)
    k = ease(min(1, t / tB)); ax = 1750 + (ex - 1750) * k; ay = 120 + (ey - 120) * k
    put_ast(im, ax, ay, 260 + 80 * k, -25, trail=0.5 + 0.5 * k)
    if t > tB:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 220, 170)), max(0, 0.9 - (t - tB) * 1.3)) if t - tB < 0.7 else im
        glowc(im, ex, ey, 260, FIRE, 180)
        dk = ease((t - tB - 0.5) / 2.0); im = Image.blend(im, Image.new('RGB', (W, H), (10, 10, 12)), 0.6 * dk)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 170), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 90), '恐竜をほろぼした 隕石の日', Fo(84), WHITE, 1.0, sw=3)
    if tF < t < tB:
        fact(im, '大きさ：富士山より大きい岩', appear(t, tF), 90, 320, 60, PALE, FIRE)
        if t > tT: fact(im, '速さ：東京→大阪を 20秒', appear(t, tT), 90, 480, 60, PALE, FIRE)
        if t > t66: fact(im, '6600万年前', appear(t, t66), 90, 640, 60, PALE, FIRE)
    if t > tB:
        alpha_text(im, (W / 2, 560), '本当にこわいのは', Fo(110), WHITE, appear(t, tB + 0.3), sw=4)
        alpha_text(im, (W / 2, 730), 'ぶつかった瞬間じゃない', Fo(110), RED, appear(t, at('hook', 'ぶつかった瞬間', pre)), sw=4)
    return finish(im, gt, caption=cap('PIA18033.jpg', 'PIA02467.jpg'))
def s_title(t, Tt, gt, pre):
    im = earth_zoom(0.3, 0.4, 1.3, 1.4); im = im.filter(ImageFilter.GaussianBlur(3))
    alpha_text(im, (W / 2, 330), '時計を進めながら', Fo(90), WHITE, appear(t, 0.1), sw=3)
    alpha_text(im, (W / 2, 480), 'その日の地上を 追いかける', Fo(96), FIRE, appear(t, 0.6), sw=3)
    a = appear(t, 1.2); d = ImageDraw.Draw(im, 'RGBA'); x0 = 330
    for i, s in enumerate(STEPS):
        k = appear(t, 1.2 + i * 0.45, 0.3); x = x0 + i * 252
        if i: d.line((x - 252 + 30, 720, x - 30, 720), fill=(230, 230, 235, int(220 * k)), width=6)
        d.ellipse((x - 18, 702, x + 18, 738), fill=FIRE + (int(255 * k),)); alpha_text(im, (x, 800), s, Fo(48), WHITE, k, sw=2)
    return finish(im, gt, caption=cap('PIA18033.jpg'))
def fuji(d, x, yb, hpx, a=1.0):
    A = int(255 * a); w = hpx * 3.2
    d.polygon([(x - w / 2, yb), (x - hpx * 0.18, yb - hpx), (x + hpx * 0.18, yb - hpx), (x + w / 2, yb)], fill=(70, 95, 140, A))
    d.polygon([(x - hpx * 0.55, yb - hpx * 0.68), (x - hpx * 0.18, yb - hpx), (x + hpx * 0.18, yb - hpx), (x + hpx * 0.55, yb - hpx * 0.68), (x + hpx * 0.25, yb - hpx * 0.75), (x, yb - hpx * 0.66), (x - hpx * 0.25, yb - hpx * 0.76)], fill=(240, 244, 250, A))
def s_size(t, Tt, gt, pre):
    ts = at('size', '速さは', pre)
    im = R.darkbg(W, H, (18, 22, 34)).copy(); stars(im, 120, 3); d = ImageDraw.Draw(im, 'RGBA')
    if t < ts:
        alpha_text(im, (W / 2, 100), '隕石の大きさ', Fo(80), WHITE, appear(t, 0.05), sw=2)
        ppk = 62; yb = 960; td = at('size', '直径は', pre); tf = at('size', '富士山', pre); ty = at('size', '山手線', pre)
        d.line((120, yb, W - 120, yb), fill=(200, 205, 215, 255), width=4)
        uk = ease((t - td) / 1.0)
        if uk > 0:
            r = 10 * ppk / 2 * uk; cx = 1050; put_ast(im, cx, yb - 10 * ppk / 2, max(8, 10 * ppk * uk * 1.2), 0)
            d = ImageDraw.Draw(im, 'RGBA'); d.line((cx + 360, yb, cx + 360, yb - 10 * ppk * uk), fill=FIRE + (255,), width=6)
            alpha_text(im, (cx + 390, yb - 10 * ppk * uk / 2), '直径 約10km', Fo(56), FIRE, fade(uk * 2 - 0.5), anchor='lm', sw=2)
            alpha_text(im, (cx, yb + 50), '（推定）', Fb(32), GREY, fade(uk * 2 - 0.5), sw=2)
        if t > tf:
            k = appear(t, tf); fuji(d, 480, yb, 3.776 * ppk, k); alpha_text(im, (480, yb - 3.776 * ppk - 50), '富士山 3776m', Fo(50), WHITE, k, sw=2)
            fact(im, '富士山の高さの 約2.6倍', appear(t, tf + 1.0), 120, 330, 56, PALE, FIRE)
        if t > ty: fact(im, '山手線の輪と 同じくらい', appear(t, ty), 120, 480, 56, PALE, FIRE)
        return finish(im, gt, caption=cap('PIA02467.jpg'), src='出典：ロンドン自然史博物館、NASA など（大きさは推定）。山手線は目安')
    alpha_text(im, (W / 2, 100), '速さ：秒速 約20km', Fo(80), WHITE, appear(t, ts), sw=2)
    tt = at('size', '東京から', pre); x0, x1, y = 1640, 280, 560   # 東京（右）→ 大阪（左）
    d.line((x1, y, x0, y), fill=(200, 205, 215, 255), width=6)
    for x, nm in ((x0, '東京'), (x1, '大阪')): d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=WHITE); alpha_text(im, (x, y + 70), nm, Fo(60), WHITE, 1.0, sw=2)
    alpha_text(im, (W / 2, y + 70), '約400km', Fo(52), GREY, 1.0, sw=2)
    u = ease((t - tt - 0.3) / 3.0); xa = x0 + (x1 - x0) * u
    if t > tt:
        put_ast(im, xa, y - 110, 120, -10, trail=0.0); d = ImageDraw.Draw(im, 'RGBA')
        d.line((xa, y - 40, x0, y - 40), fill=FIRE + (200,), width=8)
        alpha_text(im, (W / 2, 800), f'{20 * u:4.1f}', BE(170), FIRE, 1.0, anchor='rm', sw=0); alpha_text(im, (W / 2 + 20, 820), '秒', Fo(90), FIRE, 1.0, anchor='lm', sw=0)
    return finish(im, gt, src='速さは推定（秒速約20km）。東京〜大阪は直線で約400km（目安）')
def s_place(t, Tt, gt, pre):
    u = min(1, t / Tt); im = earth_zoom(0.55 + 0.45 * u, 0.95, 1.0, 2.6); ex, ey = earth_xy(0.55 + 0.45 * u, 1.0, 2.6)
    d = ImageDraw.Draw(im, 'RGBA'); p = 1 + 0.15 * math.sin(gt * 4)
    for r, a in ((60 * p, 255), (95 * p, 120)): d.ellipse((ex - r, ey - r, ex + r, ey + r), outline=RED + (a,), width=6)
    d.ellipse((ex - 12, ey - 12, ex + 12, ey + 12), fill=RED + (255,))
    alpha_text(im, (ex + 130, ey - 40), 'ここ', Fo(70), WHITE, appear(t, 0.3), anchor='lm', sw=4)
    fact(im, 'いまの メキシコ・ユカタン半島', appear(t, at('place', 'いまの', pre)), 90, 170, 60, PALE, RED)
    tk = at('place', '季節は', pre)
    if t > tk: fact(im, '季節は 北半球の「春」', appear(t, tk), 90, 330, 60, PALE, GRN)
    tf = at('place', '化石の', pre)
    if t > tf: fact(im, '化石の魚の骨の「1年ごとの成長のあと」でわかった', appear(t, tf), 90, 880, 46, PALE, GRN)
    return finish(im, gt, caption=cap('PIA18033.jpg'), src='季節：During ほか（2022）Nature' if t > tf else None)
def s_t0(t, Tt, gt, pre):
    tc = at('t0', '衝突', pre); te = at('t0', '生まれた', pre); tv = at('t0', '隕石も', pre)
    im = earth_zoom(1.0, 0.95, 1.0, 2.6); ex, ey = earth_xy(1.0, 1.0, 2.6)
    if t < tc:
        k = ease(t / tc); put_ast(im, ex + 600 * (1 - k), ey - 400 * (1 - k), 180, -25, trail=1.0)
    else:
        f = max(0.0, 1 - (t - tc) / 0.8); im = Image.blend(im, Image.new('RGB', (W, H), (255, 236, 200)), 0.92 * f)
        k = ease((t - tc) / 3.0); glowc(im, ex, ey, 120 + 380 * k, (255, 150, 70), 230); glowc(im, ex, ey, 60 + 120 * k, (255, 240, 200), 255)
    clock(im, '0秒', 0, appear(t, 0.1))
    if t > tc: alpha_text(im, (W / 2, 300), '衝突', Fo(150), WHITE, appear(t, tc, 0.3), sw=5)
    if t > te: fact(im, 'エネルギー：広島の原爆の 10億倍以上', appear(t, te), W / 2, 820, 58, PALE, FIRE, anchor='c')
    if t > tv: fact(im, '隕石も 地面の岩も 一瞬で蒸発', appear(t, tv), W / 2, 960, 50, PALE, FIRE, anchor='c')
    return finish(im, gt, caption=cap('PIA18033.jpg'), src='エネルギーは推定（目安）')
def s_t10(t, Tt, gt, pre):
    tm = at('t10', '東京都', pre)
    if t < tm:
        im = base('PIA03379.jpg', t, tm, 0.95, z0=1.0, z1=1.12, cx0=0.4, cy0=0.4, cx1=0.35, cy1=0.35, blue=0.0)
        # クレーターの位置（目安）：北の海岸の、チクシュルーブ付近を中心に直径約180km
        src = R.photo('PIA03379.jpg', W, H, 0.95, 0.0); sc = src.width / 1920
        u = t / max(tm, 1); uu = ease(u) * 0.5 + u * 0.5; z = 1.0 + 0.12 * uu; cx = 0.4 - 0.05 * uu; cy = 0.4 - 0.05 * uu
        bw = min(src.width, src.height * W / H) / z; bh = bw * H / W
        x0 = min(max(0, src.width * cx - bw / 2), src.width - bw); y0 = min(max(0, src.height * cy - bh / 2), src.height - bh)
        def P(x, y): return ((x * sc - x0) * W / bw, (y * sc - y0) * H / bh)
        c = P(530, 330); r = 360 * sc * W / bw; k = ease((t - 1.0) / 1.5); d = ImageDraw.Draw(im, 'RGBA')
        if k > 0:
            for i in range(0, int(180 * k), 6): a0 = math.radians(i); a1 = math.radians(i + 3.5); d.line((c[0] + r * math.cos(a0), c[1] + r * math.sin(a0), c[0] + r * math.cos(a1), c[1] + r * math.sin(a1)), fill=RED + (255,), width=7)
            alpha_text(im, (c[0], c[1] + r + 60), '直径 約180km', Fo(64), WHITE, k, sw=4)
        clock(im, '10分', 1, appear(t, 0.05))
        fact(im, '深い穴 → まわりがもり上がり クレーターに', appear(t, at('t10', '地面には', pre)), 640, 980, 46, PALE, RED)
        return finish(im, gt, caption=cap('PIA03379.jpg') + '（いまは地下にうまっている。円は目安）', src=None)
    im = R.darkbg(W, H, (20, 24, 36)).copy(); clock(im, '10分', 1); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 250), 'クレーターの広さ', Fo(72), WHITE, appear(t, tm), sw=2)
    cx, cy, r = 600, 640, 300; k = appear(t, tm, 0.6); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (int(255 * k),), width=8, fill=(80, 30, 25, int(120 * k)))
    alpha_text(im, (cx, cy), '約2万5000km²', Fo(56), WHITE, k, sw=2)
    for i in range(11):   # 東京都（約2194km²）＝ 1マス
        kk = appear(t, tm + 0.6 + i * 0.25, 0.25); x = 1080 + (i % 4) * 190; y = 400 + (i // 4) * 170
        d.rounded_rectangle((x, y, x + 160, y + 140), 14, fill=(90, 160, 230, int(220 * kk)))
        alpha_text(im, (x + 80, y + 70), '東京都', Fb(34), WHITE, kk, sw=2)
    fact(im, '東京都が 約11個 入る広さ', appear(t, tm + 3.2), 1080, 960, 56, PALE, SEA)
    return finish(im, gt, src='円の面積で計算（東京都 約2194km²）。目安')
def tower(d, x, yb, hpx, a=1.0):
    A = int(255 * a); w = hpx * 0.28
    d.polygon([(x - w / 2, yb), (x - w * 0.06, yb - hpx * 0.92), (x + w * 0.06, yb - hpx * 0.92), (x + w / 2, yb)], fill=(230, 80, 50, A))
    for f in (0.35, 0.6): ww = w * (1 - f) * 0.62; d.rectangle((x - ww, yb - hpx * f - hpx * 0.025, x + ww, yb - hpx * f), fill=(245, 245, 245, A))
    d.line((x, yb - hpx * 0.92, x, yb - hpx), fill=(230, 230, 230, A), width=4)
def s_tsu(t, Tt, gt, pre):
    im = R.darkbg(W, H, (12, 26, 44)).copy(); clock(im, '10分', 1); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2 + 200, 230), '海では 津波が生まれていた', Fo(70), WHITE, appear(t, 0.1), sw=2)
    ppm = 0.42; yb = 1000; tw = at('tsu', '波の高さ', pre); tt = at('tsu', '東京タワー', pre)
    d.rectangle((0, yb, W, H), fill=(10, 40, 80, 255))
    if t > tt:
        k = appear(t, tt); tower(d, 300, yb, 333 * ppm, k); alpha_text(im, (300, yb - 333 * ppm - 40), '東京タワー 333m', Fo(40), WHITE, k, sw=2)
    u = ease((t - tw) / 1.6)
    if u > 0:
        hh = 1500 * ppm * u; pts = [(600, yb)]
        for i in range(0, 1201, 20):
            x = 600 + i; s = i / 1200; y = yb - hh * math.sin(math.pi * s) ** 1.5; pts.append((x, y + 6 * math.sin(gt * 3 + i / 60)))
        pts.append((1800, yb)); d.polygon(pts, fill=(40, 120, 200, 235)); d.line(pts[1:-1], fill=(220, 240, 255, 255), width=6)
        alpha_text(im, (1100, yb - hh - 60), f'約{1.5 * u:.1f}km', Fo(80), SEA, fade(u * 2), sw=3)
    if t > tt + 0.8: fact(im, '東京タワーの 約4.5倍', appear(t, tt + 0.8), 90, 560, 60, PALE, SEA)
    fact(im, 'ぶつかった場所から 約220kmの地点', appear(t, at('tsu', 'ぶつかった', pre)), 90, 400, 46, PALE, SEA)
    return finish(im, gt, src='出典：Range ほか（2022）AGU Advances（シミュレーション）')
def s_t1h(t, Tt, gt, pre):
    tg = at('t1h', '小さなガラス', pre); tr = at('t1h', '空は', pre)
    u = min(1, t / Tt); im = earth_zoom(0.2 + 0.1 * u, 0.85, 1.0, 1.4)
    rk = ease((t - tr) / 2.0)
    if rk > 0:
        im = Image.blend(im, Image.new('RGB', (W, H), (150, 40, 15)), 0.55 * rk)
    d = ImageDraw.Draw(im, 'RGBA'); rng = np.random.default_rng(5); n = int(40 + 80 * min(1, t / 4))
    for i in range(n):   # 降ってくる岩のつぶ（光る筋）
        x0 = rng.random() * W * 1.3; sp = 400 + rng.random() * 500; ph = rng.random() * 3
        p = ((gt * 0.8 + ph) % 3) / 3; x = x0 - p * sp * 0.9; y = -80 + p * (H + 160); L = 30 + rng.random() * 50
        d.line((x, y, x + L * 0.7, y - L), fill=(255, 190, 120, 200), width=3)
    clock(im, '1時間', 2, appear(t, 0.05))
    fact(im, '宇宙の近くまで飛んだ 岩のつぶが 世界中に降る', appear(t, at('t1h', '宇宙の', pre)), 90, 300, 52, PALE, FIRE)
    if t > tg: fact(im, '小さな ガラスの玉のような つぶ', appear(t, tg), 90, 460, 52, PALE, FIRE)
    if t > tr:
        alpha_text(im, (W / 2, 720), '空気が熱くなり 空は赤く光る', Fo(76), WHITE, appear(t, tr), sw=3)
        alpha_text(im, (W / 2, 860), '各地で 山火事', Fo(96), RED, appear(t, at('t1h', '各地で', pre)), sw=4)
    return finish(im, gt, caption=cap('PIA18033.jpg') + '（色は演出）', src='出典：Robertson ほか（2013）など（推定）')
def s_t24(t, Tt, gt, pre):
    tc = at('t24', '二〇一九年', pre); ts = at('t24', 'その中には', pre)
    im = R.darkbg(W, H, (26, 22, 20)).copy(); clock(im, '24時間', 3); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2 + 200, 230), 'クレーターが うまった', Fo(70), WHITE, appear(t, 0.1), sw=2)
    # 断面図：クレーターの底に、層がたまっていく
    x0, x1, yb = 260, 1660, 900; topy = 400
    d.polygon([(x0 - 100, topy), (x0, topy), (x0 + 200, yb), (x1 - 200, yb), (x1, topy), (x1 + 100, topy), (x1 + 100, H), (x0 - 100, H)], fill=(90, 70, 55, 255))
    u = ease((t - 0.8) / 4.0); fh = 260 * u; cols = [(170, 140, 100), (140, 115, 85), (190, 165, 120), (120, 100, 80), (160, 130, 95)]
    for i in range(5):
        y1 = yb - fh * i / 5; y2 = yb - fh * (i + 1) / 5
        if y2 >= y1: continue
        def xl(y): return x0 + 200 * (y - topy) / (yb - topy)
        def xr(y): return x1 - 200 * (y - topy) / (yb - topy)
        d.polygon([(xl(y1), y1), (xr(y1), y1), (xr(y2), y2), (xl(y2), y2)], fill=cols[i] + (255,))
        if t > ts and i == 3:
            rng = np.random.default_rng(i)
            for _ in range(60): xx = xl(y2) + rng.random() * (xr(y2) - xl(y2)); yy = y2 + rng.random() * (y1 - y2); d.ellipse((xx - 5, yy - 3, xx + 5, yy + 3), fill=(20, 20, 20, int(255 * appear(t, ts))))
    if u > 0.05:
        d.line((x1 - 150, yb, x1 - 150, yb - fh), fill=FIRE + (255,), width=6)
        alpha_text(im, (x1 - 180, yb - fh / 2), f'厚さ 約{int(130 * u)}m', Fo(56), FIRE, 1.0, anchor='rm', sw=3)
    if t > tc: fact(im, '2019年：クレーターを掘った調査で 「この1日の地層」が見つかった', appear(t, tc), 90, 330, 44, PALE, FIRE)
    if t > ts: fact(im, '中には 焼けた木の炭（山火事のあと）', appear(t, ts), 520, 990, 48, PALE, RED)
    return finish(im, gt, src='出典：Gulick ほか（2019）PNAS。断面図は説明のための絵')
def s_t48(t, Tt, gt, pre):
    im = kb('GSFC_20171208_Archive_e002131.jpg', W, H, t / Tt, z0=1.0, z1=1.05, bright=0.9, blue=0.0, over=1.0).copy()
    # 地球の写真（Blue Marble 2007 West）上のユカタン付近から、波の輪が広がる（目安）
    cx, cy = 818, 470; d = ImageDraw.Draw(im, 'RGBA')
    for i in range(5):
        r = ((t * 120 + i * 80) % 420); a = int(220 * (1 - r / 420)); d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), outline=(140, 210, 255, a), width=6)
    clock(im, '48時間', 4)
    fact(im, '津波が 世界中の ほとんどの海岸へ', appear(t, 0.5), W / 2, 900, 60, PALE, SEA, anchor='c')
    return finish(im, gt, caption=cap('GSFC_20171208_Archive_e002131.jpg') + '（輪は目安）', src='出典：Range ほか（2022）AGU Advances')
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'でも', pre); im = earth_zoom(0.0, 0.3 if t < tb else 0.18, 1.0, 1.0)
    alpha_text(im, (W / 2, 420), 'ここまでが 最初の2日間', Fo(84), WHITE, appear(t, 0.05), sw=3)
    if t > tb: alpha_text(im, (W / 2, 620), '本当にこわいのは ここから', Fo(110), RED, appear(t, tb), sw=4)
    return finish(im, gt, caption=cap('PIA18033.jpg'))
def s_dark(t, Tt, gt, pre):
    tc = at('dark', '二〇二三年', pre); t620 = at('dark', '六百二十日', pre); tk = at('dark', '気温も', pre)
    u = ease(min(1, t / (t620 + 1.0))); im = earth_zoom(0.0, 0.95, 1.0, 1.1); im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.79 * u)
    im = Image.blend(im, Image.new('RGB', (W, H), (60, 55, 50)), 0.5 * u); fog(im, gt, 0.25 * u, col=(110, 100, 90))
    days = int(620 * ease((t - tc) / max(0.5, t620 - tc + 0.8))) if t > tc else 0
    clock(im, f'{days}日' if t > tc else '2日〜', 5 if t > tc else 4, 1.0)
    fact(im, '細かいちりと すすが 地球をつつむ', appear(t, 0.3), 90, 300, 54, PALE, GREY)
    if t > tc:
        alpha_text(im, (W / 2, 560), '光合成できないほどの暗さ', Fo(70), WHITE, appear(t, tc), sw=3)
        alpha_text(im, (W / 2, 720), f'約{days}日', Fo(150), RED, appear(t, tc), sw=4)
    if t > t620 + 0.5: alpha_text(im, (W / 2, 860), '＝ 2年近く', Fo(70), WHITE, appear(t, t620 + 0.5), sw=3)
    if t > tk: fact(im, '気温も 大きく下がった', appear(t, tk), W / 2, 980, 48, PALE, ICE, anchor='c')
    return finish(im, gt, caption=cap('PIA18033.jpg') + '（暗さは演出）', src='出典：Senel ほか（2023）Nature Geoscience（シミュレーション）')
def s_ext(t, Tt, gt, pre):
    tq = at('ext', 'こうして', pre); tb = at('ext', '大きな恐竜', pre)
    bg = 'trex.jpg'
    im = base(bg, t, Tt, 0.32, blur=3, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    if t < tq:
        items = [('植物', GRN, at('ext', '植物が', pre)), ('植物を食べる動物', (240, 200, 120), at('ext', '植物を食べる', pre)), ('その動物を食べる動物', RED, at('ext', 'その動物', pre))]
        for i, (s, col, t0) in enumerate(items):
            k = appear(t, t0); x = 140 + i * 590; y = 420
            box(im, x, y, 520, 180, k, col); alpha_text(im, (x + 260, y + 90), s, Fo(48 if i else 64), WHITE, k, sw=0)
            if i: alpha_text(im, (x - 36, y + 90), '→', Fo(70), WHITE, k, sw=2)
            kx = appear(t, t0 + 1.2)
            if kx > 0: d.line((x + 40, y + 20, x + 480, y + 160), fill=RED + (int(255 * kx),), width=12); d.line((x + 480, y + 20, x + 40, y + 160), fill=RED + (int(255 * kx),), width=12)
        alpha_text(im, (W / 2, 250), '食べ物のつながりが 切れる', Fo(72), WHITE, appear(t, 0.2), sw=3)
        return finish(im, gt, caption=cap(bg))
    alpha_text(im, (W / 2, 220), '生き物の種類の', Fo(72), WHITE, appear(t, tq), sw=3)
    alpha_text(im, (W / 2, 370), '約4分の3が いなくなった', Fo(96), RED, appear(t, tq + 0.4), sw=4)
    for i in range(4):
        k = appear(t, tq + 0.8 + i * 0.3); x = 560 + i * 210; col = (60, 60, 66) if i < 3 else GRN
        d.rounded_rectangle((x, 500, x + 180, 680), 18, fill=col + (int(235 * k),), outline=(255, 255, 255, int(200 * k)), width=3)
    if t > tb: fact(im, '大きな恐竜は すべて姿を消した', appear(t, tb), W / 2, 860, 60, PALE, RED, anchor='c')
    return finish(im, gt, caption=cap(bg), src='ロンドン自然史博物館などによる（目安）')
def s_surv(t, Tt, gt, pre):
    tm = at('surv', 'そのひとつが', pre); tb = at('surv', 'そして、鳥', pre)
    bg = 'PIA18033.jpg'
    im = base(bg, t, Tt, 0.42, blur=2, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 200), '生きのこったのは', Fo(80), WHITE, appear(t, 0.1), sw=3)
    for i, (s, t0) in enumerate((('体が小さい', at('surv', '体が', pre)), ('なんでも食べる', at('surv', 'なんでも', pre)), ('穴や水にかくれる', at('surv', '地面の穴', pre)))):
        S.card(im, 160 + i * 540, 330, 500, 130, i + 1, s, appear(t, t0), col=GRN)
    if t > tm: fact(im, '小さな ほ乳類 ＝ わたしたち人間の 遠い祖先', appear(t, tm), W / 2, 680, 58, PALE, GRN, anchor='c')
    if t > tb: fact(im, '鳥は 恐竜の子孫', appear(t, tb), W / 2, 860, 64, PALE, SEA, anchor='c')
    return finish(im, gt, caption=cap(bg))
def s_sum(t, Tt, gt, pre):
    tw = at('sum', 'わたしたちが', pre)
    im = earth_zoom(0.0, 0.35 if t < tw else 0.75, 1.0, 1.05)
    alpha_text(im, (W / 2, 180), 'まとめ', Fo(70), GREY, appear(t, 0.05), sw=2)
    alpha_text(im, (W / 2, 340), '恐竜をほろぼしたのは 衝突の火よりも', Fo(70), WHITE, appear(t, at('sum', '恐竜を', pre)), sw=3)
    alpha_text(im, (W / 2, 490), '約620日 太陽をかくした「ちり」', Fo(96), RED, appear(t, at('sum', 'そのあと', pre)), sw=4)
    if t > tw: fact(im, '暗い日々を 小さな祖先が 生きのびた', appear(t, tw), W / 2, 820, 60, PALE, GRN, anchor='c')
    return finish(im, gt, caption=cap('PIA18033.jpg'))
def s_outro(t, Tt, gt, pre):
    im = earth_zoom(0.3, 0.35, 1.3, 1.3).filter(ImageFilter.GaussianBlur(3))
    alpha_text(im, (W / 2, 300), 'あの日の地球にいたら', Fo(90), WHITE, appear(t, at('outro', 'もし', pre)), sw=3)
    alpha_text(im, (W / 2, 450), 'どこに かくれる？', Fo(110), FIRE, appear(t, at('outro', 'どこに', pre)), sw=4)
    for i, (s, k0) in enumerate((('地面の穴', '地面の穴'), ('水の中', '水の中'), ('空', 'それとも'))):
        k = appear(t, at('outro', k0, pre)); x = 300 + i * 480
        box(im, x, 600, 400, 150, k, FIRE); alpha_text(im, (x + 200, 675), s, Fo(64), WHITE, k, sw=0)
    alpha_text(im, (W / 2, 880), 'コメントで 教えてね', Fo(64), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, gt, caption=cap('PIA18033.jpg'))
def s_end(t, Tt, gt, pre):
    im = earth_zoom(0.0, 0.3, 1.25, 1.3).filter(ImageFilter.GaussianBlur(6)); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.6), ('title', s_title, 0.2, 0.6), ('size', s_size, 0.3, 0.8), ('place', s_place, 0.3, 0.6), ('t0', s_t0, 0.4, 0.7),
         ('t10', s_t10, 0.3, 0.8), ('tsu', s_tsu, 0.3, 0.8), ('t1h', s_t1h, 0.3, 0.8), ('t24', s_t24, 0.3, 0.8), ('t48', s_t48, 0.3, 0.6),
         ('rh', s_rh, 0.3, 0.7), ('dark', s_dark, 0.4, 1.0), ('ext', s_ext, 0.3, 0.8), ('surv', s_surv, 0.3, 0.8), ('sum', s_sum, 0.3, 1.0), ('outro', s_outro, 0.3, 1.0)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k, fn, pre, post in ORDER:
        Tt = pre + D[k] + post; out.append((k, fn, pre, off, Tt)); off += Tt
    out.append(('end', s_end, 0.5, off, ENDT)); off += ENDT
    return out, off
if __name__ == '__main__':
    P, total = plan()
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        only = sys.argv[3] if len(sys.argv) > 3 else None
        for k, fn, pre, off, Tt in P:
            if only and k != only: continue
            for j, u in enumerate((0.15, 0.4, 0.65, 0.92)):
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
