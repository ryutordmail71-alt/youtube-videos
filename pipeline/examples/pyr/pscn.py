"""ピラミッドの中の謎の空間：本編の場面（python3 pscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/pyr/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/pyr'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した紹介です（断面図は位置関係をわかりやすくした目安）'
WHITE = (255, 255, 255); SAND = (205, 170, 115); VOID = (90, 220, 255); MU = (170, 140, 255); ORA = (255, 150, 70); GRN = (130, 230, 140)
META = json.load(open(f'{G}/ph/meta.json'))
def capn(n):
    m = META[n + '.jpg']; a = (m['artist'] or 'Wikimedia Commons').strip().split('\n')[-1]
    a = a.split(' from ')[0][:26]
    return f"{a}（{m['lic'].replace('Public domain', 'パブリックドメイン')}）"
def cap(*ns): return '写真：' + '／'.join(capn(n) for n in ns) + '（Wikimedia Commons）'
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.12); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=GOLD, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD, center=False, cx=None):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def roundhead(im, t, no, name, col=GOLD):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), no, Mi(64), col, a); alpha_text(im, (W / 2, 160), name, Mi(76), PALE, appear(t, 0.25))
# ---------- ピラミッドの断面図（北が左）----------
HT = 146.6
GAL = [(62, 22), (104, 43), (104, 51.6), (62, 30.6)]
VOIDP = [(66, 47), (95, 61.5), (95, 68.5), (66, 54)]
CORR = [(18.5, 21.8), (27.5, 21.8), (27.5, 23.8), (18.5, 23.8)]
QC = (110, 21, 120, 27); KC = (106, 43, 117, 49)
class Sec:
    def __init__(s, cx, by, sc): s.cx, s.by, s.sc = cx, by, sc
    def p(s, x, y): return (s.cx + (x - 115) * s.sc, s.by - y * s.sc)
    def poly(s, pts): return [s.p(*q) for q in pts]
_TEX = {}
def stone_tex(w, h):
    k = (w, h)
    if k not in _TEX:
        rg = np.random.default_rng(4); a = np.zeros((h, w, 3), np.float32) + np.array(SAND, np.float32) * 0.55
        n = rg.normal(0, 1, (h // 4 + 1, w // 4 + 1)); n = np.kron(n, np.ones((4, 4)))[:h, :w]
        a += n[..., None] * 9; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); _TEX[k] = im
    return _TEX[k]
def section(im, sec, a=1.0, known=1.0, void=0.0, corr=0.0, glow_t=0.0, label=1.0, under=True):
    if a <= 0.01: return
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    tri = sec.poly([(0, 0), (230, 0), (115, HT)])
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(tri, fill=255)
    L.paste(stone_tex(W, H), (0, 0), m)
    for yy in range(4, int(HT), 5):  # 石の段
        x0 = yy * 115 / HT; d.line((sec.p(x0, yy), sec.p(230 - x0, yy)), fill=(60, 45, 25, 110), width=1)
    d.line(tri + [tri[0]], fill=(255, 225, 170, 255), width=4)
    gy = sec.p(0, 0)[1]; d.line((sec.p(-25, 0)[0], gy, sec.p(255, 0)[0], gy), fill=(150, 130, 100, 255), width=3)
    if known > 0:
        k = int(255 * known); c = (25, 20, 18, k)
        d.line((sec.p(15, 17), sec.p(100, -27)), fill=c, width=max(3, int(sec.sc * 1.2)))
        if under: d.rectangle((*sec.p(98, -24), *sec.p(112, -30)), fill=c)
        d.line((sec.p(33, 7.7), sec.p(62, 22)), fill=c, width=max(3, int(sec.sc * 1.2)))
        d.line((sec.p(62, 22), sec.p(110, 22)), fill=c, width=max(3, int(sec.sc * 1.2)))
        d.rectangle((*sec.p(QC[0], QC[3]), *sec.p(QC[2], QC[1])), fill=c)
        d.polygon(sec.poly(GAL), fill=c); d.rectangle((*sec.p(KC[0], KC[3]), *sec.p(KC[2], KC[1])), fill=c)
        for j in range(4): d.rectangle((*sec.p(106, 51.5 + j * 3), *sec.p(117, 50 + j * 3)), fill=(25, 20, 18, int(k * 0.6)))
        d.line((sec.p(117, 46), sec.p(230 - 46 * 115 / HT, 46)), fill=(25, 20, 18, int(k * 0.5)), width=2)
        d.line((sec.p(5.5, 22), sec.p(18, 26)), fill=(80, 60, 35, k), width=3); d.line((sec.p(18, 26), sec.p(20, 19)), fill=(80, 60, 35, k), width=3)
    if void > 0:
        g = 0.75 + 0.25 * math.sin(glow_t * 3)
        d.polygon(sec.poly(VOIDP), fill=VOID + (int(235 * void * g),))
    if corr > 0:
        g = 0.75 + 0.25 * math.sin(glow_t * 3 + 1)
        d.polygon(sec.poly(CORR), fill=GRN + (int(245 * corr * g),))
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    if void > 0 or corr > 0:
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        if void > 0: gd.polygon(sec.poly(VOIDP), fill=VOID + (int(200 * void * a),))
        if corr > 0: gd.polygon(sec.poly(CORR), fill=GRN + (int(220 * corr * a),))
        gl = gl.filter(ImageFilter.GaussianBlur(max(6, sec.sc * 2.5)))
        im.paste(gl, (0, 0), gl)
    im.paste(L, (0, 0), L)
    if label > 0 and known > 0:
        b = label * a; f = Fb(max(20, int(sec.sc * 5.2)))
        for (x, y, s) in ((115, 31, '女王の間'), (111, 53, ''), (121, 46, '王の間'), (60, 37, '大回廊'), (7, 14, '入口')):
            if s: alpha_text(im, sec.p(x, y), s, f, PALE, b, anchor='mm' if s != '入口' else 'rm', sw=3)
        alpha_text(im, sec.p(-12, 8), '北', Fb(max(22, int(sec.sc * 6))), GREY, b, sw=3); alpha_text(im, sec.p(242, 8), '南', Fb(max(22, int(sec.sc * 6))), GREY, b, sw=3)
# ---- ミューオン（上から降る線と粒）----
def muons(im, sec, t, a, n=26, target=None, seed=3, through_void=0.0):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); rg = np.random.default_rng(seed)
    for i in range(n):
        if target:
            tx, ty = target; ang = rg.uniform(-0.6, 0.6)
            x1, y1 = sec.p(tx, ty); x0 = x1 + math.tan(ang) * (y1 + 60); y0 = -60
        else:
            x0 = rg.uniform(0, W); ang = rg.uniform(-0.35, 0.35); y0 = -60; x1 = x0 - math.tan(ang) * (H + 120); y1 = H + 60
        ph = (t * 0.9 + rg.uniform(0, 1)) % 1.0
        d.line((x0, y0, x1, y1), fill=MU + (int(55 * a),), width=2)
        px = x0 + (x1 - x0) * ph; py = y0 + (y1 - y0) * ph
        R.glow(im, px, py, 16, MU, int(150 * a)); d.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(235, 225, 255, int(255 * a)))
def detector(im, x, y, a, col, lab=None, size=34):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 26, y - 16, x + 26, y + 16), 6, fill=col + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=3)
    if lab: alpha_text(im, (x, y + 52), lab, Fb(size), col, a, sw=3)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = R.darkbg(W, H, (8, 12, 24)).copy().convert('RGB'); sec = Sec(W / 2, 1000, 5.4); section(im, sec, 1, 1, 1.0, 0, gt, 0)
        alpha_text(im, (W / 2, 120), '長さ 30m以上の 空間', Mi(100), VOID, 1.0, sw=4); return finish(im, gt)
    t1 = at('hook', 'その中に', pre); t2 = at('hook', '長さは', pre); t3 = at('hook', 'しかも', pre); t4 = at('hook', 'どうやって', pre); t5 = at('hook', '答えは', pre)
    if t < t1 + 1.2:
        im = base('gp1.jpg', t, Tt, 0.85, z0=1.0, z1=1.2, cy1=0.4, blue=0.05)
        alpha_text(im, (W / 2, 140), 'エジプトの 大ピラミッド', Mi(96), PALE, appear(t, 0.1), sw=4)
        if t > t1: alpha_text(im, (W / 2, 900), 'その中に…', Mi(90), VOID, appear(t, t1), sw=4)
        return finish(im, gt, caption=cap('gp1'))
    im = R.darkbg(W, H, (8, 12, 24)).copy().convert('RGB'); sec = Sec(W / 2 + 120, 1010, 5.4)
    u = appear(t, t1 + 1.2, 0.8); section(im, sec, u, 1.0, appear(t, t1 + 1.8, 0.8), 0, gt, 0.0)
    alpha_text(im, (W / 2, 95), '4500年 だれも気づかなかった空間', Mi(78), PALE, appear(t, t1 + 1.2) * (1 - appear(t, t4 - 0.3, 0.3)), sw=4)
    if t > t2:
        vx, vy = sec.p(70, 66); fact(im, '長さ 30m以上', appear(t, t2), 120, 330, 72, VOID, VOID)
        ImageDraw.Draw(im, 'RGBA').line((560, 360, vx, vy), fill=VOID + (int(220 * appear(t, t2)),), width=4)
    if t > t3: fact(im, '石を1つも 動かさずに 見つけた', appear(t, t3), 80, 560, 54, WHITE, GOLD)
    if t4 < t < t5: alpha_text(im, (W / 2, 120), 'どうやって？', Mi(110), WHITE, appear(t, t4), sw=5)
    if t > t5:
        a = appear(t, t5); muons(im, sec, gt, a, 22, seed=1)
        alpha_text(im, (W / 2, 120), '答え：宇宙から 降ってくる粒', Mi(96), MU, a, sw=5)
    return finish(im, gt, src='Morishima ほか（2017）Nature。断面図は目安')
def s_title(t, Tt, gt, pre):
    t1 = at('title', '高さは', pre); t2 = at('title', '四十階', pre); t3 = at('title', '底の一辺', pre); t4 = at('title', '積まれた石', pre)
    t5 = at('title', '中には', pre); t6 = at('title', 'でも', pre); t7 = at('title', '石を壊さずに', pre)
    if t < t5:
        im = base('giza1.jpg', t, t5, 0.6, z0=1.05, z1=1.18, blue=0.05)
        alpha_text(im, (W / 2, 110), 'クフ王のピラミッド（エジプト・ギザ）', Mi(76), GOLD, appear(t, 0.1), sw=4)
        alpha_text(im, (W / 2, 205), 'およそ 4500年前に 建てられた', Mi(56), PALE, appear(t, 0.6), sw=3)
        rows = [('高さ（建てた時）', '約146m', t1), ('40階建てのビル', 'くらい', t2), ('底の一辺', '約230m', t3), ('積まれた石', '約230万個（目安）', t4)]
        for i, (k, v, ts) in enumerate(rows):
            a = appear(t, ts)
            if a <= 0: continue
            y = 380 + i * 140; box(im, 300, y - 55, 1320, 110, a, SAND)
            alpha_text(im, (350, y), k, Fb(46), PALE, a, anchor='lm', sw=0); alpha_text(im, (1580, y), v, Mi(64), WHITE, a, anchor='rm', sw=0)
        return finish(im, gt, caption=cap('giza1'), src='高さ・底の長さ・石の数はよく使われる値（目安）')
    im = R.darkbg(W, H, (10, 14, 26)).copy().convert('RGB'); sec = Sec(W / 2, 1000, 5.6)
    section(im, sec, appear(t, t5 - 0.2), appear(t, t5 + 0.4), 0, 0, gt, appear(t, t5 + 0.8))
    alpha_text(im, (W / 2, 90), 'わかっている 通路と部屋', Mi(72), GOLD, appear(t, t5), sw=4)
    if t > t6:
        a = appear(t, t6); d = ImageDraw.Draw(im, 'RGBA')
        for i in range(5):
            r = 30 + 12 * math.sin(gt * 2 + i); x, y = sec.p([40, 160, 90, 150, 70][i], [40, 40, 85, 15, 10][i])
            d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, int(180 * a)), width=3)
        alpha_text(im, (W / 2, 190), 'まわりは ほとんど 石のかたまり', Mi(64), PALE, a, sw=4)
    if t > t7: fact(im, '石を壊さずに 中を調べる方法が なかった', appear(t, t7), 0, 470, 54, WHITE, RED, center=True)
    return finish(im, gt, src='断面図は位置関係をわかりやすくした目安（北が左）')
def s_q1(t, Tt, gt, pre):
    t1 = at('q1', '宇宙から来た', pre); t2 = at('q1', '生まれるのは', pre); t3 = at('q1', 'そこから', pre); t4 = at('q1', 'その数', pre); t5 = at('q1', 'いまも', pre)
    t6 = at('q1', 'ミューオンは、石も', pre); t7 = at('q1', 'だから', pre); t8 = at('q1', '病院', pre)
    if t < t6:
        im = base('sky1.jpg', t, t6, 0.55, z0=1.05, z1=1.2, blue=0.1); roundhead(im, t, 'しくみ', 'ミューオンという 小さな粒', MU)
        d = ImageDraw.Draw(im, 'RGBA')
        if t > t1:
            a = appear(t, t1); R.glow(im, 380, 300, 70, (255, 240, 200), int(200 * a))
            alpha_text(im, (380, 300), '宇宙から来た粒', Fb(38), WHITE, a, sw=3)
            d.line((470, 330, 900, 380), fill=(255, 240, 200, int(200 * a)), width=5)
            for i in range(9):
                g = -0.9 + i * 0.22; d.line((900, 380, 900 + 260 * math.sin(g), 380 + 260 * math.cos(g)), fill=MU + (int(200 * a),), width=3)
            alpha_text(im, (1080, 330), '空気にぶつかって ミューオンが生まれる', Fb(38), MU, a, anchor='lm', sw=3)
        if t > t2: fact(im, '空の上 約15km', appear(t, t2), 120, 560, 56, WHITE, MU)
        if t > t3:
            a = appear(t, t3); muons(im, None, gt * 1.5, a, 30, seed=5)
            fact(im, 'ほぼ光の速さで 雨のように降る', a, 120, 720, 56, WHITE, MU)
        if t > t4: fact(im, '手のひらに 1秒に1個くらい', appear(t, t4), 1000, 880, 56, WHITE, GOLD)
        if t > t5: alpha_text(im, (1460, 990), '今も あなたの体を 通りぬけている', Fb(36), PALE, appear(t, t5), sw=3)
        return finish(im, gt, caption=cap('sky1'), src='数は海面近くでの目安')
    im = R.darkbg(W, H, (10, 12, 24)).copy().convert('RGB'); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), '石が厚いほど 途中で止まる', Mi(72), MU, appear(t, t6 - 0.1), sw=4)
    cols = [('うすい石', 60, 9), ('厚い石', 260, 4), ('中に空間', 260, 7)]
    for i, (lab, th, n) in enumerate(cols):
        x = 330 + i * 630; a = appear(t, t6 + 0.4 * i) if i < 2 else appear(t, t7)
        if a <= 0: continue
        d.rectangle((x - 200, 520 - th / 2, x + 200, 520 + th / 2), fill=SAND + (int(230 * a),))
        if i == 2: d.rectangle((x - 200, 470, x + 200, 570), fill=(10, 12, 24, int(255 * a))); alpha_text(im, (x, 520), '空っぽ', Fb(36), VOID, a, sw=2)
        for j in range(10):
            xx = x - 170 + j * 38; stop = j >= n; yend = 520 - th / 2 + 10 if stop else 900
            ph = ((gt * 0.8 + j * 0.13) % 1.0); yy = 200 + (900 - 200) * ph
            d.line((xx, 200, xx, yend), fill=MU + (int(90 * a),), width=3)
            if yy < yend: d.ellipse((xx - 6, yy - 6, xx + 6, yy + 6), fill=(235, 225, 255, int(255 * a)))
            if stop: d.line((xx - 10, yend - 10, xx + 10, yend + 10), fill=RED + (int(220 * a),), width=4); d.line((xx - 10, yend + 10, xx + 10, yend - 10), fill=RED + (int(220 * a),), width=4)
        alpha_text(im, (x, 960), f'{lab}：{n}個 届く', Mi(52), VOID if i == 2 else PALE, a, sw=3)
    if t > t8: fact(im, '病院のレントゲンと 同じ考え方', appear(t, t8), 0, 300, 58, WHITE, GOLD, center=True)
    return finish(im, gt, src='粒の数は説明のためのイメージ')
def s_q1b(t, Tt, gt, pre):
    t1 = at('q1b', '名古屋大学', pre); t2 = at('q1b', '日本のケーイーケー', pre); t3 = at('q1b', 'フランスのチーム', pre); tq = at('q1b', '予想', pre)
    im = R.darkbg(W, H, (10, 14, 26)).copy().convert('RGB'); sec = Sec(W / 2 + 230, 1010, 5.0)
    section(im, sec, 1.0, 1.0, 0, 0, gt, 1.0)
    alpha_text(im, (W / 2, 80), '2015年〜 調査チーム「スキャンピラミッド」', Mi(64), GOLD, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 160), '日本・フランス・エジプトなど', Fb(40), PALE, appear(t, 0.6), sw=3)
    qx, qy = sec.p(115, 24)
    if t > t1:
        a = appear(t, t1); muons(im, sec, gt, a * 0.8, 14, target=(115, 24), seed=8); detector(im, qx - 20, qy, a, GOLD)
        fact(im, '① 名古屋大学：フィルム（女王の間）', a, 60, 300, 44, WHITE, GOLD)
    if t > t2: a = appear(t, t2); detector(im, qx + 30, qy, a, ORA); fact(im, '② KEK：光る板で数える（女王の間）', a, 60, 420, 44, WHITE, ORA)
    if t > t3:
        a = appear(t, t3); ox, oy = sec.p(245, 2); detector(im, ox, oy - 10, a, CYAN); ox2, oy2 = sec.p(-15, 2); detector(im, ox2 + 40, oy2 - 10, a, CYAN)
        fact(im, '③ フランス：ガスの装置（ピラミッドの外）', a, 60, 540, 44, WHITE, CYAN)
    if t > tq:
        a = appear(t, tq); ImageDraw.Draw(im, 'RGBA').rectangle((0, 620, W, 800), fill=(0, 0, 0, int(190 * a)))
        alpha_text(im, (W / 2, 710), '予想：3つの方法の結果は 同じだった？', Mi(76), WHITE, a, sw=4)
    return finish(im, gt, src='Morishima ほか（2017）Nature（名古屋大学・KEK・CEA など）')
def s_void(t, Tt, gt, pre):
    t1 = at('void', '二〇一七年', pre); t2 = at('void', '場所は', pre); t3 = at('void', '長さは', pre); t4 = at('void', '新幹線', pre); t5 = at('void', '断面', pre)
    t6 = at('void', '大回廊は', pre); t7 = at('void', '四千五百年', pre)
    im = R.darkbg(W, H, (8, 12, 24)).copy().convert('RGB')
    if t < t4 or t > t7:
        sec = Sec(W / 2 + 260, 1030, 5.2 + (0.0 if t < t2 else 2.4 * ease((t - t2) / 2.0))) if t < t4 else Sec(W / 2 + 260, 1030, 5.2)
        pass
        section(im, sec, 1.0, 1.0, appear(t, 0.6), 0, gt, 1.0)
        alpha_text(im, (W / 2, 90), '答え：3つとも 同じ場所に 空間を見つけた', Mi(70), VOID, appear(t, 0.05), sw=4)
        if t > t1 and t < t4: fact(im, '2017年 科学雑誌「ネイチャー」に発表', appear(t, t1), 60, 260, 46, WHITE, GOLD)
        if t > t2 and t < t4: fact(im, '場所：大回廊の 上', appear(t, t2), 60, 400, 56, WHITE, VOID)
        if t > t3 and t < t4: fact(im, '長さ：少なくとも 30m', appear(t, t3), 60, 540, 64, VOID, VOID)
        if t > t7: fact(im, '4500年 だれも知らなかった 大きな空間', appear(t, t7), 0, 260, 58, WHITE, VOID, center=True)
        return finish(im, gt, src='Morishima ほか（2017）Nature。空間の正確な形・傾きは まだわかっていない')
    d = ImageDraw.Draw(im, 'RGBA'); alpha_text(im, (W / 2, 90), '長さを くらべると', Mi(72), GOLD, appear(t, t4), sw=4)
    X0 = 220; sc = 28.0
    rows = [('新幹線 1両', 25, PALE, t4 + 0.3, '約25m'), ('謎の空間', 30, VOID, t4 + 1.2, '30m以上'), ('大回廊', 46.7, SAND, t6, '約47m')]
    for i, (lab, v, col, ts, txt) in enumerate(rows):
        u = ease((t - ts) / 0.9)
        if u <= 0: continue
        y = 330 + i * 190; alpha_text(im, (X0, y - 70), lab, Mi(50), col, fade(u * 3), anchor='lm', sw=3)
        if sc * v * u < 50: continue
        if i == 0:
            d.rounded_rectangle((X0, y - 30, X0 + sc * v * u, y + 40), 20, fill=(230, 235, 240, 255)); d.rectangle((X0 + 20, y - 18, X0 + sc * v * u - 20, y), fill=(40, 60, 110, 255))
            d.rectangle((X0, y + 12, X0 + sc * v * u, y + 20), fill=(40, 90, 200, 255))
        else: d.rounded_rectangle((X0, y - 30, X0 + sc * v * u, y + 40), 12, fill=col + (240,))
        if i == 1: d.polygon([(X0 + sc * v * u + 10, y - 30), (X0 + sc * v * u + 60, y + 5), (X0 + sc * v * u + 10, y + 40)], fill=VOID + (int(200 * u),))
        alpha_text(im, (X0 + sc * v * u + (80 if i == 1 else 30), y + 5), txt, Mi(56), WHITE, fade(u * 2 - 0.5), anchor='lm', sw=3)
    if t > t5: fact(im, '断面の大きさは 大回廊と 同じくらい', appear(t, t5), 0, 900, 52, WHITE, VOID, center=True)
    if t > t6: alpha_text(im, (X0, 790), '（大回廊の高さ 約8.6m）', Mi(44), SAND, appear(t, t6 + 0.8), anchor='lm', sw=3)
    return finish(im, gt, src='新幹線の1両は約25m（目安）。大回廊は長さ約47m・高さ約8.6m')
def s_rh(t, Tt, gt, pre):
    im = base('night1.jpg', t, Tt, 0.45 + 0.4 * appear(t, 0.8, 1.5), blur=1, z0=1.15, z1=1.3, blue=0.2)
    alpha_text(im, (W / 2, 420), 'でも 見つかったのは', Mi(80), PALE, appear(t, 0.05), sw=4); alpha_text(im, (W / 2, 620), 'これだけじゃない', Mi(130), GRN, appear(t, at('rh', 'これだけ', 0.3)), sw=5)
    return finish(im, gt, caption=cap('night1'))
def s_corr(t, Tt, gt, pre):
    t1 = at('corr', '大きな石', pre); t2 = at('corr', 'もう一つ', pre); t3 = at('corr', '二〇二三年', pre); t4 = at('corr', '幅と高さ', pre); t5 = at('corr', 'そして', pre); t6 = at('corr', 'ミューオンで見つけた', pre)
    if t < t2:
        im = base('gp3.jpg', t, t2, 0.75, z0=1.0, z1=1.25, cx1=0.45, cy1=0.55, blue=0.05)
        alpha_text(im, (W / 2, 110), 'ピラミッドの 北側の入口の上', Mi(80), PALE, appear(t, 0.1), sw=4)
        if t > t1:
            a = appear(t, t1); fact(im, '大きな石が 山の形に 組まれた場所', a, 0, 940, 56, WHITE, SAND, center=True)
        return finish(im, gt, caption=cap('gp3'))
    im = R.darkbg(W, H, (8, 12, 24)).copy().convert('RGB')
    z = ease((t - t2) / 2.5); sc = 5.0 + 17 * z
    sx = 730 + (960 - 730) * z; sy = 885 + (600 - 885) * z; sec = Sec(sx - (23 - 115) * sc, sy + 23 * sc, sc)
    section(im, sec, 1.0, 1.0, appear(t, t2, 0.5) * (1 - z) * 0.7, appear(t, t2 + 0.6), gt, 1.0 - z, under=False)
    alpha_text(im, (W / 2, 90), 'もう1つの空間：入口の上の奥', Mi(70), GRN, appear(t, t2), sw=4)
    d = ImageDraw.Draw(im, 'RGBA')
    if t > t3:
        a = appear(t, t3); x0, y0 = sec.p(18.5, 23.8); x1, y1 = sec.p(27.5, 21.8)
        d.line((x0, y1 + 40, x1, y1 + 40), fill=WHITE + (int(255 * a),), width=4); d.line((x0, y1 + 28, x0, y1 + 52), fill=WHITE + (int(255 * a),), width=4); d.line((x1, y1 + 28, x1, y1 + 52), fill=WHITE + (int(255 * a),), width=4)
        alpha_text(im, ((x0 + x1) / 2, y1 + 90), '長さ 約9m', Mi(60), GRN, a, sw=4)
        fact(im, '2023年の発表：通路の形', a, 60, 260, 48, WHITE, GOLD)
    if t > t4:
        a = appear(t, t4); x0, y0 = sec.p(27.5, 23.8); x1, y1 = sec.p(27.5, 21.8)
        alpha_text(im, (x0 + 30, (y0 + y1) / 2), '幅・高さ 約2m', Mi(52), GRN, a, anchor='lm', sw=4)
    if t > t5:
        a = appear(t, t5); u = ease((t - t5 - 0.5) / 2.0); cx0, cy0 = sec.p(12, 24.3); cx1 = cx0 + (sec.p(19.5, 23)[0] - cx0) * u
        d.line((cx0 - 200, cy0 - 120, cx0, cy0, cx1, sec.p(19.5, 23)[1]), fill=(40, 40, 40, int(255 * a)), width=9)
        d.line((cx0 - 200, cy0 - 120, cx0, cy0, cx1, sec.p(19.5, 23)[1]), fill=(230, 230, 230, int(255 * a)), width=4)
        R.glow(im, cx1, sec.p(19.5, 23)[1], 30, (255, 255, 220), int(200 * a))
        fact(im, '石のすき間から 細いカメラを入れて 撮影', a, 60, 400, 46, WHITE, GRN)
    if t > t6: fact(im, 'はじめて 目で確かめた', appear(t, t6), 0, 960, 60, WHITE, GRN, center=True)
    return finish(im, gt, src='Procureur ほか（2023）Nature Communications。図は目安（カメラの絵はイメージ）')
def s_why(t, Tt, gt, pre):
    t1 = at('why', '答えは', pre); t2 = at('why', '上の重さ', pre); t3 = at('why', '工事の時', pre); t4 = at('why', 'それとも', pre); t5 = at('why', '大きな空間の中', pre); t6 = at('why', '調査は', pre)
    im = base('night3.jpg', t, Tt, 0.32, blur=2, z0=1.05, z1=1.18, blue=0.2)
    alpha_text(im, (W / 2, 110), 'この空間は 何のため？', Mi(84), PALE, appear(t, 0.05), sw=4)
    if t > t1: alpha_text(im, (W / 2, 220), '答え：まだ わかっていない', Mi(64), GOLD, appear(t, t1), sw=4)
    for i, (s, ts, col) in enumerate((('上の重さを 逃がすしかけ？', t2, SAND), ('工事の時に使った 通路？', t3, ORA), ('まだ見つかっていない 部屋への道？', t4, VOID))):
        S.card(im, 360, 300 + i * 160, 1200, 130, i + 1, s, appear(t, ts, 0.4), col=col)
    if t > t5: fact(im, '大きな空間の中に 入った人は まだいない', appear(t, t5), 0, 860, 54, WHITE, VOID, center=True)
    if t > t6: alpha_text(im, (W / 2, 975), '調査は 今も続いている', Fb(40), PALE, appear(t, t6), sw=3)
    return finish(im, gt, caption=cap('night3'), src='説は研究者などがあげている例（どれも確かめられていない）')
def s_japan(t, Tt, gt, pre):
    t1 = at('japan', '東京大学', pre); t2 = at('japan', 'マグマ', pre); t3 = at('japan', 'ピラミッドで使われた', pre); t4 = at('japan', '山も', pre)
    im = base('showa1.jpg', t, Tt, 0.55, z0=1.05, z1=1.2, cy1=0.35, blue=0.1); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), 'ミューオンで透かす方法は 日本で育った', Mi(70), GOLD, appear(t, 0.05), sw=4)
    if t > t1:
        a = appear(t, t1); fact(im, '浅間山（群馬・長野）', a, 80, 260, 50, WHITE, ORA); fact(im, '昭和新山（北海道）', appear(t, t1 + 0.8), 80, 380, 50, WHITE, ORA)
    if t > t2:
        a = appear(t, t2); cx, cy = 1180, 420
        for i in range(12):
            g = -0.5 + i * 0.09; x0 = cx + 900 * math.sin(g); ph = (gt * 0.7 + i * 0.17) % 1
            d.line((x0, cy - 600, cx, cy), fill=MU + (int(90 * a),), width=3)
            px = x0 + (cx - x0) * ph; py = cy - 600 + 600 * ph; d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(235, 225, 255, int(255 * a)))
        d.line((cx, cy + 340, cx + 6, cy - 60), fill=(255, 110, 60, int(230 * a)), width=26)
        alpha_text(im, (cx + 50, cy + 280), 'マグマの通り道（イメージ）', Fb(38), (255, 150, 110), a, anchor='lm', sw=3)
    if t > t3: fact(im, 'ピラミッドのフィルムも 日本の技術（名古屋大学）', appear(t, t3), 0, 880, 50, WHITE, GOLD, center=True)
    if t > t4: alpha_text(im, (W / 2, 975), '山も ピラミッドも 宇宙から降る粒で のぞける', Mi(48), MU, appear(t, t4), sw=4)
    return finish(im, gt, caption=cap('showa1'), src='Tanaka ほか（2007）など 東京大学地震研究所の研究')
def s_outro(t, Tt, gt, pre):
    im = R.darkbg(W, H, (8, 12, 24)).copy().convert('RGB'); sec = Sec(1500, 1000, 2.6); section(im, sec, 0.9, 1.0, 1.0, 1.0, gt, 0, under=False)
    alpha_text(im, (W / 2, 110), '宇宙から降る粒で 石を1つも動かさずに', Mi(60), PALE, appear(t, at('outro', 'ピラミッドの中の', pre)), sw=4)
    alpha_text(im, (W / 2, 205), '4500年かくれていた空間が 見つかった', Mi(66), VOID, appear(t, at('outro', '見つかった', pre)), sw=4)
    alpha_text(im, (760, 370), 'あなたは 何だと思う？', Mi(72), GOLD, appear(t, at('outro', 'あなたは', pre)), sw=4)
    for i, (k, s, col) in enumerate((('一、', 'まだ見つかっていない部屋', VOID), ('二、', '重さを逃がす しかけ', SAND), ('三、', '工事の時の 通路', ORA))):
        S.card(im, 160, 450 + i * 150, 1000, 120, i + 1, s, appear(t, at('outro', k, pre), 0.4), col=col)
    alpha_text(im, (760, 975), '番号で コメントしてね', Mi(56), ICE, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im, gt)
def s_end(t, Tt, gt, pre):
    im = base('giza2.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('q1', s_q1, 0.4, 0.8), ('q1b', s_q1b, 0.3, 2.2), ('void', s_void, 0.3, 1.0), ('rh', s_rh, 0.3, 0.6),
         ('corr', s_corr, 0.4, 1.0), ('why', s_why, 0.3, 0.8), ('japan', s_japan, 0.4, 1.0), ('outro', s_outro, 0.3, 1.0)]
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
