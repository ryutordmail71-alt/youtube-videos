"""平らな地球は、何秒で丸くなる？：本編の場面（python3 cscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/flt'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は目安）'
WHITE = (255, 255, 255); RED2 = (255, 70, 60); ORG = (255, 150, 70); LIME = (150, 230, 120); TEAL = (110, 220, 200); BLUE = (120, 180, 255); ICEC = (200, 230, 255)
CRED = {c['file']: c for c in json.load(open(f'{G}/ph/credits.json'))}
def cap(n):
    c = CRED.get(n)
    if not c: return None
    if c['license'] == 'Public Domain': return f"写真：{c['creator']}"
    return f"写真：{(c.get('creator') or '?')[:24]}（{c['license'].strip()}）"
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, bright=0.8, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, t / max(Tt, 1), bright=bright, **kw).copy()
# 星空の背景
_SKY = None
def space(t=0.0):
    global _SKY
    if _SKY is None:
        rng = np.random.default_rng(5); im = R.darkbg(W, H, (10, 14, 30)).copy().convert('RGB'); d = ImageDraw.Draw(im)
        for _ in range(500):
            x, y = rng.random() * W, rng.random() * H; r = rng.random() ** 3 * 2.2 + 0.4; c = int(120 + 135 * rng.random())
            d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 20)))
        _SKY = im
    return _SKY.copy()
def box(im, x, y, w, h, a, col=ORG, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(8, 12, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=WHITE, bcol=ORG, center=False, cx=None):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
_RD = {}
def roundph(name, r, tint=None):
    k = (name, r, tint)
    if k not in _RD:
        im = Image.open(f'{G}/ph/{name}').convert('RGB')
        if name == 'earth.jpg':
            g_ = np.asarray(im.convert('L')); ys, xs = np.where(g_ > 45); im = im.crop((xs.min() + 3, ys.min() + 3, xs.max() - 3, ys.max() - 3))
        s = min(im.size); im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((2 * r, 2 * r), Image.LANCZOS)
        if tint: im = fire(im, tint)
        m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255); _RD[k] = (im, m)
    return _RD[k]
def put_round(im, name, cx, cy, r, a=1.0, ring=WHITE, tint=None):
    if a <= 0.01: return
    p, m = roundph(name, int(r), tint); d = ImageDraw.Draw(im, 'RGBA')
    if ring: d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=ring + (int(255 * a),))
    im.paste(p, (int(cx - r), int(cy - r)), m.point(lambda v: int(v * a)))
def fire(im, k=1.0):
    """地球の写真を、とけた火の玉の色に"""
    g = np.asarray(im.convert('L')).astype(np.float32) / 255
    r = np.clip(80 + 200 * g ** 0.7 + 40, 0, 255); gg = np.clip(20 + 190 * g ** 1.6, 0, 255); b = np.clip(10 + 80 * g ** 3, 0, 255)
    f = np.stack([r, gg, b], 2); o = np.asarray(im.convert('RGB')).astype(np.float32); k = float(k)
    return Image.fromarray(np.clip(o * (1 - k) + f * k, 0, 255).astype(np.uint8))
def earthball(im, cx, cy, r, a=1.0, heat=0.0, t=0.0):
    """本物の地球の写真の球。heat=0〜1 で真っ赤に光る"""
    if a <= 0.01: return
    if heat > 0.02:
        R.glow(im, cx, cy, r * (1.5 + 0.05 * math.sin(t * 3)), (255, 110, 40), int(170 * heat * a))
    else: R.glow(im, cx, cy, r * 1.25, (90, 150, 255), int(70 * a))
    p, m = roundph('earth.jpg', int(r))
    if heat > 0.02:
        hk = round(heat, 1); key = ('fire', int(r), hk)
        if key not in _RD: _RD[key] = fire(p, hk)
        p = _RD[key]
    im.paste(p, (int(cx - r), int(cy - r)), m.point(lambda v: int(v * a)))
def arrow(d, x0, y0, x1, y1, col, w=8, hw=24):
    d.line((x0, y0, x1, y1), fill=col, width=w); ang = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1 + hw * math.cos(ang), y1 + hw * math.sin(ang)), (x1 + hw * math.cos(ang + 2.4), y1 + hw * math.sin(ang + 2.4)), (x1 + hw * math.cos(ang - 2.4), y1 + hw * math.sin(ang - 2.4))], fill=col)
def counter(t, t0, d, v0, v1): return v0 + (v1 - v0) * ease((t - t0) / d)
def stamp(im, cx, cy, s, col, a, size=120, rot=-8):
    if a <= 0.01: return
    f = Fo(size); bb = f.getbbox(s); w, h = bb[2] + 80, bb[3] + 60
    L = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 24, outline=col + (255,), width=12); d.text((w / 2 + 20, h / 2 + 20), s, font=f, fill=col + (255,), anchor='mm')
    sc = 1 + 0.6 * (1 - ease(a)); L = L.rotate(rot, expand=True, resample=Image.BICUBIC); L = L.resize((int(L.width * sc), int(L.height * sc)))
    L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, a * 1.5)))); im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
# ---- N体計算の結果（ふちから真ん中へ落ちる）----
SN = json.load(open(f'{G}/snaps.json')); ST = np.array([s[0] for s in SN]); SP = [np.array(s[1], np.float32) for s in SN]
P0 = SP[0]; _tex = np.asarray(S.flatmap(400).convert('RGB')).astype(np.uint8)
def _col(p):
    r = np.hypot(p[:, 0], p[:, 1]) / 20000.0; ang = np.arctan2(p[:, 0], p[:, 1])
    x = np.clip((200 + 199 * r * np.sin(ang)).astype(int), 0, 399); y = np.clip((200 + 199 * r * np.cos(ang)).astype(int), 0, 399)
    c = _tex[y, x]; c[r > 0.9] = (236, 242, 250); return c
PCOL = _col(P0)
def snap_at(ts):
    if ts <= 0: return P0
    if ts >= ST[-1]: return SP[-1]
    i = np.searchsorted(ST, ts)
    if i == 0: u = ts / ST[0]; return P0 + (SP[0] - P0) * u
    u = (ts - ST[i - 1]) / (ST[i] - ST[i - 1]); return SP[i - 1] + (SP[i] - SP[i - 1]) * u
def particles(im, ts, cx, cy, rx, ratio=0.42, rot=0.0, heat=0.0, size=7):
    p = snap_at(ts); a = math.radians(rot); x = p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a); y = p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)
    sx = cx + x / 20000 * rx; sy = cy + y / 20000 * rx * ratio; order = np.argsort(sy); d = ImageDraw.Draw(im)
    col = PCOL.astype(np.float32)
    if heat > 0: col = col * (1 - heat) + np.array((255, 120, 40), np.float32) * heat
    for i in order:
        c = tuple(int(v) for v in col[i]); d.ellipse((sx[i] - size, sy[i] - size * 0.8, sx[i] + size, sy[i] + size * 0.8), fill=c)
def clock(im, ts, a, x=1640, y=170):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); r = 95
    d.ellipse((x - r, y - r, x + r, y + r), fill=(8, 12, 20, int(220 * a)), outline=WHITE + (int(255 * a),), width=6)
    ang = ts / 3600 * 2 * math.pi; d.line((x, y, x + r * 0.8 * math.sin(ang), y - r * 0.8 * math.cos(ang)), fill=RED2 + (int(255 * a),), width=8)
    ang2 = ts / 43200 * 2 * math.pi; d.line((x, y, x + r * 0.5 * math.sin(ang2), y - r * 0.5 * math.cos(ang2)), fill=WHITE + (int(255 * a),), width=10)
    alpha_text(im, (x, y + r + 50), f'{int(ts):,}秒', Fo(64), WHITE, a, sw=4)
    alpha_text(im, (x, y + r + 115), f'（{int(ts // 60)}分）', Fo(40), GREY, a, sw=2)
# ---- 横から見た円盤の断面（坂の角度）----
TILT = [(0, 0.0), (2500, 3.7), (5000, 7.5), (6000, 9.0), (10000, 16.1), (15000, 28.2), (18000, 41.2), (19500, 56.4), (20000, 70.8)]
def tilt_at(km): return float(np.interp(km, [k for k, _ in TILT], [v for _, v in TILT]))
def section(im, a, y=560, x0=120, x1=1800, marks=(), water=0.0):
    """左＝北極（真ん中）、右＝ふち。厚さは見やすく強調"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.rectangle((x0, y, x1, y + 90), fill=(120, 86, 60, A)); d.rectangle((x0, y, x1, y + 14), fill=(104, 150, 82, A))
    d.rectangle((x1 - 120, y - 6, x1, y + 14), fill=(236, 242, 250, A))
    if water > 0:
        wl = (x1 - x0) * 0.42 * water; d.ellipse((x0 - wl, y - 70 * water, x0 + wl, y + 30), fill=(40, 110, 200, int(220 * a))); d.rectangle((x0 - 10, y - 80, x0, y + 100), fill=(0, 0, 0, 0))
    alpha_text(im, (x0, y + 150), '北極（真ん中）', Fo(42), WHITE, a, anchor='lm', sw=3)
    alpha_text(im, (x1, y + 150), 'ふち（南極の氷）', Fo(42), ICEC, a, anchor='rm', sw=3)
    for km, ta in marks:
        if ta <= 0.01: continue
        x = x0 + (x1 - x0) * km / 20000; ang = math.radians(tilt_at(km)); L = 210
        dd = ImageDraw.Draw(im, 'RGBA')
        arrow(dd, x, y - 250, x - L * math.sin(ang), y - 250 + L * math.cos(ang), RED2 + (int(255 * ta),), 10, 30)
        # 人（棒人間ではなく、重力の向きに立つ丸と胴）
        hx, hy = x - 0, y - 4; ux, uy = math.sin(ang), -math.cos(ang)
        dd.line((hx, hy, hx + ux * 130, hy + uy * 130), fill=WHITE + (int(255 * ta),), width=22)
        dd.ellipse((hx + ux * 165 - 32, hy + uy * 165 - 32, hx + ux * 165 + 32, hy + uy * 165 + 32), fill=WHITE + (int(255 * ta),))
        alpha_text(im, (x, y - 300), f'{tilt_at(km):.0f}度', Fo(56), ORG, ta, sw=4)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = space(); earthball(im, W / 2, H / 2, 330, 1.0, 1.0, t)
        alpha_text(im, (W / 2, H / 2), '火の玉', Fo(200), WHITE, 1.0, sw=8); return finish(im, gt)
    t2 = at('hook', '答えは', pre); t3 = at('hook', 'でも', pre); t4 = at('hook', '丸くなった、', pre)
    im = space(t); rot = t * 6
    if t < t3:
        S.disk(im, W / 2, 700, 740 + 16 * t, 0.34, 46, rot)
        alpha_text(im, (W / 2, 140), '平らな地球は', Fo(110), WHITE, appear(t, 0.3), sw=6)
        alpha_text(im, (W / 2, 300), '何秒で 丸くなる？', Fo(150), RED2, appear(t, 0.8), sw=7)
        if t > t2: fact(im, '答えは 思ったより ずっと短い', appear(t, t2), 0, 1000, 56, WHITE, ORG, center=True)
        return finish(im, gt)
    u = ease((t - t3) / 1.5); S.disk(im, W / 2, 700, 740, 0.34, 46, rot, a=1 - u * 0.75)
    earthball(im, W / 2, 560, 300 * u + 1, u, ease((t - t4) / 1.0), t)
    alpha_text(im, (W / 2, 140), '本当に怖いのは', Fo(130), RED2, appear(t, t3), sw=7)
    alpha_text(im, (W / 2, 960), '丸くなった そのあと', Fo(100), WHITE, appear(t, t4), sw=6)
    return finish(im, gt, caption=cap('earth.jpg') if u > 0.3 else None)
