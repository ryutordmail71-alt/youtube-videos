"""UVB-76「ザ・ブザー」：本編の場面（python3 uscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/uvb/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import ddraw as S
import pcont as C
G = '/home/claude/uvb'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE1 = '※言い伝え・うわさをもとにした紹介です（数字は公開情報・目安）'
NOTE2 = '実在の場所の立ち入り禁止区域には入らないでください'
WHITE = (255, 255, 255); TEAL = (110, 220, 200); RED2 = (255, 80, 70); BLUE = (120, 180, 255); SILVER = (205, 212, 225); GREEN = (120, 240, 160)
META = json.load(open(f'{G}/ph/meta.json'))
def cap(n):
    m = META[n]; a = m['artist'].split('\n')[0].replace('Original work: ', '')
    if a.startswith('Departamento'): a = 'U.S. Department of Defense'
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
# ---- ブザーの波形（1分に約25回＝2.4秒ごとに約1.2秒）----
PER = 2.4; ON = 1.2
def buzz_on(gt): return (gt % PER) < ON
def wave(im, x, y, w, h, gt, a=1.0, col=GREEN, span=12.0):
    """右から左へ流れる波形。ブザーが鳴っている時間は太い帯"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 16, y - h / 2 - 16, x + w + 16, y + h / 2 + 16), 16, fill=(0, 6, 4, int(190 * a)), outline=col + (int(120 * a),), width=2)
    n = 360; pts = []
    for i in range(n):
        tt = gt - span + span * i / n; on = buzz_on(tt)
        amp = (0.85 if on else 0.05) * h / 2; ph = math.sin(tt * 97.0) * 0.6 + math.sin(tt * 233.0) * 0.4
        pts.append((x + w * i / n, y + amp * ph))
    d.line(pts, fill=col + (int(235 * a),), width=3)
    on = buzz_on(gt); d.ellipse((x + w - 26, y - h / 2 - 6, x + w - 6, y - h / 2 + 14), fill=(RED2 if on else (60, 60, 60)) + (int(255 * a),))
# ---- 地図（ロシア西部）----
_WM = None
def wpolys():
    global _WM
    if _WM is None:
        g = json.load(open('/home/claude/dl/world.geojson')); _WM = []
        for f in g['features']:
            geo = f['geometry']; P = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
            rus = f['properties'].get('ADM0_A3') == 'RUS'
            for p in P: _WM.append((np.array(p[0]), rus))
    return _WM
LON0, LAT0 = 36.0, 57.0
def proj(lo, la, cx, cy, s): return cx + (lo - LON0) * s * math.cos(math.radians(LAT0)), cy - (la - LAT0) * s
_MC = {}
def rmap(im, cx, cy, s, a=1.0):
    k = (cx, cy, round(s, 2))
    if k not in _MC:
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for ring, rus in wpolys():
            xs = cx + (ring[:, 0] - LON0) * s * math.cos(math.radians(LAT0)); ys = cy - (ring[:, 1] - LAT0) * s
            if xs.max() < -50 or xs.min() > W + 50 or ys.max() < -50 or ys.min() > H + 50 or len(ring) < 3: continue
            d.polygon(list(zip(xs.tolist(), ys.tolist())), fill=(70, 90, 120, 255) if rus else (34, 42, 56, 255), outline=(150, 170, 200, 255) if rus else (70, 80, 96, 255))
        _MC[k] = L
    L = _MC[k]
    if a < 0.99: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (0, 0), L)
PL = {'mos': (37.62, 55.75, 'モスクワ'), 'pov': (37.11, 56.08, 'ポヴァロヴォ'), 'spb': (30.31, 59.94, 'サンクトペテルブルク'), 'nf': (36.73, 55.39, 'ナロ・フォミンスク')}
def pin(im, key, cx, cy, s, a, col=RED2, dx=30, dy=0, anchor='lm', size=40, ring=True, gt=0):
    if a <= 0.01: return
    lo, la, name = PL[key]; x, y = proj(lo, la, cx, cy, s); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=col + (int(255 * a),), outline=WHITE + (int(255 * a),), width=3)
    if ring:
        r = 20 + 40 * ((gt * 0.8) % 1.0); d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(200 * a * (1 - (gt * 0.8) % 1.0)),), width=4)
    alpha_text(im, (x + dx, y + dy), name, Fb(size), WHITE, a, anchor=anchor, sw=3)
