"""世界一長い船を立てたら東京タワーより高い？：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/shp'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は目安）'
WHITE = (255, 255, 255); RED2 = (255, 70, 60); ORG = (255, 150, 70); LIME = (150, 230, 120); TEAL = (110, 220, 200); BLUE = (120, 180, 255); STEEL = (190, 200, 215)
CRED = {c['file']: c for c in json.load(open(f'{G}/ph/credits.json'))}
def cap(n):
    c = CRED.get(n)
    if not c: return None
    return f"写真：{(c.get('creator') or '?')[:24]}（{c['license'].strip()}）"
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size
    if caption: d.text((w - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, h - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((w - 22, h - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, bright=0.8, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, t / max(Tt, 1), bright=bright, **kw).copy()
def dark(col=(10, 22, 38)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=ORG, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(8, 12, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=WHITE, bcol=ORG, center=False, cx=None):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    if center: x = (im.size[0] if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def stamp(im, cx, cy, s, col, a, size=120, rot=-8):
    if a <= 0.01: return
    f = Fo(size); bb = f.getbbox(s); w, h = bb[2] + 80, bb[3] + 60
    L = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 24, fill=(0, 0, 0, 150), outline=col + (255,), width=12); d.text((w / 2 + 20, h / 2 + 20), s, font=f, fill=col + (255,), anchor='mm')
    sc = 1 + 0.6 * (1 - ease(a)); L = L.rotate(rot, expand=True, resample=Image.BICUBIC); L = L.resize((int(L.width * sc), int(L.height * sc)))
    L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, a * 1.5)))); im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
def counter(t, t0, d, v0, v1): return v0 + (v1 - v0) * ease((t - t0) / d)
# ---------- 形（シルエット） ----------
def tower(im, x, gy, hp, a=1.0):
    """東京タワー：赤白の鉄塔（hp=高さpx）"""
    if a <= 0.01 or hp < 2: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a); bw = hp * 0.30
    def wid(y):  # y:0(下)〜1(上) の半幅
        return bw / 2 * (1 - y) ** 2.2 + hp * 0.008
    red = (230, 70, 40, A); wht = (245, 245, 245, A)
    n = 7
    for i in range(n):
        y0, y1 = i / n * 0.92, (i + 1) / n * 0.92
        pts = [(x - wid(y0), gy - hp * y0), (x + wid(y0), gy - hp * y0), (x + wid(y1), gy - hp * y1), (x - wid(y1), gy - hp * y1)]
        d.polygon(pts, fill=red if i % 2 == 0 else wht)
    for yy in (0.45, 0.75):   # 展望台
        w_ = wid(yy) + hp * 0.03; d.rectangle((x - w_, gy - hp * yy - hp * 0.025, x + w_, gy - hp * yy + hp * 0.01), fill=(250, 250, 250, A))
    d.rectangle((x - max(1.5, hp * 0.006), gy - hp, x + max(1.5, hp * 0.006), gy - hp * 0.92), fill=red)
    if hp > 80:  # 脚のあいだの空き
        d.polygon([(x - bw * 0.22, gy), (x + bw * 0.22, gy), (x, gy - hp * 0.13)], fill=(0, 0, 0, int(160 * a)))
def skytree(im, x, gy, hp, a=1.0):
    if a <= 0.01 or hp < 2: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a); bw = hp * 0.11
    pts = [(x - bw / 2, gy), (x + bw / 2, gy), (x + bw * 0.12, gy - hp * 0.85), (x - bw * 0.12, gy - hp * 0.85)]
    d.polygon(pts, fill=(225, 235, 248, A))
    for yy, ww in ((0.55, 0.11), (0.71, 0.085)): d.rectangle((x - hp * ww / 2, gy - hp * yy - hp * 0.02, x + hp * ww / 2, gy - hp * yy + hp * 0.01), fill=(160, 200, 240, A))
    d.rectangle((x - max(1.5, hp * 0.007), gy - hp, x + max(1.5, hp * 0.007), gy - hp * 0.85), fill=(225, 235, 248, A))
def ship_layer(L, Wp, kind, col):
    """横向きの船の絵（左が船尾、右が船首）を L(RGBA) に描く。Wp：長さpx"""
    d = ImageDraw.Draw(L); h = L.size[1]; m = h * 0.5
    if kind == 'plane':
        d.rounded_rectangle((0, m - h * 0.18, Wp * 0.95, m + h * 0.18), int(h * 0.18), fill=col + (255,))
        d.polygon([(Wp * 0.95, m - h * 0.18), (Wp, m), (Wp * 0.95, m + h * 0.18)], fill=col + (255,))
        d.polygon([(Wp * 0.42, m), (Wp * 0.62, m), (Wp * 0.40, 0), (Wp * 0.32, 0)], fill=col + (255,)); d.polygon([(Wp * 0.42, m), (Wp * 0.62, m), (Wp * 0.40, h), (Wp * 0.32, h)], fill=col + (255,))
        d.polygon([(0, m), (Wp * 0.1, m), (Wp * 0.02, h * 0.1), (0, h * 0.1)], fill=col + (255,)); return
    hull = [(0, h * 0.12), (Wp * 0.93, h * 0.12), (Wp, m), (Wp * 0.93, h * 0.88), (0, h * 0.88)]
    d.polygon(hull, fill=col + (255,))
    dk = tuple(int(c * 0.7) for c in col)
    if kind == 'cruise':
        d.rectangle((Wp * 0.04, h * 0.2, Wp * 0.85, h * 0.8), fill=(245, 245, 250, 255))
        for k in range(12): d.line((Wp * (0.06 + k * 0.065), h * 0.25, Wp * (0.06 + k * 0.065), h * 0.75), fill=(120, 170, 220, 255), width=max(1, int(Wp * 0.01)))
    elif kind == 'cont':
        cs = [(200, 70, 60), (60, 120, 200), (230, 170, 60), (90, 160, 90)]
        n = 14
        for k in range(n): d.rectangle((Wp * (0.1 + k * 0.058), h * 0.18, Wp * (0.1 + k * 0.058) + Wp * 0.05, h * 0.82), fill=cs[k % 4] + (255,))
        d.rectangle((Wp * 0.01, h * 0.25, Wp * 0.08, h * 0.75), fill=(240, 240, 240, 255))
    elif kind in ('tanker', 'flng'):
        d.line((Wp * 0.1, m, Wp * 0.9, m), fill=dk + (255,), width=max(2, int(h * 0.08)))
        for k in range(8): d.ellipse((Wp * (0.15 + k * 0.09) - h * 0.08, m - h * 0.08, Wp * (0.15 + k * 0.09) + h * 0.08, m + h * 0.08), fill=dk + (255,))
        if kind == 'flng':
            for k in range(6): d.rectangle((Wp * (0.2 + k * 0.11), h * 0.22, Wp * (0.2 + k * 0.11) + Wp * 0.07, h * 0.78), fill=(170, 175, 185, 255))
            d.rectangle((Wp * 0.88, h * 0.3, Wp * 0.94, h * 0.7), fill=(230, 230, 235, 255))
        d.rectangle((Wp * 0.01, h * 0.22, Wp * 0.07, h * 0.78), fill=(240, 240, 240, 255))
SHIPS = {'plane': (76, 'ジャンボ機', (200, 210, 225), 'plane', 64), 'cruise': (365, 'クルーズ船', (60, 90, 160), 'cruise', 48),
         'cont': (400, 'コンテナ船', (40, 60, 80), 'cont', 61), 'sg': (458, 'シーワイズ・ジャイアント', (150, 60, 45), 'tanker', 69), 'flng': (488, 'プレリュード', (120, 125, 135), 'flng', 74)}
def shipv(im, x, gy, kind, sc, a=1.0, ang=90.0, grow=1.0, wide=2.2):
    """船を描く。ang=0 で横（海に浮かぶ）、90 で船尾を下に縦に立つ。sc：1mあたりpx。幅は見やすく wide 倍"""
    if a <= 0.01: return
    m, _, col, k, beam = SHIPS[kind]; Lp = max(4, m * sc * grow); Hp = max(10, beam * sc * wide)
    L = Image.new('RGBA', (int(Lp) + 2, int(Hp) + 2), (0, 0, 0, 0)); ship_layer(L, Lp, k, col)
    R_ = L.rotate(ang, expand=True, resample=Image.BICUBIC)
    if a < 1: R_.putalpha(R_.getchannel('A').point(lambda v: int(v * a)))
    th = math.radians(ang)
    # 船尾の下の角を (x, gy) に合わせる（簡単に：回した絵の下の中央を合わせる）
    cx = x + (Lp / 2) * math.cos(th) - 0; cy = gy - (Lp / 2) * math.sin(th) - Hp / 2 * math.cos(th)
    im.paste(R_, (int(cx - R_.width / 2), int(cy - R_.height / 2)), R_)
def hline(im, y, x0, x1, col, a, lab=None, side='r', size=44):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    for xx in range(int(x0), int(x1), 28): d.line((xx, y, min(x1, xx + 16), y), fill=col + (int(230 * a),), width=4)
    if lab: alpha_text(im, (x1 + 14, y) if side == 'r' else (x0 - 14, y), lab, Fo(size), col, a, anchor='lm' if side == 'r' else 'rm', sw=3)
def ground(im, gy, a=1.0, x0=0, x1=None):
    x1 = im.size[0] if x1 is None else x1; d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle((x0, gy, x1, im.size[1]), fill=(20, 30, 45, int(255 * a))); d.line((x0, gy, x1, gy), fill=PALE + (int(255 * a),), width=4)
def label_top(im, x, gy, hp, txt, num, a, col=WHITE, size=46):
    if a <= 0.01: return
    alpha_text(im, (x, gy - hp - 50), num, Fo(size + 10), col, a, sw=4)
    alpha_text(im, (x, gy + 44), txt, Fo(size - 8), PALE, a, sw=3)
def chart(im, t, items, gy=990, sc=1.33, x0=260, dx=230, tower_x=None, lines=True):
    """items：[(kind, t0)]。kind：'tower','sky' か SHIPS のキー"""
    ground(im, gy)
    for i, (k, t0) in enumerate(items):
        a = appear(t, t0, 0.4)
        if a <= 0: continue
        x = x0 + i * dx; g = ease((t - t0) / 1.2)
        if k == 'tower':
            hp = 333 * sc * g; tower(im, x, gy, hp, a); label_top(im, x, gy, hp, '東京タワー', '333m', a, (255, 140, 110))
            if lines and g >= 1: hline(im, gy - 333 * sc, x + 60, im.size[0] - 140, (255, 140, 110), a * 0.8)
        elif k == 'sky':
            hp = 634 * sc * g; skytree(im, x, gy, hp, a); label_top(im, x, gy, hp, 'スカイツリー', '634m', a, ICE)
        else:
            m, nm, col, kk, beam = SHIPS[k]; shipv(im, x, gy, k, sc, a, 90, g)
            label_top(im, x, gy, m * sc * g, nm if len(nm) < 7 else 'シーワイズ', f'{m}m', a, WHITE)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = dark(); chart(im, 5, [('tower', 0), ('sg', 0)], x0=700, dx=520); alpha_text(im, (W / 2, 120), '458m', Fo(160), RED2, 1.0, sw=7); return finish(im, gt)
    t1 = at('hook', 'では', pre); t2 = at('hook', 'どっち', pre); t3 = at('hook', '答えは', pre)
    if t < t1:
        im = base('tt2.jpg', t, t1 + 1, 0.85, z0=1.0, z1=1.15, cy0=0.6, cy1=0.35)
        alpha_text(im, (W / 2, 160), '東京タワーの高さ', Fo(90), WHITE, appear(t, 0.2), sw=5)
        v = counter(t, 0.6, 1.8, 0, 333); alpha_text(im, (W / 2, 900), f'{v:.0f}m', Fo(230), WHITE, appear(t, 0.4), sw=6)
        return finish(im, gt, caption=cap('tt2.jpg'))
    if t < t3:
        im = base('sg1.jpg', t - t1, t3 - t1 + 1, 0.75, z0=1.05, z1=1.2)
        alpha_text(im, (W / 2, 150), '世界一長い船を 縦に立てたら', Fo(96), WHITE, appear(t, t1), sw=5)
        alpha_text(im, (W / 2, 880), 'どっちが高い？', Fo(150), RED2, appear(t, t2), sw=7)
        return finish(im, gt, caption=cap('sg1.jpg'))
    im = dark(); gy = 990
    ground(im, gy); tower(im, 600, gy, 333 * 1.33, 1.0); label_top(im, 600, gy, 333 * 1.33, '東京タワー', '333m', 1.0, (255, 140, 110))
    u = ease((t - t3) / 2.0); shipv(im, 1150, gy, 'sg', 1.33, 1.0, 90 * u, 1.0)
    cov = Image.new('L', (W, H), 0); ImageDraw.Draw(cov).rectangle((900, 0, W, gy - 300 * 1.33), fill=255); cov = cov.filter(ImageFilter.GaussianBlur(40))
    im.paste(R.darkbg(W, H, (10, 22, 38)), (0, 0), cov)
    alpha_text(im, (1450, 300), '？', Fo(260), ORG, appear(t, t3 + 0.6), sw=6)
    fact(im, '答えは 日本と深い関係', appear(t, t3 + 0.3), 0, 1040 - 60, 52, WHITE, RED2, center=True)
    return finish(im, gt)
def s_rule(t, Tt, gt, pre):
    im = dark(); gy = 900
    ground(im, gy); u = ease((t - 0.8) / 2.5); shipv(im, 300, gy, 'sg', 1.1, 1.0, 90 * u)
    alpha_text(im, (W / 2 + 200, 140), 'ルール', Fo(110), WHITE, appear(t, 0.05), sw=6)
    fact(im, '船を そのまま 縦に立てる', appear(t, at('rule', '船を', pre)), 860, 360, 66, WHITE, ORG)
    fact(im, '船の長さ ＝ 高さ として比べる', appear(t, at('rule', '船の長さ', pre)), 860, 560, 62, WHITE, BLUE)
    fact(im, '数字は 実際の記録をもとにした目安', appear(t, at('rule', '数字は', pre)), 860, 760, 56, WHITE, TEAL)
    return finish(im, gt)
def s_q1(t, Tt, gt, pre):
    im = base('sg1.jpg', t, Tt, 0.3, blur=4, z0=1.3, z1=1.4)
    alpha_text(im, (W / 2, 140), '予想：世界一長い船を立てると？', Fo(88), WHITE, appear(t, 0.05), sw=5)
    ts = [at('q1', '一、', pre), at('q1', '二、', pre), at('q1', '三、', pre)]
    labs = ['タワーに届かない', 'ちょうど同じくらい', 'タワーより高い']; ratio = [0.7, 1.0, 1.35]
    for i in range(3):
        a = appear(t, ts[i]); x = W / 2 + (i - 1) * 580
        if a <= 0: continue
        box(im, x - 260, 260, 520, 640, a, [BLUE, TEAL, RED2][i])
        gy = 760; tower(im, x - 90, gy, 330, a); d = ImageDraw.Draw(im, 'RGBA'); hh = 330 * ratio[i] * ease((t - ts[i]) / 0.8)
        d.rectangle((x + 60, gy - hh, x + 130, gy), fill=(160, 70, 50, int(255 * a))); d.polygon([(x + 60, gy - hh), (x + 130, gy - hh), (x + 95, gy - hh - 30)], fill=(160, 70, 50, int(255 * a)))
        alpha_text(im, (x, 330), ['①', '②', '③'][i], Fo(80), WHITE, a, sw=4); alpha_text(im, (x, 840), labs[i], Fo(48), WHITE, a, sw=3)
    return finish(im, gt)
def photo_then_chart(t, Tt, gt, pre, key, ph, title, sub, tsplit, items, extra=None, zkw=None):
    zkw = zkw or {}
    if t < tsplit:
        im = base(ph, t, tsplit + 1, 0.8, **zkw)
        alpha_text(im, (W / 2, 140), title, Fo(96), WHITE, appear(t, 0.1), sw=5)
        if sub: fact(im, sub[0], appear(t, sub[1]), 0, 930, 70, WHITE, ORG, center=True)
        return finish(im, gt, caption=cap(ph))
    im = dark(); chart(im, t, items)
    if extra: extra(im, t)
    return finish(im, gt)
def s_plane(t, Tt, gt, pre):
    ts = at('plane', '立てても', pre)
    def ex(im, t):
        fact(im, '東京タワーの 4分の1にも届かない', appear(t, ts + 1.2), 1000, 200, 54, WHITE, BLUE)
    return photo_then_chart(t, Tt, gt, pre, 'plane', 'b747.jpg', 'ジャンボジェット（ボーイング747）', ('長さ 約76m', at('plane', 'およそ', pre)), ts, [('tower', ts), ('plane', ts + 0.6)], ex)
def s_cruise(t, Tt, gt, pre):
    ts = at('cruise', 'なんと', pre)
    def ex(im, t):
        g = appear(t, ts + 1.6); d = ImageDraw.Draw(im, 'RGBA'); sc = 1.33; x = 720; gy = 990
        if g > 0:
            d.line((x + 70, gy - 365 * sc, x + 70, gy - 333 * sc), fill=LIME + (int(255 * g),), width=6)
            alpha_text(im, (x + 100, gy - 349 * sc), '+32m', Fo(70), LIME, g, anchor='lm', sw=4)
            fact(im, 'クルーズ船だけで タワー超え！', g, 1050, 200, 56, WHITE, LIME)
    return photo_then_chart(t, Tt, gt, pre, 'cruise', 'icon1.jpg', '世界一大きいクルーズ船', ('長さ 約365m', at('cruise', '長さ', pre)), ts, [('tower', ts - 5), ('plane', ts - 5), ('cruise', ts + 0.2)], ex)
def s_cont(t, Tt, gt, pre):
    ts = at('cont', 'コンテナを', pre)
    def ex(im, t):
        fact(im, 'コンテナ 2万個以上', appear(t, ts + 0.3), 1100, 200, 60, WHITE, ORG)
    return photo_then_chart(t, Tt, gt, pre, 'cont', 'cont1.jpg', 'いちばん大きいクラスのコンテナ船', ('長さ 約400m', at('cont', 'およそ', pre)), ts, [('tower', -9), ('plane', -9), ('cruise', -9), ('cont', ts + 0.1)], ex)
def s_sg(t, Tt, gt, pre):
    ts = at('sg', '東京タワーより', pre); tl = at('sg', '長さは', pre)
    def ex(im, t):
        g = appear(t, ts + 0.8); d = ImageDraw.Draw(im, 'RGBA'); sc = 1.33; x = 1180; gy = 990
        if g > 0:
            d.line((x + 90, gy - 458 * sc, x + 90, gy - 333 * sc), fill=RED2 + (int(255 * g),), width=8)
            alpha_text(im, (x + 120, gy - 395 * sc), '+125m', Fo(90), RED2, g, anchor='lm', sw=5)
        fact(im, 'タワーの 約1.4倍', appear(t, at('sg', 'タワーの', pre)), 1250, 760, 64, WHITE, RED2)
    if t < tl:
        im = base('sg1.jpg', t, tl + 1, 0.8, z0=1.0, z1=1.15)
        alpha_text(im, (W / 2, 140), '史上最長の船', Fo(110), WHITE, appear(t, 0.1), sw=6)
        fact(im, '石油を運ぶタンカー「シーワイズ・ジャイアント」', appear(t, at('sg', '石油', pre)), 0, 930, 60, WHITE, ORG, center=True)
        return finish(im, gt, caption=cap('sg1.jpg'))
    if t < ts:
        im = base('sg1.jpg', t, Tt, 0.55, z0=1.15, z1=1.25)
        v = counter(t, tl + 0.3, 1.5, 0, 458.45); alpha_text(im, (W / 2, 540), f'{v:.0f}m', Fo(280), WHITE, 1.0, sw=7)
        alpha_text(im, (W / 2, 260), '長さ', Fo(90), PALE, 1.0, sw=4)
        return finish(im, gt, caption=cap('sg1.jpg'))
    im = dark(); chart(im, t, [('tower', -9), ('plane', -9), ('cruise', -9), ('cont', -9), ('sg', ts)]); ex(im, t); return finish(im, gt)
def s_answer(t, Tt, gt, pre):
    t1 = at('answer', 'しかも', pre); t2 = at('answer', '神奈川', pre); t3 = at('answer', '千九百', pre); t4 = at('answer', '東京タワーから', pre)
    if t < t1:
        im = dark(); chart(im, 9, [('tower', 0), ('sg', 0)], x0=620, dx=500)
        stamp(im, 1450, 420, '③ 高い！', RED2, appear(t, 0.2, 0.35), 130)
        return finish(im, gt)
    im = base('sg1.jpg', t - t1, Tt - t1, 0.4, blur=2, z0=1.2, z1=1.3)
    alpha_text(im, (W / 2, 140), 'この船は 日本生まれ', Fo(110), WHITE, appear(t, t1), sw=6)
    fact(im, '神奈川県横須賀市・追浜の造船所', appear(t, t2), 120, 380, 60, WHITE, ORG)
    fact(im, '1979年に 完成', appear(t, t3), 120, 560, 60, WHITE, BLUE)
    # 東京タワー → 追浜 の距離（約40km）
    a = appear(t, t4); d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        p0 = (1350, 330); p1 = (1250, 860); u = ease((t - t4) / 1.2); pe = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        d.line((p0, pe), fill=WHITE + (int(255 * a),), width=6)
        d.ellipse((p0[0] - 18, p0[1] - 18, p0[0] + 18, p0[1] + 18), fill=(255, 140, 110, int(255 * a))); alpha_text(im, (p0[0] + 40, p0[1]), '東京タワー', Fo(48), (255, 140, 110), a, anchor='lm', sw=3)
        if u > 0.95: d.ellipse((p1[0] - 18, p1[1] - 18, p1[0] + 18, p1[1] + 18), fill=RED2 + (255,)); alpha_text(im, (p1[0] + 40, p1[1]), '追浜（横須賀）', Fo(48), RED2, 1.0, anchor='lm', sw=3)
        alpha_text(im, (1380, 600), '約40km', Fo(90), WHITE, appear(t, t4 + 0.6), anchor='lm', sw=5)
    return finish(im, gt, caption=cap('sg1.jpg'), src='位置関係はイメージ（距離は直線のおよそ）')
def s_weight(t, Tt, gt, pre):
    t1 = at('weight', '東京タワーの重さ', pre); t2 = at('weight', 'この船は', pre); t3 = at('weight', '東京タワーの、およそ百', pre)
    im = dark((18, 16, 30)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), '重さも けた違い', Fo(96), WHITE, appear(t, 0.05), sw=5)
    if t > t1:
        tower(im, 260, 620, 300, appear(t, t1)); alpha_text(im, (260, 690), '約4,000トン', Fo(52), (255, 140, 110), appear(t, t1), sw=3)
    if t > t2:
        v = counter(t, t2 + 0.3, 1.5, 0, 66); alpha_text(im, (260, 860), '船（満載）', Fo(48), PALE, appear(t, t2), sw=3); alpha_text(im, (260, 950), f'約{v:.0f}万トン', Fo(64), RED2, appear(t, t2), sw=4)
        # 東京タワー160本ぶんを並べる
        n = int(160 * ease((t - t2 - 0.3) / 3.5))
        for i in range(n):
            r, c = divmod(i, 20); x = 600 + c * 62; y = 330 + r * 82
            tower(im, x, y + 60, 60, 1.0)
    if t > t3:
        fact(im, '東京タワー 約160本分', appear(t, t3), 700, 985, 66, WHITE, RED2)
    return finish(im, gt, src='東京タワー約4,000トン（東洋経済）、船は満載で約65.7万トン（目安）')
def s_deck(t, Tt, gt, pre):
    t1 = at('deck', 'サッカー場', pre); t2 = at('deck', 'そして', pre); t3 = at('deck', 'スエズ', pre); t4 = at('deck', 'パナマ', pre)
    im = dark((10, 30, 50)); d = ImageDraw.Draw(im, 'RGBA'); sc = 3.4; x0 = (W - 458 * sc) / 2; y0 = 330
    alpha_text(im, (W / 2, 110), '上から見た 甲板の広さ', Fo(90), WHITE, appear(t, 0.05), sw=5)
    u = ease((t - 0.3) / 1.2); L = 458 * sc * u
    d.polygon([(x0, y0), (x0 + L * 0.95, y0), (x0 + L, y0 + 69 * sc / 2), (x0 + L * 0.95, y0 + 69 * sc), (x0, y0 + 69 * sc)], fill=(150, 60, 45, 255))
    alpha_text(im, (W / 2, y0 + 69 * sc + 60), '長さ 458m × 幅 69m', Fo(56), PALE, appear(t, 0.8), sw=3)
    if t > t1:
        for k in range(4):
            a = appear(t, t1 + 0.35 * k, 0.3)
            if a <= 0: continue
            fx = x0 + 20 + k * 108 * sc; fw = 105 * sc; fh = 68 * sc
            d.rectangle((fx, y0 + 1, fx + fw, y0 + fh), fill=(60, 150, 70, int(220 * a)), outline=(255, 255, 255, int(255 * a)), width=3)
            d.line((fx + fw / 2, y0 + 1, fx + fw / 2, y0 + fh), fill=(255, 255, 255, int(255 * a)), width=3); d.ellipse((fx + fw / 2 - 30, y0 + fh / 2 - 30, fx + fw / 2 + 30, y0 + fh / 2 + 30), outline=(255, 255, 255, int(255 * a)), width=3)
        alpha_text(im, (W / 2, 760), 'サッカー場 約4面分', Fo(80), LIME, appear(t, t1 + 1.2), sw=4)
    if t > t2:
        for i, (nm, tt_) in enumerate((('スエズ運河', t3), ('パナマ運河', t4))):
            stamp(im, W / 2 + (i - 0.5) * 640, 920, f'{nm} ×', RED2, appear(t, tt_, 0.35), 64, rot=-4)
    return finish(im, gt, src='サッカー場は105m×68mとして計算（目安）')
def s_feel(t, Tt, gt, pre):
    t1 = at('feel', '山手線', pre); t2 = at('feel', '端から', pre); t3 = at('feel', 'しかも', pre); t4 = at('feel', 'ぐるっと', pre)
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    if t < t3:
        alpha_text(im, (W / 2, 110), '身近なもので 感じてみると', Fo(86), WHITE, appear(t, 0.05), sw=5)
        sc = 3.4; x0 = (W - 458 * sc) / 2
        d.rectangle((x0, 300, x0 + 458 * sc, 380), fill=(150, 60, 45, 255)); alpha_text(im, (x0, 260), '船 458m', Fo(48), WHITE, 1.0, anchor='lm', sw=3)
        if t > t1:
            for k in range(2):
                a = appear(t, t1 + 0.6 + k * 0.6)
                if a <= 0: continue
                xx = x0 + k * 220 * sc
                for c in range(11):
                    d.rounded_rectangle((xx + c * 20 * sc + 2, 470, xx + (c + 1) * 20 * sc - 2, 540), 8, fill=(150, 200, 90, int(255 * a)))
            alpha_text(im, (x0, 600), '山手線の電車（11両）約220m × 2本 でも足りない', Fo(48), LIME, appear(t, t1 + 0.4), anchor='lm', sw=3)
        if t > t2:
            u = fade((t - t2 - 0.3) / 3.5); x = x0 + 458 * sc * u
            d.ellipse((x - 18, 660, x + 18, 696), fill=WHITE + (255,)); d.line((x, 696, x, 760), fill=WHITE + (255,), width=10)
            d.line((x, 760, x - 18 * math.sin(t * 8), 810), fill=WHITE + (255,), width=10); d.line((x, 760, x + 18 * math.sin(t * 8), 810), fill=WHITE + (255,), width=10)
            alpha_text(im, (W / 2, 920), f'端から端まで 歩いて 約{max(1, round(7 * u))}分', Fo(70), WHITE, appear(t, t2), sw=4)
        return finish(im, gt, src='山手線E235系 1両約20m、歩く速さ 時速4kmとして計算（目安）')
    alpha_text(im, (W / 2, 110), '時速30kmから 止まるまでに', Fo(86), WHITE, appear(t, t3), sw=5)
    u = ease((t - t3 - 0.5) / 2.5); x0, x1 = 200, 1720; d.line((x0, 420, x1, 420), fill=(60, 70, 90, 255), width=6)
    d.line((x0, 420, x0 + (x1 - x0) * u, 420), fill=ORG + (255,), width=10); d.polygon([(x0 + (x1 - x0) * u - 10, 380), (x0 + (x1 - x0) * u + 50, 420), (x0 + (x1 - x0) * u - 10, 460)], fill=(150, 60, 45, 255))
    alpha_text(im, (W / 2, 300), f'{9 * u:.1f}km', Fo(130), ORG, appear(t, t3 + 0.3), sw=5)
    if t > t4:
        a = appear(t, t4); r = 230 * ease((t - t4) / 1.0); d.ellipse((W / 2 - r, 760 - r * 0.55, W / 2 + r, 760 + r * 0.55), outline=TEAL + (int(255 * a),), width=6)
        alpha_text(im, (W / 2, 760), 'ぐるっと回るのに 直径 約3km', Fo(60), TEAL, a, sw=4)
    return finish(im, gt, src='船長の話として伝わる数字（Wikipedia "Seawise Giant"）')
def s_rh(t, Tt, gt, pre):
    im = base('sg1.jpg', t, Tt, 0.25, blur=6, z0=1.3, z1=1.35)
    alpha_text(im, (W / 2, 480), 'でも', Fo(110), WHITE, appear(t, 0.1), sw=5); alpha_text(im, (W / 2, 660), '上には 上がいる', Fo(150), RED2, appear(t, 0.6), sw=7)
    return finish(im, gt, caption=cap('sg1.jpg'))
def s_prelude(t, Tt, gt, pre):
    t1 = at('prelude', '長さは', pre); t2 = at('prelude', 'ただし', pre)
    if t < t1:
        im = dark((10, 30, 50)); d = ImageDraw.Draw(im, 'RGBA'); gy = 640
        d.rectangle((0, gy, W, H), fill=(14, 40, 70, 255))
        for k in range(10): d.line((0, gy + 20 + k * 40, W, gy + 20 + k * 40 + 10 * math.sin(t + k)), fill=(40, 80, 120, 255), width=2)
        shipv(im, 210 - 40 * t, gy + 30, 'flng', 3.2, 1.0, 0, 1.0, 1.6)
        alpha_text(im, (W / 2, 140), 'いま海に浮かぶ いちばん長いもの', Fo(86), WHITE, appear(t, 0.1), sw=5)
        fact(im, 'オーストラリア沖で 天然ガスを取り出す「プレリュード」', appear(t, at('prelude', 'オーストラリア', pre)), 0, 930, 52, WHITE, ORG, center=True)
        R.tag_image(ImageDraw.Draw(im, 'RGBA'), W, H, 30)
        return finish(im, gt)
    im = dark(); chart(im, t, [('tower', -9), ('cruise', -9), ('cont', -9), ('sg', -9), ('flng', t1 + 0.2)])
    if t > t2:
        fact(im, '自分では進めない → 「船」の最長は シーワイズ・ジャイアント', appear(t, t2), 0, 170, 50, WHITE, TEAL, center=True)
    return finish(im, gt)
def s_sky(t, Tt, gt, pre):
    t1 = at('sky', 'いちばん', pre); t2 = at('sky', 'スカイツリーより', pre)
    if t < t1:
        im = base('sky1.jpg', t, t1 + 1, 0.85, z0=1.0, z1=1.15, cx0=0.3, cx1=0.3, cy0=0.4, cy1=0.3)
        alpha_text(im, (W / 2, 150), '東京スカイツリー 634m には？', Fo(96), WHITE, appear(t, 0.1), sw=5)
        return finish(im, gt, caption=cap('sky1.jpg'))
    im = dark(); sc = 1.33; gy = 990; chart(im, t, [('tower', -9), ('sg', -9), ('flng', -9), ('sky', t1)], x0=380, dx=360, lines=False)
    g = appear(t, t1 + 1.3); d = ImageDraw.Draw(im, 'RGBA'); x = 1100
    if g > 0:
        hline(im, gy - 488 * sc, 980, 1500, WHITE, g); d.line((1460, gy - 634 * sc, 1460, gy - 488 * sc), fill=RED2 + (int(255 * g),), width=8)
        alpha_text(im, (1490, gy - 561 * sc), 'あと146m', Fo(70), RED2, g, anchor='lm', sw=4)
    fact(im, 'スカイツリーより長い船は まだない', appear(t, t2), 0, 120, 56, WHITE, BLUE, center=True)
    return finish(im, gt)
LINE = [('plane', 'ジャンボ機'), ('tower', '東京タワー'), ('cruise', 'クルーズ船'), ('cont', 'コンテナ船'), ('sg', 'シーワイズ'), ('flng', 'プレリュード'), ('sky', 'スカイツリー')]
def s_line(t, Tt, gt, pre):
    im = dark(); subs = ['ジャンボ機', '東京タワー', 'クルーズ船', 'コンテナ船', 'シーワイズ', 'プレリュード', 'スカイツリー']
    ts = [at('line', s, pre) for s in subs]
    chart(im, t, [(k, ts[i]) for i, (k, _) in enumerate(LINE)], x0=230, dx=245, lines=False)
    alpha_text(im, (W / 2, 70), '並べてみると', Fo(72), WHITE, appear(t, 0.05), sw=4)
    return finish(im, gt)
def s_law(t, Tt, gt, pre):
    im = base('cont2.jpg', t, Tt, 0.4, blur=2, z0=1.1, z1=1.25)
    alpha_text(im, (W / 2, 130), 'なぜ これ以上 長くならない？', Fo(96), WHITE, appear(t, 0.05), sw=5)
    fact(im, '大きい船ほど 一度にたくさん運べて 得', appear(t, at('law', '大きな船', pre)), 160, 360, 58, WHITE, LIME)
    fact(im, 'でも 港・運河の 幅と深さには 限り', appear(t, at('law', 'でも', pre)), 160, 540, 58, WHITE, ORG)
    fact(im, '大きすぎると 行ける場所が へる', appear(t, at('law', '大きすぎる', pre)), 160, 720, 58, WHITE, RED2)
    fact(im, 'シーワイズ・ジャイアントも 2010年に解体', appear(t, at('law', 'シーワイズ', pre)), 160, 900, 54, WHITE, GREY)
    return finish(im, gt, caption=cap('cont2.jpg'))
def s_outro(t, Tt, gt, pre):
    im = base('tt3.jpg', t, Tt, 0.35, blur=3, z0=1.2, z1=1.3)
    alpha_text(im, (W / 2, 120), '史上最長の船を立てると 東京タワーより125m高い', Fo(66), WHITE, appear(t, at('outro', '世界一', pre)), sw=4)
    alpha_text(im, (W / 2, 240), 'その船は 日本の横須賀生まれ', Fo(66), ORG, appear(t, at('outro', 'そして', pre)), sw=4)
    alpha_text(im, (W / 2, 360), 'スカイツリーには まだ どの船も届かない', Fo(62), ICE, appear(t, at('outro', 'でも', pre)), sw=4)
    alpha_text(im, (W / 2, 600), '東京タワーの横に', Fo(80), WHITE, appear(t, at('outro', '東京タワーの横', pre)), sw=5)
    alpha_text(im, (W / 2, 770), '立ててみたい乗り物は？', Fo(120), RED2, appear(t, at('outro', '立ててみたい', pre)), sw=6)
    alpha_text(im, (W / 2, 950), 'コメントで 教えてね', Fo(60), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, gt, caption=cap('tt3.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('sg1.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('rule', s_rule, 0.3, 0.6), ('q1', s_q1, 0.3, 1.6), ('plane', s_plane, 0.3, 1.0), ('cruise', s_cruise, 0.3, 1.0), ('cont', s_cont, 0.3, 1.0),
         ('sg', s_sg, 0.3, 1.2), ('answer', s_answer, 0.3, 1.0), ('weight', s_weight, 0.3, 1.0), ('deck', s_deck, 0.3, 1.0), ('feel', s_feel, 0.3, 1.0), ('rh', s_rh, 0.3, 0.6),
         ('prelude', s_prelude, 0.3, 1.0), ('sky', s_sky, 0.3, 1.0), ('line', s_line, 0.3, 1.5), ('law', s_law, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
            ims = [fn(Tt * u, Tt, off + Tt * u, pre).convert('RGB').resize((640, 360)) for u in (0.1, 0.3, 0.5, 0.7, 0.92)]
            sh = Image.new('RGB', (640 * 5, 360))
            for j, x in enumerate(ims): sh.paste(x, (j * 640, 0))
            sh.save(f'{G}/still/{k}.jpg', quality=85)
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