def s_rule(t, Tt, gt, pre):
    t1 = at('rule', '形は', pre); t2 = at('rule', '真ん中', pre); t3 = at('rule', 'ふちが', pre); t4 = at('rule', '直径は', pre); t5 = at('rule', '厚さは', pre); t6 = at('rule', '数字は', pre)
    im = space(t); d = ImageDraw.Draw(im, 'RGBA'); cx, cy, rx, ra = 860, 600, 640, 0.4
    if t < t1:
        alpha_text(im, (W / 2, 120), 'ルール', Fo(110), WHITE, appear(t, 0.05), sw=6)
        earthball(im, 560, 600, 260, 1 - appear(t, t1 - 0.8, 0.8))
        alpha_text(im, (1180, 450), '地球と同じ', Fo(80), WHITE, appear(t, 0.5), anchor='lm', sw=4)
        alpha_text(im, (1180, 600), '重さ・岩の量', Fo(100), ORG, appear(t, 0.9), anchor='lm', sw=5)
        alpha_text(im, (1180, 760), '→ 平らな円盤に', Fo(80), WHITE, appear(t, 1.6), anchor='lm', sw=4)
        return finish(im, gt, caption=cap('earth.jpg'))
    S.disk(im, cx, cy, rx * appear(t, t1, 0.8) + 1, ra, 34, t * 3)
    alpha_text(im, (W / 2, 90), 'よく描かれる「平らな地球」の地図', Fo(70), WHITE, appear(t, t1), sw=4)
    if t > t2:
        a = appear(t, t2); d.ellipse((cx - 14, cy - 10, cx + 14, cy + 10), fill=RED2 + (int(255 * a),)); arrow(d, cx + 170, cy - 210, cx + 22, cy - 18, WHITE + (int(255 * a),), 6, 20)
        alpha_text(im, (cx + 180, cy - 230), '北極（真ん中）', Fo(54), WHITE, a, anchor='lm', sw=4)
    if t > t3:
        a = appear(t, t3); put_round(im, 'ice1.jpg', 1640, 300, 150, a, ICEC)
        alpha_text(im, (1640, 500), 'ふち＝南極の氷の壁', Fo(46), ICEC, a, sw=3)
    if t > t4:
        a = appear(t, t4); yy = cy + rx * ra + 80; arrow(d, cx, yy, cx + rx, yy, WHITE + (int(255 * a),), 6, 20); arrow(d, cx, yy, cx - rx, yy, WHITE + (int(255 * a),), 6, 20)
        alpha_text(im, (cx, yy + 60), '直径 約4万km', Fo(64), WHITE, a, sw=4)
    if t > t5: fact(im, '厚さ 約860km', appear(t, t5), 1400, 700, 60, WHITE, ORG)
    if t > t6: fact(im, '数字は 実データをもとにした目安', appear(t, t6), 1230, 860, 40, WHITE, TEAL)
    return finish(im, gt, caption=cap('ice1.jpg') if t > t3 else None, src='地球の重さ 約60垓トン・体積 約1兆800億km³ をそのまま円盤に')
