"""黄泉比良坂：本編の場面（python3 yscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/ymh/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import ddraw as S
import pcont as C
import jmap as J
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
G = '/home/claude/ymh'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE1 = '※言い伝え・うわさをもとにした紹介です（神話は古事記などの記述をもとにしています）'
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
# ---- 地図 ----
SITE = (133.153, 35.428); INOME = (132.73, 35.455); MATSUE = (133.063, 35.4645); IZUMO = (132.69, 35.36)
def pin(im, lo, la, view, a, name, col=RED2, dx=30, dy=0, anchor='lm', size=42, ring=True, gt=0):
    if a <= 0.01: return
    x, y = J.P(lo, la, W, H, *view); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col + (int(255 * a),), outline=WHITE + (int(255 * a),), width=3)
    if ring:
        u = (gt * 0.8) % 1.0; r = 20 + 46 * u; d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(220 * a * (1 - u)),), width=4)
    if name: alpha_text(im, (x + dx, y + dy), name, Fb(size), WHITE, a, anchor=anchor, sw=3)
VJ = (137.0, 37.2, 46); VS = (132.75, 35.15, 520)
def mapimg(view): return J.jmap(W, H, *view)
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
def peachdot(im, x, y, r, a):
    if a <= 0.01: return
    R.glow(im, x, y, int(r * 2.2), PEACH, int(120 * a)); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 150, 120, int(255 * a))); d.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.05, y - r * 0.15), fill=(255, 220, 200, int(200 * a)))
    d.line((x, y - r, x + r * 0.15, y - r * 1.4), fill=(90, 60, 30, int(255 * a)), width=5); d.ellipse((x + r * 0.1, y - r * 1.5, x + r * 0.9, y - r * 1.05), fill=(90, 170, 80, int(255 * a)))
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('hira', 10, 10, 0.55, z0=1.0, z1=1.0)
        alpha_text(im, (W / 2, 330), 'あの世の入り口を ふさぐ岩', Mi(96), WHITE, 1.0, sw=6); alpha_text(im, (W / 2, 520), '動かすには 千人', Mi(150), RED2, 1.0, sw=7)
        return finish(im, cap('hira'))
    t1 = at('hook', '動かすには', pre); t2 = at('hook', '千三百年', pre); t3 = at('hook', 'そして', pre); t4 = at('hook', '神話と', pre)
    if t < t2:
        im = base('hira', t, t2, 0.5, z0=1.0, z1=1.18, cx0=0.5, cx1=0.62, cy0=0.5, cy1=0.45); im = fog(im, gt, 0.2, (90, 110, 150))
        alpha_text(im, (W / 2, 160), 'あの世の入り口を ふさぐ岩', Mi(96), WHITE, appear(t, 0.3), sw=6)
        if t > t1:
            u = ease((t - t1 - 0.3) / max(0.5, t2 - t1 - 1.0)); n = int(1000 * u)
            d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((380, 290, 1540, 900), 20, fill=(0, 0, 0, int(150 * appear(t, t1))))
            people(im, n, 422, 345, cols=50, step=22.0, a=appear(t, t1), k=0.85)
            alpha_text(im, (W / 2, 965), f'動かすには {n:,}人の力', Mi(70), RED2 if n >= 1000 else WHITE, appear(t, t1), sw=4)
        return finish(im, cap('hira'), src='千人の力がいる岩＝言い伝え')
    if t < t3:
        im = dark((24, 18, 14)); a = appear(t, t2)
        alpha_text(im, (W / 2, 150), '約1300年前の本「古事記」', Mi(70), PALE, a, sw=3)
        scroll(im, appear(t, t2 + 0.5), ['その黄泉比良坂は いま', '出雲の国の 伊賦夜坂という'], cy=560, w=1300, size=72, head='古事記（712年）より　やさしい言葉にした意味')
        return finish(im, src='原文：「其の所謂る黄泉比良坂は、今、出雲国の伊賦夜坂と謂う」')
    if t < t4:
        u = ease((t - t3) / 2.5); view = (137.0 + (133.2 - 137.0) * u, 37.2 + (35.4 - 37.2) * u, 46 + (150 - 46) * u)
        view = (round(view[0], 2), round(view[1], 2), round(view[2]))
        im = mapimg(view); pin(im, *SITE, view, appear(t, t3 + 0.5), '島根県', gt=gt, dx=-40, anchor='rm', size=56)
        alpha_text(im, (W / 2, 140), 'その場所は いまも 島根県に', Mi(84), WHITE, appear(t, t3), sw=5)
        return finish(im, src='地図：dataofjapan/land（国土数値情報をもとに作成）')
    im = base('hira', t - t4, Tt - t4, 0.45, z0=1.15, z1=1.3, cx0=0.62, cx1=0.6, cy0=0.45, cy1=0.42); im = fog(im, gt, 0.24, (90, 110, 150))
    alpha_text(im, (W / 2, 420), '黄泉比良坂', Mi(190), WHITE, appear(t, t4), sw=7)
    alpha_text(im, (W / 2, 600), 'よもつひらさか', Mi(64), PALE, appear(t, t4 + 0.4), sw=3)
    alpha_text(im, (W / 2, 760), 'あの世と この世の さかいめ', Mi(70), RED2, appear(t, t4 + 1.0), sw=4)
    return finish(im, cap('hira'))
_HOOKLAST = {}
def s_sting(t, Tt, gt, pre):
    if 'bg' not in _HOOKLAST:
        k, fn, pr, off, T0 = next(p for p in PLAN if p[0] == 'hook'); _HOOKLAST['bg'] = fn(T0 - 0.02, T0, off + T0 - 0.02, pr).convert('RGB')
    return ST.sting(min(t, ST.DUR - 1e-3), _HOOKLAST['bg'], W, H)
def s_where(t, Tt, gt, pre):
    t1 = at('where', '七百十二年', pre); t2 = at('where', 'その黄泉', pre); t3 = at('where', '電車なら', pre); t4 = at('where', '松江駅', pre); t5 = at('where', '国道九号', pre)
    if t < t1:
        im = mapimg(VS); a = appear(t, 0.1)
        pin(im, *MATSUE, VS, a * 0.8, '松江市', col=GREY, ring=False, dx=0, dy=-50, anchor='mm', size=36)
        pin(im, *SITE, VS, a, '黄泉比良坂', gt=gt, dx=30, dy=40, size=50)
        alpha_text(im, (W / 2, 120), '島根県 松江市 東出雲町揖屋', Mi(80), WHITE, a, sw=5)
        alpha_text(im, (500, 900), '日本海', Mi(60), (120, 150, 200), a, sw=0)
        return finish(im, src='地図：dataofjapan/land。位置は目安')
    if t < t3:
        im = dark((24, 18, 14)); a = appear(t, t1); d = ImageDraw.Draw(im, 'RGBA')
        y = 330; x0, x1 = 260, 1660
        d.line((x0, y, x1, y), fill=GREY + (int(255 * a),), width=6)
        d.ellipse((x0 - 16, y - 16, x0 + 16, y + 16), fill=PEACH + (int(255 * a),)); alpha_text(im, (x0, y - 70), '712年 古事記', Mi(56), PEACH, a, sw=3)
        b = appear(t, t1 + 1.2); d.ellipse((x1 - 16, y - 16, x1 + 16, y + 16), fill=WHITE + (int(255 * b),)); alpha_text(im, (x1, y - 70), '2026年 いま', Mi(56), WHITE, b, sw=3)
        alpha_text(im, ((x0 + x1) / 2, y + 80), '約1300年', Mi(80), RED2, b, sw=4)
        alpha_text(im, (W / 2, 140), '日本でいちばん古い 歴史の本', Mi(64), PALE, a, sw=3)
        if t > t2: scroll(im, appear(t, t2), ['その黄泉比良坂は いま', '出雲の国の 伊賦夜坂という'], cy=740, w=1300, size=66)
        return finish(im, src='古事記：712年にまとめられた（いちばん古い歴史書とされる）')
    if t < t5:
        im = base('hgi', t - t3, t5 - t3, 0.55, z0=1.0, z1=1.12, blue=0.25)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 560, W, 900), fill=(0, 0, 0, 150)); a = appear(t, t3)
        xs = [300, 960, 1620]; names = ['松江駅', '揖屋駅', '黄泉比良坂']
        for i, (x, nm) in enumerate(zip(xs, names)):
            b = a if i else appear(t, t4)
            if i == 2: b = appear(t, t3 + 1.2)
            if i == 0: b = appear(t, t4)
            d.ellipse((x - 18, 700 - 18, x + 18, 700 + 18), fill=(RED2 if i == 2 else WHITE) + (int(255 * b),)); alpha_text(im, (x, 780), nm, Fb(46), WHITE, b, sw=2)
        c = appear(t, t3 + 1.2); d.line((xs[1] + 30, 700, xs[1] + 30 + (xs[2] - xs[1] - 60) * c, 700), fill=PEACH + (int(255 * c),), width=8)
        alpha_text(im, ((xs[1] + xs[2]) / 2, 640), '歩いて 約25分', Mi(52), PEACH, c, sw=3)
        e = appear(t, t4 + 0.3); d.line((xs[0] + 30, 700, xs[0] + 30 + (xs[1] - xs[0] - 60) * e, 700), fill=BLUE + (int(255 * e),), width=8)
        alpha_text(im, ((xs[0] + xs[1]) / 2, 640), '電車で 約10分', Mi(52), BLUE, e, sw=3)
        alpha_text(im, (W / 2, 150), 'JR山陰本線 揖屋駅から', Mi(76), WHITE, a, sw=5)
        return finish(im, cap('hgi'), src='時間は目安（松江市の観光マップ・鉄道ニュースの記事より）')
    im = base('hira', t - t5, Tt - t5, 0.6, z0=1.0, z1=1.1, cx0=0.4, cx1=0.5); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t5)
    d.rectangle((0, 0, W, 380), fill=(0, 0, 0, int(150 * a)))
    u = ease((t - t5 - 0.4) / 2.5); x0, y0, x1, y1 = 200, 330, 1720, 140
    d.line((x0, y0, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), fill=PEACH + (int(255 * a),), width=10)
    alpha_text(im, (x0, y0 + 30), '国道9号', Fb(44), WHITE, a, anchor='lm', sw=2)
    R.glow(im, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 40, (255, 200, 150), int(200 * a))
    alpha_text(im, (W / 2 + 60, 200), 'ゆるやかな坂を 約300m', Mi(66), PEACH, a, sw=3)
    if u > 0.98: alpha_text(im, (x1 - 20, y1 + 70), '森の中', Mi(60), WHITE, appear(t, t5 + 2.9), anchor='rm', sw=3)
    return finish(im, cap('hira'), src='距離は目安')
def s_leg1(t, Tt, gt, pre):
    t1 = at('leg1', '国を生んだ', pre); t2 = at('leg1', '火の神', pre); t3 = at('leg1', '夫の', pre); t4 = at('leg1', 'イザナミは言い', pre)
    t5 = at('leg1', '決して', pre); t6 = at('leg1', 'でも、', pre); t7 = at('leg1', 'そこにいた', pre)
    if t < t4:
        im = base('for1', t, t4, 0.32, z0=1.05, z1=1.25, cy0=0.4, cy1=0.55); im = fog(im, gt, 0.22, (80, 100, 140))
        title(im, '①', '見てはいけない', t)
        if t > t1: fact(im, 'イザナミ：国を生んだ神', appear(t, t1), 0, 520, 58, WHITE, SILVER, center=True)
        if t > t2: fact(im, '火の神を生んで 亡くなり 黄泉の国へ', appear(t, t2), 0, 690, 54, WHITE, GREY, center=True)
        if t > t3: fact(im, '夫のイザナギが 連れもどしに 暗い国へ', appear(t, t3), 0, 860, 54, WHITE, TEAL, center=True)
        return finish(im, cap('for1'), src='古事記の神話より')
    im = dark((6, 8, 14)); a = appear(t, t4)
    if t < t6:
        alpha_text(im, (W / 2, 300), '「帰れるか 黄泉の神様と 話してきます」', Mi(66), PALE, a, sw=0)
        if t > t5:
            b = appear(t, t5); box(im, 260, 460, 1400, 220, b, RED2)
            alpha_text(im, (W / 2, 570), '「決して わたしを 見ないでください」', Mi(80), RED2, b, sw=0)
        return finish(im, src='イザナミのことば（古事記の神話より。やさしい言葉にした意味）')
    u = appear(t, t6, 1.0); out = 1 - appear(t, t7 + 1.5, 1.2)
    torch(im, 960, 620, 260, u * out, gt)
    alpha_text(im, (W / 2, 220), '待ちきれず 明かりをともして のぞく', Mi(70), WHITE, appear(t, t6 + 0.4), sw=4)
    if t > t7:
        alpha_text(im, (W / 2, 820), 'そこにいたのは', Mi(64), PALE, appear(t, t7), sw=3)
        alpha_text(im, (W / 2, 950), '変わり果てた 妻の姿', Mi(96), RED2, appear(t, t7 + 0.8), sw=5)
    return finish(im, src='明かりはイメージ')
def s_leg2(t, Tt, gt, pre):
    t1 = at('leg2', 'おどろいて', pre); t2 = at('leg2', '坂のふもと', pre); t3 = at('leg2', 'すると', pre); t4 = at('leg2', 'イザナギは、助けて', pre); t5 = at('leg2', 'この坂には', pre)
    if t < t2:
        im = base('for2', t, t2, 0.3, z0=1.1, z1=1.3, cx0=0.45, cx1=0.55); im = fog(im, gt, 0.2, (80, 100, 140))
        title(im, '②', '三つの桃', t)
        if t > t1:
            shadows(im, gt, appear(t, t1, 1.0), 140 + 260 * ease((t - t1) / 6))
            fact(im, '逃げる イザナギを 黄泉の国の者たちが 追う', appear(t, t1 + 0.3), 0, 900, 54, WHITE, RED2, center=True)
        return finish(im, cap('for2'), src='影はイメージ')
    if t < t4:
        im = base('for2', t - t2 + 6, t4 - t2 + 6, 0.3, z0=1.3, z1=1.4, cx0=0.55, cx1=0.6); im = fog(im, gt, 0.18, (80, 100, 140))
        back = 1 - ease((t - t3) / 2.0) if t > t3 else 1.0
        shadows(im, gt, back, 400 - 500 * (1 - back))
        alpha_text(im, (W / 2, 160), '坂のふもとで 桃の実を 三つ 投げた', Mi(70), WHITE, appear(t, t2), sw=4)
        for k in range(3):
            tk = t2 + 1.2 + k * 0.9; u = fade((t - tk) / 0.9)
            if t > tk:
                x = 1700 - 1000 * u - k * 60; y = 700 - 320 * math.sin(math.pi * u) + k * 40
                peachdot(im, x, y, 38, 1.0)
            alpha_text(im, (1300 + k * 140, 360), str(k + 1), BE(110), PEACH, appear(t, tk), sw=0)
        if t > t3: fact(im, '追っ手は みんな 逃げ帰った', appear(t, t3), 0, 920, 60, WHITE, PEACH, center=True)
        return finish(im, cap('for2'), src='桃と影はイメージ')
    if t < t5:
        im = base('peach', t - t4, t5 - t4, 0.55, z0=1.0, z1=1.15, blue=0.1, sat=0.8)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 90))
        alpha_text(im, (W / 2, 180), '助けてくれた桃に 神様の名前', Mi(70), WHITE, appear(t, t4), sw=4)
        box(im, 330, 330, 1260, 260, appear(t, t4 + 0.6), PEACH)
        alpha_text(im, (W / 2, 420), 'オオカムヅミノミコト', Mi(96), PEACH, appear(t, t4 + 0.6), sw=0)
        alpha_text(im, (W / 2, 530), '（意富加牟豆美命）', Mi(50), PALE, appear(t, t4 + 1.0), sw=0)
        alpha_text(im, (W / 2, 800), '「困っている人を 助けてほしい」', Mi(76), WHITE, appear(t, at('leg2', '困って', pre)), sw=4)
        return finish(im, cap('peach'), src='古事記の神話より')
    im = base('bloom', t - t5, Tt - t5, 0.55, z0=1.0, z1=1.15, blue=0.15, sat=0.7)
    fact(im, 'この坂には いまも 桃の木が 植えられている', appear(t, t5), 0, 300, 62, WHITE, PEACH, center=True)
    alpha_text(im, (W / 2, 480), 'と 紹介されている', Mi(56), PALE, appear(t, t5 + 0.8), sw=3)
    return finish(im, cap('bloom'), src='トラベルjp の紹介記事（2015年）より。写真は別の場所の桃の花')
def s_leg3(t, Tt, gt, pre):
    t1 = at('leg3', '最後に', pre); t2 = at('leg3', 'イザナギは、千人', pre); t3 = at('leg3', 'これが', pre); t4 = at('leg3', '岩をはさんで', pre)
    t5 = at('leg3', 'イザナギは答え', pre); t6 = at('leg3', 'こうして', pre)
    if t < t2:
        im = base('for3', t, t2, 0.3, z0=1.05, z1=1.2); im = fog(im, gt, 0.22, (80, 100, 140))
        title(im, '③', '千人で引く岩', t)
        if t > t1: fact(im, '最後に イザナミ自身が 追ってきた', appear(t, t1), 0, 700, 60, WHITE, RED2, center=True)
        return finish(im, cap('for3'), src='古事記の神話より')
    if t < t4:
        im = base('for3', 8, 10, 0.22, z0=1.3, z1=1.3, blur=2); d = ImageDraw.Draw(im, 'RGBA')
        u = ease((t - t2 - 0.3) / 2.5); rk = rock(620); x = int(1500 - 600 * u); im.paste(rk, (x - 310, 380), rk)
        alpha_text(im, (W / 2, 140), '大きな岩で 坂をふさいだ', Mi(76), WHITE, appear(t, t2), sw=4)
        n = int(1000 * ease((t - t2 - 0.6) / 2.6)); people(im, n, 90, 300, cols=40, step=11, a=appear(t, t2 + 0.3), col=(255, 220, 190), k=0.42)
        alpha_text(im, (305, 680), f'{n:,}人', Mi(80), PEACH, appear(t, t2 + 0.3), sw=4)
        if t > t3:
            box(im, 960, 830, 860, 170, appear(t, t3), RED2)
            alpha_text(im, (1390, 890), '千引の岩', Mi(84), RED2, appear(t, t3), sw=0); alpha_text(im, (1390, 965), 'ちびきのいわ', Fb(36), PALE, appear(t, t3), sw=0)
        return finish(im, src='岩の絵はイメージ（千人でやっと動く岩＝言い伝え）')
    im = dark((10, 10, 18)); d = ImageDraw.Draw(im, 'RGBA'); rk = rock(300); im.paste(rk, (810, 60), rk)
    alpha_text(im, (W / 2, 400), '岩をはさんで', Mi(54), PALE, appear(t, t4), sw=0)
    bx = 640; bw = 1000; rows = [('イザナミ', '1日に 千人 連れていく', 1000, RED2, t4 + 0.8), ('イザナギ', '1日に 千五百人 生まれるように', 1500, GREEN, t5)]
    for i, (nm, txt, v, col, tt) in enumerate(rows):
        a = appear(t, tt); y = 560 + i * 190
        alpha_text(im, (bx - 40, y), nm, Mi(60), col, a, anchor='rm', sw=0)
        L = bw * v / 1500 * ease((t - tt) / 1.2); d.rounded_rectangle((bx, y - 50, bx + max(4, L), y + 10), 10, fill=col + (int(200 * a),))
        alpha_text(im, (bx + 10, y + 50), txt, Fb(40), WHITE, a, anchor='lm', sw=2)
    if t > t6: fact(im, '生まれる人のほうが 多い', appear(t, t6 + 1.0), 0, 975, 60, WHITE, GREEN, center=True)
    return finish(im, src='古事記の神話より（やさしい言葉にした意味）')
def s_rh(t, Tt, gt, pre):
    im = base('hira', t, Tt, 0.4 + 0.1 * appear(t, 0.5, 2.0), z0=1.2, z1=1.6, cx0=0.55, cx1=0.48, cy0=0.5, cy1=0.52); im = fog(im, gt, 0.24, (80, 100, 140))
    alpha_text(im, (W / 2, 420), 'その岩は いまも', Mi(96), WHITE, appear(t, 0.1), sw=5)
    alpha_text(im, (W / 2, 600), '坂の上に', Mi(160), RED2, appear(t, at('rh', '坂の上', pre)), sw=7)
    return finish(im, cap('hira'))
def ring(im, x, y, r, a, col=RED2):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(255 * a),), width=6)
def s_now(t, Tt, gt, pre):
    t1 = at('now', '入り口には', pre); t2 = at('now', 'しめ縄には', pre); t3 = at('now', '奥には', pre); t4 = at('now', 'そして、千引', pre)
    t5 = at('now', '道のわき', pre); t6 = at('now', '近くの', pre); t7 = at('now', '千三百年前', pre)
    if t < t6:
        # 写真 hira（1280x853）を画面いっぱいに：s=1.5
        im = base('hira', 0, 1, 0.78, z0=1.0, z1=1.0, over=1.0, blue=0.15, sat=0.8); sx = W / 1280; sy = H / 853 * (853 * W / 1280) / H
        def P(x, y): return x * W / 1280, y * W / 1280 - (853 * W / 1280 - H) / 2
        d = ImageDraw.Draw(im, 'RGBA')
        if t < t1 + 0.2:
            d.rectangle((0, 0, W, H), fill=(0, 0, 0, 90)); alpha_text(im, (W / 2, 470), 'いま その場所は？', Mi(120), WHITE, appear(t, 0.1), sw=6)
            return finish(im, cap('hira'))
        if t < t3:
            a = appear(t, t1)
            for x in (735, 1085):
                (px0, py0), (px1, py1) = P(x - 45, 240), P(x + 45, 750); d.rounded_rectangle((px0, py0, px1, py1), 12, outline=WHITE + (int(255 * a),), width=5)
            fact(im, '石の柱 2本 ＋ しめ縄', a, 60, 140, 58, WHITE, SILVER)
            if t > t2:
                b = appear(t, t2)
                for x, y in ((810, 345), (917, 362), (1028, 375)):
                    px, py = P(x, y); ring(im, px, py, 50, b)
                fact(im, '3つの房 ＝ ここから先は 特別な場所', b, 0, 960, 56, WHITE, RED2, center=True)
            return finish(im, cap('hira'), src='しめ縄の3つの房（トラベルjp の紹介記事より）')
        if t < t5:
            if t < t4:
                a = appear(t, t3); px, py = P(655, 470); ring(im, px, py, 150, a, PEACH)
                fact(im, '1940年に建てられた 石碑', a, 60, 140, 58, WHITE, PEACH)
                return finish(im, cap('hira'), src='石碑：皇紀2600年（1940年）の記念（松江市の観光マップより）。位置は目安')
            a = appear(t, t4); px, py = P(560, 560); u = ease((t - t4) / 1.5)
            pts = [P(900, 820), P(700, 700), P(480, 590), P(330, 540)]; n = 1 + int(3 * u)
            d.line(pts[:n + 1], fill=RED2 + (int(255 * a),), width=10, joint='curve')
            fact(im, 'この奥に 千引の岩とされる 大きな岩 2つ', a, 0, 140, 58, WHITE, RED2, center=True)
            return finish(im, cap('hira'), src='トラベルjp の紹介記事より。矢印は目安')
        a = appear(t, t5); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(80 * a)))
        fact(im, '道のわきには 塞の神（さいのかみ）の石', a, 0, 140, 58, WHITE, TEAL, center=True)
        alpha_text(im, (W / 2, 280), '＝ さかいめを 守る神様', Mi(60), TEAL, appear(t, t5 + 0.8), sw=4)
        return finish(im, cap('hira'), src='松江市の観光マップより')
    if t < t7:
        im = base('iya5', t - t6, t7 - t6, 0.75, z0=1.0, z1=1.12, blue=0.15, sat=0.8)
        fact(im, '揖夜神社：イザナミを まつる神社', appear(t, t6), 0, 160, 62, WHITE, SILVER, center=True)
        return finish(im, cap('iya5'), src='揖夜神社（松江市東出雲町揖屋）')
    im = base('iya2', t - t7, Tt - t7, 0.7, z0=1.0, z1=1.12, blue=0.15, sat=0.8, cy0=0.55, cy1=0.5)
    fact(im, '約1300年前の 日本書紀にも 名前が出てくる', appear(t, t7), 0, 160, 58, WHITE, PEACH, center=True)
    alpha_text(im, (W / 2, 320), '（「言屋社」という名前で）', Mi(50), PALE, appear(t, t7 + 0.8), sw=3)
    return finish(im, cap('iya2'), src='日本書紀は720年に完成。松江市の観光マップより')
def s_ana(t, Tt, gt, pre):
    t1 = at('ana', '日本海に', pre); t2 = at('ana', '七百三十三年', pre); t3 = at('ana', 'だから', pre)
    if t < t1:
        im = mapimg(VS); a = appear(t, 0.1)
        pin(im, *SITE, VS, a * 0.8, '黄泉比良坂', col=GREY, ring=False, dx=30, dy=40, size=40)
        pin(im, *INOME, VS, appear(t, 0.8), '猪目洞窟（出雲市）', gt=gt, dx=-30, dy=-40, anchor='rm', size=46)
        alpha_text(im, (W / 2, 120), 'もうひとつの あの世の入り口', Mi(84), WHITE, a, sw=5)
        return finish(im, src='地図：dataofjapan/land。位置は目安')
    if t < t2:
        im = base('inome', t - t1, t2 - t1, 0.55, z0=1.2, z1=1.35, cx0=0.45, cx1=0.4, cy0=0.42, cy1=0.4, blue=0.3)
        fact(im, '日本海に面した 猪目洞窟', appear(t, t1), 0, 150, 64, WHITE, SILVER, center=True)
        return finish(im, cap('inome'))
    im = base('inome', 6, 8, 0.3, z0=1.35, z1=1.35, cx0=0.4, cy0=0.4, blur=3); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 80))
    scroll(im, appear(t, t2), ['夢で この洞窟のそばに 来た人は', 'かならず 死ぬ'], cy=420, w=1300, size=70, head='出雲国風土記（733年）より　やさしい言葉にした意味')
    if t > t3: fact(im, 'だから人々は「黄泉の坂・黄泉の穴」と呼んだ', appear(t, t3), 0, 820, 60, WHITE, RED2, center=True)
    return finish(im, cap('inome'), src='言い伝え（出雲国風土記の記述）')
def s_outro(t, Tt, gt, pre):
    im = base('hira', t, Tt, 0.3, blur=2, z0=1.2, z1=1.3); im = fog(im, gt, 0.2, (80, 100, 140))
    alpha_text(im, (W / 2, 110), 'あの世と この世の さかいめ', Mi(66), PALE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 220), '約1300年たった いまも 森の中に', Mi(62), RED2, appear(t, at('outro', '千三百年', pre)), sw=4)
    a = appear(t, at('outro', '訪れる', pre)) * (1 - appear(t, at('outro', 'あなたは', pre)))
    fact(im, '訪れるときは 神聖な場所と 地元の暮らしを 大切に', a, 0, 560, 56, WHITE, TEAL, center=True)
    alpha_text(im, (W / 2, 400), 'あなたは 夜に この坂を ひとりで歩ける？', Mi(70), BLUE, appear(t, at('outro', 'あなたは', pre)), sw=4)
    S.card(im, 460, 520, 1000, 130, 1, '歩ける', appear(t, at('outro', '歩けるなら', pre), 0.4), col=TEAL)
    S.card(im, 460, 690, 1000, 130, 2, 'むり', appear(t, at('outro', 'むりなら', pre), 0.4), col=RED2)
    alpha_text(im, (W / 2, 930), '番号で コメントしてね', Mi(52), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, cap('hira'))
def s_end(t, Tt, gt, pre):
    im = base('for2', t, Tt, 0.3, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('sting', s_sting, 0.0, 0.0), ('where', s_where, 0.3, 0.8), ('leg1', s_leg1, 0.4, 1.0), ('leg2', s_leg2, 0.4, 1.0), ('leg3', s_leg3, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.6), ('now', s_now, 0.3, 1.0), ('ana', s_ana, 0.3, 1.0), ('outro', s_outro, 0.3, 1.0)]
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