# ---- 絵：マイクとブザー、音符 ----
def mic_buzzer(im, cx, cy, a, gt):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.rounded_rectangle((cx - 330, cy - 90, cx - 90, cy + 110), 18, fill=(40, 44, 54, A), outline=SILVER + (A,), width=4)
    for k in range(4): d.ellipse((cx - 290 + k * 50, cy - 30, cx - 260 + k * 50, cy), fill=(15, 15, 20, A))
    alpha_text(im, (cx - 210, cy + 60), 'ブザー', Fb(40), WHITE, a, sw=2)
    if buzz_on(gt):
        for k in range(3): r = 50 + k * 40; d.arc((cx - 90 - r, cy - r, cx - 90 + r, cy + r), -40, 40, fill=GREEN + (int(200 * a),), width=5)
    mx = cx + 220
    d.rounded_rectangle((mx - 55, cy - 150, mx + 55, cy + 20), 55, fill=(60, 64, 74, A), outline=SILVER + (A,), width=4)
    for k in range(5): d.line((mx - 40, cy - 120 + k * 26, mx + 40, cy - 120 + k * 26), fill=(30, 32, 40, A), width=4)
    d.arc((mx - 85, cy - 70, mx + 85, cy + 70), 0, 180, fill=SILVER + (A,), width=6); d.line((mx, cy + 70, mx, cy + 170), fill=SILVER + (A,), width=8)
    d.line((mx - 70, cy + 170, mx + 70, cy + 170), fill=SILVER + (A,), width=8)
    alpha_text(im, (mx, cy + 225), 'マイク', Fb(40), WHITE, a, sw=2)
def notes(im, gt, a, x0=0, x1=W):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(9):
        u = (gt * 0.12 + k / 9) % 1.0; x = x0 + (x1 - x0) * (k + 0.5) / 9; y = 900 - 700 * u + 30 * math.sin(gt + k)
        al = int(220 * a * math.sin(math.pi * u)); s = 34 + (k % 3) * 8
        d.ellipse((x - s, y - s * 0.7, x + s * 0.5, y + s * 0.5), fill=(230, 235, 250, al)); d.line((x + s * 0.45, y, x + s * 0.45, y - s * 2.6), fill=(230, 235, 250, al), width=6)
        d.line((x + s * 0.45, y - s * 2.6, x + s * 1.3, y - s * 2.0), fill=(230, 235, 250, al), width=6)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('spec1', 10, 10, 0.7, blue=0.0, sat=1.0); alpha_text(im, (W / 2, H / 2), '50年で 約6億回', Mi(150), RED2, 1.0, sw=6); return finish(im, cap('spec1'))
    t1 = at('hook', 'ロシア', pre); t2 = at('hook', '五十年', pre); t3 = at('hook', 'だれが', pre); t4 = at('hook', 'ときどき', pre)
    t5 = at('hook', 'ネットでは', pre); t6 = at('hook', 'うわさと', pre)
    if t < t3:
        im = base('pine', t, t3, 0.45, z0=1.0, z1=1.15); im = fog(im, gt, 0.2, (90, 110, 150))
        alpha_text(im, (W / 2, 190), '1分間に 約25回', Mi(110), WHITE, appear(t, 0.3), sw=6)
        wave(im, 360, 420, 1200, 150, gt, appear(t, 0.5))
        if t > t1: alpha_text(im, (W / 2, 640), 'ロシアのどこかから ブザーの音だけ', Mi(76), PALE, appear(t, t1), sw=5)
        if t > t2: alpha_text(im, (W / 2, 800), '50年近く 流れ続けるラジオ', Mi(96), RED2, appear(t, t2), sw=6)
        return finish(im, cap('pine'), src='波形と音はイメージ（実際のブザー音ではありません）')
    if t < t5:
        im = base('ant', t - t3, t5 - t3, 0.4, z0=1.05, z1=1.2, cx0=0.4, cx1=0.6); im = fog(im, gt, 0.18, (90, 110, 150))
        alpha_text(im, (W / 2, 200), 'だれが？ 何のために？', Mi(110), WHITE, appear(t, t3), sw=6)
        if t > t4:
            wave(im, 360, 560, 1200, 130, gt, appear(t, t4) * 0.9, col=GREY)
            fact(im, 'ときどき ブザーが止まり 人の声が 意味のわからない言葉を…', appear(t, t4 + 0.6), 0, 820, 50, WHITE, RED2, center=True)
        return finish(im, cap('ant'))
    im = base('spec2', t - t5, Tt - t5, 0.8, z0=1.05, z1=1.25, blue=0.0, sat=1.0)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 320), '「世界の終わりに つながる放送」？', Mi(92), RED2, appear(t, t5), sw=6)
    alpha_text(im, (W / 2, 470), 'ネットで語られる うわさ', Mi(58), PALE, appear(t, t5 + 0.6), sw=4)
    if t > t6: fact(im, 'うわさ ＋ わかっていること', appear(t, t6), 0, 760, 64, WHITE, TEAL, center=True)
    return finish(im, cap('spec2'), src='ブザーを受信した記録（スペクトログラム）')