OPTS = ['1万年', '1年', '1日もかからない']
def s_q1(t, Tt, gt, pre):
    im = space(t); S.disk(im, W / 2, 700, 820, 0.3, 30, t * 3, a=0.35, glow=False)
    alpha_text(im, (W / 2, 150), '予想：丸くなるまでの時間は？', Fo(90), WHITE, appear(t, 0.05), sw=5)
    ts = [at('q1', '一、', pre), at('q1', '二、', pre), at('q1', '三、', pre)]
    for i in range(3):
        a = appear(t, ts[i])
        if a <= 0: continue
        x = W / 2 + (i - 1) * 580; box(im, x - 250, 380, 500, 330, a, [BLUE, ORG, RED2][i], 30)
        alpha_text(im, (x, 470), str(i + 1), BE(140), [BLUE, ORG, RED2][i], a, sw=0)
        alpha_text(im, (x, 620), OPTS[i], Fo(62 if i < 2 else 48), WHITE, a, sw=3)
    return finish(im, gt)
def s_center(t, Tt, gt, pre):
    t1 = at('center', '体が', pre); t2 = at('center', '重力は', pre); t3 = at('center', '体重', pre); t4 = at('center', '月の', pre)
    im = base('flat1.jpg', t, Tt, 0.75, z0=1.0, z1=1.15)
    alpha_text(im, (W / 2, 110), '北極（円盤の真ん中）に立つと', Fo(80), WHITE, appear(t, 0.1), sw=5)
    if t > t2:
        g = counter(t, t2 + 0.2, 1.0, 1.0, 0.2); alpha_text(im, (520, 420), '重力', Fo(70), WHITE, appear(t, t2), sw=4)
        alpha_text(im, (520, 560), f'{g:.1f}倍', Fo(130), RED2, appear(t, t2), sw=6); alpha_text(im, (520, 690), '（今の約5分の1）', Fo(48), WHITE, appear(t, t2 + 0.8), sw=3)
    if t > t3:
        v = counter(t, t3 + 0.5, 1.2, 60, 12); alpha_text(im, (1380, 420), '体重', Fo(70), WHITE, appear(t, t3), sw=4)
        alpha_text(im, (1380, 570), f'{v:.0f}kg', Fo(170), BLUE if v < 59 else WHITE, appear(t, t3), sw=6)
    if t > t4: fact(im, '月の重力（約0.17倍）より 少し強いくらい', appear(t, t4), 0, 900, 56, WHITE, TEAL, center=True)
    if t < t2: fact(im, '体が 軽い！', appear(t, t1), 0, 520, 110, WHITE, BLUE, center=True)
    return finish(im, gt, caption=cap('flat1.jpg'), src='一様な円盤（厚さ約860km・密度 約5.5g/cm³）の重力を計算した目安。写真はイメージ（ボリビアのウユニ塩湖）')
