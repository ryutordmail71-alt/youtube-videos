"""カマキリを水に飛びこませる寄生虫：本編の場面（python3 hscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
R.PH = '/home/claude/hrg/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/hrg'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した紹介です（図は研究結果をわかりやすくした目安）'
WHITE = (255, 255, 255); MAN = (140, 230, 120); WORM = (205, 150, 95); WAT = (90, 180, 255); ROADC = (200, 200, 210); ORA = (255, 150, 70)
META = json.load(open(f'{G}/ph/meta.json'))
NAMES = json.load(open(f'{G}/names.json'))
def capn(n):
    m = META[n]; a = (m['artist'] or 'Wikimedia Commons').strip().split('\n')[-1][:28]
    return f"{a}（{m['lic'].replace('Public domain', 'パブリックドメイン')}）"
def cap(*ns): return '写真：' + '／'.join(f"{NAMES.get(n + '.jpg', '')} {capn(n + '.jpg')}" for n in ns)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.08); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=GOLD, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD, center=False):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = W / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def panel(im, name, u, x, y, w, h, a, col, bright=0.95, **kw):
    if a <= 0.01: return
    p = kb(name, w, h, u, bright=bright, blue=0.0, **kw); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=int(255 * a))
    im.paste(p, (int(x), int(y)), m); ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x - 3, y - 3, x + w + 2, y + h + 2), 20, outline=col + (int(255 * a),), width=5)
def roundhead(im, t, no, name, col=GOLD):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), no, Mi(64), col, a); alpha_text(im, (W / 2, 160), name, Mi(76), PALE, appear(t, 0.25))
# ---- カマキリの切り抜き ----
_CUT = {}
def mcut(h, flip=False, dark=1.0, tint=None):
    k = (int(h), flip, round(dark, 2), tint)
    if k not in _CUT:
        c = Image.open(f'{G}/ph/cut_mantis.png').convert('RGBA')
        if flip: c = c.transpose(Image.FLIP_LEFT_RIGHT)
        s = h / c.height; c = c.resize((max(1, int(c.width * s)), max(1, int(h))), Image.LANCZOS)
        if dark != 1.0 or tint:
            rgb = ImageEnhance.Brightness(c.convert('RGB')).enhance(dark)
            if tint: rgb = Image.blend(rgb, Image.new('RGB', rgb.size, tint), 0.55)
            rgb = rgb.convert('RGBA'); rgb.putalpha(c.getchannel('A')); c = rgb
        _CUT[k] = c
    return _CUT[k]
def mput(im, cx, cy, h, a=1.0, flip=False, dark=1.0, tint=None, rot=0):
    if a <= 0.01: return
    c = mcut(h, flip, dark, tint)
    if rot: c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    m = c.getchannel('A')
    if a < 0.99: m = m.point(lambda v: int(v * a))
    im.paste(c.convert('RGB'), (int(cx - c.width / 2), int(cy - c.height / 2)), m)
# ---- ハリガネムシ（線の絵）----
def worm(im, pts_fn, a, width=10, col=WORM, n=120):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); P = [pts_fn(i / (n - 1)) for i in range(n)]
    d.line(P, fill=(30, 20, 10, int(200 * a)), width=width + 6, joint='curve'); d.line(P, fill=col + (int(255 * a),), width=width, joint='curve')
def wave_worm(x0, y0, L, amp, ph, k=3.0):
    return lambda u: (x0 + L * u, y0 + amp * math.sin(2 * math.pi * k * u + ph))
# ---- 光の向き（偏光の図）----
def ray(d, x0, y0, x1, y1, a, col, ang=None, nb=5, seed=0):
    """光の進む線と、ゆれる向きの短い棒（ang=None ならばらばら、数値ならそろう）"""
    d.line((x0, y0, x1, y1), fill=col + (int(200 * a),), width=4)
    rg = np.random.default_rng(seed)
    for i in range(1, nb + 1):
        u = i / (nb + 1); x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
        g = rg.uniform(0, math.pi) if ang is None else ang; L = 30
        d.line((x - L * math.cos(g), y - L * math.sin(g), x + L * math.cos(g), y + L * math.sin(g)), fill=col + (int(255 * a),), width=7)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('glare2.jpg', 1, 2, 0.5, z0=1.15, z1=1.15); alpha_text(im, (W / 2, 540), '16匹中 14匹が 暗いプールへ', Mi(100), WAT, 1.0, sw=4); return finish(im, gt)
    t1 = at('hook', '泳げない', pre); t2 = at('hook', 'あやつって', pre); t3 = at('hook', 'いったい', pre); t4 = at('hook', '答えは', pre)
    im = base('mant1.jpg', t, Tt, 0.9, z0=1.05, z1=1.25)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 230), fill=(0, 0, 0, 150))
    alpha_text(im, (W / 2, 115), 'カマキリが 自分から 水に飛びこむ', Mi(96), PALE, 1.0)
    if t1 < t < t3: fact(im, '泳げないのに', appear(t, t1), 120, 420, 70, WHITE, WAT)
    if t > t2:
        a = appear(t, t2); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(120 * a)))
        worm(im, wave_worm(560, 640, 800, 40, gt * 3), a, 14); fact(im, 'ハリガネムシ（寄生虫）', a, 0, 800, 66, WORM, WORM, center=True)
    if t > t3: alpha_text(im, (W / 2, 420), '何を見せている？', Mi(110), WHITE, appear(t, t3), sw=4)
    if t > t4:
        a = appear(t, t4); d.rectangle((0, 260, W, 1000), fill=(0, 0, 0, int(200 * a)))
        alpha_text(im, (W / 2, 560), '答えは 水に映る光', Mi(120), WAT, a, sw=4)
        for i in range(7):
            x = 300 + i * 220; y = 760 + 30 * math.sin(i * 1.7); g = 0.5 + 0.5 * math.sin(gt * 4 + i)
            R.glow(im, x, y, 40 + 20 * g, (200, 230, 255), int(120 * a * g))
    return finish(im, gt, caption=cap('mant1'))
def s_title(t, Tt, gt, pre):
    tc = at('title', '卵から', pre); tw = at('title', '水の中で', pre); ty = at('title', 'その虫', pre); te = at('title', 'カマキリに食べ', pre); tg = at('title', 'カマキリの体の中', pre)
    tb = at('title', 'でも', pre); tr = at('title', 'だから', pre); tk = at('title', '今日は', pre); tq = at('title', '最後に', pre)
    if t < tk:
        im = base('forest3.jpg', t, tk, 0.35, blur=2, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 100), 'ハリガネムシの一生', Mi(84), WORM, appear(t, 0.1))
        worm(im, wave_worm(560, 220, 800, 18, gt * 3, 4), appear(t, 0.3), 10)
        d.rectangle((0, 640, W, 940), fill=(20, 60, 110, 150)); alpha_text(im, (90, 670), '水の中', Fb(34), WAT, 1.0, anchor='lm', sw=2)
        alpha_text(im, (90, 320), '陸', Fb(34), MAN, 1.0, anchor='lm', sw=2)
        nodes = [(330, 790, '① 卵 → 子ども', tc), (800, 790, '② 水の虫の 幼虫に入る', tw), (1050, 430, '③ 大人の虫 → カマキリが食べる', te), (1660, 430, '④ カマキリの中で 育つ', tg)]
        for i, (x, y, s, ts) in enumerate(nodes):
            a = appear(t, ts)
            if a <= 0: continue
            f = Fo(40); w = f.getbbox(s)[2] + 50; box(im, x - w / 2, y - 45, w, 90, a, WORM if i != 2 else MAN); alpha_text(im, (x, y), s, f, PALE, a, sw=0)
        if t > ty: d.line((900, 740, 1020, 480), fill=(255, 255, 255, int(220 * appear(t, ty))), width=6)
        if t > te: mput(im, 1330, 300, 120, appear(t, te), dark=0.95)
        if t > tb:
            a = appear(t, tb); fact(im, '卵を産めるのは 水の中だけ', a, 0, 980 if t < tr else 980, 52, WHITE, WAT, center=True)
        if t > tr:
            a = appear(t, tr); u = ease((t - tr) / 1.5)
            d.line((1660, 480, 1660, 480 + 250 * u), fill=RED + (int(255 * a),), width=10)
            d.polygon([(1635, 480 + 250 * u - 10), (1685, 480 + 250 * u - 10), (1660, 480 + 250 * u + 25)], fill=RED + (int(255 * a),))
            alpha_text(im, (1600, 820), '⑤ 水へ 連れていく', Mi(56), (255, 120, 110), a, sw=3)
        return finish(im, gt, caption=cap('forest3'), src='一生のようす：Sawada ほか（2024）PNAS Nexus／京都大学の発表をもとにした図（目安）')
    im = base('mant3.jpg', t, Tt, 0.3, blur=4, z0=1.05, z1=1.15)
    alpha_text(im, (W / 2, 120), '日本の研究チームの実験で 3つのなぞ', Mi(70), GOLD, appear(t, tk))
    items = [('何を目印に 水へ向かう？', WAT), ('どうやって 行動を変える？', WORM), ('森と川に 何が起きる？', MAN)]
    for i, (s, col) in enumerate(items):
        S.card(im, 300, 240 + i * 170, 1320, 135, i + 1, s, appear(t, tk + 1.0 + 0.7 * i, 0.4), col=col)
    if t > tq: alpha_text(im, (W / 2, 830), '最後に 予想クイズも', Mi(64), PALE, appear(t, tq))
    return finish(im, gt, caption=cap('mant3'))
def s_q1(t, Tt, gt, pre):
    t1 = at('q1', '答えは', pre); t2 = at('q1', 'ふつうの光', pre); t3 = at('q1', 'ところが', pre); t4 = at('q1', 'これを', pre); t5 = at('q1', '二〇二一年', pre)
    t6 = at('q1', '十分後', pre); t7 = at('q1', 'ハリガネムシに寄生', pre)
    if t < t5:
        im = base('pond1.jpg', t, t5, 0.3, blur=3, z0=1.05, z1=1.15); roundhead(im, t, 'なぞ 1', '何を目印に 水へ向かう？', WAT); d = ImageDraw.Draw(im, 'RGBA')
        if t > t1: fact(im, '水面で 反射した光', appear(t, t1), 0, 320, 60, WHITE, WAT, center=True)
        WY = 860; d.rectangle((0, WY, W, H), fill=(20, 60, 120, int(200 * appear(t, t2)))) if t > t2 else None
        if t > t2:
            a = appear(t, t2); R.glow(im, 260, 450, 90, (255, 230, 150), int(180 * a)); d.ellipse((220, 410, 300, 490), fill=(255, 235, 160, int(255 * a)))
            ray(d, 300, 490, 860, WY, a, (255, 235, 160), None, 5, seed=int(gt * 3))
            alpha_text(im, (520, 560), 'ふつうの光：いろいろな向きに ゆれる', Fb(34), (255, 235, 160), a, anchor='lm', sw=2)
        if t > t3:
            a = appear(t, t3); u = ease((t - t3) / 1.2); ray(d, 860, WY, 860 + 600 * u, WY - 380 * u, a, WAT, 0.0, 5)
            alpha_text(im, (1240, 640), '反射した光：横向きにそろう', Fb(36), WAT, a, anchor='lm', sw=2)
        if t > t4: fact(im, 'これが「偏光（へんこう）」', appear(t, t4), 1050, 960, 54, WHITE, WAT)
        return finish(im, gt, caption=cap('pond1'), src='偏光のしくみは単純化した図')
    im = R.darkbg(W, H, (10, 16, 30)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), '2021年 神戸大学などの実験', Mi(70), GOLD, appear(t, t5))
    a = appear(t, t5 + 1.0); X0, X1, Y0, Y1 = 260, 1660, 330, 610
    if a > 0:
        d.rounded_rectangle((X0, Y0, X1, Y1), 120, outline=(220, 225, 235, int(230 * a)), width=6)
        for i in range(8): d.line((X0 + 60 + i * 40, Y0 + 40, X0 + 60 + i * 40, Y1 - 40), fill=WAT + (0,), width=1)
        for i in range(5): d.line((X0 + 60, Y0 + 50 + i * 45, X0 + 420, Y0 + 50 + i * 45), fill=WAT + (int(200 * a),), width=6)
        alpha_text(im, (X0 + 240, Y1 + 50), '偏光（横にそろった光）', Fb(36), WAT, a, sw=2)
        for i in range(10):
            g = 1.1 * i + 0.7; cx = X1 - 240 + 90 * math.cos(g) * 0.3; cy = (Y0 + Y1) / 2
            d.line((cx - 120 * math.cos(g), cy - 120 * math.sin(g), cx + 120 * math.cos(g), cy + 120 * math.sin(g)), fill=(255, 235, 160, int(160 * a)), width=5)
        alpha_text(im, (X1 - 240, Y1 + 50), 'ふつうの光', Fb(36), (255, 235, 160), a, sw=2)
        mx = (X0 + X1) / 2
        if t > t6:
            u = ease((t - t6 - 0.5) / 2.0); mx = mx - 430 * u
            ang = (t - t6) * 60; cr = 60; ccx, ccy = 1760, 200; d.ellipse((ccx - cr, ccy - cr, ccx + cr, ccy + cr), outline=(255, 255, 255, 230), width=5)
            d.line((ccx, ccy, ccx + cr * 0.8 * math.sin(math.radians(min(ang, 360))), ccy - cr * 0.8 * math.cos(math.radians(min(ang, 360)))), fill=(255, 255, 255, 230), width=5)
            alpha_text(im, (ccx, ccy + 95), '10分後', Fb(36), PALE, 1.0, sw=2)
        mput(im, mx, (Y0 + Y1) / 2, 200, a, flip=True)
    if t > t7:
        b = appear(t, t7); box(im, 260, 720, 1400, 220, b, MAN)
        alpha_text(im, (300, 785), '寄生されたカマキリ', Mi(52), MAN, b, anchor='lm', sw=0); alpha_text(im, (300, 875), 'ふつうのカマキリより 偏光の側を選ぶ割合が 高い', Mi(48), WHITE, appear(t, t7 + 1.0), anchor='lm', sw=0)
    return finish(im, gt, src='Obayashi ほか（2021）Current Biology／神戸大学の発表。図は実験のようすを単純化したもの')
def pool(d, x, y, w, h, kind, a):
    if kind == 'A':
        d.rounded_rectangle((x, y, x + w, y + h), 30, fill=(10, 25, 50, int(255 * a)), outline=(160, 200, 255, int(255 * a)), width=6)
        for i in range(6): d.line((x + 40, y + 30 + i * (h - 60) / 5, x + w - 40, y + 30 + i * (h - 60) / 5), fill=WAT + (int(220 * a),), width=6)
    else:
        d.rounded_rectangle((x, y, x + w, y + h), 30, fill=(150, 200, 235, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=6)
        rg = np.random.default_rng(3)
        for i in range(10):
            g = rg.uniform(0, math.pi); cx = x + rg.uniform(80, w - 80); cy = y + rg.uniform(40, h - 40)
            d.line((cx - 40 * math.cos(g), cy - 40 * math.sin(g), cx + 40 * math.cos(g), cy + 40 * math.sin(g)), fill=(255, 255, 255, int(200 * a)), width=5)
def s_q1b(t, Tt, gt, pre):
    t1 = at('q1b', 'エーは', pre); t2 = at('q1b', 'ビーは', pre); tq = at('q1b', '予想', pre); ta = at('q1b', '答えは', pre); t3 = at('q1b', 'カマキリが追いかけて', pre)
    im = base('glare2.jpg', t, Tt, 0.22, blur=5, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), '外で実験：プールを 2つ', Mi(70), GOLD, appear(t, 0.1))
    pool(d, 160, 330, 700, 380, 'A', appear(t, t1)); pool(d, 1060, 330, 700, 380, 'B', appear(t, t2))
    if t > t1: alpha_text(im, (510, 230), 'A：暗い・偏光が強い', Mi(52), WAT, appear(t, t1), sw=3)
    if t > t2: alpha_text(im, (1410, 230), 'B：明るい・偏光が弱い', Mi(52), (255, 235, 160), appear(t, t2), sw=3)
    if tq < t < ta + 0.3:
        alpha_text(im, (W / 2, 830), 'カマキリが飛びこむのは どっち？', Mi(76), WHITE, appear(t, tq), sw=4)
    if t > ta:
        n = int(min(16, (t - ta) / 0.18)); cA = 0; cB = 0
        for i in range(n):
            toA = i not in (5, 11)
            if toA: x = 240 + (cA % 6) * 108; y = 410 + (cA // 6) * 105; cA += 1
            else: x = 1300 + cB * 200; y = 520; cB += 1
            mput(im, x, y, 52, 1.0, flip=bool(i % 2), dark=0.9)
        alpha_text(im, (510, 790), f'{cA}匹', Mi(100), WAT, 1.0, sw=4); alpha_text(im, (1410, 790), f'{cB}匹', Mi(100), (255, 235, 160), 1.0, sw=4)
        if n >= 16: fact(im, '16匹のうち 14匹が 暗いほうの A', appear(t, ta + 3.2), 0, 930, 56, WHITE, WAT, center=True)
    if t > t3:
        a = appear(t, t3); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(200 * a)))
        alpha_text(im, (W / 2, 440), '追いかけていたのは 明るさではなく', Mi(70), PALE, a); alpha_text(im, (W / 2, 620), '横にそろった光', Mi(130), WAT, appear(t, t3 + 1.5), sw=4)
    return finish(im, gt, caption=cap('glare2'), src='Obayashi ほか（2021）Current Biology／神戸大学の発表（寄生されたカマキリ）')
def s_rh(t, Tt, gt, pre):
    im = base('road0.jpg', t, Tt, 0.12 + 0.25 * appear(t, 1.0, 1.5), blur=3, z0=1.15, z1=1.3)
    alpha_text(im, (W / 2, 420), 'でも この光のトリックには', Mi(80), PALE, appear(t, 0.05)); alpha_text(im, (W / 2, 620), '思わぬ 落とし穴', Mi(130), RED, appear(t, at('rh', '思わぬ', 0.3)), sw=4)
    return finish(im, gt, caption=cap('road0'))
def s_road(t, Tt, gt, pre):
    t1 = at('road', '黒いアスファルト', pre); t2 = at('road', '偏光の強さ', pre); t3 = at('road', 'アスファルトは', pre); t4 = at('road', 'カマキリには', pre)
    t5 = at('road', '台湾と日本', pre); t6 = at('road', 'ところが', pre); t7 = at('road', '大阪', pre)
    if t < t5:
        im = base('road0.jpg', t, t5, 0.35, blur=2, z0=1.05, z1=1.2); roundhead(im, t, '2024年の研究', '道路も 偏光をつくる', RED); d = ImageDraw.Draw(im, 'RGBA')
        x0 = 700; L = 1000; mx = 45.0
        rows = [('池・川の水', 38.1, WAT, t2 + 0.3, '約38%'), ('アスファルトの道路', 30.2, ROADC, t3, '約30%'), ('セメントの道路（実験の場所）', 18.6, GREY, t3 + 1.5, '約3〜19%')]
        for i, (lab, v, col, ts, txt) in enumerate(rows):
            u = ease((t - ts) / 0.9)
            if u <= 0: continue
            y = 380 + i * 140; alpha_text(im, (x0 - 20, y), lab, Fb(38), col, fade(u * 3), anchor='rm', sw=2)
            d.rounded_rectangle((x0, y - 32, x0 + L * v / mx * u, y + 32), 12, fill=col + (240,))
            alpha_text(im, (x0 + L * v / mx * u + 20, y), txt, Mi(52), WHITE, fade(u * 2 - 0.5), anchor='lm')
        if t > t2: alpha_text(im, (x0 + 400, 290), '偏光の強さ（平均）', Fb(34), PALE, appear(t, t2), sw=2)
        if t > t4: fact(im, 'カマキリには 道路が「水」に見えている？', appear(t, t4), 0, 900, 56, WHITE, RED, center=True)
        return finish(im, gt, caption=cap('road0'), src='Sawada ほか（2024）PNAS Nexus。偏光の強さは調べた場所の平均')
    im = base('mant0.jpg', t - t5, Tt - t5, 0.17, blur=4, z0=1.05, z1=1.2); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), '寄生されていたカマキリの割合（台湾と日本）', Mi(62), PALE, appear(t, t5))
    for r, (lab, k, col, ts, txt) in enumerate((('木の上', 2, MAN, t5 + 1.0, '20%未満'), ('アスファルトの道路', 8, RED, t6, '80%以上'))):
        a = appear(t, ts)
        if a <= 0: continue
        y = 330 + r * 290; alpha_text(im, (110, y - 110), lab, Mi(54), col, a, anchor='lm', sw=3)
        for i in range(10):
            b = appear(t, ts + 0.1 * i, 0.3); x = 170 + i * 128
            mput(im, x, y + 20, 74, b, dark=0.95 if i < k else 0.45, tint=(255, 90, 80) if i < k else None)
        alpha_text(im, (1440, y + 10), txt, Mi(80), col, a, anchor='lm', sw=3)
    if t > t6 + 1.5: alpha_text(im, (W / 2, 920), '赤＝寄生されていた（10匹で表した目安）', Fb(32), PALE, appear(t, t6 + 1.5), sw=2)
    if t > t7:
        a = appear(t, t7); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(200 * a)))
        alpha_text(im, (W / 2, 330), '大阪：およそ500mの道路で', Mi(80), PALE, a)
        alpha_text(im, (W / 2, 560), 'ハリガネムシ 100匹以上', Mi(130), WORM, appear(t, t7 + 1.2), sw=4)
        alpha_text(im, (W / 2, 760), '（2021年・2022年に見つかった数）', Fb(40), GREY, appear(t, t7 + 1.8), sw=2)
    return finish(im, gt, caption=cap('mant0'), src='Sawada ほか（2024）PNAS Nexus')
def s_q2(t, Tt, gt, pre):
    t1 = at('q2', '二〇二三年', pre); t2 = at('q2', 'すると', pre); t3 = at('q2', 'しかも', pre); t4 = at('q2', 'カマキリの遺伝子を使って', pre); t5 = at('q2', 'ただし', pre)
    im = base('mant4.jpg', t, Tt, 0.22, blur=5, z0=1.05, z1=1.2); roundhead(im, t, 'なぞ 2', 'どうやって 行動を変える？', WORM); d = ImageDraw.Draw(im, 'RGBA')
    if t > t1:
        a = appear(t, t1); alpha_text(im, (W / 2, 300), '2023年 京都大学などのチーム：ハリガネムシの遺伝子を調べた', Fb(40), GOLD, a, sw=2)
        X0, Y0, N = 160, 380, 60; rg = np.random.default_rng(5); hl = rg.random(N) < 0.3
        for i in range(N):
            b = appear(t, t1 + 0.6 + i * 0.02, 0.3)
            c = (255, 110, 100) if (t > t2 and hl[i]) else WORM
            d.rounded_rectangle((X0 + i * 26.6, Y0, X0 + i * 26.6 + 22, Y0 + 90), 5, fill=c + (int(240 * b),))
        alpha_text(im, (X0, Y0 + 130), 'ハリガネムシの遺伝子（並びのイメージ）', Fb(32), PALE, a, anchor='lm', sw=2)
        if t > t2: fact(im, '赤：カマキリから もらったと考えられる遺伝子が 大量に', appear(t, t2), 0, 640, 46, WHITE, (255, 110, 100), center=True)
    if t > t3:
        a = appear(t, t3); d.rectangle((0, 560, W, 1000), fill=(0, 0, 0, int(220 * a)))
        alpha_text(im, (W / 2, 610), 'あやつっている時に 遺伝子の働きが大きく変わったのは？', Mi(48), PALE, a)
        box(im, 220, 690, 680, 190, a, MAN); alpha_text(im, (560, 740), 'カマキリ', Mi(56), MAN, a); alpha_text(im, (560, 830), 'はっきりした変化 なし', Mi(46), GREY, appear(t, t3 + 1.5))
        box(im, 1020, 690, 680, 190, a, WORM); alpha_text(im, (1360, 740), 'ハリガネムシ', Mi(56), WORM, a); alpha_text(im, (1360, 830), '大きく変わった', Mi(52), WHITE, appear(t, t3 + 2.5))
    if t4 < t < t5: alpha_text(im, (W / 2, 950), 'カマキリの遺伝子で カマキリをあやつる…？（仮説）', Mi(48), GOLD, appear(t, t4), sw=3)
    if t > t5: alpha_text(im, (W / 2, 950), 'ただし 仕組みは まだ研究のとちゅう', Mi(48), PALE, appear(t, t5), sw=3)
    return finish(im, gt, caption=cap('mant4'), src='Mishina ほか（2023）Current Biology／京都大学の発表。遺伝子の図はイメージ')
def s_q3(t, Tt, gt, pre):
    t1 = at('q3', '二〇一一年', pre); t2 = at('q3', 'カマドウマ', pre); t3 = at('q3', 'その結果', pre); t4 = at('q3', '六割', pre)
    im = base('iwana1.jpg', t, Tt, 0.35, blur=2, z0=1.05, z1=1.18); roundhead(im, t, 'なぞ 3', '森と川に 何が起きる？', MAN); d = ImageDraw.Draw(im, 'RGBA')
    if t > t1: alpha_text(im, (W / 2, 300), '2011年 京都大学などの研究', Fb(42), GOLD, appear(t, t1), sw=2)
    if t > t2 and t < t3 + 0.5:
        a = appear(t, t2); panel(im, 'kama2.jpg', (t - t2) / 6, 200, 380, 640, 430, a, WORM); alpha_text(im, (520, 860), 'カマドウマ', Mi(50), WORM, a)
        if True: panel(im, 'kiri2.jpg', (t - t2) / 6, 1080, 380, 640, 430, appear(t, t2 + 0.8), WORM); alpha_text(im, (1400, 860), 'キリギリスの仲間', Mi(50), WORM, appear(t, t2 + 0.8))
        alpha_text(im, (W / 2, 960), 'これらの虫も 川へ飛びこませる', Mi(52), WHITE, appear(t, t2 + 1.0), sw=3)
    if t > t3:
        a = appear(t, t3); d.rectangle((0, 260, W, H), fill=(0, 0, 0, int(170 * a)))
        cx, cy, r = 600, 640, 270; u = ease((t - t3 - 0.8) / 2.0)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 70, 90, int(230 * a)))
        if u > 0: d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 0.6 * u, fill=WORM + (int(250 * a),))
        alpha_text(im, (cx, cy), f'{int(round(60 * u))}%' if u < 1 else '約6割', Mi(110), WHITE, a, sw=4)
        alpha_text(im, (1300, 400), '川の魚 イワナが', Mi(60), PALE, a); alpha_text(im, (1300, 500), '1年に食べる量の', Mi(60), PALE, appear(t, t3 + 0.8))
        if t > t4:
            alpha_text(im, (1300, 640), '約6割が', Mi(96), WORM, appear(t, t4), sw=4)
            alpha_text(im, (1300, 790), 'ハリガネムシに', Mi(54), WHITE, appear(t, t4 + 0.8)); alpha_text(im, (1300, 880), '水へ入らされた虫', Mi(60), WHITE, appear(t, t4 + 1.2))
    return finish(im, gt, caption=cap('iwana1', 'kama2') if t < t3 + 0.5 else cap('iwana1'), src='Sato ほか（2011）Ecology／京都大学の発表。調べた川での結果')
def s_why(t, Tt, gt, pre):
    t1 = at('why', '光の見え方', pre); t2 = at('why', '森の虫', pre); t3 = at('why', '川へ', pre); t4 = at('why', '魚の', pre); t5 = at('why', '一ぴき', pre)
    im = base('forest3.jpg', t, Tt, 0.25, blur=4, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), '小さな寄生虫が つないでいたもの', Mi(76), PALE, appear(t, 0.05))
    steps = [(300, '光の見え方を 変える', WAT, t1, 'glare2.jpg'), (760, '森の虫', MAN, t2, 'kama2.jpg'), (1220, '川へ', WAT, t3, 'forest3.jpg'), (1640, '魚のごはん', WORM, t4, 'iwana1.jpg')]
    for i, (x, s, col, ts, ph) in enumerate(steps):
        a = appear(t, ts)
        if a <= 0: continue
        panel(im, ph, (t - ts) / 8, int(x - 170), 260, 340, 220, a, col)
        f = Mi(46); w = f.getbbox(s)[2] + 60; box(im, x - w / 2, 540, w, 120, a, col); alpha_text(im, (x, 600), s, f, PALE, a, sw=0)
        if i:
            px = steps[i - 1][0] + 175; alpha_text(im, ((px + x - 175) / 2, 370), '→', Mi(70), WHITE, a)
    if t > t5: fact(im, '1ぴきの虫が 森と川を つないでいた', appear(t, t5), 0, 820, 64, WHITE, GOLD, center=True)
    return finish(im, gt, caption=cap('kama2', 'iwana1') if t > t4 else cap('forest3'))
def s_outro(t, Tt, gt, pre):
    im = base('mant3.jpg', t, Tt, 0.35, blur=3, z0=1.05, z1=1.2)
    alpha_text(im, (W / 2, 130), 'ハリガネムシは 水面の「横にそろった光」を', Mi(64), PALE, appear(t, at('outro', 'ハリガネムシ', pre)))
    alpha_text(im, (W / 2, 230), '追いかけさせていた', Mi(76), WAT, appear(t, at('outro', '追いかけ', pre)))
    alpha_text(im, (W / 2, 400), 'あなたが いちばん驚いたのは？', Mi(80), GOLD, appear(t, at('outro', 'あなたが', pre)))
    for i, (k, s, col) in enumerate((('一、', '光でだます', WAT), ('二、', '道路を水とまちがえる', ROADC), ('三、', 'イワナのごはんの 6割', WORM))):
        S.card(im, 460, 480 + i * 150, 1000, 120, i + 1, s, appear(t, at('outro', k, pre), 0.4), col=col)
    alpha_text(im, (W / 2, 975), '番号で コメントしてね', Mi(56), ICE, appear(t, at('outro', '番号', pre)))
    return finish(im, gt, caption=cap('mant3'))
def s_end(t, Tt, gt, pre):
    im = base('strm4.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('q1', s_q1, 0.4, 0.8), ('q1b', s_q1b, 0.3, 1.2), ('rh', s_rh, 0.3, 0.6),
         ('road', s_road, 0.4, 1.0), ('q2', s_q2, 0.4, 0.8), ('q3', s_q3, 0.4, 1.2), ('why', s_why, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