def s_where(t, Tt, gt, pre):
    t1 = at('where', '周波数', pre); t2 = at('where', '短い波', pre); t3 = at('where', 'いまは、インター', pre); t4 = at('where', '放送が始まった', pre)
    t5 = at('where', '電波の出どころ', pre); t6 = at('where', '二〇一〇年', pre); t7 = at('where', 'いまは、モスクワ', pre)
    if t < t1:
        im = base('spec1', t, t1, 0.85, z0=1.0, z1=1.2, blue=0.0, sat=1.0); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 330), fill=(0, 0, 0, 170))
        alpha_text(im, (W / 2, 120), 'UVB-76　ザ・ブザー', Mi(110), WHITE, appear(t, 0.1), sw=5)
        alpha_text(im, (W / 2, 260), '※「UVB-76」は読みまちがいから広まった名前（もとは UZB-76）', Fb(40), PALE, appear(t, 1.5), sw=2)
        return finish(im, cap('spec1'), src='ブザーの記録（スペクトログラム。縦の帯1本が ブザー1回）')
    if t < t2:
        im = base('dial', t - t1, t2 - t1, 0.55, z0=1.1, z1=1.3); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 300, W, 760), fill=(0, 0, 0, 160))
        alpha_text(im, (W / 2 - 90, 470), '4625', BE(280), GREEN, appear(t, t1), sw=0); alpha_text(im, (W / 2 + 250, 500), 'kHz', Fo(110), GREEN, appear(t, t1), anchor='lm', sw=0)
        alpha_text(im, (W / 2, 660), '周波数（短波）', Mi(64), WHITE, appear(t, t1 + 0.4), sw=3)
        return finish(im, cap('dial'))
    if t < t3:
        im = dark((8, 12, 26)); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t2)
        R0 = 2600; cx, cy = W / 2, 820 + R0
        d.ellipse((cx - R0, cy - R0, cx + R0, cy + R0), fill=(30, 70, 60, int(255 * a)), outline=(120, 200, 160, int(255 * a)), width=4)
        Ri = R0 + 420; d.arc((cx - Ri, cy - Ri, cx + Ri, cy + Ri), 250, 290, fill=(120, 160, 255, int(200 * a)), width=26)
        alpha_text(im, (W / 2, 110), '空の高い層（電離層）で はね返る', Mi(64), BLUE, a, sw=3)
        u = fade((t - t2 - 0.5) / max(1, t3 - t2 - 1.5)); hops = [(-19, -9.5), (-9.5, 0), (0, 9.5), (9.5, 19)]
        pts = []
        for i, (a0, a1) in enumerate(hops):
            for j in range(11):
                th = math.radians(270 + a0 + (a1 - a0) * j / 10); rr = R0 + 420 * (1 - abs(j - 5) / 5)
                pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
        n = max(2, int(len(pts) * u)); d.line(pts[:n], fill=RED2 + (int(255 * a),), width=6, joint='curve')
        sx, sy = pts[0]; d.polygon([(sx, sy - 70), (sx - 20, sy), (sx + 20, sy)], fill=SILVER + (int(255 * a),)); alpha_text(im, (sx, sy + 50), '放送', Fb(40), WHITE, a, sw=2)
        if u > 0.95: ex, ey = pts[-1]; R.glow(im, ex, ey, 60, (255, 120, 100), 160); alpha_text(im, (ex, ey + 50), '何千kmも先', Fb(40), WHITE, 1, sw=2)
        return finish(im, src='図はイメージ（短波は電離層ではね返って遠くまで届く）')
    if t < t4:
        im = base('rx', t - t3, t4 - t3, 0.6, z0=1.0, z1=1.15, cx0=0.4, cx1=0.6)
        wave(im, 360, 260, 1200, 120, gt, appear(t, t3))
        fact(im, 'ネットにつながった受信機で 世界中の人が 聞いている', appear(t, t3 + 0.3), 0, 820, 54, WHITE, TEAL, center=True)
        return finish(im, cap('rx'))
    if t < t5:
        im = dark((10, 14, 26)); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t4)
        y = 560; x0, x1 = 160, 1760; d.line((x0, y, x1, y), fill=GREY + (int(255 * a),), width=6)
        def X(yr): return x0 + (x1 - x0) * (yr - 1970) / (2026 - 1970)
        for yr in range(1970, 2030, 10):
            if yr <= 2026: d.line((X(yr), y - 16, X(yr), y + 16), fill=GREY + (int(255 * a),), width=4); alpha_text(im, (X(yr), y + 60), str(yr), Fb(38), GREY, a, sw=0)
        d.rounded_rectangle((X(1970), y - 50, X(1980), y - 20), 10, fill=TEAL + (int(200 * a),)); alpha_text(im, (X(1970), y - 110), '1970年代 始まったと言われる', Mi(48), TEAL, a, anchor='lm', sw=3)
        b = appear(t, t4 + 2.5); d.ellipse((X(1982) - 16, y - 16, X(1982) + 16, y + 16), fill=RED2 + (int(255 * b),))
        alpha_text(im, (X(1982) + 60, y - 250), '1982年 残っている いちばん古い録音', Mi(52), RED2, b, anchor='lm', sw=3); d.line((X(1982), y - 20, X(1982) + 40, y - 220), fill=RED2 + (int(255 * b),), width=4)
        c = appear(t, t4 + 4.0); d.rectangle((X(1982), y + 120, X(1982) + (X(2026) - X(1982)) * c, y + 150), fill=GREEN + (int(220 * c),))
        alpha_text(im, (X(2004), y + 220), 'いまも 続いている', Mi(50), GREEN, c, sw=3)
        return finish(im, src='Wikipedia「UVB-76」')
    im = dark((8, 12, 22)); cx, cy, s = 1150, 560, 64
    if t < t6:
        u = ease((t - t5) / 2.0); s = 40 + 60 * u; cx = 1150 + 40 * u
    elif t < t7: s = 100 * (1 - ease((t - t6) / 1.5)) + 46 * ease((t - t6) / 1.5)
    else: s = 46 + 54 * ease((t - t7) / 1.5)
    rmap(im, int(cx), int(cy), round(s, 1)); a = appear(t, t5)
    alpha_text(im, (430, 110), '電波の出どころ', Mi(70), WHITE, a, sw=4)
    if t < t6:
        pin(im, 'mos', cx, cy, s, a, col=GREY, dx=0, dy=60, anchor='mm', ring=False, size=36); pin(im, 'pov', cx, cy, s, a, gt=gt, dx=-30, anchor='rm')
        alpha_text(im, (430, 260), 'はじめ：モスクワの北西', Mi(52), RED2, a, sw=3)
        b = appear(t, t5 + 3.0)
        if b > 0:
            sat = R.photo('sat.jpg', 560, 560, bright=0.95, blue=0.0, over=1.0, sat=0.0); m = Image.new('L', sat.size, int(255 * b))
            im.paste(sat, (120, 360), m); dd = ImageDraw.Draw(im, 'RGBA'); dd.rectangle((120, 360, 680, 920), outline=WHITE + (int(255 * b),), width=4)
            alpha_text(im, (400, 960), 'ポヴァロヴォの アンテナ群（上空から）', Fb(34), WHITE, b, sw=2)
        return finish(im, cap('sat') if t > t5 + 3.0 else None, src='地図：Natural Earth。位置は目安')
    if t < t7:
        pin(im, 'pov', cx, cy, s, 0.5, col=GREY, ring=False, dx=-30, anchor='rm', size=30); pin(im, 'spb', cx, cy, s, appear(t, t6), gt=gt, dx=-30, anchor='rm')
        alpha_text(im, (430, 260), '2010年：サンクトペテルブルクの近くへ', Mi(50), RED2, appear(t, t6), sw=3)
        return finish(im, src='地図：Natural Earth。位置は目安')
    pin(im, 'pov', cx, cy, s, 0.5, col=GREY, ring=False, dx=-30, anchor='rm', size=30); pin(im, 'nf', cx, cy, s, appear(t, t7), gt=gt, dx=30, dy=30)
    pin(im, 'mos', cx, cy, s, 0.6, col=GREY, ring=False, dx=30, dy=-30, size=30)
    alpha_text(im, (430, 260), 'いま：モスクワの南西', Mi(52), RED2, appear(t, t7), sw=3)
    b = appear(t, t7 + 2.0)
    if b > 0:
        nf = R.photo('nf.jpg', 560, 380, bright=0.8, blue=0.2, over=1.0, sat=0.6); im.paste(nf, (120, 380), Image.new('L', nf.size, int(255 * b)))
        alpha_text(im, (400, 810), 'ナロ・フォミンスクの町（考えられている場所）', Fb(32), WHITE, b, sw=2)
    return finish(im, cap('nf') if b > 0 else None, src='地図：Natural Earth。位置は目安')