def s_why(t, Tt, gt, pre):
    t1 = at('why', '丸い地球', pre); t2 = at('why', 'でも円盤', pre); t3 = at('why', '足の下に', pre) if '足の下にあるのは' in C.NAR['why'] else t2
    t3 = at('why', '足の下にあるのは', pre)
    im = space(t); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), 'なぜ 軽い？', Fo(90), WHITE, appear(t, 0.05), sw=5)
    a1 = appear(t, min(t1, 0.3)); earthball(im, 480, 540, 250, a1)
    if a1 > 0:
        for k in range(8):
            ang = k * math.pi / 4 + 0.3; arrow(d, 480 + 360 * math.cos(ang), 540 + 360 * math.sin(ang), 480 + 280 * math.cos(ang), 540 + 280 * math.sin(ang), WHITE + (int(220 * a1),), 6, 18)
        alpha_text(im, (480, 850), '丸い地球：重さが 足の下にまとまる', Fo(40), WHITE, a1, sw=3)
    a2 = appear(t, t2)
    if a2 > 0:
        S.disk(im, 1420, 560, 420, 0.22, 12, 0, a=a2, glow=False)
        for k in range(7):
            x = 1420 + (k - 3) * 130; arrow(d, x, 400, x + (1420 - x) * 0.25, 480, WHITE + (int(200 * a2),), 5, 16)
        alpha_text(im, (1420, 760), '円盤：重さが 横に4万km', Fo(48), WHITE, a2, sw=3)
    if t > t3: fact(im, '足の下は 厚さ860kmの うすい板だけ', appear(t, t3), 0, 975, 58, WHITE, ORG, center=True)
    return finish(im, gt, caption=cap('earth.jpg'))
