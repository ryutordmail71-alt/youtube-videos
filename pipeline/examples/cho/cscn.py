"""1兆円を1万円札で積むと：本編（python3 cscn.py main [still [key]] / main 0|1）
画面は横から見た景色。1万円札の束が止まらずに積み上がり、カメラは束のてっぺんを追いながら引いていく。
左に金額・高さ・重さのメーター、右に「10倍ごとの目盛り」。"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/cho/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/cho'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（1万円札1枚＝厚さ約0.1mm・重さ約1gの目安で計算。札束の横はばは大きくして表示）'
WHITE = (255, 255, 255); RED = (255, 80, 70); ACC = (120, 230, 255); MON = (255, 196, 120); SKYC = (170, 220, 255); GRN = (150, 230, 140); LAND = (255, 225, 190)
CAP = {'tt2.jpg': '写真：東京タワー Reinhold Möller Ermell（CC BY-SA 4.0）', 'sky.jpg': '写真：東京スカイツリー Akonnchiroll（CC0）', 'fuji.jpg': '写真：富士山 Romain Guy（CC0）',
       'ev.jpg': '写真：エベレスト Carsten.nebel（CC BY-SA 3.0）', 'pl1.jpg': '写真：旅客機 planes, space, nature（パブリックドメイン）', 'iss.jpg': '写真：国際宇宙ステーション NASA（iss056e201248）',
       'diet_day.jpg': '写真：国会議事堂 Daderot（CC0）', 'japan.jpg': '写真：宇宙から見た日本 NASA/MODIS（パブリックドメイン）'}
YC = 330; SX = 560; SW = 170; X0 = 330; X1 = 1640
BILL = 1e-4
def scale_of(cam): return 0.5 * H / max(2e-3, cam * 0.92)
def yc(cam): return 330 + 300 * (1 - fade((math.log10(max(cam, 1e-5)) + 3) / 1.6))
def yh(h, cam): return yc(cam) - (h - cam) * scale_of(cam)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.45): return ease((t - t0) / d)
# ---------- 単位 ----------
def yen(h):
    v = round(h / BILL) * 1e4
    if v < 1e8: return f'{v / 1e4:,.0f}万円'
    if v < 1e12: return f'{v / 1e8:,.0f}億円'
    x = v / 1e12; return f'{x:,.1f}兆円' if x < 99.95 and abs(x - round(x)) > 0.05 else f'{round(x):,}兆円'
def hgt(h):
    if h < 0.01: return f'{h * 1000:.1f}', 'mm'
    if h < 1: return f'{h * 100:.0f}' if h >= 0.0995 else f'{h * 100:.1f}', 'cm'
    if h < 1000: return f'{h:,.0f}', 'm'
    if h < 100000: return f'{h / 1000:,.1f}', 'km'
    return f'{h / 1000:,.0f}', 'km'
def wgt(h):
    g = h / BILL
    if g < 1000: return f'{g:,.0f}', 'g'
    if g < 1e6: return f'{g / 1000:,.1f}' if g < 1e4 else f'{g / 1000:,.0f}', 'kg'
    return f'{g / 1e6:,.0f}', 'トン'
# ---------- 背景：高さで色が変わる空と、丸い地球 ----------
SKYS = [(0, (150, 205, 245)), (2000, (115, 180, 235)), (10000, (55, 115, 200)), (30000, (25, 55, 130)), (60000, (10, 20, 60)), (100000, (3, 6, 22)), (200000, (1, 2, 8))]
def sky_at(a):
    a = max(0.0, a)
    for (p, ca), (q, cb) in zip(SKYS, SKYS[1:]):
        if a <= q:
            u = (a - p) / (q - p); return tuple(ca[i] + (cb[i] - ca[i]) * u for i in range(3))
    return SKYS[-1][1]
rng = np.random.default_rng(5); STX = rng.uniform(0, W, 400); STY = rng.uniform(0, H, 400); STS = rng.uniform(0.8, 2.4, 400)
def section(cam, gt):
    sc = scale_of(cam); ys = np.arange(H); alt = cam - (ys - yc(cam)) / sc
    cols = np.array([sky_at(x) for x in alt], np.float32)
    im = Image.fromarray(np.ascontiguousarray(np.broadcast_to(cols[:, None, :], (H, W, 3)).astype(np.uint8)))
    d = ImageDraw.Draw(im, 'RGBA')
    dark = fade((cam - 40000) / 80000)
    if dark > 0.01:   # 星
        for x, y, s in zip(STX, STY, STS):
            if y < yh(0, cam) - 60: d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, int(200 * dark)))
    # 地面（地球の丸み：半径6371km をそのまま縮尺に）
    R_ = 6.371e6 * sc; gy = yh(0, cam); cx = SX
    if R_ < 1e6:
        gk = fade((cam - 20000) / 300000)
        def arc(r):   # 円の上側だけを、見えている幅で折れ線に
            pts = []
            for x in range(-40, W + 41, 16):
                dxx = x - cx; yv = gy + R_ - math.sqrt(max(0.0, r * r - dxx * dxx)) if abs(dxx) < r else H + 50
                pts.append((x, min(yv, H + 50)))
            return pts
        if gk > 0.01:
            for k in range(6): d.line(arc(R_ + (k + 1) * 6), fill=(120, 190, 255, int(60 * gk * (1 - k / 6))), width=6)
        gc = tuple(int(a * (1 - gk) + b * gk) for a, b in zip((86, 110, 78), (40, 90, 150)))
        if cam < 3: tk = fade((cam - 0.3) / 1.5); gc = tuple(int(a * (1 - tk) + b * tk) for a, b in zip((120, 88, 58), gc))
        pts = arc(R_); d.polygon(pts + [(W + 40, H + 60), (-40, H + 60)], fill=gc + (255,))
    else:
        tk = fade((cam - 0.3) / 1.5)
        if gy < H: d.rectangle((0, gy, W, H), fill=tuple(int(a * (1 - tk) + b * tk) for a, b in zip((120, 88, 58), (86, 110, 78))) + (255,))
    if gy < H: d.line((0, gy, W, gy), fill=(60, 80, 55, 255), width=3) if R_ >= 1e6 else None
    # 雲（高さ1〜3km のあたりに、うすく）
    if 300 < cam < 60000:
        a = fade((cam - 300) / 1500) * (1 - fade((cam - 20000) / 30000))
        for i in range(6):
            hh = 1200 + 300 * (i % 3); y = yh(hh, cam); x = (i * 380 + gt * 12) % (W + 400) - 200
            if -50 < y < H: d.ellipse((x, y - 18, x + 260, y + 18), fill=(255, 255, 255, int(90 * a)))
    return im
# ---------- 札束 ----------
FR = (198, 172, 128); TOP = (228, 208, 168); SIDE = (150, 128, 94); LINE = (120, 100, 70)
def stack(im, cam):
    d = ImageDraw.Draw(im, 'RGBA'); sc = scale_of(cam); gy = min(yh(0, cam), H + 40); x0, x1 = SX - SW / 2, SX + SW / 2; dx, dy = 34, 26; YC = yc(cam)
    d.polygon([(x1, YC), (x1 + dx, YC - dy), (x1 + dx, gy - dy), (x1, gy)], fill=SIDE + (255,))
    d.rectangle((x0, YC, x1, gy), fill=FR + (255,))
    bp = BILL * sc
    if bp >= 3:   # 1枚ずつの線
        n = int(cam / BILL + 0.5)
        for k in range(1, n):
            y = yh(k * BILL, cam)
            if y > H: continue
            d.line((x0, y, x1, y), fill=LINE + (200,), width=1 if bp < 10 else 2); d.line((x1, y, x1 + dx, y - dy), fill=LINE + (160,), width=1)
    if cam >= 0.0099:   # 帯（100枚＝1cmの束ごと）
        d.rectangle((SX - 18, YC, SX + 18, gy), fill=(246, 246, 240, 255))
        cp = 0.01 * sc
        if cp >= 5:
            n = int(cam / 0.01 + 0.5)
            for k in range(1, n):
                y = yh(k * 0.01, cam)
                if 0 < y < H: d.line((x0, y, x1, y), fill=(95, 75, 50, 255), width=2 if cp > 12 else 1)
    d.polygon([(x0, YC), (x1, YC), (x1 + dx, YC - dy), (x0 + dx, YC - dy)], fill=TOP + (255,), outline=LINE + (255,))
    # てっぺんの1枚（デザインはまねしない：無地＋丸い透かしの形だけ）
    d.ellipse((x0 + dx * 0.5 + 28, YC - dy * 0.5 - 8, x0 + dx * 0.5 + 52, YC - dy * 0.5 + 8), outline=(200, 180, 140, 255), width=2)
    d.rectangle((x0, YC, x1, gy), outline=LINE + (255,), width=2)
# ---------- 比べるもの（高さは同じ縮尺。横はばは縮めて表示） ----------
def person(d, cx, cam, a):
    sc = scale_of(cam); g = yh(0, cam); h = 1.7 * sc; A = int(255 * a); c = (60, 70, 90, A)
    d.ellipse((cx - h * 0.07, g - h, cx + h * 0.07, g - h * 0.86), fill=c); d.rounded_rectangle((cx - h * 0.11, g - h * 0.85, cx + h * 0.11, g - h * 0.45), int(h * 0.05) + 1, fill=c)
    d.rectangle((cx - h * 0.09, g - h * 0.46, cx - h * 0.015, g), fill=c); d.rectangle((cx + h * 0.015, g - h * 0.46, cx + h * 0.09, g), fill=c)
def building(d, cx, cam, a):
    sc = scale_of(cam); g = yh(0, cam); h = 10 * sc; w = 9 * sc; A = int(255 * a)
    d.rectangle((cx - w / 2, g - h, cx + w / 2, g), fill=(170, 175, 185, A), outline=(90, 95, 110, A), width=3)
    for f in range(3):
        for j in range(3):
            x = cx - w / 2 + w * (0.12 + j * 0.3); y = g - h * (0.3 + f * 0.31)
            d.rectangle((x, y, x + w * 0.18, y + h * 0.14), fill=(120, 160, 200, A))
def tower(d, cx, cam, a):   # 東京タワー（赤白の鉄塔の形）
    sc = scale_of(cam); g = yh(0, cam); A = int(255 * a)
    def P(hh, ww): return (cx - ww * sc, g - hh * sc), (cx + ww * sc, g - hh * sc)
    prof = [(0, 48), (60, 34), (125, 22), (180, 14), (223, 9), (250, 5), (333, 0.6)]
    pts = [P(h, w)[0] for h, w in prof] + [P(h, w)[1] for h, w in prof[::-1]]
    d.polygon(pts, fill=(230, 80, 60, A)); d.line(pts + [pts[0]], fill=(255, 245, 240, A), width=2)
    for h in (125, 223):
        l, r = P(h, prof[[p[0] for p in prof].index(h)][1] + 6); d.rectangle((l[0], l[1] - 6, r[0], r[1]), fill=(250, 250, 250, A))
    for h, w in prof[1:5]:
        l, r = P(h, w); d.line((l, r), fill=(255, 240, 235, A), width=2)
def skytree(d, cx, cam, a):
    sc = scale_of(cam); g = yh(0, cam); A = int(255 * a); L, Rr = [], []
    for h in np.linspace(0, 634, 60):
        w = 34 * (1 - h / 634) ** 0.55 + 2
        if 335 < h < 365: w += 10
        if 440 < h < 455: w += 6
        if h > 500: w = 3
        L.append((cx - w * sc, g - h * sc)); Rr.append((cx + w * sc, g - h * sc))
    pts = L + Rr[::-1]; d.polygon(pts, fill=(225, 235, 245, A)); d.line(pts + [pts[0]], fill=(120, 140, 170, A), width=2)
def mountain(d, cx, cam, Hm, hw, a, snow=True, jag=0):
    sc = scale_of(cam); g = yh(0, cam); A = int(255 * a); r = np.random.default_rng(jag); n = 40
    left = [(cx - hw * (1 - k / n) ** 1.25, g - Hm * sc * (k / n)) for k in range(n + 1)]
    right = [(cx + hw * (1 - k / n) ** 1.15, g - Hm * sc * (k / n)) for k in range(n + 1)]
    if jag:
        left = [(x + r.uniform(-1, 1) * 8 * (0 < i < n), y) for i, (x, y) in enumerate(left)]; right = [(x + r.uniform(-1, 1) * 8 * (0 < i < n), y) for i, (x, y) in enumerate(right)]
    poly = left + right[::-1]; d.polygon(poly, fill=(90, 100, 125, A))
    if snow:
        k0 = int(n * 0.72); sp = left[k0:] + right[k0:][::-1]; d.polygon(sp, fill=(240, 245, 252, A))
    d.line(poly + [poly[0]], fill=(40, 45, 60, A), width=3)
def plane(d, cx, cy, s, A):
    c = (245, 245, 250, A)
    d.polygon([(cx - s, cy), (cx + s, cy - s * 0.08), (cx + s * 1.1, cy), (cx + s, cy + s * 0.08)], fill=c)
    d.polygon([(cx + s * 0.05, cy), (cx - s * 0.3, cy - s * 0.55), (cx - s * 0.15, cy - s * 0.55), (cx + s * 0.35, cy)], fill=c)
    d.polygon([(cx + s * 0.05, cy), (cx - s * 0.3, cy + s * 0.55), (cx - s * 0.15, cy + s * 0.55), (cx + s * 0.35, cy)], fill=c)
    d.polygon([(cx - s * 0.9, cy), (cx - s * 1.05, cy - s * 0.3), (cx - s * 0.95, cy - s * 0.3), (cx - s * 0.75, cy)], fill=c)
def iss_icon(d, cx, cy, s, A):
    d.line((cx - s, cy, cx + s, cy), fill=(230, 230, 235, A), width=max(2, int(s * 0.06)))
    for k in (-0.85, -0.55, 0.55, 0.85):
        x = cx + k * s; d.rectangle((x - s * 0.1, cy - s * 0.45, x + s * 0.1, cy - s * 0.05), fill=(200, 140, 70, A)); d.rectangle((x - s * 0.1, cy + s * 0.05, x + s * 0.1, cy + s * 0.45), fill=(200, 140, 70, A))
    d.rounded_rectangle((cx - s * 0.25, cy - s * 0.1, cx + s * 0.25, cy + s * 0.1), 4, fill=(240, 240, 245, A))
# ---------- 目印の線 ----------
MK = [('b10', 0.001, '1mm', '10万円'), ('m100', 0.01, '1cm', '100万円（ひと束）'), ('m1000', 0.1, '10cm', '1,000万円'), ('oku1', 1, '1m', '1億円'), ('oku10', 10, '10m', '10億円'),
      ('oku100', 100, '100m', '100億円'), ('tt', 333, '333m', '333億円＝東京タワー'), ('sky', 634, '634m', '634億円＝スカイツリー'), ('oku1000', 1000, '1km', '1,000億円'),
      ('fuji', 3776, '3,776m', '3,776億円＝富士山'), ('ev', 8849, '8,849m', '8,849億円＝エベレスト'), ('cho1', 10000, '10km', '1兆円'),
      ('space', 100000, '100km', '10兆円＝宇宙の入り口'), ('iss', 400000, '400km', '40兆円＝宇宙ステーション'), ('budget', 1223000, '約1,220km', '約122兆円＝国の1年の予算')]
def markers(im, cam, shown):
    d = ImageDraw.Draw(im, 'RGBA'); used = []
    for key, hh, lab, name in MK[::-1]:
        if key not in shown: continue
        a0 = shown[key]; y = yh(hh, cam)
        if y < 300 or y > yh(0, cam) - 4: continue
        col = RED if key in ('cho1', 'budget') else MON
        for x in range(int(SX + SW / 2 + 40), X1, 26): d.line((x, y, x + 14, y), fill=col + (int(190 * a0),), width=3)
        if any(abs(y - u) < 58 for u in used): continue
        LX = SX + SW / 2 + 50; alpha_text(im, (LX, y - 24), f'{lab}  {name}', Fb(30), WHITE, a0 * fade((y - 300) / 60), anchor='lm', sw=3); used.append(y)
# ---------- 左：メーター ----------
def meter(im, cam):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, X0 - 20, H), fill=(0, 0, 0, 135))
    alpha_text(im, (28, 60), '積んだ金額', Fb(30), GREY, 1.0, anchor='lm', sw=2)
    t = yen(cam); f = Fo(76 if len(t) <= 7 else 64); alpha_text(im, (28, 140), t, f, MON, 1.0, anchor='lm', sw=3)
    alpha_text(im, (28, 250), '高さ', Fb(30), GREY, 1.0, anchor='lm', sw=2)
    v, u = hgt(cam); f2 = BE(112); alpha_text(im, (28, 335), v, f2, WHITE, 1.0, anchor='lm', sw=2); alpha_text(im, (40 + f2.getlength(v), 360), u, Fo(40), GREY, 1.0, anchor='lm', sw=2)
    alpha_text(im, (28, 455), '重さ', Fb(30), GREY, 1.0, anchor='lm', sw=2)
    v, u = wgt(cam); f3 = BE(92); alpha_text(im, (28, 530), v, f3, ACC, 1.0, anchor='lm', sw=2); alpha_text(im, (40 + f3.getlength(v), 550), u, Fo(36), ACC, 1.0, anchor='lm', sw=2)
    alpha_text(im, (28, 640), '1万円札の枚数', Fb(26), GREY, 1.0, anchor='lm', sw=2)
    n = int(round(cam / BILL)); s = f'{n:,}枚' if n < 1e8 else f'{n / 1e8:,.1f}億枚'.replace('.0億', '億')
    if 1e4 <= n < 1e8: s = f'{n / 1e4:,.0f}万枚'
    alpha_text(im, (28, 700), s, Fo(52), WHITE, 1.0, anchor='lm', sw=2)
# ---------- 右：10倍ごとの目盛り ----------
MX = 1790; MY0, MY1 = 970, 120; L0, L1 = -4, 7   # 0.1mm 〜 10,000km
def ly(h): return MY0 + (MY1 - MY0) * (math.log10(max(h, 1e-4)) - L0) / (L1 - L0)
TICK = ['0.1mm', '1mm', '1cm', '10cm', '1m', '10m', '100m', '1km', '10km', '100km', '1000km', '1万km']
def mini(im, cam, shown):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((X1 + 20, 0, W, H), fill=(0, 0, 0, 135))
    alpha_text(im, (MX, 50), '10倍ごとの', Fb(24), GREY, 1.0, sw=2); alpha_text(im, (MX, 82), 'ものさし', Fb(24), GREY, 1.0, sw=2)
    d.line((MX, MY0, MX, MY1), fill=(255, 255, 255, 150), width=4)
    for i, lab in enumerate(TICK):
        y = MY0 + (MY1 - MY0) * i / (L1 - L0); d.line((MX - 14, y, MX + 14, y), fill=(255, 255, 255, 190), width=3)
        alpha_text(im, (MX - 22, y), lab, Fb(20), PALE, 0.85, anchor='rm', sw=2)
    d.rectangle((MX - 5, ly(cam), MX + 5, MY0), fill=MON + (255,))
    for key, hh, lab, name in MK:
        if key in shown and key in ('tt', 'sky', 'fuji', 'ev', 'cho1', 'space', 'iss', 'budget'):
            y = ly(hh); d.line((MX + 8, y, MX + 40, y), fill=(RED if key in ('cho1', 'budget') else LAND) + (int(255 * shown[key]),), width=3)
    y = ly(cam); d.polygon([(MX + 50, y - 13), (MX + 22, y), (MX + 50, y + 13)], fill=RED + (255,))
# ---------- 部品 ----------
def panel(im, name, u, x, y, w, h, a, cap=True):
    if a <= 0.01: return
    ph = kb(name, w, h, u, bright=0.97, blue=0.04, z0=1.0, z1=1.1)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=int(255 * a))
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 5, y - 5, x + w + 5, y + h + 5), 22, fill=(240, 240, 245, int(230 * a)))
    im.paste(ph, (int(x), int(y)), m)
def box(im, x, y, w, h, a, col=MON):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 20, fill=(10, 14, 26, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=50, col=WHITE, bcol=MON):
    if a <= 0.01: return
    f = Fo(size); w = f.getlength(s) + 64; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 32, y), s, f, col, a, anchor='lm', sw=0)
CXT = 1150
def big(im, s, a, y=150, size=96, col=WHITE, x=CXT):
    alpha_text(im, (x, y), s, Fo(size), col, a, sw=4)
def finish(im, caption=None, src=None):
    d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((X1 - 10, 24), caption, font=Fb(22), fill=(235, 238, 245), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((X0 + 10, H - 46), src, font=Fb(24), fill=(215, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(19), fill=(225, 228, 235), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
# ---------- 計画 ----------
TGT = {'hook': 0.0003, 'title': 0.0001, 'b1': 0.0001, 'b10': 0.001, 'm100': 0.01, 'm1000': 0.1, 'oku1': 1, 'oku10': 10, 'quiz': 12, 'oku100': 100, 'tt': 333, 'sky': 634,
       'oku1000': 1000, 'rh': 1300, 'fuji': 3776, 'ev': 8849, 'cho1': 10000, 'weight': 10000, 'count': 10000, 'share': 10000, 'space': 100000, 'iss': 400000, 'budget': 1223000,
       'verdict': 1223000, 'outro': 1223000}
ORDER = ['hook', 'title', 'b1', 'b10', 'm100', 'm1000', 'oku1', 'oku10', 'quiz', 'oku100', 'tt', 'sky', 'oku1000', 'rh', 'fuji', 'ev', 'cho1', 'weight', 'count', 'share', 'space', 'iss', 'budget', 'verdict', 'outro']
PRE = 0.35; POST = {'hook': 0.5, 'quiz': 2.2, 'cho1': 1.0, 'share': 0.9, 'budget': 1.0, 'verdict': 1.0, 'outro': 1.2}
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k in ORDER:
        Tt = PRE + D[k] + POST.get(k, 0.75); out.append((k, off, Tt)); off += Tt
    out.append(('end', off, ENDT)); off += ENDT
    return out, off
P, TOTAL = plan()
START = {k: off for k, off, Tt in P}
def lg(h): return math.log(h + 2e-5)
HOLD = {'cho1', 'weight', 'count', 'share', 'budget', 'verdict', 'outro'}
KF = [(0.0, 0.0001)]; prev = 0.0001
for k, off, Tt in P:
    if k == 'end': KF.append((off + Tt, prev)); break
    tg = TGT[k]; arrive = 0.55
    if k in ('hook', 'title', 'b1'): KF.append((off + Tt, tg)); prev = tg; continue
    KF.append((off, prev)); KF.append((off + Tt * arrive, tg)); prev = tg * (1.002 if k in HOLD else 1.015)
    KF.append((off + Tt, prev))
def cam_at(gt):
    for (a, da), (b, db) in zip(KF, KF[1:]):
        if a <= gt <= b:
            if b - a < 1e-6: return db
            u = (gt - a) / (b - a); u = u * u * (3 - 2 * u)
            return math.exp(lg(da) + (lg(db) - lg(da)) * u) - 2e-5
    return KF[-1][1]
def shown_at(gt):
    return {key: fade((gt - START[key]) / 0.6) for key, *_ in MK if key in START and gt >= START[key]}
def objs_alpha(gt, k0, k1=None):
    if gt < START[k0]: return 0.0
    a = fade((gt - START[k0]) / 0.8)
    if k1 and gt > START[k1]: a *= 1 - fade((gt - START[k1]) / 1.0)
    return a
def world(gt, cam=None):
    if cam is None: cam = cam_at(gt)
    im = section(cam, gt); d = ImageDraw.Draw(im, 'RGBA')
    a = objs_alpha(gt, 'oku10', 'oku100')
    if a > 0.01: person(d, SX + SW / 2 + 140, cam, a)
    a = objs_alpha(gt, 'oku10', 'oku1000')
    if a > 0.01: building(d, SX + SW / 2 + 420, cam, a)
    a = objs_alpha(gt, 'tt', 'fuji')
    if a > 0.01: tower(d, 930, cam, a)
    a = objs_alpha(gt, 'sky', 'fuji')
    if a > 0.01: skytree(d, 1120, cam, a)
    a = objs_alpha(gt, 'fuji', 'space')
    if a > 0.01: mountain(d, 1000, cam, 3776, 300, a)
    a = objs_alpha(gt, 'ev', 'space')
    if a > 0.01: mountain(d, 1330, cam, 8849, 260, a, jag=3)
    a = objs_alpha(gt, 'cho1', 'iss')
    if a > 0.01:
        y = yh(10000, cam); x = 1000 + (gt - START['cho1']) * 30
        if -50 < y < H: plane(d, x, y, 46, int(255 * a))
    a = objs_alpha(gt, 'space')
    if a > 0.01:
        y = yh(100000, cam)
        if 0 < y < H:
            for x in range(int(SX + SW / 2 + 40), X1, 30): d.line((x, y, x + 18, y), fill=(160, 200, 255, int(220 * a)), width=4)
    a = objs_alpha(gt, 'iss')
    if a > 0.01:
        y = yh(400000, cam); x = 1150 + 60 * math.sin(gt * 0.3)
        if -50 < y < H: iss_icon(d, x, y, 60, int(255 * a))
    stack(im, cam)
    markers(im, cam, shown_at(gt))
    meter(im, cam); mini(im, cam, shown_at(gt))
    return im, cam
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im, _ = world(START['cho1'] + 6, 10000); big(im, '1兆円 ＝ 高さ ？', 1.0, 430, 110, RED); return finish(im)
    im, cam = world(gt)
    big(im, '1兆円を 1万円札で', 1.0, 150, 86); big(im, '積むと どこまで届く？', 1.0, 280, 104, MON)
    ts = at('hook', '今日は', pre)
    if t > ts: fact(im, '1枚から 止まらずに 積み上げていく', appear(t, ts), 760, 620, 48)
    return finish(im)
def s_title(t, Tt, gt, pre):
    im, cam = world(gt)
    tm = at('title', '左の', pre); a = appear(t, tm)
    tc = at('title', 'とちゅうで', pre)
    if t < tc:
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((10, 20, X0 - 30, 760), 18, outline=RED + (int(255 * a),), width=6)
        alpha_text(im, (X0 + 30, 140), '← 積んだ金額', Fo(60), MON, a, anchor='lm', sw=3)
        alpha_text(im, (X0 + 30, 335), '← 高さ', Fo(60), WHITE, appear(t, at('title', '高さと', pre)), anchor='lm', sw=3)
        alpha_text(im, (X0 + 30, 530), '← 重さ', Fo(60), ACC, appear(t, at('title', '重さ', pre)), anchor='lm', sw=3)
    else:
        a1 = appear(t, at('title', '東京タワー', pre)); a2 = appear(t, at('title', '富士山', pre))
        panel(im, 'tt2.jpg', (t - tc) / 6, 760, 130, 300, 400, a1); panel(im, 'fuji.jpg', (t - tc) / 6, 1110, 130, 500, 400, a2)
        alpha_text(im, (910, 580), '東京タワー 333m', Fo(40), LAND, a1, sw=3); alpha_text(im, (1360, 580), '富士山 3,776m', Fo(40), LAND, a2, sw=3)
        tq = at('title', 'どこまで', pre)
        if t > tq: fact(im, '1兆円は どこまで届く？ 予想してね', appear(t, tq), 760, 760, 54, WHITE, RED)
    cp = '写真：東京タワー Reinhold Möller Ermell（CC BY-SA 4.0）／富士山 Romain Guy（CC0）' if t >= tc else None
    return finish(im, caption=cp)
def s_b1(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '1万円札 1枚', appear(t, 0.1), 140, 90, MON)
    t1 = at('b1', '厚さ', pre)
    if t > t1: fact(im, '厚さ 約0.1mm', appear(t, t1), 820, 520, 60, WHITE)
    t2 = at('b1', '重さ', pre)
    if t > t2: fact(im, '重さ 約1g', appear(t, t2), 820, 700, 60, ACC, ACC)
    return finish(im, src='出典：国立印刷局（お札の厚さは約0.1mm）。重さは約1gの目安')
def s_b10(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '10枚（10万円）', appear(t, 0.1), 140, 84, MON)
    if t > at('b10', '1ミリ', pre): fact(im, '＝ 1mm', appear(t, at('b10', '1ミリ', pre)), 860, 600, 70)
    return finish(im)
def s_m100(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '100枚 ＝ 100万円', appear(t, 0.1), 140, 84, MON)
    t1 = at('m100', '高さは', pre)
    if t > t1: fact(im, '高さ 約1cm・重さ 100g', appear(t, t1), 760, 560, 56)
    t2 = at('m100', '銀行', pre)
    if t > t2: fact(im, '帯でまとめた「ひと束」', appear(t, t2), 760, 740, 52, WHITE, GREY)
    return finish(im)
def s_m1000(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '1,000万円', appear(t, 0.1), 140, 100, MON)
    if t > at('m1000', '10センチ', pre): fact(im, '高さ 10cm・重さ 1kg', appear(t, at('m1000', '10センチ', pre)), 760, 600, 56)
    return finish(im)
def ricebag(d, x, y, A):
    d.rounded_rectangle((x, y, x + 130, y + 170), 18, fill=(245, 240, 225, A), outline=(150, 130, 90, A), width=4)
    d.rectangle((x + 20, y + 50, x + 110, y + 110), fill=(200, 60, 50, A))
def s_oku1(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '1億円', appear(t, 0.1), 140, 130, MON)
    t1 = at('oku1', '高さは', pre)
    if t > t1: fact(im, '高さ 1m・重さ 10kg', appear(t, t1), 900, 300, 54)
    t2 = at('oku1', 'お米', pre); t3 = at('oku1', '1秒に', pre)
    if t2 < t < t3:
        a = appear(t, t2); d = ImageDraw.Draw(im, 'RGBA'); box(im, 1050, 420, 520, 300, a, GREY)
        ricebag(d, 1100, 460, int(255 * a)); ricebag(d, 1260, 460, int(255 * appear(t, t2 + 0.4)))
        alpha_text(im, (1510, 560), '×2', Fo(60), WHITE, a, sw=3); alpha_text(im, (1310, 680), 'お米5kgの袋 2つぶん', Fb(34), WHITE, a, sw=2)
    if t > t3:
        a = appear(t, t3); box(im, 1000, 430, 600, 300, a, ACC)
        alpha_text(im, (1300, 500), '1秒に1枚 数えると', Fb(38), WHITE, a, sw=2)
        alpha_text(im, (1300, 620), '2時間47分', Fo(84), ACC, appear(t, at('oku1', '2時間', pre)), sw=3)
    return finish(im, src='人の形は身長1.7mの目安（同じ縮尺）。1万枚 × 1秒 ＝ 1万秒 ＝ 約2時間47分')
def s_oku10(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '10億円', appear(t, 0.1), 140, 120, MON)
    if t > at('oku10', '10メートル', pre): fact(im, '高さ 10m', appear(t, at('oku10', '10メートル', pre)), 1150, 330, 56)
    if t > at('oku10', '3階', pre): fact(im, '3階建ての建物くらい', appear(t, at('oku10', '3階', pre)), 1100, 470, 50, WHITE, GREY)
    return finish(im, src='建物は1階を約3mとした目安')
def s_quiz(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.05); d.rounded_rectangle((720, 90, 1600, 990), 30, fill=(8, 12, 26, int(215 * a)), outline=RED + (int(255 * a),), width=5)
    alpha_text(im, (1160, 180), '問題', Fo(86), RED, a, sw=3)
    alpha_text(im, (1160, 300), '1兆円を積むと どこまで届く？', Fo(54), WHITE, appear(t, at('quiz', '1兆円', pre)), sw=2)
    opts = [('A', '東京タワー（333m）', 'tt'), ('B', '富士山（3,776m）', 'fuji'), ('C', 'エベレストより高い', 'ev')]
    cues = [at('quiz', '東京タワー？', pre), at('quiz', '富士山？', pre), at('quiz', 'それとも', pre)]
    for i, ((L, txt, _), tc) in enumerate(zip(opts, cues)):
        if t > tc:
            aa = appear(t, tc); y = 400 + i * 150; box(im, 800, y, 720, 120, aa, [LAND, LAND, MON][i])
            alpha_text(im, (860, y + 60), L, BE(80), MON, aa, sw=0); alpha_text(im, (930, y + 60), txt, Fo(50), WHITE, aa, anchor='lm', sw=0)
    tc = pre + D['quiz']
    if t > tc - 0.3:
        k = min(1, (t - tc + 0.3) / 2.2); d.arc((1100, 870, 1220, 990), -90, -90 + 360 * k, fill=RED + (255,), width=10)
        alpha_text(im, (1160, 930), str(max(1, 3 - int((t - tc + 0.3) / 0.75))), BE(60), WHITE, 1.0)
    return finish(im)
def s_oku100(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '100億円', appear(t, 0.1), 140, 120, MON)
    if t > at('oku100', '100メートル', pre): fact(im, '高さ 100m', appear(t, at('oku100', '100メートル', pre)), 1000, 330, 56)
    if t > at('oku100', 'ここから', pre): fact(im, 'ここから どんどん 高くなる', appear(t, at('oku100', 'ここから', pre)), 900, 480, 50, WHITE, RED)
    return finish(im)
def s_tt(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '333億円', appear(t, 0.1), 140, 110, MON, x=1250)
    panel(im, 'tt2.jpg', t / Tt, 1270, 260, 300, 400, appear(t, 0.3))
    if t > at('tt', '東京タワー', pre): fact(im, '東京タワー 333m に並んだ', appear(t, at('tt', '東京タワー', pre)), 760, 760, 50, WHITE, LAND)
    return finish(im, caption=CAP['tt2.jpg'], src='塔の横はばは目安（高さは同じ縮尺）')
def s_sky(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '634億円', appear(t, 0.1), 140, 110, MON, x=1250)
    panel(im, 'sky.jpg', t / Tt, 1300, 260, 280, 420, appear(t, 0.3))
    if t > at('sky', '東京スカイツリー', pre): fact(im, '東京スカイツリー 634m', appear(t, at('sky', '東京スカイツリー', pre)), 700, 760, 50, WHITE, LAND)
    return finish(im, caption=CAP['sky.jpg'])
def s_oku1000(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '1,000億円', appear(t, 0.1), 140, 110, MON)
    t1 = at('oku1000', 'ついに', pre)
    if t > t1: big(im, 'ついに 1km', appear(t, t1), 270, 84, WHITE)
    t2 = at('oku1000', '歩いて', pre)
    if t > t2: fact(im, '歩いて約13分の距離を まっすぐ上へ', appear(t, t2), 720, 520, 46)
    t3 = at('oku1000', 'でも', pre)
    if t > t3: fact(im, 'でも まだ 1兆円の 10分の1', appear(t, t3), 760, 700, 54, WHITE, RED)
    return finish(im, src='歩く速さは分速80m（不動産の表示のきまり）で計算した目安')
def s_rh(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, 'ここからが 本番', appear(t, 0.05), 400, 100, MON)
    ts = at('rh', 'スピード', pre)
    if t > ts:
        a = appear(t, ts); alpha_text(im, (1150, 560), 'スピード アップ', Fo(70), WHITE, a, sw=3)
        for i in range(3): alpha_text(im, (1150, 760 - i * 60 - (t * 120 % 60)), '▲', Fo(56), MON, a * (0.4 + 0.2 * i), sw=0)
    return finish(im)
def s_fuji(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '3,776億円', appear(t, 0.1), 140, 110, MON, x=1230)
    panel(im, 'fuji.jpg', t / Tt, 1170, 250, 440, 290, appear(t, 0.3))
    if t > at('fuji', '富士山', pre): fact(im, '富士山 3,776m', appear(t, at('fuji', '富士山', pre)), 760, 820, 56, WHITE, LAND)
    return finish(im, caption=CAP['fuji.jpg'], src='山の形は横を縮めて表示（高さは同じ縮尺）')
def s_ev(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '8,849億円', appear(t, 0.1), 140, 110, MON, x=1230)
    panel(im, 'ev.jpg', t / Tt, 1170, 250, 440, 290, appear(t, 0.3))
    if t > at('ev', '世界一', pre): fact(im, '世界一高い山 エベレスト 8,849m', appear(t, at('ev', '世界一', pre)), 700, 820, 50, WHITE, LAND)
    if t > at('ev', '1兆円まで', pre): fact(im, '1兆円まで あと少し', appear(t, at('ev', '1兆円まで', pre)), 760, 960, 46, WHITE, RED)
    return finish(im, caption=CAP['ev.jpg'], src='エベレストの高さ 8,849m（2020年の測量）')
def s_cho1(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '1兆円', appear(t, 0.1), 140, 150, RED)
    t1 = at('cho1', '高さは', pre)
    if t > t1: big(im, '高さ 1万m（10km）', appear(t, t1), 290, 80, WHITE)
    t2 = at('cho1', 'エベレストより', pre); t3 = at('cho1', 'ジェット', pre); t4 = at('cho1', '答えは', pre)
    if t2 < t < t4:
        fact(im, 'エベレストより 1,000m以上 高い', appear(t, t2), 720, 470, 50, WHITE, RED)
        if t > t3: panel(im, 'pl1.jpg', (t - t3) / 5, 1060, 560, 500, 340, appear(t, t3)); alpha_text(im, (1310, 950), 'ジェット旅客機が飛ぶ高さ', Fo(44), WHITE, appear(t, t3), sw=3)
    if t > t4:
        a = appear(t, t4); box(im, 760, 480, 820, 260, a, RED)
        alpha_text(im, (1170, 550), '答え', Fo(48), GREY, a, sw=0); alpha_text(im, (1170, 660), 'C：エベレストより高い', Fo(68), MON, a, sw=0)
    return finish(im, caption=CAP['pl1.jpg'] if t3 < t < t4 else None, src='1億枚 × 0.1mm ＝ 1万m。旅客機が飛ぶ高さは約1万mの目安')
def truck(d, x, y, s, A):
    d.rectangle((x, y - s * 0.5, x + s * 0.72, y), fill=(220, 225, 235, A), outline=(90, 95, 110, A), width=2)
    d.rounded_rectangle((x + s * 0.74, y - s * 0.38, x + s, y), 6, fill=(70, 130, 200, A))
    for wx in (0.15, 0.55, 0.87): d.ellipse((x + s * wx - s * 0.08, y - s * 0.08, x + s * wx + s * 0.08, y + s * 0.08), fill=(30, 30, 35, A))
def s_weight(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '重さ 約100トン', appear(t, 0.1), 160, 100, ACC)
    t1 = at('weight', '10トン', pre)
    if t > t1:
        d = ImageDraw.Draw(im, 'RGBA'); box(im, 760, 330, 840, 420, appear(t, t1), ACC)
        for i in range(10):
            a = appear(t, t1 + i * 0.12); truck(d, 800 + (i % 5) * 158, 490 + (i // 5) * 170, 140, int(255 * a))
        alpha_text(im, (1180, 710), '10トントラック 10台ぶん', Fo(44), WHITE, appear(t, t1), sw=2)
    return finish(im, src='1億枚 × 約1g ＝ 約100トン（目安）')
def s_count(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '1秒に1枚 数えると？', appear(t, 0.1), 160, 84, WHITE)
    t1 = at('count', '1億枚', pre)
    if t > t1:
        a = appear(t, t1); box(im, 780, 300, 800, 460, a, ACC); d = ImageDraw.Draw(im, 'RGBA')
        u = ease((t - t1) / 2.5); d.arc((900, 360, 1180, 640), -90, -90 + 360 * u, fill=ACC + (255,), width=18); d.ellipse((900, 360, 1180, 640), outline=(255, 255, 255, int(120 * a)), width=3)
        alpha_text(im, (1040, 500), '休まず', Fb(40), WHITE, a, sw=0)
        t2 = at('count', '3年', pre)
        alpha_text(im, (1380, 470), '約3年', Fo(90), ACC, appear(t, t2), sw=0); alpha_text(im, (1380, 590), '2か月', Fo(80), ACC, appear(t, t2 + 0.2), sw=0)
        alpha_text(im, (1180, 710), '1億枚 ＝ 1億秒', Fb(40), WHITE, a, sw=0)
    return finish(im, src='1億秒 ÷（60×60×24×365）＝ 約3.17年（休まずに数えた場合の計算）')
def s_share(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '日本の全員で 分けると？', appear(t, 0.1), 160, 84, WHITE)
    t1 = at('share', '1億2243万人', pre)
    if t > t1: fact(im, '日本に住む人 約1億2,243万人', appear(t, t1), 760, 330, 50, WHITE, GREY)
    t2 = at('share', 'ひとりあたり', pre)
    if t > t2:
        a = appear(t, t2); box(im, 760, 430, 840, 300, a, MON); alpha_text(im, (1180, 500), 'ひとりあたり', Fb(44), WHITE, a, sw=0)
        alpha_text(im, (1180, 630), '約8,200円', Fo(120), MON, appear(t, at('share', '8200円', pre)), sw=0)
    t3 = at('share', '積むと', pre)
    if t > t3: fact(im, '積むとエベレスト超え、分けると意外と少ない', appear(t, t3), 700, 860, 44, WHITE, RED)
    return finish(im, src='出典：総務省統計局 人口推計（2026年11月1日現在・概算値 1億2,243万人）。1兆円 ÷ 1億2,243万人 ＝ 約8,168円')
def s_space(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '10兆円', appear(t, at('space', '10兆円', pre)), 140, 120, MON)
    t0 = at('space', 'でも', pre)
    if t < at('space', '10兆円', pre): big(im, 'まだ 止まらない', appear(t, t0), 300, 90, WHITE)
    t1 = at('space', '高さ', pre)
    if t > t1: fact(im, '高さ 100km', appear(t, t1), 1000, 300, 56)
    t2 = at('space', 'ここから', pre)
    if t > t2:
        panel(im, 'japan.jpg', (t - t2) / 5, 1150, 420, 420, 330, appear(t, t2))
        fact(im, 'ここから先は「宇宙」', appear(t, t2), 720, 830, 56, WHITE, SKYC)
    return finish(im, caption=CAP['japan.jpg'] if t > t2 else None, src='宇宙の入り口：高さ100km（国際航空連盟が使う目安「カーマン・ライン」）')
def s_iss(t, Tt, gt, pre):
    im, cam = world(gt); big(im, '40兆円', appear(t, 0.1), 140, 120, MON)
    panel(im, 'iss.jpg', t / Tt, 1050, 280, 540, 360, appear(t, 0.3))
    if t > at('iss', '国際', pre): fact(im, '国際宇宙ステーションの高さ 約400km', appear(t, at('iss', '国際', pre)), 680, 800, 48, WHITE, SKYC)
    return finish(im, caption=CAP['iss.jpg'], src='国際宇宙ステーションは高さ約400kmを飛ぶ（NASA・JAXA）')
def s_budget(t, Tt, gt, pre):
    im, cam = world(gt)
    t0 = at('budget', '2026年度', pre); t1 = at('budget', '1万円札', pre); t2 = at('budget', '宇宙ステーションの', pre); t3 = at('budget', 'ひとりあたり', pre)
    big(im, '国の 1年の予算は？', appear(t, 0.1), 140, 84, WHITE)
    if t < t1:
        panel(im, 'diet_day.jpg', t / 6, 900, 250, 560, 360, appear(t, 0.3))
        if t > t0: fact(im, '2026年度 一般会計 約122兆円', appear(t, t0), 720, 800, 54, WHITE, MON)
    else:
        big(im, '約1,220km', appear(t, t1), 300, 130, RED)
        if t > t2:
            a = appear(t, t2); d = ImageDraw.Draw(im, 'RGBA'); box(im, 760, 420, 840, 300, a, SKYC)
            L = 700; d.rounded_rectangle((820, 500, 820 + L / 3, 540), 10, fill=SKYC + (int(255 * a),)); alpha_text(im, (820 + L / 3 + 16, 520), '宇宙ステーション 400km', Fb(30), WHITE, a, anchor='lm', sw=0)
            u = ease((t - t2) / 0.9); d.rounded_rectangle((820, 590, 820 + max(10, L * u), 630), 10, fill=RED + (int(255 * a),)); alpha_text(im, (1540, 670), '国の予算 約1,220km ＝ 約3倍', Fb(32), WHITE, a, anchor='rm', sw=0)
        if t > t3: fact(im, 'ひとりあたり 約100万円', appear(t, t3), 840, 840, 60, MON, MON)
    return finish(im, caption=CAP['diet_day.jpg'] if t < t1 else None,
                  src='出典：財務省（令和8年度一般会計予算 122兆3,092億円、2026年4月7日成立）。122.3兆円 ÷ 1億2,243万人 ＝ 約100万円')
def s_verdict(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((X0 - 20, 0, X1 + 20, H), fill=(0, 0, 0, 150))
    big(im, 'まとめ', appear(t, 0.05), 110, 64, GREY, x=1100)
    rows = [('1億円', '1m', MON, at('verdict', '1兆円を', pre)), ('1兆円', '1万m（エベレストより高い）', RED, at('verdict', 'エベレスト', pre)),
            ('国の1年の予算（約122兆円）', '約1,220km（宇宙まで）', SKYC, at('verdict', 'そして', pre))]
    for i, (a_, b_, col, tc) in enumerate(rows):
        if t > tc:
            a = appear(t, tc); y = 300 + i * 220; box(im, 420, y - 80, 1140, 170, a, col)
            alpha_text(im, (470, y - 22), a_, Fo(46), col, a, anchor='lm', sw=0); alpha_text(im, (1520, y + 34), '→ ' + b_, Fo(56), WHITE, a, anchor='rm', sw=0)
    return finish(im)
def s_outro(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((X0 - 20, 0, X1 + 20, H), fill=(0, 0, 0, 130))
    big(im, 'あなたなら', appear(t, 0.05), 300, 84, x=1100)
    big(im, '1億円（高さ1m）あったら', appear(t, at('outro', '1億円', pre)), 450, 84, MON, x=1100)
    big(im, '何に使う？', appear(t, at('outro', '何に', pre)), 600, 120, WHITE, x=1100)
    big(im, 'コメントで 教えてね！', appear(t, at('outro', 'コメント', pre)), 800, 70, x=1100)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = kb('iss.jpg', W, H, 0.5, bright=0.35, blue=0.25, z0=1.2, z1=1.2, blur=8).copy(); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
FN = {k: globals()['s_' + k] for k in ORDER + ['end']}
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        os.makedirs(f'{G}/still', exist_ok=True); only = sys.argv[3] if len(sys.argv) > 3 else None
        for k, off, Tt in P:
            if only and k != only: continue
            for j, u in enumerate((0.15, 0.45, 0.7, 0.95)):
                FN[k](Tt * u, Tt, off + Tt * u, PRE).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', TOTAL); sys.exit()
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    json.dump({'scenes': [(k, off, Tt, PRE) for k, off, Tt in P], 'total': TOTAL}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(TOTAL * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
    for i in rng_:
        gt = i / 30
        while idx + 1 < len(P) and gt >= P[idx + 1][1]: idx += 1
        k, off, Tt = P[idx]
        p.stdin.write(FN[k](gt - off, Tt, gt, PRE).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', TOTAL)
