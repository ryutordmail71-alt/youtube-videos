"""ジェットコースター vs 戦闘機：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
R.PH = '/home/claude/rcf/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/rcf'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（G・速さは目安）'
CST = (255, 120, 70); JET = (110, 190, 255); WHITE = (255, 255, 255); SKY = (150, 220, 255)
META = json.load(open(f'{G}/ph/meta.json'))
def capn(n):
    m = META[n]; a = m['artist'] or '?'
    a = {'Flickr user divemasterking2000': 'divemasterking2000', 'US Air Force from USA': 'US Air Force', 'Master Sgt. Michael Haggerty': 'U.S. Air Force', 'United States Air Force': 'U.S. Air Force'}.get(a, a)
    return f"{a}（{m['lic']}）"
NAMES = {'jet_sky': '戦闘機 F-15', 'f15j': '航空自衛隊の F-15J', 'jet_ab': '戦闘機 F-15', 'jet_up': '戦闘機 F-15', 'cockpit': '操縦席（イメージ）', 'rossa': 'フォーミュラ・ロッサ',
         'rossa2': 'フォーミュラ・ロッサ', 'rossa3': 'フォーミュラ・ロッサ', 'falcon': 'ファルコンズ・フライト', 'sdragon': 'スチールドラゴン2000', 'sdragon2': 'スチールドラゴン2000',
         'drop': 'コースター（イメージ）', 'loop': 'コースター（イメージ）', 'curve': 'コースター（イメージ）', 'blue': 'ブルーインパルス T-4'}
def cap(*ns): return '写真：' + '／'.join(f"{NAMES[n.split('.')[0]]} {capn(n)}" for n in ns)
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
def box(im, x, y, w, h, a, col=GOLD):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD, center=False):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = W / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def human(d, x, yb, hp, a=1.0, col=(200, 210, 225)):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
def split(t, Tt, left, right, dark=0.8, gap=8, lkw=None, rkw=None, **kw):
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1); kw.setdefault('blue', 0.05)
    im.paste(kb(left, W // 2 - gap, H, u, bright=dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(kb(right, W // 2 - gap, H, u, bright=dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), no, Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def winner(im, t, t0, who, y=430, x=None):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = x or W / 2; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'jet': 'WIN！ 戦闘機', 'cst': 'WIN！ コースター'}[who]; ww = 330 if who == 'jet' else 400
    col = (20, 60, 140) if who == 'jet' else (150, 60, 10)
    d.rounded_rectangle((x - ww * s, y - 85 * s, x + ww * s, y + 85 * s), 30, fill=col + (int(225 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, y), txt, Mi(int(84 * s)), WHITE, a)
def panel(im, name, u, x, y, w, h, a, col, bright=0.95, **kw):
    if a <= 0.01: return
    p = kb(name, w, h, u, bright=bright, blue=0.0, **kw); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=int(255 * a))
    im.paste(p, (int(x), int(y)), m); ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x - 3, y - 3, x + w + 2, y + h + 2), 20, outline=col + (int(255 * a),), width=5)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('jet_sky.jpg', 1, 2, 1.0, z0=1.15, z1=1.15); alpha_text(im, (W / 2, 880), '9G ＝ 体重の9倍', Mi(120), JET, 1.0, sw=4); return finish(im, gt)
    im = split(t, Tt, 'drop.jpg', 'jet_sky.jpg', 0.95, lkw=dict(z0=1.0, z1=1.15, cy0=0.4, cy1=0.6), rkw=dict(z0=1.25, z1=1.05))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 140))
    alpha_text(im, (W / 2, 120), '体にかかる力が 大きいのは どっち？', Mi(96), PALE, 1.0)
    alpha_text(im, (W * 0.25, 930), 'ジェットコースター', Mi(96), CST, 1.0); alpha_text(im, (W * 0.75, 930), '戦闘機', Mi(120), JET, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), WHITE, 1.0, sw=4)
    tn = at('hook', '何倍', pre)
    if t > tn: fact(im, 'そして 何倍ちがう？', appear(t, tn), 0, 380, 64, GOLD, center=True)
    return finish(im, gt, caption=cap('drop.jpg', 'jet_sky.jpg'))
def s_title(t, Tt, gt, pre):
    im = base('rossa.jpg', t, Tt, 0.35, blur=3, z0=1.05, z1=1.15)
    alpha_text(im, (W / 2, 120), '実際のデータで 3つの勝負', Mi(80), GOLD, appear(t, 0.05))
    items = [('一回戦は', '速さ', JET), ('二回戦は', '体にかかる力（G）', CST), ('決勝は', 'ふつうの人が 乗れるのは？', GOLD)]
    for i, (k, s, col) in enumerate(items):
        S.card(im, 260, 220 + i * 170, 1400, 135, i + 1, s, appear(t, at('title', k, pre), 0.4), col=col)
    ta = at('title', 'あなたは', pre)
    if t > ta:
        a = appear(t, ta); alpha_text(im, (W / 2, 790), '力は 何倍ちがう？ 予想してね', Mi(72), PALE, a)
        for i, o in enumerate(('A  約2倍', 'B  約5倍', 'C  10倍以上')):
            b = appear(t, ta + 0.4 + 0.3 * i); x = 330 + i * 450; box(im, x, 860, 380, 110, b, GOLD); alpha_text(im, (x + 190, 915), o, Mi(58), WHITE, b)
    return finish(im, gt, caption=cap('rossa.jpg'))
def s_r1(t, Tt, gt, pre):
    t1 = at('r1', '世界一速い', pre); t2 = at('r1', '日本では', pre); t3 = at('r1', '対する', pre); t4 = at('r1', 'その差', pre); tw = at('r1', '一回戦は', pre)
    if t < t2: nm, col, kw = 'falcon.jpg', CST, dict(z0=1.0, z1=1.12)
    elif t < t3: nm, col, kw = 'sdragon2.jpg', CST, dict(z0=1.05, z1=1.2, cx0=0.35, cx1=0.4)
    else: nm, col, kw = 'jet_up.jpg', JET, dict(z0=1.0, z1=1.2)
    im = base(nm, t, Tt, 0.25, blur=6, z0=1.1, z1=1.2); roundhead(im, t, '第1回戦', '速さ')
    seg = (t1, t2, t3, 1e9); k = 0 if t < t2 else (1 if t < t3 else 2); u = (t - seg[k]) / max(1, seg[k + 1] - seg[k]) if k < 2 else (t - t3) / 10
    panel(im, nm, min(1, max(0, u)), 120, 270, 780, 480, appear(t, t1 if k == 0 else seg[k], 0.4), col, **kw)
    lab = [('ファルコンズ・フライト', 'サウジアラビア・2025年12月開業'), ('スチールドラゴン2000', '三重県（ナガシマスパーランド）'), ('戦闘機（F-15 など）', '高い空なら マッハ2以上')][k]
    alpha_text(im, (510, 800), lab[0], Mi(52), col, appear(t, seg[k] if k else t1)); alpha_text(im, (510, 860), lab[1], Fb(34), GREY, appear(t, (seg[k] if k else t1) + 0.2), sw=2)
    d = ImageDraw.Draw(im, 'RGBA'); x0 = 1000; L = 820
    rows = [('スチールドラゴン2000', 153, CST, t2 + 2.5, '時速153km'), ('ファルコンズ・フライト', 250, CST, t1 + 4.5, '時速250km'), ('戦闘機', 2000, JET, t3 + 4.0, '時速2,000km以上')]
    for i, (nm2, v, c, ts, lb) in enumerate(rows):
        uu = ease((t - ts) / 1.0)
        if uu <= 0: continue
        y = 330 + i * 150; alpha_text(im, (x0, y - 50), nm2, Fb(32), c, fade(uu * 3), anchor='lm', sw=2)
        d.rounded_rectangle((x0, y - 26, x0 + max(30, L * v / 2000 * uu), y + 26), 12, fill=c + (240,))
        alpha_text(im, (x0 + max(30, L * v / 2000 * uu) + 16 if v < 2000 else x0 + L - 10, y + (0 if v < 2000 else 60)), lb, Mi(44), WHITE, fade(uu * 2 - 0.5), anchor='lm' if v < 2000 else 'rm')
    if t > t4: fact(im, '速さの差は 8倍以上', appear(t, t4), 1000, 785, 62, GOLD, JET)
    winner(im, t, tw, 'jet', y=965, x=1410)
    return finish(im, gt, caption=cap(nm), src='ファルコンズ・フライト／スチールドラゴン2000：運営会社・Wikipedia／戦闘機：目安')
def gauge(im, cx, cy, r, g, a=1.0, col=CST, gmax=10):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(6, 10, 20, int(220 * a)), outline=(200, 205, 215, int(200 * a)), width=4)
    for i in range(gmax + 1):
        ang = math.radians(225 - 270 * i / gmax); x1, y1 = cx + r * 0.88 * math.cos(ang), cy - r * 0.88 * math.sin(ang); x2, y2 = cx + r * 0.75 * math.cos(ang), cy - r * 0.75 * math.sin(ang)
        d.line((x1, y1, x2, y2), fill=(220, 225, 235, int(255 * a)), width=4); alpha_text(im, (cx + r * 0.62 * math.cos(ang), cy - r * 0.62 * math.sin(ang)), str(i), Fb(int(r * 0.13)), GREY, a, sw=0)
    for i in range(int(g * 10)):
        ang0 = math.radians(225 - 270 * i / (gmax * 10)); ang1 = math.radians(225 - 270 * (i + 1) / (gmax * 10))
        c2 = col if i < 50 else (RED if i >= 60 else GOLD)
        d.line((cx + r * 0.94 * math.cos(ang0), cy - r * 0.94 * math.sin(ang0), cx + r * 0.94 * math.cos(ang1), cy - r * 0.94 * math.sin(ang1)), fill=c2 + (int(255 * a),), width=int(r * 0.07))
    ang = math.radians(225 - 270 * min(g, gmax) / gmax); d.line((cx, cy, cx + r * 0.7 * math.cos(ang), cy - r * 0.7 * math.sin(ang)), fill=(255, 255, 255, int(255 * a)), width=8)
    alpha_text(im, (cx, cy + r * 0.45), f'{g:.1f}G', BE(int(r * 0.42)), WHITE, a, sw=2)
def s_r2(t, Tt, gt, pre):
    t1 = at('r2', '地球の上', pre); t2 = at('r2', '発進の', pre); t3 = at('r2', '乗っている', pre); t4 = at('r2', '体重六十キロの人', pre); t5 = at('r2', '対する', pre)
    t6 = at('r2', '体重六十キロなら', pre); t7 = at('r2', '自分の体', pre); tw = at('r2', '二回戦も', pre)
    jet = t > t5
    im = base('jet_ab.jpg' if jet else 'rossa2.jpg', t, Tt, 0.3, blur=4, z0=1.05, z1=1.2); roundhead(im, t, '第2回戦', '体にかかる力（G）')
    if t < t2: g = 1.0; lab = '立っているだけで 1G'
    elif t < t3: u = min(1, (t - t2) / 4.0); g = 1 + 0.7 * u; lab = '0→時速240km（4.9秒）'
    elif not jet: g = 1.7 + 3.1 * ease((t - t3) / 1.6); lab = 'コースターの いちばん大きい時'
    else: g = 4.8 + 4.2 * ease((t - t5) / 1.6); lab = '戦闘機の いちばん大きい時'
    a = appear(t, t1 - 0.3); gauge(im, 470, 600, 300, g, a, JET if jet else CST)
    alpha_text(im, (470, 960), lab, Mi(46), JET if jet else CST, a)
    if t2 < t < t5: panel(im, 'rossa.jpg', (t - t2) / 12, 1000, 280, 760, 330, appear(t, t2), CST)
    if t > t5: panel(im, 'jet_sky.jpg', (t - t5) / 12, 1000, 280, 760, 330, appear(t, t5), JET)
    d = ImageDraw.Draw(im, 'RGBA')
    if t > t4:   # 体重60kgの人が何人分の重さ
        n = 4.8 if t < t6 else 9; kg = 288 if t < t6 else 540; col = CST if t < t6 else JET; a2 = appear(t, t4 if t < t6 else t6)
        alpha_text(im, (1380, 680), f'体重60kgの人 → {kg}kg', Mi(58), col, a2)
        for i in range(9):
            frac = min(1, max(0, n - i));
            if frac <= 0: continue
            human(d, 1050 + i * 80, 900, 150, a2 * (0.4 + 0.6 * frac), col)
        if t > t7: alpha_text(im, (1380, 970), '自分の体が 9人分の重さ', Mi(54), GOLD, appear(t, t7))
    winner(im, t, tw, 'jet', y=470, x=1380)
    return finish(im, gt, caption=cap('jet_sky.jpg' if jet else 'rossa.jpg'), src='フォーミュラ・ロッサ：ギネス世界記録（2026年）・Wikipedia／戦闘機の9G：アメリカ連邦航空局（FAA）')
def s_rh(t, Tt, gt, pre):
    im = base('jet_up.jpg', t, Tt, 0.25, blur=6, z0=1.15, z1=1.3); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 140), '2勝0敗で 戦闘機', Mi(80), JET, appear(t, 0.05))
    ta = at('rh', '速さは', pre); tb = at('rh', '力は', pre); tc = at('rh', 'なぜ', pre)
    for i, (lab, cv, jv, ts, res) in enumerate((('速さ', 250, 2000, ta, '8倍以上'), ('力（G）', 4.8, 9, tb, '2倍もない'))):
        u = ease((t - ts) / 0.9)
        if u <= 0: continue
        y = 360 + i * 260; alpha_text(im, (300, y + 30), lab, Mi(64), PALE, fade(u * 3), anchor='rm')
        L = 1000; d.rounded_rectangle((360, y - 30, 360 + L * cv / jv * u, y + 20), 10, fill=CST + (240,)); d.rounded_rectangle((360, y + 40, 360 + L * u, y + 90), 10, fill=JET + (240,))
        alpha_text(im, (1400, y + 30), res, Mi(70), GOLD if i == 0 else RED, fade(u * 2 - 0.6), anchor='lm')
    alpha_text(im, (200, 960), '■ コースター', Fb(34), CST, appear(t, ta), anchor='lm', sw=2); alpha_text(im, (520, 960), '■ 戦闘機', Fb(34), JET, appear(t, ta), anchor='lm', sw=2)
    if t > tc: alpha_text(im, (W / 2, 860), 'なぜ？', Mi(110), WHITE, appear(t, tc))
    return finish(im, gt, caption=cap('jet_up.jpg'))
def track_pt(s):
    """0〜1 のコース（まっすぐ→発進して上る→カーブ→谷の底→上る）"""
    xs = 140 + 1640 * s; B, Rr, Dp = 820, 260, 330
    if s < 0.45: y = B
    elif s < 0.7: y = B - Rr * math.sin((s - 0.45) / 0.25 * math.pi / 2)
    else: y = (B - Rr) + Dp * math.sin(math.pi * (s - 0.7) / 0.3)
    return xs, y
def s_why(t, Tt, gt, pre):
    im = base('curve.jpg', t, Tt, 0.22, blur=6, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    ta = at('why', '決める', pre); tb = at('why', '一秒で', pre); tc = at('why', 'だから', pre); td = at('why', '力が大きく', pre)
    te = at('why', '急に速く', pre); tf = at('why', '急なカーブ', pre); tg = at('why', '谷の底', pre)
    alpha_text(im, (W / 2, 110), '力は「速さ」では決まらない', Mi(80), PALE, appear(t, 0.1))
    if t > ta: alpha_text(im, (W / 2, 220), '決めるのは 速さの「変わり方」', Mi(76), GOLD, appear(t, ta))
    if tb < t < td:
        a = appear(t, tb); box(im, 330, 300, 1260, 150, a, GOLD)
        alpha_text(im, (W / 2, 375), '1秒で 時速 約35km 変わる ＝ 1G', Mi(70), WHITE, a)
    pts = [track_pt(i / 200) for i in range(201)]
    a = appear(t, 0.3)
    if a > 0:
        d.line(pts, fill=(200, 205, 220, int(220 * a)), width=10)
        s = min(1, max(0, (t - tc) / max(1, Tt - tc - 1)))
        if t < td: s = min(0.42, max(0, t - tc) / 6 * 0.42)
        else: s = 0.0 if t < te else (0.5 if t < tf else (0.62 if t < tg else 0.85))
        x, y = track_pt(s); d.rounded_rectangle((x - 40, y - 46, x + 40, y - 6), 10, fill=CST + (int(255 * a),))
        gnow = 1.0 if (t < td or t < te) else ({0.5: 1.7, 0.62: 3.5, 0.85: 4.8}[s])
        alpha_text(im, (x, y - 100), f'{gnow:.1f}G', BE(70), WHITE if gnow == 1 else GOLD, a)
        if tc < t < td: alpha_text(im, (300, 930), '時速250kmでも まっすぐ同じ速さ → よけいな力は 0', Mi(50), ICE, appear(t, tc + 1.0), anchor='lm')
        for tt, s2, lb in ((te, 0.5, '急に速くなる 発進'), (tf, 0.62, '急なカーブ'), (tg, 0.85, '谷の底（上に向きを変える）')):
            if t > tt:
                x2, y2 = track_pt(s2); b = appear(t, tt); d.ellipse((x2 - 18, y2 - 18, x2 + 18, y2 + 18), outline=RED + (int(255 * b),), width=6)
                alpha_text(im, (x2 + (0 if s2 != 0.85 else 0), y2 + 70 if s2 != 0.62 else y2 - 80), lb, Mi(44), RED, b)
    return finish(im, gt, caption=cap('curve.jpg'), src='1G ＝ 1秒あたり時速約35kmの変化（Wikipedia「G-force」）。Gの値は目安')
def s_hee(t, Tt, gt, pre):
    im = base('rossa3.jpg', t, Tt, 0.25, blur=5, z0=1.05, z1=1.2); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), '身近なものの G', Mi(80), PALE, appear(t, 0.05))
    rows = [('立っているとき', 1.0, GREY, 0.3), ('スポーツカーの発進（2.4秒で時速100km）', 1.55, ICE, at('hee', '速いスポーツカー', pre) + 1.0),
            ('世界一のコースターの発進', 1.7, CST, at('hee', '世界一の', pre)), ('くしゃみの瞬間（頭）', 2.9, RED, at('hee', 'くしゃみをした', pre) + 1.0)]
    x0 = 160; L = 1300
    for i, (lab, g, col, ts) in enumerate(rows):
        u = ease((t - ts) / 0.9)
        if u <= 0: continue
        y = 280 + i * 165; alpha_text(im, (x0, y - 48), lab, Fb(38), col, fade(u * 3), anchor='lm', sw=2)
        d.rounded_rectangle((x0, y - 18, x0 + L * g / 3 * u, y + 40), 12, fill=col + (240,))
        alpha_text(im, (x0 + L * g / 3 * u + 24, y + 11), f'{g}G', BE(80), WHITE, fade(u * 2 - 0.5), anchor='lm')
    tk = at('hee', 'なんと', pre)
    if t > tk and t < rows[3][3]: alpha_text(im, (W / 2, 860), 'なんと… くしゃみ', Mi(90), RED, appear(t, tk))
    tz = at('hee', 'ただし', pre)
    if t > tz: fact(im, 'ただし ほんの一瞬', appear(t, tz), 0, 960, 56, PALE, RED, center=True)
    return finish(im, gt, caption=cap('rossa3.jpg'), src='Wikipedia「G-force」の表（くしゃみ 2.9G など）・フォーミュラ・ロッサ発進 最大1.7G。数値は目安')
def s_body(t, Tt, gt, pre):
    ta = at('body', '力がかかると、血', pre); tb = at('body', 'まず', pre); tc = at('body', '灰色', pre); td = at('body', '真っ暗', pre); te = at('body', '最後は', pre)
    im = base('cockpit.jpg', t, Tt, 0.8, blue=0.0, z0=1.0, z1=1.2)
    k = 0 if t < tb else (1 if t < tc else (2 if t < td else (3 if t < te else 4)))
    tun = [0, 0.45, 0.6, 0.85, 1.0][k]; tun0 = [0, 0, 0.45, 0.6, 0.85][k]; tk = [0, tb, tc, td, te][k]; tun = tun0 + (tun - tun0) * ease((t - tk) / 1.2) if k else 0
    if k >= 2: im = ImageEnhance.Color(im).enhance(max(0, 1 - ease((t - tc) / 1.0)))
    if tun > 0:
        yy, xx = np.mgrid[0:H:4, 0:W:4]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        R0 = 1.5 * (1 - tun); m = np.clip((r - R0) / 0.35, 0, 1); m = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        im.paste((0, 0, 0), (0, 0), m)
    if k == 4: im = Image.blend(im, Image.new('RGB', (W, H)), min(1, (t - te) / 1.0) * 0.9)
    alpha_text(im, (W / 2, 110), '大きな力がかかると 体の中では？', Mi(72), PALE, appear(t, 0.05))
    if t > ta and t < tb + 0.5:
        a = appear(t, ta); fact(im, '血も重くなり 心臓が頭まで押し上げにくくなる', a, 0, 260, 54, PALE, RED, center=True)
    steps = ['① まわりが見えにくい', '② 目の前が灰色に', '③ 真っ暗に', '④ 気を失う']
    for i, (s, ts) in enumerate(zip(steps, (tb, tc, td, te))):
        if t > ts: alpha_text(im, (W / 2, 420 + i * 120), s, Mi(70), [WHITE, GREY, ICE, RED][i], appear(t, ts))
    return finish(im, gt, caption=cap('cockpit.jpg'), src='アメリカ連邦航空局（FAA）「Acceleration in Aviation: G-Force」より')
def s_final(t, Tt, gt, pre):
    t1 = at('final', 'ふつうの人は', pre); t2 = at('final', 'だから', pre); t3 = at('final', 'いま動いて', pre); t4 = at('final', 'しかも', pre); t5 = at('final', 'いっぽう', pre); tw = at('final', '決勝は、ふつうの人が乗れる', pre)
    jet = t > t5
    im = base('f15j.jpg' if jet else 'loop.jpg', t, Tt, 0.28, blur=4, z0=1.05, z1=1.2); roundhead(im, t, '決勝', 'ふつうの人が 乗れるのは？')
    d = ImageDraw.Draw(im, 'RGBA'); X = 300; Y0, Y1 = 980, 300; gy = lambda g: Y0 - (Y0 - Y1) * g / 10
    d.line((X, Y0, X, Y1), fill=(220, 225, 235, 255), width=6)
    for g in range(0, 11):
        d.line((X - 20, gy(g), X, gy(g)), fill=(220, 225, 235, 255), width=4); alpha_text(im, (X - 40, gy(g)), f'{g}G', Fb(30), GREY, 1.0, anchor='rm', sw=2)
    marks = [(5.0, 'ふつうの人が 気を失う目安 約5G', RED, t1), (6.0, 'コースターの設計の目安 約6G', CST, t2), (5.9, 'いま動いている中で最大 約5.9G', CST, t3), (9.0, '戦闘機 9G（特別なスーツ＋訓練）', JET, t5)]
    for g, lb, col, ts in marks:
        a = appear(t, ts)
        if a <= 0: continue
        y = gy(g); d.line((X, y, X + 1300 * a, y), fill=col + (int(200 * a),), width=6 if g != 5.9 else 3)
        yy = y - 34 if g in (6.0, 9.0) else (y + 34 if g == 5.0 else y - 34)
        if g == 6.0: alpha_text(im, (X + 30, y - 34), lb, Mi(44), col, a, anchor='lm')
        else: alpha_text(im, (X + 1300, yy), lb, Mi(44), col, a, anchor='rm')
    if t > t1 and t < t5:
        k = min(1, (t - t1) / 2.0); d.rectangle((X + 10, gy(10), X + 1300, gy(5)), fill=(200, 30, 30, int(40 * k)))
    if t4 < t < t5 + 0.5:
        a = appear(t, t4); fact(im, 'コースターの大きな力は 一瞬で終わる', a, 170, 1000 - 30, 50, PALE, CST)
    if t2 < t < t5: panel(im, 'loop.jpg', (t - t2) / 15, 1120, 700, 560, 300, appear(t, t2 + 0.2), CST)
    if t > t5: panel(im, 'f15j.jpg', (t - t5) / 12, 1120, 700, 560, 300, appear(t, t5 + 0.2), JET)
    if t1 < t < t2:
        a = appear(t, t1 + 0.6); d.rounded_rectangle((1120, 700, 1680, 1000), 18, fill=(10, 10, 20, int(200 * a)), outline=RED + (int(255 * a),), width=4)
        for i, s2 in enumerate(('まわりが見えにくい', '目の前が灰色', '真っ暗', '気を失う')):
            alpha_text(im, (1400, 740 + i * 66), s2, Mi(40), [WHITE, GREY, ICE, RED][i], appear(t, t1 + 0.8 + i * 0.5))
    winner(im, t, tw, 'cst', y=640, x=820)
    return finish(im, gt, caption=cap('f15j.jpg' if jet else 'loop.jpg'), src='約5G：Wikipedia「G-force」／6Gの目安：Science News（2026年）／9G：FAA')
def s_lesson(t, Tt, gt, pre):
    im = base('loop.jpg', t, Tt, 0.4, z0=1.0, z1=1.1, blur=2)
    alpha_text(im, (W / 2, 110), 'コースターに 乗るときは', Mi(80), GOLD, appear(t, 0.05))
    items = [('身長', '身長の決まりを 守る'), ('体調', '体調の注意を 必ず守る'), ('だれでも', '力を計算して 決められているから')]
    for i, (k, s) in enumerate(items):
        S.card(im, 230, 230 + i * 200, 1460, 150, i + 1, s, appear(t, at('lesson', k, pre), 0.4), col=CST if i < 2 else ICE)
    return finish(im, gt, caption=cap('loop.jpg'))
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 'drop.jpg', 'jet_sky.jpg', 0.45, blur=2, rkw=dict(z0=1.2, z1=1.05))
    alpha_text(im, (W / 2, 150), '速さも 力も 戦闘機の勝ち', Mi(80), JET, appear(t, at('outro', '速さも', pre)))
    alpha_text(im, (W / 2, 300), 'でも 速さは8倍以上なのに 力は2倍もない', Mi(72), GOLD, appear(t, at('outro', 'でも', pre)))
    alpha_text(im, (W / 2, 600), 'あなたが 乗ってみたいのは', Mi(90), PALE, appear(t, at('outro', 'あなたが', pre)))
    alpha_text(im, (W / 2, 750), 'どっち？', Mi(130), GOLD, appear(t, at('outro', 'どっち', pre)))
    alpha_text(im, (W / 2, 910), 'コメントで教えて！', Mi(70), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, caption=cap('drop.jpg', 'jet_sky.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('jet_up.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.7), ('r1', s_r1, 0.4, 1.2), ('r2', s_r2, 0.4, 1.2), ('rh', s_rh, 0.3, 0.6),
         ('why', s_why, 0.4, 0.8), ('hee', s_hee, 0.4, 1.0), ('body', s_body, 0.4, 0.8), ('final', s_final, 0.4, 1.2), ('lesson', s_lesson, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