def s_walk(t, Tt, gt, pre):
    t1 = at('walk', '北極から', pre); t2 = at('walk', '重力が', pre); t3 = at('walk', '九度', pre); t4 = at('walk', '赤道', pre)
    if t < t2:
        im = space(t); S.disk(im, W / 2, 620, 760, 0.4, 30, 0)
        p = S.flatmap(1600); tx, ty = S.disk_pt(W / 2, 620, 760, 0.4, (90 - 35.7) / 180, 139.7, 0)
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t1)
        d.line((W / 2, 620, tx, ty), fill=RED2 + (int(255 * a),), width=6); d.ellipse((tx - 16, ty - 16, tx + 16, ty + 16), fill=RED2 + (int(255 * a),))
        alpha_text(im, (W / 2, 110), '南へ 歩いてみる', Fo(90), WHITE, appear(t, 0.1), sw=5)
        alpha_text(im, (tx + 40, ty - 60), '東京 あたり（約6,000km）', Fo(52), WHITE, a, anchor='lm', sw=4)
        return finish(im, gt, src='平らな地球の地図では、北極から南へ1度で約111km')
    im = base('road1.jpg', t - t2, Tt - t2, 0.45, blur=2, z0=1.05, z1=1.2) if t < t4 else R.darkbg(W, H, (14, 20, 34)).copy().convert('RGB')
    alpha_text(im, (W / 2, 100), '重力が 真ん中へ ななめに引っぱる', Fo(76), WHITE, appear(t, t2), sw=5)
    section(im, 1.0, marks=[(6000, appear(t, t3)), (10000, appear(t, t4))])
    alpha_text(im, (120 + 1680 * 6000 / 20000, 760), '東京あたり', Fo(40), WHITE, appear(t, t3), sw=3)
    alpha_text(im, (120 + 1680 * 10000 / 20000, 760), '赤道あたり', Fo(40), WHITE, appear(t, t4), sw=3)
    if t > t3: fact(im, '平らな地面が 坂道に感じる', appear(t, t3 + 0.4), 0, 930, 56, WHITE, ORG, center=True)
    return finish(im, gt, caption=cap('road1.jpg') if t < t4 else None, src='赤い矢印＝重力の向き（計算の目安）。円盤の厚さは見やすく強調')
def s_edge(t, Tt, gt, pre):
    t1 = at('edge', '一万八千', pre); t2 = at('edge', 'ふちでは', pre); t3 = at('edge', 'もう', pre); t4 = at('edge', '海の水', pre)
    if t < t4:
        im = R.darkbg(W, H, (14, 20, 34)).copy().convert('RGB') if t < t3 else base('ice2.jpg', t - t3, t4 - t3 + 1, 0.4, blur=2, z0=1.05, z1=1.15)
        alpha_text(im, (W / 2, 100), 'ふちに近づくほど 急な坂に', Fo(80), WHITE, appear(t, 0.1), sw=5)
        section(im, 1.0, marks=[(6000, 0.5), (10000, 0.5), (18000, appear(t, t1)), (20000, appear(t, t2))])
        if t > t3: stamp(im, W / 2 + 200, 900, 'もう 壁', RED2, appear(t, t3, 0.35), 110)
        return finish(im, gt, caption=cap('ice2.jpg') if t > t3 else None, src='赤い矢印＝重力の向き（計算の目安）')
    im = R.darkbg(W, H, (10, 18, 34)).copy().convert('RGB')
    alpha_text(im, (W / 2, 100), '海の水も 坂を流れて 真ん中へ', Fo(80), WHITE, appear(t, t4), sw=5)
    section(im, 1.0, water=ease((t - t4) / 3.0))
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(6):
        u = ((t * 0.5 + k / 6) % 1.0); x = 1700 - u * 1300; d.ellipse((x - 14, 540 - 10, x + 14, 540 + 10), fill=(80, 150, 240, 220))
    if t > at('edge', '北極は', pre): fact(im, '北極は 深い海の底に', appear(t, at('edge', '北極は', pre)), 0, 860, 70, WHITE, BLUE, center=True)
    return finish(im, gt, src='水は低いほう（重力の向き）へ流れる：単純化した絵')
