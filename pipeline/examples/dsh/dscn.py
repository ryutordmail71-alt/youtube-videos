"""深海の深さ比べ：本編（python3 dscn.py main [still [key]] / main 0|1）
画面は海の断面。カメラは海面から止まらずに降りていく。左に深さと気圧のメーター、右に海全体の深さの縮図。"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/dsh/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/dsh'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（深さは公表された記録・目安。気圧は10mで1気圧ふえる目安）'
WHITE = (255, 255, 255); RED = (255, 80, 70); ACC = (120, 230, 255); HUM = (255, 160, 110); WHA = (130, 200, 255); GRN = (150, 230, 140); SKY = (255, 215, 150)
CAP = {'fd1.jpg': '写真：素もぐり jayhem（CC BY 2.0）', 'fd3.jpg': '写真：素もぐり Lars Plougmann（CC BY-SA 2.0）', 'sw4.jpg': '写真：マッコウクジラ Daniel Benák（CC BY 4.0）',
       'zc2.jpg': '写真：アカボウクジラ Lucas Benaiche（CC BY-SA 4.0）', 'sky.jpg': '写真：東京スカイツリー Akonnchiroll（CC0）', 'fuji.jpg': '写真：富士山 Romain Guy（CC0）',
       'ev.jpg': '写真：エベレスト Carsten.nebel（CC BY-SA 3.0）', 'shk.jpg': '写真：しんかい6500 Matheus Misumoto（CC BY 2.0）', 'bg1.jpg': '写真：深海のエビ NOAA（パブリックドメイン）'}
YC = 600; X0, X1 = 340, 1630          # 断面の範囲
def scale_of(cam): return 0.43 * H / max(32.0, cam * 0.92)
def ydepth(d, cam): return YC + (d - cam) * scale_of(cam)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.45): return ease((t - t0) / d)
def pressure(d):
    p = 1 + d / 10
    if p >= 1000: return f'{int(round(p, -2)):,}'
    if p >= 20: return f'{int(round(p)):,}'
    return f'{p:.1f}'
# ---------- 背景：深さで色が変わる断面 ----------
CST = [(0, (70, 175, 225)), (20, (35, 125, 195)), (60, (22, 90, 165)), (200, (10, 45, 105)), (600, (5, 22, 60)), (1000, (3, 10, 32)), (3000, (2, 6, 20)), (11000, (1, 3, 12))]
def col_at(d):
    d = max(0.0, d)
    for (a, ca), (b, cb) in zip(CST, CST[1:]):
        if d <= b:
            u = (d - a) / (b - a); return tuple(ca[i] + (cb[i] - ca[i]) * u for i in range(3))
    return CST[-1][1]
_SKY = None
def section(cam, gt):
    sc = scale_of(cam); ys = np.arange(H); dep = cam + (ys - YC) / sc
    cols = np.array([col_at(x) for x in dep], np.float32)
    sky = dep < 0
    if sky.any():
        k = np.clip(-dep[sky] * sc / 400, 0, 1)[:, None]; cols[sky] = np.array((200, 228, 248)) * (1 - k) + np.array((110, 170, 230)) * k
    a = np.broadcast_to(cols[:, None, :], (H, W, 3)).astype(np.uint8)
    im = Image.fromarray(np.ascontiguousarray(a))
    ysurf = ydepth(0, cam)
    d = ImageDraw.Draw(im, 'RGBA')
    if -50 < ysurf < H:   # 波打つ海面と、光の筋
        pts = [(x, ysurf + 5 * math.sin(x / 70 + gt * 1.6) + 3 * math.sin(x / 23 - gt * 2.3)) for x in range(0, W + 20, 20)]
        d.polygon(pts + [(W, ysurf - 3), (0, ysurf - 3)], fill=(150, 205, 240, 255)) if False else None
        d.line(pts, fill=(235, 250, 255, 230), width=4)
        lk = max(0.0, 1 - cam / 220)
        if lk > 0.02:
            ray = Image.new('L', (W, H), 0); rd = ImageDraw.Draw(ray)
            for i in range(7):
                x = 420 + i * 190 + 60 * math.sin(gt * 0.3 + i); w = 40 + 25 * math.sin(gt * 0.5 + i * 2)
                rd.polygon([(x - w, ysurf), (x + w, ysurf), (x + w * 3 + 200, H), (x - w * 2 + 150, H)], fill=int(38 * lk))
            im.paste((210, 240, 255), (0, 0), ray.filter(ImageFilter.GaussianBlur(25)))
    return im
# ---------- 漂う粒（マリンスノー）：世界の深さに固定。カメラと同じ速さで流れる ----------
rng = np.random.default_rng(5); NP = 7000
PU = rng.uniform(math.log(2), math.log(11500), NP); PD = np.exp(PU) - 2; PX = rng.uniform(X0 + 10, X1 - 10, NP); PS = rng.uniform(0.8, 3.2, NP); PPH = rng.uniform(0, 6.28, NP)
def particles(im, cam, gt, vel):
    sc = scale_of(cam); y = YC + (PD - cam) * sc + 5 * np.sin(gt * 0.7 + PPH); x = PX + 8 * np.sin(gt * 0.4 + PPH * 2)
    m = (y > 0) & (y < H) & (PD > 0.5)
    d = ImageDraw.Draw(im, 'RGBA'); st = min(40.0, abs(vel) * sc * 0.06)   # 速いときは縦にのびる
    br = 150 if cam < 150 else 110
    for xi, yi, s in zip(x[m], y[m], PS[m]):
        if st > 2: d.line((xi, yi - st, xi, yi), fill=(200, 225, 245, int(br * 0.8)), width=max(1, int(s * 0.7)))
        else: d.ellipse((xi - s, yi - s, xi + s, yi + s), fill=(200, 225, 245, br))
# ---------- 目印（深さの線） ----------
MK = [('d10', 10, '10m', '2気圧', ACC), ('d40', 40, '40m', 'レジャーダイビングの目安', ACC), ('d200', 200, '200m', 'ここから下が「深海」', ACC),
      ('d214', 214, '214m', '素もぐりの最深記録', HUM), ('d332', 332, '332m', 'ボンベで潜った記録', HUM), ('d634', 634, '634m', 'スカイツリー（さかさま）', SKY),
      ('d1000', 1000, '1,000m', '日の光が届かない', ACC), ('d2000', 2000, '約2,000m', 'マッコウクジラ', WHA), ('d2992', 2992, '2,992m', 'アカボウクジラ', WHA),
      ('d3776', 3776, '3,776m', '富士山（さかさま）', SKY), ('d5000', 5000, '5,000m', '平らな海底（深海平原）', ACC), ('d6500', 6500, '6,500m', 'しんかい6500', GRN),
      ('d8336', 8336, '8,336m', '魚が見られた最深記録', WHA), ('d8849', 8849, '8,849m', 'エベレスト（さかさま）', SKY), ('d10900', 10900, '約10,900m', 'チャレンジャー海淵', RED)]
def markers(im, cam, gt, shown):
    d = ImageDraw.Draw(im, 'RGBA'); used = []
    for key, dep, lab, name, col in MK[::-1]:
        if key not in shown: continue
        a0 = shown[key]; y = ydepth(dep, cam)
        if y < -10 or y > H + 10: continue
        for x in range(X0, X1, 28): d.line((x, y, x + 16, y), fill=col + (int(200 * a0),), width=3)
        la = a0 * fade((y - 230) / 90) * (0.0 if any(abs(y - u) < 62 for u in used) else 1.0)
        if la > 0.02:
            LX = X0 + 100; alpha_text(im, (LX, y - 30), lab, Fo(40), col, la, anchor='lm', sw=2); used.append(y)
            tw = Fo(40).getlength(lab); alpha_text(im, (LX + 20 + tw, y - 28), name, Fb(30), WHITE, la * 0.95, anchor='lm', sw=2)
# ---------- 逆さに沈めたもの（スカイツリー・富士山・エベレスト） ----------
def skytree_poly(cam, cx):
    sc = scale_of(cam); y0 = ydepth(0, cam); pts_l, pts_r = [], []
    for h in np.linspace(0, 634, 60):
        w = 34 * (1 - h / 634) ** 0.55 + 2
        if 335 < h < 365: w += 10
        if 440 < h < 455: w += 6
        if h > 500: w = 3
        pts_l.append((cx - w * sc, y0 + h * sc)); pts_r.append((cx + w * sc, y0 + h * sc))
    return pts_l + pts_r[::-1]
def mountain_poly(cam, cx, Hm, half_w_px, jag=0):
    sc = scale_of(cam); y0 = ydepth(0, cam); r = np.random.default_rng(jag); n = 40
    left = [(cx - half_w_px * (1 - k / n) ** 1.25, y0 + Hm * sc * (k / n)) for k in range(n + 1)]
    right = [(cx + half_w_px * (1 - k / n) ** 1.15, y0 + Hm * sc * (k / n)) for k in range(n + 1)]
    if jag:
        left = [(x + r.uniform(-1, 1) * 10 * (0 < i < n), y) for i, (x, y) in enumerate(left)]; right = [(x + r.uniform(-1, 1) * 10 * (0 < i < n), y) for i, (x, y) in enumerate(right)]
    return left + right[::-1]
def sunk(im, poly, col, a):
    if a <= 0.01: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon(poly, fill=col + (int(80 * a),)); d.line(poly + [poly[0]], fill=col + (int(240 * a),), width=4)
    im.paste(L, (0, 0), L)
# ---------- 左：深さメーター ----------
def meter(im, cam, gt):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, X0 - 20, H), fill=(0, 0, 0, 120))
    alpha_text(im, (30, 70), '深さ', Fb(34), GREY, 1.0, anchor='lm', sw=2)
    txt = f'{int(round(cam)):,}'; f = BE(120 if len(txt) <= 5 else 108)
    alpha_text(im, (30, 165), txt, f, WHITE, 1.0, anchor='lm', sw=2); alpha_text(im, (34 + f.getlength(txt), 185), 'm', BE(60), GREY, 1.0, anchor='lm', sw=2)
    alpha_text(im, (30, 290), '体にかかる水の重さ', Fb(28), GREY, 1.0, anchor='lm', sw=2)
    p = pressure(cam); f2 = BE(96); alpha_text(im, (30, 375), p, f2, ACC, 1.0, anchor='lm', sw=2); alpha_text(im, (40 + f2.getlength(p), 385), '気圧', Fo(44), ACC, 1.0, anchor='lm', sw=2)
    # 目盛り（カメラの深さのまわり）
    sc = scale_of(cam); step = 10 ** math.floor(math.log10(max(1.0, 120 / sc)))
    for m in (1, 2, 5):
        if step * m * sc >= 60: step *= m; break
    y_lo, y_hi = 480, H - 40; d.line((250, y_lo, 250, y_hi), fill=(255, 255, 255, 120), width=2)
    k0 = math.floor((cam - (YC - y_lo) / sc) / step); k1 = math.ceil((cam + (y_hi - YC) / sc) / step)
    for k in range(k0, k1 + 1):
        v = k * step; y = ydepth(v, cam)
        if v < 0 or v > 11000 or y < y_lo or y > y_hi: continue
        d.line((215, y, 250, y), fill=(255, 255, 255, 170), width=3); alpha_text(im, (200, y), f'{int(v):,}m', Fb(26), PALE, 0.85, anchor='rm', sw=2)
    d.polygon([(255, YC), (290, YC - 16), (290, YC + 16)], fill=RED + (255,))
# ---------- カメラ（降りていく探査ライト） ----------
def probe(im, gt, x=395):
    y = YC + 6 * math.sin(gt * 1.3)
    L = Image.new('L', (W, H), 0); ImageDraw.Draw(L).polygon([(x - 18, y + 10), (x + 18, y + 10), (x + 150, y + 330), (x - 150, y + 330)], fill=46)
    im.paste((190, 230, 255), (0, 0), L.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(im, 'RGBA'); d.line((x, 0, x, y - 22), fill=(220, 235, 255, 70), width=2)
    d.rounded_rectangle((x - 26, y - 22, x + 26, y + 16), 12, fill=(240, 245, 250, 255), outline=(40, 60, 80, 255), width=3)
    d.ellipse((x - 10, y - 2, x + 10, y + 18), fill=(255, 245, 200, 255))
# ---------- 右：海全体の縮図 ----------
MX0, MX1, MY0, MY1 = 1680, 1880, 150, 990
def mini(im, cam, shown, objs):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((MX0 - 30, 0, W, H), fill=(0, 0, 0, 120))
    alpha_text(im, ((MX0 + MX1) / 2, 60), '海の深さ 全体', Fb(28), GREY, 1.0, sw=2)
    k = (MY1 - MY0) / 11000
    for y in range(MY0, MY1, 4):
        c = col_at((y - MY0) / k); d.rectangle((MX0, y, MX1, y + 4), fill=tuple(int(v * 1.6 + 10) for v in c) + (255,))
    d.rectangle((MX0, MY0, MX1, MY1), outline=(200, 220, 240, 200), width=2)
    for name, dep, wfrac, a in objs:   # 逆さの山（横は縮めて表示）
        if a <= 0.01: continue
        yb = MY0 + dep * k; hw = (MX1 - MX0) * wfrac / 2; cx = (MX0 + MX1) / 2
        d.polygon([(cx - hw, MY0), (cx + hw, MY0), (cx, yb)], fill=SKY + (int(90 * a),), outline=SKY + (int(255 * a),))
    for key, dep, lab, name, col in MK:
        if key in shown: y = MY0 + dep * k; d.line((MX0, y, MX0 + 26, y), fill=col + (int(255 * shown[key]),), width=3)
    y = MY0 + min(cam, 10950) * k; d.polygon([(MX0 - 26, y - 14), (MX0 - 4, y), (MX0 - 26, y + 14)], fill=RED + (255,))
    d.line((MX0, y, MX1, y), fill=RED + (230,), width=3)
    for v in (0, 2000, 4000, 6000, 8000, 10000):
        alpha_text(im, (MX1 + 8, MY0 + v * k), f'{v // 1000}km' if v else '0', Fb(20), GREY, 0.9, anchor='lm', sw=2) if False else None
    alpha_text(im, ((MX0 + MX1) / 2, MY1 + 34), '0 〜 11,000m', Fb(22), GREY, 1.0, sw=2)
# ---------- 部品 ----------
def panel(im, name, u, x, y, w, h, a, cap=True):
    if a <= 0.01: return
    ph = kb(name, w, h, u, bright=0.95, blue=0.05, z0=1.0, z1=1.1)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=int(255 * a))
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 5, y - 5, x + w + 5, y + h + 5), 22, fill=(230, 240, 250, int(230 * a)))
    im.paste(ph, (int(x), int(y)), m)
    if cap: alpha_text(im, (x + w - 10, y + h - 18), CAP[name], Fb(20), WHITE, a, anchor='rm', sw=2)
def box(im, x, y, w, h, a, col=ACC):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 20, fill=(4, 10, 22, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=50, col=WHITE, bcol=ACC):
    if a <= 0.01: return
    f = Fo(size); w = f.getlength(s) + 64; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 32, y), s, f, col, a, anchor='lm', sw=0)
def big(im, s, a, y=150, size=96, col=WHITE, x=(X0 + X1) / 2):
    alpha_text(im, (x, y), s, Fo(size), col, a, sw=4)
def balloon(im, x, y, r, a, lab, col=ACC):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - r, y - r * 1.1, x + r, y + r * 1.1), fill=col + (int(170 * a),), outline=WHITE + (int(255 * a),), width=4)
    d.line((x, y + r * 1.1, x, y + r * 1.1 + 40), fill=WHITE + (int(200 * a),), width=3)
    alpha_text(im, (x, y + r * 1.1 + 75), lab, Fb(34), WHITE, a, sw=2)
def bars(im, rows, a, x, y, L, dmax, hgt=46, gap=84):
    d = ImageDraw.Draw(im, 'RGBA'); box(im, x - 30, y - 70, L + 500, gap * len(rows) + 60, a, GREY)
    for i, (lab, v, col, u) in enumerate(rows):
        yy = y + i * gap; alpha_text(im, (x, yy), lab, Fb(34), col, a, anchor='lm', sw=2)
        l = L * v / dmax * ease(u); bx = x + 260
        if l > 1: d.rounded_rectangle((bx, yy - hgt / 2, bx + max(8, l), yy + hgt / 2), 10, fill=col + (int(235 * a),))
        alpha_text(im, (bx + max(8, l) + 16, yy), f'{v:,}m', Fo(36), WHITE, a * fade(u * 3), anchor='lm', sw=2)
def finish(im, gt, caption=None, src=None):
    d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((X1 - 10, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((X0 + 10, H - 46), src, font=Fb(24), fill=(205, 210, 220), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
# ---------- 計画：場面ごとの到達深さ ----------
TGT = {'hook': 3, 'title': 6, 'd10': 10, 'd40': 40, 'd200': 200, 'quiz': 206, 'd214': 214, 'd332': 332, 'd634': 634, 'rh': 760, 'd1000': 1000, 'd2000': 2000, 'd2992': 2992,
       'd3776': 3776, 'd5000': 5000, 'd6500': 6500, 'd8336': 8336, 'd8849': 8849, 'd10900': 10900, 'press': 10900, 'verdict': 10900, 'outro': 10900}
ORDER = ['hook', 'title', 'd10', 'd40', 'd200', 'quiz', 'd214', 'd332', 'd634', 'rh', 'd1000', 'd2000', 'd2992', 'd3776', 'd5000', 'd6500', 'd8336', 'd8849', 'd10900', 'press', 'verdict', 'outro']
PRE = 0.35; POST = {'hook': 0.5, 'quiz': 1.6, 'd214': 1.0, 'd634': 1.0, 'rh': 0.6, 'd10900': 1.2, 'verdict': 1.0, 'outro': 1.2}
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k in ORDER:
        Tt = PRE + D[k] + POST.get(k, 0.8); out.append((k, off, Tt)); off += Tt
    out.append(('end', off, ENDT)); off += ENDT
    return out, off
P, TOTAL = plan()
START = {k: off for k, off, Tt in P}
def lg(d): return math.log(d + 6)
KF = []
prev = 0.0
for k, off, Tt in P:
    if k == 'end': KF.append((off, prev)); KF.append((off + Tt, prev)); break
    tg = TGT[k]; arrive = 0.62 if k not in ('hook', 'title') else 0.95
    if k == 'd214': arrive = 0.25
    KF.append((off, prev)); KF.append((off + Tt * arrive, tg)); prev = min(10900.0, tg * 1.02 + 0.4) if tg < 10900 else 10900.0
    KF.append((off + Tt, prev))
def cam_at(gt):
    for (a, da), (b, db) in zip(KF, KF[1:]):
        if a <= gt <= b:
            if b - a < 1e-6: return db
            u = (gt - a) / (b - a); u = u * u * (3 - 2 * u)
            return math.exp(lg(da) + (lg(db) - lg(da)) * u) - 6
    return KF[-1][1]
def shown_at(gt):
    s = {}
    for key, dep, *_ in MK:
        if key in START and gt >= START[key]: s[key] = fade((gt - START[key]) / 0.6)
    return s
OBJ = [('sky', 634, 0.12, 'd634', 'd1000'), ('fuji', 3776, 0.9, 'd3776', 'd6500'), ('ev', 8849, 0.9, 'd8849', None)]
def world(gt, cam=None):
    if cam is None: cam = cam_at(gt)
    vel = (cam_at(gt + 0.05) - cam_at(gt - 0.05)) / 0.1
    im = section(cam, gt); sh = shown_at(gt)
    objs = []
    for nm, dep, wf, k0, k1 in OBJ:
        a = fade((gt - START[k0]) / 0.8) if gt >= START[k0] else 0
        if k1 and gt > START[k1]: a *= 1 - fade((gt - START[k1]) / 1.0)
        objs.append((nm, dep, wf, a))
        if a > 0.01:
            cx = 1150
            if nm == 'sky': sunk(im, skytree_poly(cam, cx), SKY, a)
            else: sunk(im, mountain_poly(cam, cx, dep, 430 if nm == 'fuji' else 330, jag=0 if nm == 'fuji' else 3), SKY, a)
    particles(im, cam, gt, vel)
    if gt >= START['d10900'] - 2:   # 海の底
        y = ydepth(10900, cam); d = ImageDraw.Draw(im, 'RGBA')
        pts = [(x, y + 8 + 10 * math.sin(x / 90) + 6 * math.sin(x / 31)) for x in range(X0 - 20, X1 + 40, 20)]
        d.polygon(pts + [(X1 + 40, H + 10), (X0 - 20, H + 10)], fill=(58, 50, 44, 255)); d.line(pts, fill=(120, 105, 90, 255), width=4)
    markers(im, cam, gt, sh)
    probe(im, gt)
    vignette(im, 0.35)
    meter(im, cam, gt); mini(im, cam, sh, objs)
    return im, cam
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ：いちばん深い所
        im, _ = world(START['d10900'] + 6, 10900); big(im, '約10,900m', 1.0, 420, 150, RED); return finish(im, gt)
    im, cam = world(gt)
    big(im, '人間は 海のどこまで', 1.0, 150, 92); big(im, '潜れる？', 1.0, 270, 120, ACC)
    panel(im, 'fd1.jpg', t / Tt, 900, 640, 620, 360, appear(t, 0.35))
    ts = at('hook', '今日は', pre)
    if t > ts: fact(im, '海面から いちばん深い底まで 止まらずに', appear(t, ts), X0 + 30, 400, 44)
    return finish(im, gt, caption=CAP['fd1.jpg'])
def s_title(t, Tt, gt, pre):
    im, cam = world(gt)
    tm = at('title', '左の', pre); a = appear(t, tm)
    if t < at('title', 'とちゅうで', pre):
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((10, 40, X0 - 30, 430), 18, outline=RED + (int(255 * a),), width=6)
        alpha_text(im, (X0 + 30, 170), '← いまの深さ', Fo(60), WHITE, a, anchor='lm', sw=3)
        alpha_text(im, (X0 + 30, 375), '← 気圧（水の重さ）', Fo(60), ACC, appear(t, at('title', '体に', pre)), anchor='lm', sw=3)
    else:
        tc = at('title', 'とちゅうで', pre)
        panel(im, 'sky.jpg', (t - tc) / 6, 700, 120, 380, 300, appear(t, at('title', 'スカイツリー', pre)), cap=False)
        panel(im, 'fuji.jpg', (t - tc) / 6, 1130, 120, 460, 300, appear(t, at('title', '富士山', pre)), cap=False)
        alpha_text(im, (890, 470), 'スカイツリー 634m', Fo(40), SKY, appear(t, at('title', 'スカイツリー', pre)), sw=3)
        alpha_text(im, (1360, 470), '富士山 3,776m', Fo(40), SKY, appear(t, at('title', '富士山', pre)), sw=3)
        ts = at('title', 'さかさまに', pre)
        if t > ts: alpha_text(im, (1140, 550), 'を さかさまに 沈めて比べる', Fo(52), WHITE, appear(t, ts), sw=3)
        tq = at('title', '人間は', pre)
        if t > tq: fact(im, '人間は どこで 追いつけなくなる？', appear(t, tq), 640, 900, 56, WHITE, HUM)
    cp = '写真：スカイツリー Akonnchiroll（CC0）／富士山 Romain Guy（CC0）' if t >= at('title', 'とちゅうで', pre) else None
    return finish(im, gt, caption=cp)
def s_d10(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '水深 10m', appear(t, 0.1), 150, 90)
    t2 = at('d10', '二気圧', pre)
    if t > t2: big(im, 'もう 2気圧', appear(t, t2), 260, 72, ACC)
    t3 = at('d10', '水の重さは', pre)
    if t > t3: fact(im, '10m 潜るごとに ＋1気圧', appear(t, t3), 780, 420, 50)
    tl = at('d10', '水面で', pre)
    if t > tl:
        a = appear(t, tl); u = ease((t - at('d10', 'ここで', pre)) / 1.2)
        balloon(im, 900, 700, 120, a, '水面（1気圧）'); r = 120 * (1 - (1 - 0.794) * u)
        balloon(im, 1320, 700, r, appear(t, tl + 0.6), '10m（2気圧）', HUM)
        if u > 0.5: alpha_text(im, (1320, 520), '空気の体積が 半分', Fo(46), HUM, fade((u - 0.5) * 3), sw=3)
    return finish(im, gt, src='気圧は「海面の空気の1気圧＋10mごとに約1気圧」の目安')
def s_d40(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '40m', appear(t, 0.1), 150, 110)
    tl = at('d40', 'ボンベ', pre)
    if t > tl: fact(im, 'レジャーダイビングで 潜る深さの目安', appear(t, tl), 720, 330, 50)
    tp = at('d40', '体に', pre)
    if t > tp:
        a = appear(t, tp)
        for i, (p, lab) in enumerate(((1, '1気圧'), (2, '2気圧'), (5, '5気圧'))):
            balloon(im, 900 + i * 300, 700, 110 / p ** (1 / 3), a, lab, ACC if i < 2 else HUM)
        alpha_text(im, (1200, 920), '空気の体積は 5分の1', Fo(46), HUM, appear(t, tp + 0.6), sw=3)
    return finish(im, gt, src='出典：PADI（レジャーダイビングの最大深度の目安 40m）')
def s_d200(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '200m', appear(t, 0.1), 150, 110)
    ts = at('d200', '深海', pre)
    if t > ts: big(im, 'ここから下が「深海」', appear(t, ts), 280, 78, ACC)
    tl = at('d200', '日の光', pre)
    panel(im, 'bg1.jpg', (t - tl) / 6, 980, 400, 560, 330, appear(t, tl))
    if t > tl: fact(im, '日の光が ほとんど届かない', appear(t, tl), 700, 830, 48)
    tc = at('d200', '青から', pre)
    if t > tc: fact(im, '青 → 黒の世界へ', appear(t, tc), 700, 960, 48, WHITE, GREY)
    return finish(im, gt, caption=CAP['bg1.jpg'] if t > tl else None, src='出典：JAMSTEC（深海＝水深200mより深い海）')
def s_quiz(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.05); d.rounded_rectangle((640, 110, 1600, 980), 30, fill=(2, 8, 22, int(200 * a)), outline=HUM + (int(255 * a),), width=5)
    alpha_text(im, (1120, 200), '問題', Fo(90), HUM, a, sw=3)
    alpha_text(im, (1120, 330), '息を止めて潜った 人間の', Fo(54), WHITE, appear(t, at('quiz', '息を', pre)), sw=2)
    alpha_text(im, (1120, 420), 'いちばん深い記録は？', Fo(64), WHITE, appear(t, at('quiz', 'いちばん', pre)), sw=2)
    tq = at('quiz', 'スカイツリー', pre)
    if t > tq:
        box(im, 700, 520, 400, 180, appear(t, tq), SKY); alpha_text(im, (900, 580), 'A', BE(70), SKY, appear(t, tq)); alpha_text(im, (900, 655), 'スカイツリーより深い', Fb(34), WHITE, appear(t, tq))
        box(im, 1140, 520, 400, 180, appear(t, tq + 0.3), ACC); alpha_text(im, (1340, 580), 'B', BE(70), ACC, appear(t, tq + 0.3)); alpha_text(im, (1340, 655), 'スカイツリーより浅い', Fb(34), WHITE, appear(t, tq + 0.3))
        alpha_text(im, (1120, 800), '（スカイツリー＝634m）', Fb(36), GREY, appear(t, tq + 0.5), sw=2)
        tc = pre + D['quiz'];
        if t > tc - 0.5:   # 考える時間のカウント
            k = min(1, (t - tc + 0.5) / 1.8); d.arc((1060, 840, 1180, 960), -90, -90 + 360 * k, fill=HUM + (255,), width=10)
            alpha_text(im, (1120, 900), str(max(1, 3 - int((t - tc + 0.5) / 0.6))), BE(60), WHITE, 1.0)
    return finish(im, gt)
def s_d214(t, Tt, gt, pre):
    im, cam = world(gt)
    alpha_text(im, (1120, 160), '答え', Fo(56), GREY, appear(t, 0.05), sw=2)
    big(im, '214m', appear(t, 0.2), 280, 150, HUM, x=1120)
    tr = at('d214', 'いちばん深い', pre)
    if t > tr: alpha_text(im, (1120, 400), 'B：スカイツリーより浅い（約3分の1）', Fo(46), WHITE, appear(t, tr), sw=3)
    tm = at('d214', 'おもり', pre); tw = at('d214', 'とても', pre)
    if tm < t < tw:
        panel(im, 'fd3.jpg', (t - tm) / 6, 760, 470, 300, 420, appear(t, tm))
        fact(im, 'おもりで降りて', appear(t, tm), 1110, 560, 46); fact(im, '袋をふくらませて 上がる', appear(t, at('d214', 'ふくらませ', pre)), 1110, 700, 46)
    if t > tw:
        a = appear(t, tw); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((720, 500, 1580, 880), 26, fill=(40, 0, 0, int(215 * a)), outline=RED + (int(255 * a),), width=6)
        alpha_text(im, (1150, 600), '⚠ とても危険な挑戦です', Fo(52), WHITE, a); alpha_text(im, (1150, 760), 'ぜったい まねしないで', Fo(76), RED, appear(t, at('d214', 'まねは', pre)), sw=3)
    return finish(im, gt, caption=CAP['fd3.jpg'] if tm < t < tw else None, src='出典：ギネス世界記録（素もぐり・ノーリミット 214m、2007年）')
def s_d332(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '332m', appear(t, 0.1), 160, 120, HUM, x=1120)
    alpha_text(im, (1120, 280), 'ボンベで潜った 人間の世界記録', Fo(50), WHITE, appear(t, at('d332', 'ボンベ', pre)), sw=3)
    tb = at('d332', 'それでも', pre)
    if t > tb - 1.5:
        u = (t - tb + 1.5) / 1.0
        bars(im, [('素もぐり', 214, HUM, u), ('ボンベ', 332, HUM, u - 0.4), ('スカイツリー', 634, SKY, u - 0.9)], appear(t, tb - 1.5), 700, 520, 520, 634)
    return finish(im, gt, src='出典：ギネス世界記録（スキューバの最深記録 332.35m、2014年）')
def s_d634(t, Tt, gt, pre):
    im, cam = world(gt)
    ts = at('d634', '東京', pre); tt = at('d634', 'てっぺん', pre); th = at('d634', '人間の記録', pre)
    if t < tt: panel(im, 'sky.jpg', t / Tt, 1340, 120, 260, 360, appear(t, ts))
    big(im, 'スカイツリーを さかさまに', appear(t, ts), 150, 64, SKY, x=820)
    th6 = at('d634', '六百', pre)
    if t > th6: big(im, '634m', appear(t, th6), 260, 96, SKY, x=820)
    if t > tt: alpha_text(im, (1260, ydepth(634, cam) - 80), 'てっぺん ↓', Fo(52), WHITE, appear(t, tt), anchor='lm', sw=3)
    if t > th:
        a = appear(t, th); d = ImageDraw.Draw(im, 'RGBA'); y0 = ydepth(0, cam); y1 = ydepth(332, cam)
        d.line((980, y0, 980, y1), fill=HUM + (int(255 * a),), width=10); d.line((955, y1, 1005, y1), fill=HUM + (int(255 * a),), width=8)
        fact(im, '人間の記録は スカイツリーの 半分ほど', a, 640, 900, 50, WHITE, HUM)
    return finish(im, gt, caption=CAP['sky.jpg'] if t < tt else None, src='東京スカイツリーの高さ 634m。人間の記録はボンベで332m')
def s_rh(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, 'でも 海の底は', appear(t, 0.05), 330, 84)
    big(im, 'まだまだ この先', appear(t, at('rh', 'まだまだ', pre)), 460, 110, ACC)
    ts = at('rh', 'ここから', pre)
    if t > ts:
        a = appear(t, ts); alpha_text(im, (1120, 680), 'スピード アップ', Fo(70), HUM, a, sw=3)
        for i in range(3): alpha_text(im, (1120, 790 + i * 60 + (t * 120 % 60)), '▼', Fo(56), HUM, a * (0.4 + 0.2 * i), sw=0)
    return finish(im, gt)
def s_d1000(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '1,000m', appear(t, 0.1), 160, 120)
    tk = at('d1000', '真っ暗', pre)
    if t > at('d1000', '日の光', pre): fact(im, '日の光が まったく届かない', appear(t, at('d1000', '日の光', pre)), 760, 330, 50)
    if t > tk: big(im, '真っ暗な世界', appear(t, tk), 520, 100, GREY, x=1120)
    tp = at('d1000', '水の重さ', pre)
    if t > tp: fact(im, '水の重さ：約100気圧', appear(t, tp), 820, 760, 54, ACC)
    return finish(im, gt, src='出典：NOAA（日の光は水深1,000mより下には届かない）')
def s_d2000(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '約2,000m', appear(t, 0.1), 160, 110, WHA)
    tm = at('d2000', 'マッコウクジラ', pre)
    panel(im, 'sw4.jpg', (t - tm) / Tt, 800, 280, 640, 400, appear(t, tm))
    if t > tm: fact(im, 'マッコウクジラ：エサのイカを探して', appear(t, tm), 720, 800, 50, WHITE, WHA)
    return finish(im, gt, caption=CAP['sw4.jpg'], src='深さは目安（マッコウクジラは1,000〜2,000mほどまで潜るとされる）')
def s_d2992(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '2,992m', appear(t, 0.1), 160, 120, WHA)
    ta = at('d2992', 'アカボウクジラ', pre); th = at('d2992', '哺乳類', pre); tx = at('d2992', '人間の', pre)
    if t < tx: panel(im, 'zc2.jpg', (t - ta) / Tt, 800, 280, 640, 400, appear(t, ta))
    if t > th and t < tx: fact(im, '息を止めて潜る 哺乳類の最深記録', appear(t, th), 720, 800, 50, WHITE, WHA)
    if t > tx - 0.2:
        u = (t - tx + 0.2) / 1.2
        bars(im, [('人間（素もぐり）', 214, HUM, u), ('アカボウクジラ', 2992, WHA, u - 0.3)], appear(t, tx - 0.2), 700, 420, 520, 2992)
        alpha_text(im, (1120, 720), '約14倍', Fo(110), WHA, appear(t, at('d2992', 'およそ', pre)), sw=4)
    return finish(im, gt, caption=CAP['zc2.jpg'] if t < tx else None, src='出典：Schorr ほか（2014）PLOS ONE')
def s_d3776(t, Tt, gt, pre):
    im, cam = world(gt)
    tf = at('d3776', '富士山', pre); tz = at('d3776', '実は', pre)
    if t < tz: panel(im, 'fuji.jpg', t / Tt, 1210, 640, 400, 260, appear(t, 0.2))
    big(im, '富士山を さかさまに', appear(t, 0.1), 160, 64, SKY, x=820)
    t3 = at('d3776', '三千七百七十六', pre)
    if t > t3: big(im, '3,776m', appear(t, t3), 270, 96, SKY, x=820)
    if t > tz:
        a = appear(t, tz); y = ydepth(3700, cam); d = ImageDraw.Draw(im, 'RGBA')
        for x in range(X0, X1, 18): d.line((x, y, x + 10, y), fill=(255, 255, 255, int(230 * a)), width=4)
        fact(im, '海の平均の深さ：約3,700m', a, 620, 860, 54, WHITE, SKY)
    tm = at('d3776', 'まるごと', pre)
    if t > tm: alpha_text(im, (1120, 420), '＝ 富士山が まるごと沈む', Fo(60), WHITE, appear(t, tm), sw=3)
    return finish(im, gt, caption=CAP['fuji.jpg'] if t < tz else None, src='山の形は横を縮めて表示。海の平均の深さ：NOAA（約3,682m）')
def thermo(im, x, y, h, a, u):
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.rounded_rectangle((x - 22, y, x + 22, y + h), 22, outline=WHITE + (A,), width=5); d.ellipse((x - 44, y + h - 20, x + 44, y + h + 68), outline=WHITE + (A,), width=5, fill=ACC + (A,))
    lv = h * (0.15 + 0.15 * u); d.rounded_rectangle((x - 12, y + h - lv, x + 12, y + h + 10), 12, fill=ACC + (A,))
def s_d5000(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '5,000m', appear(t, 0.1), 160, 120)
    th = at('d5000', '海の底の', pre)
    if t > th: fact(im, '海の底の 約半分は 深さ3,000〜6,000m', appear(t, th), 700, 330, 46)
    tp = at('d5000', '平らな', pre)
    if t > tp: fact(im, '平らな海底（深海平原）', appear(t, tp), 700, 460, 46, WHITE, GREY)
    tt = at('d5000', '水の温度', pre)
    if t > tt:
        a = appear(t, tt); thermo(im, 900, 560, 260, a, ease((t - tt) / 1.5))
        alpha_text(im, (1000, 640), '水温 1〜4℃', Fo(80), ACC, a, anchor='lm', sw=3)
        alpha_text(im, (1000, 780), '冷蔵庫の中くらい', Fo(60), WHITE, appear(t, at('d5000', '冷蔵庫', pre)), anchor='lm', sw=3)
    return finish(im, gt, src='出典：NOAA ほか（深海平原は海底の約半分、深さ3,000〜6,000m。深海の水温は約1〜4℃の目安）')
def s_d6500(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '6,500m', appear(t, 0.1), 160, 120, GRN)
    tsh = at('d6500', '有人', pre)
    panel(im, 'shk.jpg', (t - tsh) / Tt, 800, 280, 640, 427, appear(t, tsh))
    if t > tsh: fact(im, '日本の有人潜水調査船「しんかい6500」', appear(t, tsh), 660, 820, 48, WHITE, GRN)
    tp = at('d6500', '人が乗った', pre)
    if t > tp: fact(im, '人が乗ったまま 6,500mまで', appear(t, tp), 760, 950, 48, WHITE, GRN)
    return finish(im, gt, caption=CAP['shk.jpg'], src='出典：JAMSTEC（しんかい6500 最大潜航深度 6,500m）')
def snailfish(im, cx, cy, s, gt, a):
    """シンカイクサウオの仲間（イメージ）：大きな頭、細くなる尾、うすいピンクで透きとおった体"""
    if a <= 0.01: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); A = int(225 * a); col = (240, 205, 215, A)
    top, bot = [], []
    for k in range(61):
        u = k / 60; x = cx - s * 1.1 + s * 2.6 * u
        h = s * (0.46 * (1 - u) ** 0.9 if u > 0.18 else 0.46 * math.sqrt(max(0.0, 1 - ((0.18 - u) / 0.18) ** 2)) * (1 - 0.18) ** 0.9) + 2
        yo = math.sin(u * 5 - gt * 4) * s * 0.07 * u ** 1.5
        top.append((x, cy - h + yo)); bot.append((x, cy + h * 0.9 + yo))
    d.polygon(top + bot[::-1], fill=col)
    for k in range(18, 58, 3):   # 背びれ・しりびれ（すける）
        x, y = top[k]; d.line((x, y, x + s * 0.06, y - s * 0.12 * (1 - k / 60)), fill=(240, 210, 220, A // 2), width=3)
        x, y = bot[k]; d.line((x, y, x + s * 0.06, y + s * 0.1 * (1 - k / 60)), fill=(240, 210, 220, A // 2), width=3)
    fx, fy = cx - s * 0.45, cy + s * 0.1; fw = math.sin(gt * 3) * 0.1
    d.polygon([(fx, fy), (fx + s * 0.25, fy + s * (0.45 + fw)), (fx + s * 0.5, fy + s * (0.3 + fw)), (fx + s * 0.3, fy)], fill=(245, 215, 225, A // 2))
    d.ellipse((cx - s * 0.92, cy - s * 0.2, cx - s * 0.8, cy - s * 0.08), fill=(25, 25, 35, A))
    d.arc((cx - s * 1.08, cy - s * 0.05, cx - s * 0.9, cy + s * 0.1), 200, 330, fill=(180, 140, 150, A), width=3)
    b = L.filter(ImageFilter.GaussianBlur(1.2)); im.paste(b, (0, 0), b)
def s_d8336(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '8,336m', appear(t, 0.1), 160, 120, WHA)
    tf = at('d8336', '伊豆', pre)
    if t > at('d8336', '二〇二二年', pre): fact(im, '2022年 日本の近く「伊豆・小笠原海溝」', appear(t, at('d8336', '二〇二二年', pre)), 660, 330, 46)
    ts = at('d8336', '魚が', pre)
    if t > ts:
        a = appear(t, ts); snailfish(im, 1130 + 30 * math.sin(gt * 0.6), 560, 150, gt, a)
        alpha_text(im, (1500, 690), 'シンカイクサウオの仲間（絵・イメージ）', Fb(26), GREY, a, anchor='rm', sw=2)
    tr = at('d8336', '魚が見られた', pre)
    if t > tr: fact(im, '魚が見られた いちばん深い記録', appear(t, tr), 760, 860, 50, WHITE, WHA)
    return finish(im, gt, src='出典：西オーストラリア大学・東京海洋大学（2023年発表、2022年9月に撮影）')
def s_d8849(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, 'エベレストを さかさまに', appear(t, 0.1), 160, 64, SKY, x=820)
    te = at('d8849', '八千', pre)
    if t > te: big(im, '8,849m', appear(t, te), 270, 96, SKY, x=820)
    panel(im, 'ev.jpg', t / Tt, 1200, 120, 400, 260, appear(t, 0.3))
    tn = at('d8849', 'それでも', pre)
    if t > tn: fact(im, 'それでも まだ 底に着かない', appear(t, tn), 660, 900, 56)
    return finish(im, gt, caption=CAP['ev.jpg'], src='山の形は横を縮めて表示。エベレストの高さ 8,849m（2020年の測量）')
def s_d10900(t, Tt, gt, pre):
    im, cam = world(gt)
    big(im, '約10,900m', appear(t, 0.1), 150, 110, RED)
    tm = at('d10900', 'マリアナ', pre)
    if t > tm: alpha_text(im, (1120, 270), 'マリアナ海溝 チャレンジャー海淵', Fo(54), WHITE, appear(t, tm), sw=3)
    tl = at('d10900', 'ここが', pre)
    if t > tl: fact(im, '海の いちばん深い場所', appear(t, tl), 870, 380, 52, WHITE, RED)
    te = at('d10900', 'エベレストを', pre)
    if t > te:
        a = appear(t, te); d = ImageDraw.Draw(im, 'RGBA'); y0 = ydepth(8849, cam); y1 = ydepth(10900, cam)
        d.line((1500, y0, 1500, y1), fill=ACC + (int(255 * a),), width=8); d.line((1475, y0, 1525, y0), fill=ACC + (int(255 * a),), width=6); d.line((1475, y1, 1525, y1), fill=ACC + (int(255 * a),), width=6)
        alpha_text(im, (1480, (y0 + y1) / 2), 'まだ 約2,000mの水', Fo(48), ACC, appear(t, at('d10900', 'まだ', pre)), anchor='rm', sw=3)
    return finish(im, gt, src='出典：NOAA（チャレンジャー海淵 約10,900m。測り方で数十mちがう）')
def coin(im, cx, cy, r, a):
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.ellipse((cx - r, cy - r * 0.32, cx + r, cy + r * 0.32 + 14), fill=(150, 155, 165, A)); d.ellipse((cx - r, cy - r * 0.32, cx + r, cy + r * 0.32), fill=(215, 220, 228, A), outline=(250, 250, 255, A), width=3)
    alpha_text(im, (cx, cy), '1円', Fo(int(r * 0.4)), (120, 125, 135), a, sw=0)
def car(d, x, y, s, A):
    d.rounded_rectangle((x, y - s * 0.32, x + s, y), 14, fill=(225, 90, 80, A)); d.polygon([(x + s * 0.22, y - s * 0.32), (x + s * 0.35, y - s * 0.55), (x + s * 0.7, y - s * 0.55), (x + s * 0.82, y - s * 0.32)], fill=(225, 90, 80, A))
    d.polygon([(x + s * 0.3, y - s * 0.34), (x + s * 0.39, y - s * 0.5), (x + s * 0.66, y - s * 0.5), (x + s * 0.75, y - s * 0.34)], fill=(170, 210, 240, A))
    for wx in (0.24, 0.76): d.ellipse((x + s * wx - s * 0.1, y - s * 0.1, x + s * wx + s * 0.1, y + s * 0.1), fill=(30, 30, 35, A))
def s_press(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((X0 - 20, 0, X1, H), fill=(0, 0, 0, 120))
    big(im, '水の重さ 約1,100気圧', appear(t, 0.1), 140, 84, ACC, x=1000)
    tc = at('press', '一円玉', pre)
    if t > tc:
        a = appear(t, tc); coin(im, 1000, 850, 130, a)
        alpha_text(im, (1300, 850), '1円玉1枚（直径2cm）', Fb(34), WHITE, a, anchor='lm', sw=2)
        tt = at('press', '三・五トン', pre)
        if t > tt:
            u = ease((t - tt) / 0.7); y = 300 + 400 * u; A = int(255 * appear(t, tt))
            d.rectangle((900, y, 1100, y + 120), fill=(60, 65, 75, A), outline=WHITE + (A,), width=4)
            alpha_text(im, (1000, y + 60), '約3.5t', Fo(64), WHITE, appear(t, tt), sw=2)
        tk = at('press', '車', pre)
        if t > tk:
            A = int(255 * appear(t, tk)); car(d, 460, 520, 300, A); car(d, 1300, 520, 300, A)
            alpha_text(im, (1000, 280), '＝ 車 2台ぶん', Fo(70), HUM, appear(t, tk), sw=3)
    return finish(im, gt, src='目安：1,100気圧 × 1円玉の面積（約3.1平方cm）→ 約3.5トン')
def s_verdict(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((X0 - 20, 0, X1, H), fill=(0, 0, 0, 150))
    big(im, 'まとめ', appear(t, 0.05), 110, 70, GREY, x=1000)
    th = at('verdict', '息を止めた', pre); tp = at('verdict', '海のいちばん', pre); tb = at('verdict', 'でも', pre)
    if t < tb:
        # 海全体の深さ（横の帯）と、人間の記録
        x0, x1, y = 420, 1560, 480; a = appear(t, th)
        d.rounded_rectangle((x0, y - 50, x1, y + 50), 14, fill=(20, 60, 120, int(255 * a)), outline=WHITE + (int(220 * a),), width=3)
        alpha_text(im, (x1, y - 90), '海のいちばん深い所 約10,900m', Fb(36), WHITE, appear(t, tp), anchor='rm', sw=2)
        L = (x1 - x0) * 214 / 10900 * ease((t - th) / 0.8)
        d.rounded_rectangle((x0, y - 50, x0 + max(6, L), y + 50), 8, fill=HUM + (int(255 * a),))
        alpha_text(im, (x0, y + 100), '↑ 人間（素もぐり）214m', Fo(46), HUM, a, anchor='lm', sw=3)
        tt = at('verdict', 'たった', pre)
        if t > tt: big(im, 'たった 2%', appear(t, tt), 760, 150, HUM, x=1000)
    else:
        panel(im, 'shk.jpg', (t - tb) / 8, 640, 220, 720, 480, appear(t, tb))
        fact(im, '乗り物を作って 深い海を 調べ続けている', appear(t, at('verdict', 'しんかい', pre)), 560, 860, 52, WHITE, GRN)
    return finish(im, gt, caption=CAP['shk.jpg'] if t >= tb else None, src='214m ÷ 約10,900m ＝ 約2%' if t < tb else None)
def s_outro(t, Tt, gt, pre):
    im, cam = world(gt)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((X0 - 20, 0, X1, H), fill=(0, 0, 0, 120))
    big(im, 'あなたなら', appear(t, 0.05), 330, 90, x=1000)
    big(im, 'どの深さまで 行ってみたい？', appear(t, at('outro', 'どの', pre)), 480, 100, ACC, x=1000)
    big(im, 'コメントで 教えてね！', appear(t, at('outro', 'コメント', pre)), 700, 76, x=1000)
    return finish(im, gt)
def s_end(t, Tt, gt, pre):
    im = kb('sw4.jpg', W, H, 0.5, bright=0.35, blue=0.25, z0=1.2, z1=1.2, blur=8).copy(); im = vignette(im, 0.6)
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