def s_leg1(t, Tt, gt, pre):
    t1 = at('leg1', 'もし国が', pre); t2 = at('leg1', 'ブザーは、その', pre); t3 = at('leg1', 'でも', pre); t4 = at('leg1', 'それでも', pre); t5 = at('leg1', 'いまでは', pre)
    if t < t3:
        im = base('pine', t, t3, 0.32, blur=1, z0=1.2, z1=1.4); im = fog(im, gt, 0.22, (80, 100, 140))
        alpha_text(im, (W / 2, 170), 'うわさ①', Mi(70), GREY, appear(t, 0.05), sw=3)
        alpha_text(im, (W / 2, 320), '世界が終わる日の 合図', Mi(110), RED2, appear(t, 0.3), sw=6)
        if t > t1:
            fact(im, 'ブザーが止まったら 自動で反撃する装置が 動き出す？', appear(t, t1), 0, 560, 54, WHITE, GREY, center=True)
        if t > t2:
            stop = (t - t2) > 2.5; d = ImageDraw.Draw(im, 'RGBA')
            wave(im, 460, 800, 1000, 140, gt if not stop else t2 + 2.5 + 0.2 + pre * 0, appear(t, t2), col=RED2 if stop else GREEN)
            alpha_text(im, (W / 2, 950), 'ブザー ＝ 装置の「心臓の音」？', Mi(56), WHITE, appear(t, t2), sw=3)
        return finish(im, cap('pine'))
    im = base('ant2', t - t3, Tt - t3, 0.55, z0=1.05, z1=1.2, cy0=0.45); d = ImageDraw.Draw(im, 'RGBA')
    fact(im, 'でも ブザーは 何度も止まり 点検で切られてきた', appear(t, t3), 0, 220, 56, WHITE, TEAL, center=True)
    if t > t4: alpha_text(im, (W / 2, 520), 'それでも 何も起きていない', Mi(100), WHITE, appear(t, t4), sw=6)
    if t > t5: fact(im, 'いまは「その装置とは関係ない」と考えられている', appear(t, t5), 0, 800, 54, WHITE, GREEN, center=True)
    return finish(im, cap('ant2'), src='Wikipedia「UVB-76」')