def s_law(t, Tt, gt, pre):
    t1 = at('law', '土星の月', pre); t2 = at('law', '同じ土星', pre); t3 = at('law', '直径九百', pre); t4 = at('law', '境目は', pre)
    im = space(t); alpha_text(im, (W / 2, 110), '大きい天体は 自分の重さで 丸くなる', Fo(76), WHITE, appear(t, 0.1), sw=5)
    items = [('hyperion2.jpg', t1, 'ヒペリオン', '約270km', 'ジャガイモ形'), ('mimas.jpg', t2, 'ミマス', '約400km', 'ほぼ丸い'), ('ceres4.jpg', t3, 'ケレス', '約940km', 'きれいな丸')]
    for i, (ph, ts, nm, sz, sh) in enumerate(items):
        a = appear(t, ts)
        if a <= 0: continue
        x = W / 2 + (i - 1) * 580; put_round(im, ph, x, 470, 200, a, None)
        alpha_text(im, (x, 730), nm, Fo(64), WHITE, a, sw=4); alpha_text(im, (x, 820), sz, Fo(56), ORG, a, sw=3); alpha_text(im, (x, 900), sh, Fo(46), [RED2, LIME, LIME][i], a, sw=3)
    if t > t4: fact(im, '境目は だいたい 数百km', appear(t, t4), 0, 1000, 56, WHITE, RED2, center=True)
    c = 'hyperion2.jpg' if t < t2 else ('mimas.jpg' if t < t3 else 'ceres4.jpg')
    return finish(im, gt, caption=cap(c))
def s_law2(t, Tt, gt, pre):
    t1 = at('law2', '境目の', pre); t2 = at('law2', '岩の強さ', pre)
    im = space(t); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), '平らな地球の直径 約4万km', Fo(84), WHITE, appear(t, 0.1), sw=5)
    S.disk(im, W / 2, 560, 860, 0.12, 10, t * 3, a=appear(t, 0.3), glow=False)
    a = appear(t, t1); x0 = W / 2 - 860
    if a > 0:
        d.rectangle((x0, 700, x0 + 1720 / 100, 760), fill=RED2 + (int(255 * a),)); alpha_text(im, (x0 + 40, 730), '← 丸くなる境目（約400km）', Fo(48), RED2, a, anchor='lm', sw=3)
        alpha_text(im, (W / 2, 860), 'およそ 100倍', Fo(110), ORG, appear(t, t1 + 0.4), sw=5)
    if t > t2: fact(im, '岩の強さでは 形を保てない', appear(t, t2), 0, 1000, 56, WHITE, RED2, center=True)
    return finish(im, gt)
COLLAPSE_END = 4200.0
def s_collapse(t, Tt, gt, pre):
    t0 = at('collapse', 'ふちの岩', pre); t2 = at('collapse', '三十分', pre); t3 = at('collapse', 'でも', pre); t4 = at('collapse', '最後は', pre); t5 = at('collapse', '新幹線', pre)
    # 時計：ナレーションに合わせて 0 → 30分 → 4200秒
    if t < t2: ts = 1800 * ease((t - 0.6) / max(0.1, t2 - 0.6)) * 0.95
    else: ts = 1800 + (COLLAPSE_END - 1800) * ease((t - t2) / max(0.1, Tt - t2 - 0.8))
    im = space(t); particles(im, ts, 860, 600, 760, 0.42, 20 + t * 2)
    alpha_text(im, (W / 2, 80), '時計 スタート', Fo(74), WHITE, appear(t, 0.05), sw=4)
    clock(im, ts, appear(t, 0.2))
    if t > t2 and ts < 2400: fact(im, '30分：まだ 約4,000km（全体の5分の1）', appear(t, t2), 0, 950, 50, WHITE, BLUE, center=True)
    if t > t4: fact(im, '最後は 秒速10km近く', appear(t, t4), 1100, 760, 60, WHITE, RED2)
    if t > t5: fact(im, '新幹線の 約100倍', appear(t, t5), 1100, 900, 56, WHITE, ORG)
    return finish(im, gt, src='1,500個の岩のかたまりで、重力だけを計算（N体計算・目安）。色はもとの地図の場所')
