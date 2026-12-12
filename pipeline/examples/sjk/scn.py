"""バネ足ジャック：本編・ショートの場面（1行＝1つの絵の変化。話し言葉のテロップ）
python3 scn.py main [0|1] / main still [key] / short / short still"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import ddraw as DD
import pcont as C
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
G = '/home/claude/sjk'; D = json.load(open(f'{G}/dur.json'))
WHITE = (255, 255, 255); RED2 = (255, 80, 70); BLUE = (120, 180, 255); SILVER = (205, 212, 225); TEAL = (110, 220, 200); AMBER = (255, 160, 90)
NOTE1 = '※言い伝え・うわさをもとにした紹介です'
NOTE2 = '実在の場所の立ち入り禁止区域には入らないでください'
META = json.load(open(f'{G}/ph/meta.json'))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'main'
W, H = (1920, 1080) if MODE == 'main' else (1080, 1920)
V = H > W
def cap(n):
    m = META[n]; return f"写真：{m['artist'][:40]}（{m['lic']}）" + ('　イメージ' if m['image'] else '')
def appear(t, t0, d=0.4): return ease((t - t0) / d)
# ---------- 台本の時間 ----------
def lines(key, pre):
    out = []; t = pre
    for i, ln in enumerate(C.S[key]):
        d = D[f'{key}_{i}']
        if ln[0] == 'Z': t += 0.2; out.append(dict(i=i, who='Z', t=t, d=d, ln=ln)); t += d + 0.35
        else: out.append(dict(i=i, who='A', t=t, d=d, ln=ln)); t += d + 0.12
    return out, t
def cur(L, t):
    """いまの行（Z の行は、その前の A の行の絵を続ける）。戻り値：(行番号, その行の開始, 直前の A 行番号)"""
    k = 0
    for j, x in enumerate(L):
        if t >= x['t'] - 0.05: k = j
    return k
# ---------- 文字 ----------
def telop(im, text, hl=(), a=1.0, y=None, size=None):
    """話し言葉そのままのテロップ。hl の語だけ赤"""
    if a <= 0.01: return
    text = text.replace('、', ' ').rstrip('。')
    size = size or (78 if not V else 74); f = Fo(size)
    maxw = W - (360 if not V else 120)
    while f.getbbox(text)[2] > maxw and size > 46: size -= 4; f = Fo(size)
    y = y if y is not None else (H - 175 if not V else 1330)
    segs = []; rest = text
    while rest:
        best = None
        for h in hl:
            j = rest.find(h)
            if j >= 0 and (best is None or j < best[0]): best = (j, h)
        if best is None: segs.append((rest, WHITE)); break
        if best[0] > 0: segs.append((rest[:best[0]], WHITE))
        segs.append((best[1], RED2)); rest = rest[best[0] + len(best[1]):]
    tw = sum(f.getbbox(s)[2] for s, _ in segs); x = W / 2 - tw / 2
    pop = 1.0
    for s, c in segs:
        alpha_text(im, (x, y), s, f, c, a, anchor='lm', sw=5, blur=8); x += f.getbbox(s)[2]
def big(im, s, a, y, size=150, col=RED2, x=None, f=None):
    alpha_text(im, (W / 2 if x is None else x, y), s, (f or Fo)(size), col, a, sw=7)
def box(im, x, y, w, h, a, col=SILVER, r=22, fill=(6, 10, 20)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
def card(im, s, a, cx, cy, size=60, col=WHITE, bcol=SILVER):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70; hh = size * 1.8
    box(im, cx - w / 2, cy - hh / 2 + (1 - a) * 20, w, hh, a, bcol); alpha_text(im, (cx, cy + (1 - a) * 20), s, f, col, a, sw=0)
NIGHT = '月の写真：BLM Nevada（CC BY 2.0）・Jakec（CC BY-SA 4.0）イメージ'
def finish(im, caption=None, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 20, 20), caption, font=Fb(22 if not V else 26), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((20, 20 if not V else 60), src, font=Fb(22 if not V else 26), fill=(205, 210, 220), anchor='la', stroke_width=2, stroke_fill=(0, 0, 0))
    if not V:
        d.text((20, H - 40), NOTE1, font=Fb(20), fill=(215, 218, 225), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((20, H - 14), NOTE2, font=Fb(20), fill=(215, 218, 225), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    else:
        d.text((W / 2, H - 70), NOTE1, font=Fb(26), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((W / 2, H - 34), NOTE2, font=Fb(26), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    return im
def base(name, u, dark=0.6, **kw):
    kw.setdefault('blue', 0.35); kw.setdefault('sat', 0.55); return kb(name + '.jpg', W, H, u, bright=dark, **kw).copy()
def dark(col=(10, 14, 26)): return R.darkbg(W, H, col).copy().convert('RGB')
# ---------- 絵：屋根の街なみと、跳ぶ影（イメージ）----------
_SKY = {}
def skyline(seed=2, col=(6, 8, 14)):
    k = (seed, W, H)
    if k not in _SKY:
        L = Image.new('RGBA', (W * 2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); rng = np.random.default_rng(seed); x = 0
        base_y = H * (0.72 if not V else 0.62)
        while x < W * 2:
            w = rng.integers(160, 320); h = rng.integers(60, 200); y = base_y - h
            d.rectangle((x, y, x + w, H), fill=col + (255,))
            d.polygon([(x - 10, y), (x + w / 2, y - rng.integers(40, 110)), (x + w + 10, y)], fill=col + (255,))
            for c in range(rng.integers(1, 3)):   # 煙突
                cx = x + rng.integers(20, max(21, w - 40)); ch = rng.integers(40, 90); d.rectangle((cx, y - ch, cx + 26, y), fill=col + (255,))
                for p in range(3): d.rectangle((cx + 2 + p * 8, y - ch - 14, cx + 7 + p * 8, y - ch), fill=col + (255,))
            for wy in range(int(y + 30), H, 70):   # 窓のあかり（少し）
                for wx in range(int(x + 25), int(x + w - 30), 60):
                    if rng.random() < 0.12: d.rectangle((wx, wy, wx + 22, wy + 30), fill=(255, 190, 110, 150))
            x += w + rng.integers(0, 20)
        _SKY[k] = L
    return _SKY[k]
def figure(im, cx, cy, s, a=1.0, gt=0.0, pose=0.0, eyes=True, flame=0.0):
    """マントの影（イメージ）。s：高さ。pose 0=立つ 1=跳ぶ"""
    if a <= 0.01: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = (4, 4, 8, int(255 * a))
    hx, hy = cx, cy - s * 0.42
    d.ellipse((hx - s * 0.07, hy - s * 0.09, hx + s * 0.07, hy + s * 0.06), fill=c)   # 頭（かぶと）
    d.polygon([(hx - s * 0.05, hy - s * 0.07), (hx, hy - s * 0.16), (hx + s * 0.05, hy - s * 0.07)], fill=c)
    sp = s * (0.30 + 0.06 * pose); fl = math.sin(gt * 3) * s * 0.03
    d.polygon([(hx - s * 0.09, hy + s * 0.05), (hx + s * 0.09, hy + s * 0.05), (cx + sp + fl, cy + s * 0.25), (cx + sp * 0.3, cy + s * 0.32 - pose * s * 0.08), (cx - sp * 0.3, cy + s * 0.34), (cx - sp - fl, cy + s * 0.22)], fill=c)   # マント
    lg = pose * s * 0.12
    if pose > 0.3:
        d.line((hx - s * 0.06, hy + s * 0.1, hx - s * 0.3, hy - s * 0.12), fill=c, width=max(3, int(s * 0.04))); d.line((hx + s * 0.06, hy + s * 0.1, hx + s * 0.32, hy - s * 0.05), fill=c, width=max(3, int(s * 0.04)))
        for sx_ in (-1, 1):
            ex_, ey_ = (hx - s * 0.3, hy - s * 0.12) if sx_ < 0 else (hx + s * 0.32, hy - s * 0.05)
            for f_ in range(3): d.line((ex_, ey_, ex_ + sx_ * s * 0.06, ey_ - s * 0.03 + f_ * s * 0.025), fill=c, width=max(2, int(s * 0.012)))
    d.line((cx - s * 0.05, cy + s * 0.25, cx - s * 0.08 - lg, cy + s * 0.5 - lg * 0.6), fill=c, width=max(3, int(s * 0.05)))
    d.line((cx + s * 0.05, cy + s * 0.25, cx + s * 0.1 + lg, cy + s * 0.48 - lg), fill=c, width=max(3, int(s * 0.05)))
    rim = L.getchannel('A').filter(ImageFilter.GaussianBlur(max(2, s * 0.02)))
    im.paste((120, 140, 200), (0, 0), rim.point(lambda v: int(v * 0.5)))
    im.paste(L, (0, 0), L)
    if eyes:
        for ex in (-0.025, 0.025):
            R.glow(im, hx + ex * s, hy - s * 0.01, max(4, int(s * 0.035)), (255, 40, 30), int(230 * a)); R.glow(im, hx + ex * s, hy - s * 0.01, max(2, int(s * 0.01)), (255, 210, 170), int(255 * a))
    if flame > 0.01:
        for k in range(5):
            u = ((gt * 2 + k * 0.2) % 1.0); x = hx + s * (0.06 + 0.35 * u); y = hy + s * 0.03 - s * 0.05 * math.sin(u * 3)
            R.glow(im, x, y, int(s * (0.04 + 0.06 * u)), (90, 150, 255) if k % 2 else (230, 240, 255), int(200 * flame * (1 - u)))
def night(gt, moon=True, seed=2, scroll=0.0, col=(14, 22, 44)):
    if moon: im = kb('moon.jpg', W, H, (gt * 0.02) % 1.0, z0=1.0, z1=1.1, cx0=0.62, cx1=0.62, cy0=0.45, cy1=0.45, bright=0.5, blue=0.5, sat=0.4).copy()
    else: im = kb('moon2.jpg', W, H, (gt * 0.02) % 1.0, z0=1.0, z1=1.1, bright=0.4, blue=0.6, sat=0.3).copy()
    S = skyline(seed); x = int(scroll) % W; im.paste(S.crop((x, 0, x + W, H)), (0, 0), S.crop((x, 0, x + W, H))); return fog(im, gt, 0.12, (90, 110, 150))
# ---------- 地図 ----------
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
LATC = 53.0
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
            pts = list(zip(xs.tolist(), ys.tolist()))
            if len(pts) < 3: continue
            d.polygon(pts, fill=(70, 86, 116) if gb else (34, 42, 56), outline=(150, 170, 205) if gb else (66, 76, 92))
        if len(_MC) > 30: _MC.clear()
        _MC[k] = im
    return _MC[k].copy()
LON = (-0.128, 51.507); LIV = (-2.98, 53.41); ALD = (-0.76, 51.25)
def mpin(im, ll, view, a, name, col=RED2, dx=30, anchor='lm', size=48, gt=0, sub=None):
    if a <= 0.01: return
    x, y = MP(*ll, view); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col + (int(255 * a),), outline=WHITE + (int(255 * a),), width=3)
    u = (gt * 0.8) % 1.0; r = 20 + 46 * u; d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(220 * a * (1 - u)),), width=4)
    alpha_text(im, (x + dx, y - (22 if sub else 0)), name, Fo(size), WHITE, a, anchor=anchor, sw=4)
    if sub: alpha_text(im, (x + dx, y + 36), sub, Fo(int(size * 0.8)), col, a, anchor=anchor, sw=4)
def flash(im, t, t0, k=0.6):
    u = t - t0
    if 0 <= u < 0.35:
        v = max(0, 1 - u / 0.12)
        if v > 0.01: im.paste((255, 240, 220), (0, 0), Image.new('L', im.size, int(255 * v * k)))
def timeline(im, t, t0, y, items, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); x0, x1 = (220, W - 220) if not V else (120, W - 120)
    d.line((x0, y, x1, y), fill=GREY + (int(255 * a),), width=6)
    y0, y1 = items[0][0], items[-1][0]
    for k, (yr, lab, col) in enumerate(items):
        b = appear(t, t0 + 0.5 * k) * a; x = x0 + (x1 - x0) * (yr - y0) / (y1 - y0)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=col + (int(255 * b),)); alpha_text(im, (x, y - 70), f'{yr}', Fo(56 if not V else 50), col, b, sw=4)
        if lab: alpha_text(im, (x, y + 70), lab, Fo(40 if not V else 38), PALE, b, sw=3)
# ====================== 本編の場面 ======================
def s_hook(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k == 0:
        im = night(gt, scroll=gt * 60)
        u = ease((t + 0.3) / 2.0); x = W * (0.15 + 0.7 * u); y = H * 0.5 - math.sin(math.pi * min(1, u * 1.1)) * H * 0.28
        figure(im, x, y, 300, 1.0, gt, pose=1.0)
        big(im, '67年', 1.0, 170, 150); alpha_text(im, (W / 2, 300), 'つかまらなかった 怪人', Fo(76), WHITE, 1.0, sw=6)
        telop(im, ln[0]['ln'][1], ('跳んで消える',), 1.0); return finish(im, src='影と街なみはイメージ。' + NIGHT)
    if k == 1:
        im = base('pd1', (t - T[1]) / 3, 0.55, z0=1.6, z1=1.9, cx0=0.55, cx1=0.55, cy0=0.33, cy1=0.3, blue=0.2, sat=0.8)
        telop(im, ln[1]['ln'][1], ('赤く', '青い火'), 1.0); return finish(im, cap('pd1'), src='1904年の読み物の表紙')
    if k in (2, 3):
        im = night(gt, scroll=gt * 30); figure(im, W * 0.72, H * 0.42, 340, 1.0, gt, pose=0, flame=0.8)
        u = ease((t - T[2] - 0.2) / 1.6); n = int(1837 + 67 * u)
        alpha_text(im, (W * 0.3, H * 0.3), f'{n}年', Fo(120), WHITE, appear(t, T[2]), anchor='mm', sw=4)
        big(im, f'{int(67 * u)}年', appear(t, T[2]), H * 0.52, 190, RED2, x=W * 0.3)
        telop(im, ln[2]['ln'][1], ('六十七年',), 1.0 if k == 2 else 0.0); return finish(im, src='影はイメージ。' + NIGHT)
    im = base('pd2', (t - T[4]) / 4, 0.5, z0=1.15, z1=1.3, cx0=0.5, cx1=0.5, cy0=0.42, cy1=0.4, blue=0.2, sat=0.8)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 90))
    big(im, 'バネ足ジャック', appear(t, T[4]), H * 0.4, 170, WHITE); alpha_text(im, (W / 2, H * 0.4 + 140), 'Spring-heeled Jack', Fb(64), PALE, appear(t, T[4] + 0.3), sw=3)
    if k >= 5: big(im, '正体は 最後に', appear(t, T[5]), H * 0.68, 90, RED2)
    telop(im, ln[k]['ln'][1].replace('バネ足ジャック', 'バネ足ジャック') if ln[k]['who'] == 'A' else '', ('バネ足ジャック', '正体'), 1.0)
    return finish(im, cap('pd2'), src='1904年の読み物の表紙')
VUK = (-2.2, 53.6, 95)
def s_quiz(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 2:
        u = ease(t / 1.2); view = (VUK[0], VUK[1], VUK[2] * (0.6 + 0.4 * u)); view = (view[0], view[1], round(view[2]))
        im = wmap(view)
        mpin(im, LON, view, appear(t, T[0]), 'ロンドン', sub='1837年', dx=34, gt=gt)
        if k >= 1:
            mpin(im, LIV, view, appear(t, T[1]), 'リバプール', sub='1904年', dx=-34, anchor='rm', gt=gt, col=AMBER)
            x0, y0 = MP(*LON, view); x1, y1 = MP(*LIV, view); v = ease((t - T[1]) / 1.2); d = ImageDraw.Draw(im, 'RGBA')
            for s in range(20):
                if s / 20 < v and s % 2 == 0: d.line((x0 + (x1 - x0) * s / 20, y0 + (y1 - y0) * s / 20, x0 + (x1 - x0) * (s + 1) / 20, y0 + (y1 - y0) * (s + 1) / 20), fill=AMBER + (255,), width=6)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('千八百三十七年', '千九百四年'), 1.0)
        return finish(im, src='地図：Natural Earth')
    im = night(gt, moon=True, scroll=40); figure(im, W / 2, H * 0.42, 280, 0.9, gt)
    a = appear(t, T[3])
    if k >= 3:
        c1 = W * 0.25 if not V else W * 0.27; c2 = W * 0.75 if not V else W * 0.73
        box(im, c1 - 230, H * 0.3, 460, 220, a, TEAL); alpha_text(im, (c1, H * 0.3 + 110), '人間', Fo(110), TEAL, a, sw=0)
        box(im, c2 - 230, H * 0.3, 460, 220, a, RED2); alpha_text(im, (c2, H * 0.3 + 110), '怪物', Fo(110), RED2, a, sw=0)
        if k in (3, 4):
            n = 3 - int(max(0, t - T[3] - 0.6) / 1.0)
            if n >= 1: alpha_text(im, (W / 2, H * 0.62), str(n), BE(240), WHITE, appear(t, T[3] + 0.3), sw=0)
    if k >= 6: card(im, 'まずは うわさを3つ', appear(t, T[6]), W / 2, H * 0.62, 70, WHITE, AMBER)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('三秒', '人間', '怪物', '三つ'), 1.0)
    return finish(im, src='影はイメージ。' + NIGHT)
def s_leg1(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k == 0:
        im = night(gt, scroll=gt * 80, seed=4); u = ((t * 0.6) % 1.0); x = W * (0.1 + 0.8 * u); y = H * 0.55 - math.sin(math.pi * u) * H * 0.3
        figure(im, x, y, 260, 1.0, gt, pose=1.0); big(im, 'うわさ①', 1.0, 140, 80, GREY); big(im, 'とんでもなく 跳ぶ', appear(t, 0.2), 270, 120, RED2)
        telop(im, ln[0]['ln'][1], ('跳ぶ',)); return finish(im, src='影はイメージ。' + NIGHT)
    if k <= 5:
        im = dark((10, 12, 22)); d = ImageDraw.Draw(im, 'RGBA'); gy = H * (0.70 if not V else 0.62); px = (H * 0.19) if not V else 260
        d.line((60, gy, W - 60, gy), fill=GREY + (255,), width=4)
        for m in (1, 2, 3):
            d.line((60, gy - m * px, W - 60, gy - m * px), fill=(60, 70, 90, 255), width=2); alpha_text(im, (80, gy - m * px - 24), f'{m}m', Fb(32), GREY, 1.0, anchor='lm', sw=0)
        cols = [0.22, 0.5, 0.78]
        # 人 1.7m
        x = W * cols[0]; hh = 1.7 * px; d.ellipse((x - hh * 0.07, gy - hh, x + hh * 0.07, gy - hh * 0.86), fill=(200, 205, 220, 255)); d.rounded_rectangle((x - hh * 0.1, gy - hh * 0.84, x + hh * 0.1, gy), 12, fill=(200, 205, 220, 255))
        alpha_text(im, (x, gy + 42), 'おとな 約1.7m', Fo(40), WHITE, 1.0, sw=0)
        b = appear(t, T[3] - 0.2 if len(T) > 3 else 99)
        x = W * cols[1]; d.rectangle((x - 140, gy - 2.4 * px - 12, x + 140, gy - 2.4 * px), fill=(180, 160, 130, int(255 * b))); d.line((x - 140, gy, x - 140, gy - 2.4 * px), fill=(180, 160, 130, int(200 * b)), width=6); d.line((x + 140, gy, x + 140, gy - 2.4 * px), fill=(180, 160, 130, int(200 * b)), width=6)
        alpha_text(im, (x, gy + 42), '部屋の天井 約2.4m', Fo(40), WHITE, b, sw=0)
        c = appear(t, T[1]); x = W * cols[2]; wh = 2.7 * px * ease((t - T[1]) / 0.8)
        d.rectangle((x - 110, gy - wh, x + 110, gy), fill=(120, 90, 80, int(255 * c)), outline=(200, 160, 140, int(255 * c)), width=4)
        for r in range(int(wh // 40)): d.line((x - 110, gy - r * 40, x + 110, gy - r * 40), fill=(90, 66, 60, int(255 * c)), width=2)
        alpha_text(im, (x, gy + 42), '壁 2.7m', Fo(46), RED2, c, sw=0)
        if k >= 1:
            u = ease((t - T[1] - 0.6) / 1.4); fx = W * (cols[2] - 0.17) + W * 0.34 * u; fy = gy - 0.45 * px * 0 - (2.7 * px + 120) * math.sin(math.pi * u) - 60 * (1 - math.sin(math.pi * u))
            figure(im, fx, min(fy, gy - 140), 230, c, gt, pose=1.0 if 0.05 < u < 0.95 else 0.2, eyes=True)
        if k >= 4: big(im, 'ハハハ…', appear(t, T[4]), H * 0.16 if not V else 300, 90, PALE)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('二・七メートル', '天井より上', '笑いながら'), 1.0)
        return finish(im, src='天井の高さは目安。壁の高さ（9フィート＝約2.7m）は言い伝え（Wikipedia「Spring-heeled Jack」）')
    im = base('pd2', (t - T[6]) / 4, 0.5, z0=1.5, z1=1.7, cx0=0.5, cx1=0.45, cy0=0.32, cy1=0.3, blue=0.15, sat=0.8)
    big(im, 'Spring-heeled', appear(t, T[6]), H * 0.3, 110, WHITE, f=Fb); big(im, '＝ バネのかかと', appear(t, T[7] if k >= 7 else 99), H * 0.3 + 150, 100, RED2)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('バネ足', 'バネ'), 1.0)
    return finish(im, cap('pd2'), src='1904年の読み物の表紙')
def s_leg2(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    im = base('pd1', (t) / Tt, 0.32, z0=1.25, z1=1.4, cx0=0.55, cx1=0.55, cy0=0.38, cy1=0.34, blue=0.4, sat=0.4)
    big(im, 'うわさ②', 1.0, 110 if not V else 220, 70, GREY); big(im, '見た目', 1.0, 210 if not V else 320, 100, RED2)
    items = [('背が高く やせた紳士', 1), ('黒いマント＋かぶと', 2), ('白い ぴったりした服', 3), ('金属のツメ', 4), ('赤い火の玉の目', 5), ('青と白の炎', 7)]
    x0 = W * 0.08 if not V else 120; y0 = 330 if not V else 470
    for j, (s, li) in enumerate(items):
        a = appear(t, T[li]); yy = y0 + j * (100 if not V else 110)
        box(im, x0, yy - 42, (720 if not V else 840), 84, a, RED2 if li in (5, 7) else SILVER)
        alpha_text(im, (x0 + 30, yy), s, Fo(52), RED2 if li in (5, 7) else WHITE, a, anchor='lm', sw=0)
    fig_x = W * 0.74 if not V else W * 0.72; fig_y = H * 0.48 if not V else H * 0.5
    figure(im, fig_x, fig_y, 420 if not V else 380, appear(t, T[2]), gt, eyes=t > T[5] - 0.1, flame=appear(t, T[7]))
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('紳士', 'かぶと', 'ぴったり', '金属のツメ', '赤い火の玉', '青と白の炎'), 1.0)
    return finish(im, cap('pd1'), src='言い伝えの見た目（Wikipedia）。右の影はイメージ')
def letters(im, n, a, cx, cy, gt):
    d = ImageDraw.Draw(im, 'RGBA'); rng = np.random.default_rng(1)
    for j in range(int(n)):
        x = cx + rng.uniform(-320, 320); y = cy + rng.uniform(-120, 120) - j * 3; r = rng.uniform(-0.3, 0.3)
        w, h = 220, 140; pts = [(x + math.cos(r) * dx - math.sin(r) * dy, y + math.sin(r) * dx + math.cos(r) * dy) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
        d.polygon(pts, fill=(222, 210, 180, int(250 * a)), outline=(120, 100, 70, int(255 * a)))
        d.line((pts[0], ((pts[0][0] + pts[1][0]) / 2 + 0, (pts[0][1] + pts[2][1]) / 2), pts[1]), fill=(150, 120, 90, int(255 * a)), width=3)
def s_leg3(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 2:
        im = base('mh', (t) / max(1, T[3]), 0.55, z0=1.0, z1=1.15, cx0=0.45, cx1=0.55, blue=0.4, sat=0.5)
        big(im, 'うわさ③', 1.0, 110 if not V else 220, 70, GREY); big(im, 'ロンドン市長まで', appear(t, 0.2), 220 if not V else 330, 100, RED2)
        if k >= 1: card(im, '1838年 1月9日', appear(t, T[1]), W / 2, H * 0.47, 90, WHITE, RED2)
        if k >= 2: DD.card if False else None
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('ロンドン市長', '一月九日', '手紙'), 1.0)
        return finish(im, cap('mh'), src='ロンドン市長の公邸（マンション・ハウス）')
    if k <= 4:
        im = dark((24, 18, 14)); a = appear(t, T[3])
        if k == 3:
            box(im, W / 2 - 700 if not V else 60, H * 0.28, 1400 if not V else W - 120, 300, a, AMBER, fill=(40, 30, 20))
            alpha_text(im, (W / 2, H * 0.28 + 90), '「賭けで 化けて', Fo(70 if not V else 60), WHITE, a, sw=0); alpha_text(im, (W / 2, H * 0.28 + 200), '人をおどす男がいる」', Fo(70 if not V else 60), RED2, a, sw=0)
        else:
            n = 3 + 40 * ease((t - T[4]) / 1.8); letters(im, n, 1.0, W / 2, H * 0.42, gt); card(im, '似た手紙が 山ほど', 1.0, W / 2, H * 0.18 if not V else H * 0.2, 70, WHITE, AMBER)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('賭け', '山ほど'), 1.0)
        return finish(im, src='1838年1月の新聞の記事より（Wikipedia）。手紙の絵はイメージ')
    im = night(gt, scroll=gt * 20, seed=6)
    if k >= 5:
        box(im, W / 2 - 380, H * 0.22, 760, 260, appear(t, T[5]), AMBER, fill=(40, 30, 20)); alpha_text(im, (W / 2, H * 0.22 + 80), '探しています', Fo(70), WHITE, appear(t, T[5]), sw=0)
        alpha_text(im, (W / 2, H * 0.22 + 180), '懸賞金', Fo(80), AMBER, appear(t, T[5] + 0.3), sw=0)
    if k >= 7: big(im, 'つかまらず', appear(t, T[7]), H * 0.6, 150, RED2); figure(im, W * 0.85, H * 0.4, 200, appear(t, T[7]), gt)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('懸賞金', 'だれも'), 1.0)
    return finish(im, src='はり紙の絵・影はイメージ。' + NIGHT)
def s_ald(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 1:
        im = base('ald', t / max(1, T[2]), 0.6, z0=1.0, z1=1.2, cx0=0.5, cx1=0.5, cy0=0.45, cy1=0.5, blue=0.45, sat=0.3)
        card(im, '1877年', appear(t, T[0]), W / 2, H * 0.2, 110, WHITE, RED2)
        if k >= 1: card(im, 'オールダーショット（軍の基地）', appear(t, T[1]), W / 2, H * 0.36, 58, WHITE, SILVER)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('四十年後', '基地'), 1.0)
        return finish(im, cap('ald'), src='1866年ごろの北キャンプ（オールダーショット）の版画')
    im = night(gt, moon=True, seed=9, scroll=200, col=(10, 16, 30))
    d = ImageDraw.Draw(im, 'RGBA'); gx = W * 0.25
    d.rectangle((gx - 60, H * 0.45, gx + 60, H * 0.72), fill=(30, 26, 22, 255)); d.polygon([(gx - 80, H * 0.45), (gx, H * 0.36), (gx + 80, H * 0.45)], fill=(30, 26, 22, 255))   # 見張り小屋
    R.glow(im, gx + 100, H * 0.52, 90, (255, 190, 110), 120)
    fx = W * (0.7 - 0.25 * ease((t - T[2]) / 4)) if k <= 6 else W * (0.45 + 0.6 * ease((t - T[7]) / 1.5))
    fy = H * 0.5 if k <= 6 else H * 0.5 - math.sin(math.pi * min(1, ease((t - T[7]) / 1.5) * 2 % 1.0001)) * H * 0.3
    figure(im, fx, fy, 300, 1 - appear(t, T[7] + 1.4, 0.4) if k >= 7 else 1.0, gt, pose=1.0 if k >= 7 else 0.0)
    if k == 3: card(im, '「止まれ！」', appear(t, T[3]), W * 0.25, H * 0.25, 70, WHITE, SILVER)
    if k >= 4:
        flash(im, t, T[4] + 0.55, 0.7)
        if k == 4 or k == 5: big(im, 'パン！', appear(t, T[4] + 0.5, 0.1), H * 0.25, 120, AMBER, x=W * 0.3)
    if k >= 6 and k < 7: big(im, '効かない', appear(t, T[6], 0.2), H * 0.25, 160, RED2)
    if k >= 7: big(im, 'ものすごい跳び方で', appear(t, T[7]), H * 0.2, 90, WHITE)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('あやしい影', '撃った', '効かなかった', 'ものすごい'), 1.0)
    return finish(im, src='言い伝え（Wikipedia）。空砲だった・外れた、という話もある。絵はイメージ。' + NIGHT)
VLV = (-2.98, 53.41, 900)
def s_more(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 1:
        im = base('npa', t / max(1, T[2]), 0.5, z0=1.0, z1=1.15, cx0=0.45, cx1=0.55, blue=0.55, sat=0.35); im = fog(im, gt, 0.15)
        card(im, '1877年 リンカーン', appear(t, T[0]), W / 2, H * 0.2, 90, WHITE, RED2)
        if k >= 1: card(im, 'ローマ時代の門（ニューポート・アーチ）', appear(t, T[1]), W / 2, H * 0.36, 54, WHITE, SILVER)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('リンカーン', 'ローマ時代'), 1.0)
        return finish(im, cap('npa'), src='リンカーンのニューポート・アーチ（いまの写真）')
    if k <= 5:
        im = base('npa2', (t - T[2]) / 6, 0.32, z0=1.0, z1=1.2, blue=0.6, sat=0.3); im = fog(im, gt, 0.2)
        if k <= 3:
            u = ease((t - T[2]) / 3); figure(im, W * (0.55 + 0.05 * u), H * 0.55, 300, 1.0, gt)
            for j in range(5): R.glow(im, W * (0.05 + 0.08 * j + 0.15 * u), H * 0.75, 50, (255, 170, 80), 150)   # 町の人のあかり
        if k == 3 or k == 4:
            flash(im, t, T[3] + 0.45, 0.7); big(im, 'パン！', appear(t, T[3] + 0.4, 0.1), H * 0.25, 120, AMBER, x=W * 0.3)
        if k >= 5:
            u = ease((t - T[5] - 0.6) / 1.4); figure(im, W * (0.55 + 0.5 * u), H * 0.55 - math.sin(math.pi * u) * H * 0.35, 300, 1.0, gt, pose=1.0)
            big(im, 'やっぱり 効かない', appear(t, T[5], 0.2), H * 0.2, 120, RED2)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('羊の毛皮', '撃った', '効かない'), 1.0)
        return finish(im, cap('npa2'), src='言い伝え（Wikipedia）。影・あかりはイメージ')
    im = night(gt, scroll=gt * 30, seed=13)
    card(im, '1838年 イギリス南部の海ぞい', appear(t, T[6]), W / 2, H * 0.14, 64, WHITE, SILVER)
    if k >= 7:
        d = ImageDraw.Draw(im, 'RGBA'); wy = H * 0.62; d.rectangle((0, wy, W, wy + 26), fill=(40, 34, 30, 255)); d.rectangle((0, wy + 26, W, H), fill=(14, 12, 14, 230))
        u = ((t - T[7]) * 0.35) % 1.0; bx = W * (0.1 + 0.8 * u); a = appear(t, T[7])
        L2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(L2); c = (4, 4, 8, int(255 * a))
        d2.ellipse((bx - 120, wy - 130, bx + 120, wy - 30), fill=c); d2.ellipse((bx + 90, wy - 150, bx + 170, wy - 80), fill=c)
        for j, lx in enumerate((-90, -40, 50, 100)): d2.line((bx + lx, wy - 60, bx + lx + 20 * math.sin(gt * 9 + j * 1.6), wy), fill=c, width=22)
        im.paste(L2, (0, 0), L2); R.glow(im, bx + 145, wy - 120, 12, (255, 40, 30), int(230 * a))
    if k >= 8: big(im, '四つ足で', appear(t, T[8], 0.2), H * 0.32, 140, RED2)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('千八百三十八年', 'クマ', '塀の上', '四つ足'), 1.0)
    return finish(im, src='言い伝え（1838年4月の新聞記事、Wikipedia）。影はイメージ。' + NIGHT)
def s_liv(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 1:
        u = ease(t / 1.6); view = (VUK[0] + (VLV[0] - VUK[0]) * u, VUK[1] + (VLV[1] - VUK[1]) * u, round(VUK[2] + (420 - VUK[2]) * u))
        im = wmap(view); mpin(im, LIV, view, 1.0, 'リバプール', col=AMBER, gt=gt, dx=34)
        if k >= 1: card(im, '1888年ごろ', appear(t, T[1]), W / 2, H * 0.22, 90, WHITE, AMBER)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('リバプール', '千八百八十八年'), 1.0)
        return finish(im, src='地図：Natural Earth')
    if k == 2:
        im = base('sfx1', (t - T[2]) / 4, 0.42, z0=1.0, z1=1.25, cx0=0.5, cx1=0.5, cy0=0.5, cy1=0.25, blue=0.6, sat=0.3); im = fog(im, gt, 0.18)
        u = ease((t - T[2] - 0.8) / 1.0); figure(im, W * 0.55, H * 0.2, 110 if not V else 150, u, gt)
        telop(im, ln[2]['ln'][1], ('屋根の上',), 1.0); return finish(im, cap('sfx1'), src='聖フランシスコ・ザビエル教会（リバプール・エヴァートン）。影はイメージ')
    if k <= 4:
        im = base('wh', (t - T[3]) / 4, 0.45, z0=1.0, z1=1.15, blue=0.55, sat=0.3); im = fog(im, gt, 0.2)
        card(im, '1904年', appear(t, T[3]), W / 2, H * 0.22, 100, WHITE, RED2)
        if k >= 4: card(im, '最後のうわさ', appear(t, T[4]), W / 2, H * 0.4, 80, RED2, RED2)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('千九百四年', '最後'), 1.0)
        return finish(im, cap('wh'), src='ウィリアム・ヘンリー通りの向かいの門（いまのエヴァートン）')
    im = dark((14, 12, 20)); timeline(im, t, T[5] - 0.6, H * 0.45, [(1837, 'ロンドン', WHITE), (1877, '軍の基地', SILVER), (1904, 'リバプール', AMBER)])
    big(im, '67年', appear(t, T[5] - 0.2), H * 0.72, 170, RED2)
    return finish(im, src='最初の目撃1837年〜最後のうわさ1904年')
def s_hero(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 2:
        im = base('pd1', t / max(1, T[3]), 0.62, z0=1.0, z1=1.12, blue=0.1, sat=0.85)
        if k >= 1: card(im, '物語の主人公に', appear(t, T[1]), W / 2, H * 0.14 if not V else H * 0.16, 70, WHITE, AMBER)
        if k >= 2: card(im, '1ペニーの 安い読み物', appear(t, T[2]), W / 2, H * 0.3 if not V else H * 0.27, 60, AMBER, AMBER)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('主人公', '一ペニー'), 1.0)
        return finish(im, cap('pd1'), src='『Spring-heeled Jack』1904年の表紙')
    if k <= 4:
        im = dark((24, 10, 14)); a = appear(t, T[3])
        box(im, W * 0.12 if not V else 80, H * 0.3, 640 if not V else 400, 260, a, RED2); alpha_text(im, (W * 0.12 + 320 if not V else 280, H * 0.3 + 130), '悪役', Fo(110), RED2, a, sw=0)
        alpha_text(im, (W / 2 if not V else W * 0.62, H * 0.3 + 130), '→', Fo(110), GREY, appear(t, T[3] + 0.8), sw=0)
        box(im, W * 0.88 - 640 if not V else W - 400 - 40, H * 0.3, 640 if not V else 400, 260, appear(t, T[3] + 1.2), GREY); alpha_text(im, (W * 0.88 - 320 if not V else W - 240, H * 0.3 + 130), '？', Fo(130), WHITE, appear(t, T[3] + 1.2), sw=0)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('悪役',), 1.0)
        return finish(im, src='19世紀後半〜1900年代はじめの読み物')
    im = base('pd2', (t - T[5]) / 6, 0.62, z0=1.0, z1=1.12, blue=0.1, sat=0.85)
    big(im, '正義の味方に', appear(t, T[5], 0.25), H * 0.2 if not V else H * 0.16, 130, RED2)
    if k >= 7: card(im, 'スーパーヒーローの ご先祖？', appear(t, T[7]), W / 2, H * 0.36 if not V else H * 0.27, 62, WHITE, SILVER)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('正義の味方', 'ヒーロー', 'ご先祖'), 1.0)
    return finish(im, cap('pd2'), src='1900年代はじめには ヒーローとして描かれた（Wikipedia）')
def s_ans(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 2:
        im = night(gt, scroll=gt * 15, seed=11); figure(im, W / 2, H * 0.42, 360, 1.0, gt)
        big(im, '正体は？', appear(t, T[0]), H * 0.16 if not V else H * 0.2, 140, WHITE)
        if k >= 1: card(im, 'つかまった本人 0人', appear(t, T[1]), W / 2, H * 0.62, 70, RED2, RED2)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('正体', 'ひとりも', '二つ'), 1.0)
        return finish(im, src='影はイメージ。' + NIGHT)
    if k <= 6:
        im = dark((10, 14, 26))
        c1 = W * 0.27 if not V else W / 2; c2 = W * 0.73 if not V else W / 2; y1 = H * 0.3 if not V else H * 0.22; y2 = H * 0.3 if not V else H * 0.48
        a1 = appear(t, T[3]); box(im, c1 - 380, y1 - 120, 760, 240, a1, AMBER); alpha_text(im, (c1, y1 - 30), '説1 悪ふざけ', Fo(68), AMBER, a1, sw=0)
        alpha_text(im, (c1, y1 + 60), '＋まねする人が 次々', Fo(46), WHITE, appear(t, T[4]), sw=0)
        a2 = appear(t, T[5]); box(im, c2 - 380, y2 - 120, 760, 240, a2, BLUE); alpha_text(im, (c2, y2 - 30), '説2 うわさが うわさを', Fo(60), BLUE, a2, sw=0)
        alpha_text(im, (c2, y2 + 60), '新聞・読み物で 広がる', Fo(46), WHITE, a2, sw=0)
        if k >= 4:   # まねする影がふえる
            n = 1 + int(8 * ease((t - T[4]) / 2.0))
            for j in range(n): figure(im, W * (0.1 + 0.1 * j) if not V else W * (0.1 + 0.1 * j), H * 0.72 if not V else H * 0.72, 150, 0.9, gt + j, eyes=True)
        if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('悪ふざけ', 'まね', 'うわさを呼んだ', '六十七年'), 1.0)
        return finish(im, src='説はWikipedia「Spring-heeled Jack」より。影はイメージ')
    im = night(gt, scroll=gt * 15, seed=11)
    n = 9
    for j in range(n): figure(im, W * (0.08 + 0.105 * j), H * 0.45 + 30 * math.sin(j), 220, 0.95, gt + j)
    if k >= 7: big(im, 'ひとりじゃない', appear(t, T[7]), H * 0.2, 130, RED2)
    if k >= 9:
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(150 * appear(t, T[9]))))
        big(im, 'うわさの寿命', appear(t, T[9]), H * 0.36, 130, WHITE); big(im, '67年', appear(t, T[10] if k >= 10 else 99), H * 0.58, 220, RED2)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('ひとりじゃない', 'うわさの寿命', '六十七年'), 1.0)
    return finish(im, src='影はイメージ。' + NIGHT)
def s_now(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    if k <= 1:
        im = base('clap', t / max(1, T[2]), 0.62, z0=1.0, z1=1.15, cx0=0.4, cx1=0.6, blue=0.25, sat=0.65)
        if k == 0: big(im, 'いま その場所は？', appear(t, 0.1), H * 0.4, 120, WHITE)
        else: card(im, 'クラパム・コモン（ロンドン）', appear(t, T[1]), W / 2, H * 0.18, 60, WHITE, SILVER)
        if ln[k]['who'] == 'A' and k >= 1: telop(im, ln[k]['ln'][1], ('広い芝生',), 1.0)
        return finish(im, cap('clap'), src='古いうわさに出てくる公園のひとつ')
    if k == 2:
        im = base('sfx3', (t - T[2]) / 4, 0.7, z0=1.0, z1=1.1, cy0=0.5, cy1=0.4, blue=0.2, sat=0.7)
        card(im, 'いまも建つ 教会', appear(t, T[2]), W / 2, H * 0.16, 60, WHITE, SILVER); telop(im, ln[2]['ln'][1], ('いまも',), 1.0)
        return finish(im, cap('sfx3'), src='聖フランシスコ・ザビエル教会（リバプール）')
    im = base('chim', (t - T[3]) / 5, 0.35, z0=1.05, z1=1.2, blue=0.7, sat=0.3); im = fog(im, gt, 0.2)
    d = ImageDraw.Draw(im, 'RGBA'); wx, wy = (W * 0.5, H * 0.45) if not V else (W * 0.5, H * 0.42)
    d.rectangle((wx - 170, wy - 210, wx + 170, wy + 210), fill=(255, 200, 120, 200)); d.line((wx, wy - 210, wx, wy + 210), fill=(30, 25, 20, 255), width=14); d.line((wx - 170, wy, wx + 170, wy), fill=(30, 25, 20, 255), width=14)
    figure(im, wx + 60, wy + 40, 260, appear(t, T[4]), gt)
    card(im, '子どもをしかる おばけの名前に', appear(t, T[3]), W / 2, H * 0.12 if not V else H * 0.14, 60, WHITE, AMBER)
    if k >= 5: card(im, '人形劇の悪魔も「ジャック」', appear(t, T[5]), W / 2, H * 0.27 if not V else H * 0.25, 56, WHITE, RED2)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('おばけの名前', '窓', '人形劇の悪魔'), 1.0)
    return finish(im, cap('chim'), src='窓と影はイメージ')
def s_outro(t, Tt, gt, L, ln):
    k = cur(L, t); T = [x['t'] for x in L]
    im = night(gt, scroll=gt * 25, seed=2); figure(im, W * 0.78, H * 0.3, 200, 1.0, gt)
    big(im, '夜のロンドンで 屋根を見上げる？', appear(t, T[0]), H * 0.12, 72, WHITE)
    DD.card(im, W / 2 - 500, H * 0.27, 1000, 130, 1, '見上げる', appear(t, T[1]), col=TEAL)
    DD.card(im, W / 2 - 500, H * 0.27 + 170, 1000, 130, 2, 'にげる', appear(t, T[1] + 0.8), col=RED2)
    alpha_text(im, (W / 2, H * 0.27 + 400), '番号で コメントしてね', Fo(56), ICE, appear(t, T[2]), sw=3)
    if ln[k]['who'] == 'A': telop(im, ln[k]['ln'][1], ('一', '二', 'コメント', 'イギリス'), 1.0)
    return finish(im, src='影はイメージ。' + NIGHT)
def s_end(t, Tt, gt, L, ln):
    im = base('moon', t / Tt, 0.35, z0=1.1, z1=1.2, blur=6, blue=0.5); vignette(im, 0.6)
    DD.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
_HL = {}
def s_sting(t, Tt, gt, L, ln):
    if 'bg' not in _HL:
        p = next(p for p in PLAN if p[0] == 'hook'); _HL['bg'] = p[1](p[4] - 0.02, p[4], p[3] + p[4] - 0.02, p[5], p[5]).convert('RGB')
    return ST.sting(min(t, ST.DUR - 1e-3), _HL['bg'], W, H)
ORDER = [('hook', s_hook, 0.08, 0.5), ('sting', s_sting, 0, 0), ('quiz', s_quiz, 0.3, 0.9), ('leg1', s_leg1, 0.3, 0.9), ('leg2', s_leg2, 0.3, 0.9), ('leg3', s_leg3, 0.3, 0.8),
         ('ald', s_ald, 0.3, 0.6), ('more', s_more, 0.3, 0.6), ('liv', s_liv, 0.3, 0.7), ('hero', s_hero, 0.3, 0.9), ('ans', s_ans, 0.3, 0.9), ('now', s_now, 0.3, 0.9), ('outro', s_outro, 0.3, 0.8)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k, fn, pre, post in ORDER:
        if k == 'sting': out.append((k, fn, pre, off, ST.DUR, [])); off += ST.DUR; continue
        L, end = lines(k, pre); Tt = end + post; out.append((k, fn, pre, off, Tt, L)); off += Tt
    L, _ = lines('end', 0.5); out.append(('end', s_end, 0.5, off, ENDT, L)); off += ENDT
    return out, off
# ====================== ショート ======================
def short_frame(t, gt, L, T_END, thumb):
    k = cur(L, t); T = [x['t'] for x in L]
    if t >= T_END - 2.2:   # 最後：本編のサムネ
        im = night(gt, scroll=gt * 30); a = appear(t, T_END - 2.2, 0.3)
        tw = 900; th = int(tw * 9 / 16); tt = thumb.resize((tw, th)); x0 = (W - tw) // 2; y0 = 640
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x0 - 8, y0 - 8, x0 + tw + 8, y0 + th + 8), 18, fill=(255, 255, 255, int(255 * a)))
        if a > 0.5: im.paste(tt, (x0, y0))
        big(im, '続きは 本編で', a, 470, 110, WHITE); big(im, '▼ 関連動画から', a, y0 + th + 110, 70, RED2)
        return finish(im)
    if k <= 2:
        im = night(gt, scroll=gt * 70, seed=3); u = ((t * 0.45) % 1.0); x = W * (0.1 + 0.8 * u); y = H * 0.5 - math.sin(math.pi * u) * H * 0.18
        figure(im, x, y, 300, 1.0, gt, pose=1.0)
        alpha_text(im, (W / 2, 300), 'バネ足ジャック', Fo(110), WHITE, 1.0, sw=7)
        alpha_text(im, (W / 2, 470), '何年', Fo(170), RED2, 1.0, sw=8); alpha_text(im, (W / 2, 640), 'つかまらなかった？', Fo(100), WHITE, 1.0, sw=7)
        if k == 0: telop(im, L[0]['ln'][1], ('バネ足ジャック',), 1.0, size=64)
        elif k == 1: telop(im, L[1]['ln'][1], ('何年',), 1.0)
        return finish(im, src='影と街なみはイメージ。' + NIGHT)
    if k == 3:
        im = dark((14, 12, 20)); u = ease((t - T[3] - 0.1) / 1.0)
        timeline(im, t, T[3] - 0.3, 900, [(1837, 'ロンドン', WHITE), (1904, 'リバプール', AMBER)])
        big(im, f'{int(67 * u)}年', 1.0, 560, 260, RED2); telop(im, L[3]['ln'][1], ('六十七年',), 1.0)
        return finish(im, src='最初の目撃1837年〜最後のうわさ1904年（Wikipedia）')
    if k == 4:
        im = night(gt, seed=5, scroll=120); d = ImageDraw.Draw(im, 'RGBA'); gy = 1130; px = 215
        x = 300; hh = 1.7 * px; d.ellipse((x - hh * 0.07, gy - hh, x + hh * 0.07, gy - hh * 0.86), fill=(200, 205, 220, 255)); d.rounded_rectangle((x - hh * 0.1, gy - hh * 0.84, x + hh * 0.1, gy), 12, fill=(200, 205, 220, 255))
        alpha_text(im, (x, gy + 50), 'おとな 1.7m', Fo(46), WHITE, 1.0, sw=4)
        x = 720; wh = 2.7 * px * ease((t - T[4]) / 0.6); d.rectangle((x - 120, gy - wh, x + 120, gy), fill=(120, 90, 80, 255), outline=(200, 160, 140, 255), width=4)
        alpha_text(im, (x, gy + 50), '壁 2.7m', Fo(56), RED2, 1.0, sw=4)
        u = ease((t - T[4] - 0.4) / 1.3); figure(im, 480 + 500 * u, gy - 60 - (2.7 * px + 160) * math.sin(math.pi * u), 220, 1.0, gt, pose=1.0 if 0.05 < u < 0.95 else 0.2)
        big(im, '2.7mの壁を ひと跳び', 1.0, 330, 90, WHITE); telop(im, L[4]['ln'][1], ('二・七メートル',), 1.0)
        return finish(im, src='言い伝え（Wikipedia）。影はイメージ。' + NIGHT)
    if k <= 6:
        im = night(gt, moon=True, seed=9, scroll=200, col=(10, 16, 30)); flash(im, t, T[5] + 0.6, 0.5)
        u = ease((t - T[5] - 0.9) / 1.5); figure(im, W * (0.5 + 0.5 * u), H * 0.45 - math.sin(math.pi * u) * 300, 320, 1.0, gt, pose=1.0 if u > 0.02 else 0)
        big(im, '1877年 軍の基地', 1.0, 300, 80, WHITE)
        big(im, 'パン！' if t < T[5] + 1.6 else '効かない', appear(t, T[5] + 0.5, 0.1), 520, 150, AMBER if t < T[5] + 1.6 else RED2)
        if k == 5: telop(im, L[5]['ln'][1], ('撃っても', '効かなかった'), 1.0)
        return finish(im, src='言い伝え（Wikipedia）。絵はイメージ。' + NIGHT)
    im = base('pd2', (t - T[7]) / 3, 0.5, z0=1.2, z1=1.35, cy0=0.4, cy1=0.35, blue=0.2, sat=0.8)
    big(im, '正体は？', appear(t, T[7]), 400, 150, WHITE)
    if k == 8: im2 = night(gt, scroll=gt * 70, seed=3); im = Image.blend(im, im2, appear(t, T[8], 0.6)); figure(im, W * 0.5, H * 0.38, 300, appear(t, T[8]), gt)
    telop(im, L[k]['ln'][1], ('本編', '屋根の上'), 1.0)
    return finish(im, cap('pd2') if k == 7 else None)
if MODE == 'main': PLAN, TOTAL = plan()
if __name__ == '__main__':
    if MODE == 'main':
        P, total = PLAN, TOTAL
        if len(sys.argv) > 2 and sys.argv[2] == 'still':
            only = sys.argv[3] if len(sys.argv) > 3 else None
            for k, fn, pre, off, Tt, L in P:
                if only and k != only: continue
                us = [x['t'] + min(1.0, x['d'] * 0.7) for x in L] if L else [0.5]
                for j, u in enumerate(us):
                    fn(min(u, Tt - 0.01), Tt, off + u, L, L).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
            print('stills', total); sys.exit()
        if len(sys.argv) > 2 and sys.argv[2].startswith('r'):
            a_, b_ = map(int, sys.argv[2][1:].split(':')); part = 'r'
        else: part = int(sys.argv[2]) if len(sys.argv) > 2 else None
        json.dump({'scenes': [(k, off, Tt, [(x['who'], x['t'], x['d'], x['i']) for x in L]) for k, fn, pre, off, Tt, L in P], 'total': total}, open(f'{G}/main_plan.json', 'w'))
        n = int(round(total * 30)); rng_ = range(n) if part is None else (range(a_, b_) if part == 'r' else (range(0, n // 2) if part == 0 else range(n // 2, n)))
        p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
        if part == 'r': json.load(open(f'{G}/main_plan.json'))
        for i in rng_:
            gt = i / 30
            while idx + 1 < len(P) and gt >= P[idx + 1][3]: idx += 1
            k, fn, pre, off, Tt, L = P[idx]
            p.stdin.write(fn(gt - off, Tt, gt, L, L).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('main video', total)
    else:
        L, end = lines('short', 0.05); T_END = end + 2.6
        thumb = Image.open(f'{G}/thumb.jpg').convert('RGB') if os.path.exists(f'{G}/thumb.jpg') else Image.new('RGB', (1280, 720), (30, 30, 40))
        json.dump({'dur': T_END, 'lines': [(x['who'], x['t'], x['d'], x['i']) for x in L]}, open(f'{G}/s_meta.json', 'w'))
        if len(sys.argv) > 2 and sys.argv[2] == 'still':
            for j, u in enumerate([0.0] + [x['t'] + 0.6 for x in L] + [T_END - 1.0]):
                short_frame(u, u, L, T_END, thumb).convert('RGB').resize((540, 960)).save(f'{G}/still/s_{j}.jpg', quality=85)
            print('short stills', T_END); sys.exit()
        p = R.writer(f'{G}/s_video.mp4', W, H)
        for i in range(int(round(T_END * 30))):
            gt = i / 30; p.stdin.write(short_frame(gt, gt, L, T_END, thumb).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('short video', T_END)