MSG = [('НЖТИ НЖТИ', '呼び出しの名前 ×2', '呼び出し'), ('34 511', '数字', '数字'), ('ГОЛОСОК', 'ひとつの単語', 'ひとつの単語'), ('80 17 81 54', '数字', None)]
def s_leg2(t, Tt, gt, pre):
    t1 = at('leg2', '千九百九十七年', pre); t2 = at('leg2', 'たとえば', pre); t3 = at('leg2', 'この単語は', pre); t4 = at('leg2', '何を伝えて', pre)
    if t < t2:
        im = base('spec2', t, t2, 0.55, z0=1.1, z1=1.3, blue=0.1, sat=0.9); im = fog(im, gt, 0.15, (80, 100, 140))
        alpha_text(im, (W / 2, 170), 'うわさ②', Mi(70), GREY, appear(t, 0.05), sw=3)
        alpha_text(im, (W / 2, 320), 'ブザーを止めて 読み上げられる 暗号', Mi(96), RED2, appear(t, 0.3), sw=6)
        if t > t1: fact(im, '1997年ごろから ときどき ロシア語の 人の声', appear(t, t1), 0, 640, 58, WHITE, TEAL, center=True)
        return finish(im, cap('spec2'))
    im = dark((8, 12, 22)); d = ImageDraw.Draw(im, 'RGBA')
    wave(im, 460, 150, 1000, 90, t2 + 0.5 + pre * 0 if True else gt, 0.7, col=GREY)
    alpha_text(im, (W / 2, 280), '読み上げられた言葉の例', Mi(56), PALE, appear(t, t2), sw=3)
    f = Fo(72); tot = sum(f.getbbox(w_)[2] for w_, _, _ in MSG) + 60 * 3; x = (W - tot) / 2; ts = [at('leg2', '呼び出し', pre), at('leg2', '数字', pre), at('leg2', 'ひとつの単語', pre), at('leg2', 'ひとつの単語', pre) + 1.2]
    for i, (word, lab, _) in enumerate(MSG):
        a = appear(t, ts[i] - 0.2); w = f.getbbox(word)[2]
        hi = i == 2 and t > t3
        col = RED2 if hi else (GREEN if i == 0 else WHITE)
        alpha_text(im, (x, 470), word, f, col, a, anchor='lm', sw=0)
        alpha_text(im, (x + w / 2, 580), lab, Fb(36), GREY, a, sw=0); x += w + 60
    if t > t3:
        b = appear(t, t3); fact(im, 'ГОЛОСОК（ゴロソク）＝ ロシア語で「小さな声」', b, 0, 760, 60, WHITE, RED2, center=True)
    if t > t4: alpha_text(im, (W / 2, 920), '何を伝えているのか 公表されていない', Mi(60), PALE, appear(t, t4), sw=3)
    return finish(im, src='例はWikipediaにのっている形（呼び出しの名前は2020年12月から）')