def s_answer(t, Tt, gt, pre):
    t1 = at('answer', 'ふちの岩', pre); t2 = at('answer', '四千三百', pre); t3 = at('answer', '一時間', pre); t4 = at('answer', '正解は', pre); t5 = at('answer', '円盤は', pre)
    im = space(t)
    if t < t5:
        ts = COLLAPSE_END + 100 * ease(t / 2.0); particles(im, ts, 600, 600, 760, 0.42, 20 + t * 2)
        clock(im, 4300 if t > t2 else ts, 1.0, 600, 190)
        alpha_text(im, (1380, 200), '答え', Fo(90), WHITE, appear(t, 0.05), sw=5)
        alpha_text(im, (1380, 420), '約4,300秒', Fo(150), RED2, appear(t, t2), sw=7)
        alpha_text(im, (1380, 580), '＝ 1時間と少し', Fo(80), WHITE, appear(t, t3), sw=4)
        if t > t4: stamp(im, 1380, 800, '正解 3', LIME, appear(t, t4, 0.35), 110)
        return finish(im, gt, src='ふちの岩が真ん中に届くまで（N体計算の目安。かたまりがぶつかったあとの動きは単純化）')
    u = ease((t - t5) / 2.5); particles(im, COLLAPSE_END + 100, W / 2, 560, 760 * (1 - u * 0.6), 0.42 + 0.5 * u, 0)
    earthball(im, W / 2, 560, 300 * u + 1, u, 0.0, t)
    alpha_text(im, (W / 2, 120), '1日もかからずに くずれて', Fo(80), WHITE, appear(t, t5), sw=5)
    alpha_text(im, (W / 2, 960), '丸い玉に まとまっていく', Fo(90), ORG, appear(t, t5 + 1.2), sw=5)
    return finish(im, gt, caption=cap('earth.jpg') if u > 0.3 else None)
def s_rh(t, Tt, gt, pre):
    im = space(t); earthball(im, W / 2, 600, 330, 1.0, ease((t - 0.8) / 1.6), t)
    alpha_text(im, (W / 2, 140), 'でも 本当に怖いのは', Fo(110), RED2, appear(t, 0.1), sw=6)
    alpha_text(im, (W / 2, 1000), '丸くなった そのあと', Fo(90), WHITE, appear(t, at('rh', '丸く', pre)), sw=5)
    return finish(im, gt, caption=cap('earth.jpg'))
def s_heat(t, Tt, gt, pre):
    t1 = at('heat', 'このとき', pre); t2 = at('heat', '恐竜', pre); t3 = at('heat', '太陽', pre)
    im = space(t)
    if t < t1:
        particles(im, 3600 + 600 * ease(t / max(1, t1)), W / 2, 600, 760, 0.42, 10, heat=ease(t / max(1, t1)))
        alpha_text(im, (W / 2, 120), '秒速10km近くで ぶつかり合う', Fo(86), WHITE, appear(t, 0.1), sw=5)
        return finish(im, gt)
    earthball(im, 560, 580, 330, 1.0, 1.0, t)
    alpha_text(im, (1300, 230), 'このとき出る熱', Fo(76), WHITE, appear(t, t1), sw=4)
    if t > t2: alpha_text(im, (1300, 400), '恐竜をほろぼした 隕石の', Fo(58), WHITE, appear(t, t2), sw=3); alpha_text(im, (1300, 540), '約3億倍', Fo(150), RED2, appear(t, t2 + 0.5), sw=7)
    if t > t3: fact(im, '太陽が 約4日で出す光と 同じくらい', appear(t, t3), 1300 - 450, 800, 50, WHITE, ORG)
    return finish(im, gt, caption=cap('earth.jpg'), src='円盤と球の重力のエネルギーの差 約1.2×10の32乗J（目安）。隕石は約4×10の23乗J、太陽の光は1秒に約3.8×10の26乗J')
def s_heat2(t, Tt, gt, pre):
    t1 = at('heat2', '岩は', pre); t2 = at('heat2', '海の水', pre); t3 = at('heat2', '丸くなった', pre)
    if t < t3:
        im = base('lava5.jpg' if t < t2 else 'lava7.jpg', t, Tt, 0.85 if t < t2 else 1.0, z0=1.0, z1=1.15)
        alpha_text(im, (W / 2, 120), '地球全体を 約2万度 温めるほどの熱', Fo(76), WHITE, appear(t, 0.1), sw=5)
        if t > t1: fact(im, '岩 → とけて マグマの海に', appear(t, t1), 0, 780, 66, WHITE, RED2, center=True)
        if t > t2: fact(im, '海の水 → すべて 蒸発', appear(t, t2), 0, 940, 66, WHITE, ORG, center=True)
        return finish(im, gt, caption=cap('lava5.jpg' if t < t2 else 'lava7.jpg'), src='温度は、熱を岩にならした単純な目安（1kgを1度上げるのに約1,000J）。写真はハワイの溶岩（イメージ）')
    im = space(t); earthball(im, W / 2, 560, 360, 1.0, 1.0, t)
    alpha_text(im, (W / 2, 1000), '真っ赤に光る 火の玉', Fo(100), RED2, appear(t, t3), sw=6)
    return finish(im, gt, caption=cap('earth.jpg'), src='画像は写真を加工したイメージ')