def s_leg3(t, Tt, gt, pre):
    t1 = at('leg3', 'ブザーの音の', pre); t2 = at('leg3', '二千一年', pre); t3 = at('leg3', 'そこから', pre); t4 = at('leg3', 'そして二〇一〇年', pre)
    if t < t2:
        im = base('bld', t, t2, 0.4, z0=1.05, z1=1.25, cx0=0.4, cx1=0.55); im = fog(im, gt, 0.2, (80, 100, 140))
        alpha_text(im, (W / 2, 170), 'うわさ③', Mi(70), GREY, appear(t, 0.05), sw=3)
        alpha_text(im, (W / 2, 320), 'ブザーの後ろで だれかが 話している', Mi(96), RED2, appear(t, 0.3), sw=6)
        if t > t1:
            wave(im, 460, 640, 1000, 140, gt, appear(t, t1))
            d = ImageDraw.Draw(im, 'RGBA')
            for k in range(5):
                xx = 520 + k * 190 + 30 * math.sin(gt + k); a = appear(t, t1 + 0.8 + k * 0.4) * (0.5 + 0.5 * math.sin(gt * 2 + k))
                alpha_text(im, (xx, 790), ('…', 'ガタッ', '…話し声', 'コツ', '…')[k], Fb(40), PALE, a, sw=2)
            alpha_text(im, (W / 2, 900), '遠くの話し声や 物音', Mi(56), WHITE, appear(t, t1 + 0.5), sw=3)
        return finish(im, cap('bld'))
    if t < t3:
        im = dark((10, 12, 20)); a = appear(t, t2)
        alpha_text(im, (W / 2, 200), '2001年 ブザーの後ろから 聞こえた声', Mi(60), PALE, a, sw=3)
        box(im, 260, 350, 1400, 300, a, RED2)
        alpha_text(im, (W / 2, 440), '「こちら 143。', Mi(80), WHITE, appear(t, t2 + 0.8), sw=0)
        alpha_text(im, (W / 2, 560), '発振器の信号が 来ていない」', Mi(80), WHITE, appear(t, t2 + 2.2), sw=0)
        alpha_text(im, (W / 2, 760), '（ロシア語の声。日本語の意味は目安）', Fb(36), GREY, a, sw=0)
        return finish(im, src='Wikipedia「UVB-76」')
    if t < t4:
        im = dark((10, 14, 26)); a = appear(t, t3)
        mic_buzzer(im, W / 2, 520, a, gt)
        alpha_text(im, (W / 2, 170), '機械だけで 流しているのではなく', Mi(64), PALE, a, sw=3)
        alpha_text(im, (W / 2, 880), 'マイクの前で 鳴らしている？', Mi(80), TEAL, appear(t, t3 + 1.5), sw=4)
        return finish(im, src='絵はイメージ（考えられている しくみ）')
    im = base('pine', t - t4, Tt - t4, 0.3, blur=2, z0=1.3, z1=1.4); notes(im, gt, appear(t, t4))
    alpha_text(im, (W / 2, 300), '2010年9月', Mi(70), PALE, appear(t, t4), sw=4)
    alpha_text(im, (W / 2, 470), 'ブザーの一部が 「白鳥の湖」に', Mi(100), WHITE, appear(t, t4 + 0.5), sw=6)
    alpha_text(im, (W / 2, 620), '（チャイコフスキーの バレエ曲）', Mi(52), GREY, appear(t, t4 + 1.5), sw=3)
    return finish(im, cap('pine'), src='Wikipedia「UVB-76」')