def s_real(t, Tt, gt, pre):
    t1 = at('real', '岩が集まって', pre); t2 = at('real', 'いまの', pre)
    if t < t2:
        im = space(t); d = ImageDraw.Draw(im, 'RGBA')
        earthball(im, 520, 560, 260, 1.0, 1.0, t)
        alpha_text(im, (W / 2, 110), '本物の地球も 生まれたばかりのころは', Fo(76), WHITE, appear(t, 0.1), sw=5)
        alpha_text(im, (520, 860), '約45億年前', Fo(70), ORG, appear(t, 0.6), sw=4); alpha_text(im, (520, 945), 'とけた岩の海（マグマの海）', Fo(50), WHITE, appear(t, 1.0), sw=3)
        a = appear(t, t1)
        if a > 0:
            arrow(d, 850, 560, 1150, 560, WHITE + (int(255 * a),), 10, 30); alpha_text(im, (1000, 470), '冷えていく', Fo(46), WHITE, a, sw=3)
            earthball(im, 1450, 560, 260 * (0.6 + 0.4 * a), a)
            alpha_text(im, (1450, 860), 'いま', Fo(70), BLUE, a, sw=4); alpha_text(im, (1450, 945), '岩が集まって丸くなるときの熱', Fo(44), WHITE, a, sw=3)
        return finish(im, gt, caption=cap('earth.jpg'), src='左は写真を加工したイメージ')
    im = base('limb.jpg', t - t2, Tt - t2, 0.85, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 160), 'いまの丸い地球は', Fo(90), WHITE, appear(t, t2), sw=5)
    alpha_text(im, (W / 2, 320), 'その熱が 冷めた姿', Fo(120), ICEC, appear(t, t2 + 1.0), sw=6)
    return finish(im, gt, caption=cap('limb.jpg'))
def s_outro(t, Tt, gt, pre):
    t1 = at('outro', '本当に', pre); t2 = at('outro', 'もし', pre); t3 = at('outro', 'コメント', pre)
    if t < t2:
        im = space(t); earthball(im, 400, 560, 250, 1.0, 1.0, t)
        alpha_text(im, (1180, 260), '平らな地球は', Fo(70), WHITE, appear(t, 0.1), sw=4); alpha_text(im, (1180, 400), '約4,300秒で 丸くなる', Fo(90), ORG, appear(t, 0.5), sw=5)
        if t > t1: alpha_text(im, (1180, 600), '本当に怖いのは そのときの熱', Fo(64), WHITE, appear(t, t1), sw=4); alpha_text(im, (1180, 750), '隕石の 約3億倍', Fo(110), RED2, appear(t, t1 + 0.8), sw=6)
        return finish(im, gt, caption=cap('earth.jpg'))
    im = R.darkbg(W, H, (12, 18, 32)).copy().convert('RGB')
    alpha_text(im, (W / 2, 110), '平らな地球に住むなら、どっち？', Fo(86), WHITE, appear(t, t2), sw=5)
    for i, (ph, l1, l2, col) in enumerate((('flat1.jpg', 'A  北極', '体重が5分の1', BLUE), ('ice2.jpg', 'B  ふち', '70度の坂＝壁', ICEC))):
        x = W / 2 + (i * 2 - 1) * 440; a = appear(t, t2 + 0.6 + i * 0.6); put_round(im, ph, x, 500, 230, a, col)
        alpha_text(im, (x, 810), l1, Fo(80), col, a, sw=4); alpha_text(im, (x, 910), l2, Fo(54), WHITE, a, sw=3)
    alpha_text(im, (W / 2, 1010), 'コメントで 教えてね', Fo(56), ORG, appear(t, t3), sw=3)
    return finish(im, gt)
def s_end(t, Tt, gt, pre):
    im = base('limb.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('rule', s_rule, 0.3, 0.6), ('q1', s_q1, 0.3, 1.6), ('center', s_center, 0.3, 0.8), ('why', s_why, 0.3, 0.8), ('walk', s_walk, 0.3, 0.8),
         ('edge', s_edge, 0.3, 0.9), ('law', s_law, 0.3, 0.8), ('law2', s_law2, 0.3, 0.8), ('collapse', s_collapse, 0.3, 1.0), ('answer', s_answer, 0.3, 1.2), ('rh', s_rh, 0.3, 0.6),
         ('heat', s_heat, 0.3, 0.9), ('heat2', s_heat2, 0.3, 0.9), ('real', s_real, 0.3, 0.9), ('outro', s_outro, 0.3, 1.0)]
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
            for j, u in enumerate((0.1, 0.3, 0.5, 0.7, 0.92)):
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