def s_rh(t, Tt, gt, pre):
    im = base('forest', t, Tt, 0.3 + 0.15 * appear(t, 1.0, 2.0), z0=1.0, z1=1.1); im = fog(im, gt, 0.2, (80, 100, 140))
    alpha_text(im, (W / 2, 380), '本当に ぞっとするのは', Mi(80), PALE, appear(t, 0.05), sw=4)
    alpha_text(im, (W / 2, 600), 'その 回数', Mi(170), RED2, appear(t, at('rh', 'その回数', 0.3)), sw=7)
    return finish(im, cap('forest'))
def s_count(t, Tt, gt, pre):
    ts = [at('count', k, pre) for k in ('ブザーは', '一時間', '一日', 'それを', 'ざっと', 'いまこの')]
    im = dark((8, 12, 22)); d = ImageDraw.Draw(im, 'RGBA')
    wave(im, 360, 150, 1200, 110, gt, appear(t, 0.1))
    rows = [('1分間', '約25回'), ('1時間', '約1,500回'), ('1日', '約3万6,000回'), ('× 50年近く', '（1970年代から）')]
    for i, (l, r) in enumerate(rows):
        a = appear(t, ts[i] + 0.3); y = 330 + i * 110
        alpha_text(im, (760, y), l, Mi(64), PALE, a, anchor='rm', sw=0); alpha_text(im, (820, y), r, Mi(70), WHITE if i < 3 else GREY, a, anchor='lm', sw=0)
    if t > ts[4]:
        u = ease((t - ts[4]) / 2.2); v = 6e8 * u; a = appear(t, ts[4])
        box(im, 360, 790, 1200, 200, a, RED2)
        alpha_text(im, (W / 2, 890), f'約 {v / 1e8:.1f}億回' if u < 1 else '約 6億回', Mi(130), RED2, a, sw=0)
    if t > ts[5]: alpha_text(im, (1700, 890), 'いまも', Fb(44), GREEN, appear(t, ts[5]), sw=2)
    return finish(im, src='計算は目安：25回×60分×24時間×365日×50年（止まった時間は考えない）')
def s_now(t, Tt, gt, pre):
    t1 = at('now', '二千十一年', pre); t2 = at('now', 'いちばん有力', pre); t3 = at('now', 'ブザーは、この', pre); t4 = at('now', '声の言葉', pre)
    t5 = at('now', '二〇二四年', pre); t6 = at('now', 'それでも', pre)
    if t < t1:
        im = base('povst', t, t1, 0.7, z0=1.0, z1=1.12)
        alpha_text(im, (W / 2, 160), 'いま この放送は？', Mi(90), WHITE, appear(t, 0.05), sw=5)
        return finish(im, cap('povst'), src='ポヴァロヴォの駅（モスクワの北西）')
    if t < t2:
        im = base('journal', t - t1, t2 - t1, 0.75, z0=1.0, z1=1.1, cy0=0.25, cy1=0.35, blue=0.15, sat=0.5, blur=3)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 280), fill=(0, 0, 0, 170))
        alpha_text(im, (W / 2, 90), '2011年 使われなくなった建物を探検した人たち', Mi(56), WHITE, appear(t, t1), sw=3)
        alpha_text(im, (W / 2, 200), '放送の記録のノートを 見つけたと話している', Mi(60), TEAL, appear(t, t1 + 0.8), sw=3)
        return finish(im, cap('journal'), src='その記録とされるノート（4625の数字が見える）')
    if t < t5:
        im = base('ant3', t - t2, t5 - t2, 0.5, z0=1.05, z1=1.2, cx0=0.4, cx1=0.6)
        fact(im, 'いちばん有力：ロシアの軍の 連絡用のチャンネル', appear(t, t2), 0, 200, 58, WHITE, TEAL, center=True)
        if t > t3: fact(im, 'ブザー ＝「この周波数は 使用中」の目印', appear(t, t3), 0, 480, 56, WHITE, GREEN, center=True)
        if t > t4: fact(im, '声 ＝ 受け取る側が 起きているかを 確かめる合図？', appear(t, t4), 0, 720, 56, WHITE, BLUE, center=True)
        return finish(im, cap('ant3'), src='Wikipedia「UVB-76」（有力とされる考え）')
    im = base('spec2', t - t5, Tt - t5, 0.6, z0=1.1, z1=1.3, blue=0.0, sat=0.9); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 90))
    fact(im, '2024年 知らない人が 電波に割り込み 放送している人と話す', appear(t, t5), 0, 260, 52, WHITE, RED2, center=True)
    if t > t6:
        alpha_text(im, (W / 2, 560), 'それでも ブザーは', Mi(80), WHITE, appear(t, t6), sw=5)
        alpha_text(im, (W / 2, 700), 'また 鳴り始める', Mi(110), GREEN, appear(t, t6 + 0.8), sw=6)
        wave(im, 460, 900, 1000, 100, gt, appear(t, t6 + 0.8))
    return finish(im, cap('spec2'), src='Wikipedia「UVB-76」。波形と音はイメージ')
def s_outro(t, Tt, gt, pre):
    im = base('forest2', t, Tt, 0.32, blur=2, z0=1.2, z1=1.3); im = fog(im, gt, 0.16, (80, 100, 140))
    alpha_text(im, (W / 2, 110), '50年近く 止まらない ブザー', Mi(66), PALE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 220), '何を伝えているのかは いまも わからない', Mi(62), RED2, appear(t, at('outro', '何を', pre)), sw=4)
    alpha_text(im, (W / 2, 400), 'あなたは ひと晩中 聞いていられる？', Mi(74), BLUE, appear(t, at('outro', 'あなたは', pre)), sw=4)
    S.card(im, 460, 520, 1000, 130, 1, '聞いていられる', appear(t, at('outro', '聞けるなら', pre), 0.4), col=TEAL)
    S.card(im, 460, 690, 1000, 130, 2, 'むり', appear(t, at('outro', 'むりなら', pre), 0.4), col=RED2)
    alpha_text(im, (W / 2, 930), '番号で コメントしてね', Mi(52), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, cap('forest2'))
def s_end(t, Tt, gt, pre):
    im = base('pine', t, Tt, 0.3, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.6), ('where', s_where, 0.3, 0.8), ('leg1', s_leg1, 0.4, 1.0), ('leg2', s_leg2, 0.4, 1.0), ('leg3', s_leg3, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.6), ('count', s_count, 0.3, 1.2), ('now', s_now, 0.3, 1.0), ('outro', s_outro, 0.3, 1.0)]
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
            us = (0.03, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9) if k != 'end' else (0.5,)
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
