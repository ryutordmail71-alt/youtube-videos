"""地球に土星の輪：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/sat'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は目安）'
WHITE = (255, 255, 255); RED2 = (255, 70, 60); ORG = (255, 150, 70); TEAL = (110, 220, 200); BLUE = (120, 180, 255); SAND = (236, 226, 208)
CRED = {c['file']: c for c in json.load(open(f'{G}/ph/credits.json'))}
def cap(n):
    if n.startswith('PIA') or n.startswith('iss'): return f'写真：NASA（{n[:-4]}）'
    c = CRED.get(n)
    if not c: return None
    return f"写真：{(c.get('creator') or '?')[:24]}（{c['license'].strip()}）"
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None, image=False):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size
    if caption: d.text((w - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if image: d.text((w - 24, 56 if caption else 24), '計算した輪を重ねたイメージ', font=Fb(24), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, h - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((w - 22, h - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, bright=0.9, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, t / max(Tt, 1), bright=bright, **kw).copy()
def dark(col=(10, 16, 34)): return R.darkbg(W, H, col).copy().convert('RGB')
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
def xfade(a, b, u):
    return Image.blend(a, b, max(0.0, min(1.0, u)))
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    im = base('c_night.jpg', t, Tt, 1.0, z0=1.0, z1=1.1, cy0=0.45, cy1=0.4)
    alpha_text(im, (W / 2, 140), '地球に 土星の輪', Fo(110), WHITE, appear(t, 0.0, 0.3), sw=5)
    alpha_text(im, (W / 2, 290), '本当に怖いのは？', Fo(96), RED2, appear(t, 0.2, 0.3), sw=5)
    if t > at('hook', '本当に', pre):
        stamp(im, W / 2, 560, '冬にくる「影」', RED2, appear(t, at('hook', '影', pre), 0.4), size=110, rot=-4)
    return finish(im, gt, caption=cap('nt3.jpg'), image=True)
def s_title(t, Tt, gt, pre):
    im = base('PIA06193.jpg', t, Tt, 1.0, z0=1.05, z1=1.15)
    alpha_text(im, (W / 2, 820), '本物の土星の輪を', Fo(84), WHITE, appear(t, pre), sw=4)
    alpha_text(im, (W / 2, 950), 'そのまま地球へ', Fo(100), SAND, appear(t, at('title', 'そのまま', pre)), sw=5)
    return finish(im, gt, caption=cap('PIA06193.jpg'))
def s_size(t, Tt, gt, pre):
    im = base('PIA06193.jpg', t, Tt, 0.75, z0=1.15, z1=1.25)
    d = ImageDraw.Draw(im, 'RGBA')
    a1 = appear(t, at('size', '直径', pre))
    v = counter(t, at('size', '直径', pre), 1.6, 0, 27)
    if a1 > 0: alpha_text(im, (W / 2, 120), f'輪の直径 約{int(round(v))}万km', Fo(88), WHITE, a1, sw=4)
    t2 = at('size', '地球を', pre)
    n = int(max(0, min(21, (t - t2) * 14)))
    for i in range(n):
        x = W / 2 - 21 * 40 + i * 80 + 40; y = 260
        d.ellipse((x - 36, y - 36, x + 36, y + 36), fill=(70, 130, 220, 255), outline=(200, 230, 255, 255), width=3)
    if n: alpha_text(im, (W / 2, 350), f'地球 {n}個分', Fo(56), BLUE, 1.0, sw=3)
    t3 = at('size', '厚さ', pre); a3 = appear(t, t3)
    if a3 > 0:
        box(im, 330, 470, 1260, 500, a3, col=ORG)
        alpha_text(im, (W / 2, 530), '厚さは ほとんどの場所で 約10m', Fo(62), ORG, a3, sw=0)
        gy = 930; ta = appear(t, at('size', '東京タワー', pre))
        hp = 250 * ta
        d.rectangle((760, gy - hp, 800, gy), fill=(230, 70, 50, int(255 * ta)))
        if ta > 0.1: alpha_text(im, (780, gy - hp - 36), '東京タワー 333m', Fo(40), WHITE, ta, sw=2)
        hr = max(3, 250 * 10 / 333)
        d.rectangle((1050, gy - hr, 1350, gy), fill=SAND + (int(255 * a3),))
        alpha_text(im, (1200, gy - hr - 36), '輪の厚さ 約10m', Fo(40), SAND, a3, sw=2)
        alpha_text(im, (1200, gy + 30), '（およそ30分の1）', Fb(34), GREY, ta, sw=0)
        d.line((560, gy, 1460, gy), fill=(200, 200, 210, int(200 * a3)), width=3)
    return finish(im, gt, caption=cap('PIA06193.jpg'), src='出典：NASA Saturn Facts ／ NSSDC Saturnian Rings Fact Sheet')
def s_parts(t, Tt, gt, pre):
    im = base('PIA21352.jpg', t, Tt, 0.8, z0=1.0, z1=1.2, cx0=0.6, cy0=0.6)
    fact(im, '一枚の板ではない', appear(t, pre), 120, 200, 62)
    fact(im, 'ほとんどが 氷のつぶ', appear(t, at('parts', 'ほとんど', pre)), 120, 360, 62, bcol=BLUE)
    fact(im, '砂つぶほど 〜 家くらい', appear(t, at('parts', '小さい', pre)), 120, 520, 62, bcol=BLUE)
    fact(im, '重さ 全部で 月の約5000分の1', appear(t, at('parts', '全部', pre)), 120, 720, 62, col=SAND, bcol=SAND)
    return finish(im, gt, caption=cap('PIA21352.jpg'), src='出典：NASA ／ Iess ほか（2019, Science）')
def earth(im, cx, cy, r, a=1.0):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(int(r), 0, -3):
        k = i / r; c = (int(40 + 60 * (1 - k)), int(90 + 80 * (1 - k)), int(170 + 70 * (1 - k)), int(255 * a))
        d.ellipse((cx - i, cy - i, cx + i, cy + i), fill=c)
    im.paste(L, (0, 0), L)
def s_rule(t, Tt, gt, pre):
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), '土星と輪の比率を そのまま地球に', Fo(64), WHITE, appear(t, pre), sw=3)
    cx, cy, r = 700, 600, 150
    k = r / 6378.0
    ar = appear(t, at('rule', 'すると', pre), 1.2)
    # 横から見た輪（赤道の面）：左右にのびる帯
    for a_, b_, al, col in [(74658, 92000, 0.35, (190, 182, 170)), (92000, 117580, 0.95, SAND), (122170, 136775, 0.7, (220, 214, 202))]:
        ra = a_ / 60268 * 6378 * k; rb = b_ / 60268 * 6378 * k
        for sgn in (1, -1):
            x0, x1 = sorted((cx + sgn * ra, cx + sgn * (ra + (rb - ra) * ar)))
            if ar > 0: d.rectangle((x0, cy - 9, x1, cy + 9), fill=col + (int(255 * al * min(1, ar * 2)),))
    earth(im, cx, cy, r)
    ay = cy + 70
    if ar > 0.3:
        a2 = appear(t, at('rule', '千五百', pre))
        x15 = cx + r + 1523 * k; x81 = cx + r + 8097 * k
        d.line((x15, cy + 12, x15, ay + 40), fill=(255, 255, 255, int(200 * a2)), width=3); d.line((x81, cy + 12, x81, ay + 40), fill=(255, 255, 255, int(200 * a2)), width=3)
        alpha_text(im, (x15, ay + 80), '高さ1,500km', Fo(40), SAND, a2, sw=2)
        alpha_text(im, (x81, ay + 140), '〜8,100km', Fo(40), SAND, appear(t, at('rule', '八千', pre)), sw=2)
    ai = appear(t, at('rule', '宇宙ステーション', pre))
    if ai > 0:
        ri = r + 400 * k; d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), outline=(110, 230, 220, int(220 * ai)), width=3)
        alpha_text(im, (cx - 40, cy - ri - 40), '宇宙ステーション 高さ400km（輪の下）', Fo(38), TEAL, ai, sw=2)
    ah = appear(t, at('rule', '気象衛星', pre))
    if ah > 0:
        box(im, 1300, 230, 560, 230, ah, col=BLUE)
        alpha_text(im, (1580, 290), '気象衛星ひまわり', Fo(46), BLUE, ah, sw=0)
        alpha_text(im, (1580, 360), '高さ 約36,000km', Fo(46), WHITE, ah, sw=0)
        alpha_text(im, (1580, 420), '輪のずっと外 →', Fb(36), GREY, ah, sw=0)
    fact(im, '土星の輪：土星の半径の 1.24〜2.27倍', appear(t, at('rule', '比率', pre)), 100, 230, 44, col=SAND, bcol=SAND)
    fact(im, '地上 1,500〜8,100km に浮かぶ', appear(t, at('rule', '浮かび', pre)), 1060, 880, 50, col=WHITE, bcol=ORG)
    alpha_text(im, (W / 2, 1000), '輪の幅は 約6,600km（日本列島の長さの2倍以上）', Fb(40), GREY, appear(t, at('rule', 'ルール', pre) + 3), sw=0)
    return finish(im, gt, src='輪：地球の中心から 1.24〜2.27倍（地球の半径）')
def s_q1(t, Tt, gt, pre):
    im = base('c_night.jpg', t, Tt, 0.45, blur=6)
    alpha_text(im, (W / 2, 160), '問題', Fo(70), ORG, appear(t, pre), sw=3)
    alpha_text(im, (W / 2, 280), '東京から見ると、輪はどこ？', Fo(90), WHITE, appear(t, pre), sw=4)
    for i, (k, s) in enumerate([('一、', '1  真上'), ('二、', '2  南の空'), ('三、', '3  見えない')]):
        a = appear(t, at('q1', k, pre)); x = 260 + i * 480
        box(im, x, 520, 420, 200, a, col=[BLUE, ORG, TEAL][i]); alpha_text(im, (x + 210, 620), s, Fo(70), WHITE, a, sw=0)
    if t > Tt - 1.4:
        n = int(Tt - t) + 1; alpha_text(im, (W / 2, 880), str(n), BE(160), ORG, 1.0, sw=0)
    return finish(im, gt)
def s_tokyo(t, Tt, gt, pre):
    im = base('c_night.jpg', t, Tt, 1.0, z0=1.0, z1=1.06)
    stamp(im, W / 2, 140, '答え：2 南の空', ORG, appear(t, pre, 0.4), size=80, rot=-3)
    d = ImageDraw.Draw(im, 'RGBA')
    aa = appear(t, at('tokyo', '東から', pre))
    if aa > 0:
        alpha_text(im, (150, 430), '← 東', Fo(56), WHITE, aa, sw=3); alpha_text(im, (W - 150, 430), '西 →', Fo(56), WHITE, aa, sw=3)
    ah = appear(t, at('tokyo', 'いちばん', pre))
    if ah > 0:
        yh = 720; ppd = 17.0; ytop = yh - 32.5 * ppd
        d.line((W / 2 + 330, yh, W / 2 + 330, yh - (yh - ytop) * ah), fill=(255, 150, 70, 255), width=6)
        d.line((W / 2 + 310, ytop, W / 2 + 350, ytop), fill=(255, 150, 70, int(255 * ah)), width=6)
        alpha_text(im, (W / 2 + 560, ytop + 60), '地平線から 約32°', Fo(54), ORG, ah, sw=3)
        alpha_text(im, (W / 2 + 560, ytop + 140), 'にぎりこぶし 3つ分', Fo(44), WHITE, appear(t, at('tokyo', '手を', pre)), sw=3)
    return finish(im, gt, caption=cap('nt3.jpg'), image=True)
PAN = [('sg', 'シンガポール', '真上に 細い線', 'p_sg.png', 'シンガポール'), ('naha', '那覇', '最高 46°', 'p_naha.png', '那覇'), ('tokyo', '東京', '最高 32°', 'p_tokyo.png', '見え方'), ('sapporo', '札幌', '最高 23°', 'p_sapporo.png', '札幌'), ('north', '北緯64°より北', '見えない', 'p_north.png', '北緯')]
_PI = {}
def s_cities(t, Tt, gt, pre):
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 80), '南の空を見ると（北ほど 輪は低い）', Fo(60), WHITE, appear(t, pre), sw=3)
    for i, (k, name, sub, f, cue) in enumerate(PAN):
        a = appear(t, at('cities', cue, pre) - 0.3, 0.5)
        if a <= 0: continue
        if f not in _PI: p = Image.open(f'{G}/ph/{f}').convert('RGB'); _PI[f] = p.resize((340, 414))
        x = 50 + i * 370; y = 220 + int((1 - a) * 30)
        p = _PI[f]
        if a < 1: p = Image.blend(Image.new('RGB', p.size, (10, 16, 34)), p, a)
        im.paste(p, (x, y)); d.rectangle((x, y, x + 340, y + 414), outline=(200, 205, 215, int(255 * a)), width=2)
        alpha_text(im, (x + 170, y + 470), name, Fo(46), WHITE, a, sw=0)
        alpha_text(im, (x + 170, y + 540), sub, Fo(42), [TEAL, ORG, ORG, ORG, RED2][i], a, sw=0)
    return finish(im, gt, src='それぞれの緯度から真南を見た図（計算）')
def s_day(t, Tt, gt, pre):
    t2 = at('day', '夜中', pre)
    if t < t2 - 0.5:
        im = base('c_day.jpg', t, Tt, 1.0, z0=1.0, z1=1.08)
        alpha_text(im, (W / 2 - 300, 160), '昼の青空にも 白いアーチ', Fo(76), WHITE, appear(t, pre), sw=4)
        return finish(im, gt, caption=cap('tt3.jpg'), image=True)
    im = base('c_midnight.jpg', t, Tt, 1.0, z0=1.02, z1=1.1)
    if t < t2: im = Image.blend(base('c_day.jpg', t, Tt, 1.0, z0=1.0, z1=1.08), im, (t - t2 + 0.5) / 0.5)
    alpha_text(im, (W / 2, 150), '夜中：地球の影で 真ん中が欠ける', Fo(72), WHITE, appear(t, t2), sw=4)
    return finish(im, gt, caption=cap('nt3.jpg'), image=True)
def s_rh(t, Tt, gt, pre):
    im = base('c_night.jpg', t, Tt, 0.35, blur=4, z0=1.1, z1=1.2)
    alpha_text(im, (W / 2, H / 2), 'でも 本当に怖いのは ここから', Fo(100), RED2, appear(t, pre, 0.4), sw=5)
    return finish(im, gt)
def s_satshadow(t, Tt, gt, pre):
    im = base('PIA14640.jpg', t, Tt, 1.0, z0=1.0, z1=1.12, cx0=0.45, cy0=0.55)
    alpha_text(im, (W / 2, 110), '探査機カッシーニが撮った 本物の土星', Fo(64), WHITE, appear(t, pre), sw=3)
    stamp(im, 1450, 820, '黒い帯 ＝ 輪の影', RED2, appear(t, at('satshadow', 'これは、輪', pre), 0.4), size=78, rot=-3)
    return finish(im, gt, caption=cap('PIA14640.jpg'))
def s_why(t, Tt, gt, pre):
    im = dark((8, 14, 30)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 80), '冬（12月）の太陽と 輪（横から見た図）', Fo(60), WHITE, appear(t, pre), sw=3)
    cx, cy, r = 560, 560, 170; k = r
    # 輪（右＝南側の空へのびる。赤道の面）
    for a_, b_, al, col in [(1.239, 1.527, 0.35, (190, 182, 170)), (1.527, 1.951, 0.95, SAND), (2.027, 2.27, 0.7, (220, 214, 202))]:
        for sgn in (1, -1): d.rectangle(sorted((cx + sgn * a_ * k, cx + sgn * b_ * k)) + [0, 0] if False else (min(cx + sgn * a_ * k, cx + sgn * b_ * k), cy - 9, max(cx + sgn * a_ * k, cx + sgn * b_ * k), cy + 9), fill=col + (int(255 * al),))
    earth(im, cx, cy, r)
    alpha_text(im, (cx, cy - r - 40), '北', Fb(36), GREY, 1.0, sw=0); alpha_text(im, (cx, cy + r + 40), '南', Fb(36), GREY, 1.0, sw=0)
    # 東京（北緯35.7度）
    p = math.radians(35.7); tx, ty = cx + r * math.cos(p), cy - r * math.sin(p)
    d.ellipse((tx - 10, ty - 10, tx + 10, ty + 10), fill=(255, 80, 70, 255)); alpha_text(im, (tx + 70, ty - 30), '東京', Fo(40), RED2, 1.0, sw=2)
    # 太陽の光（右下から、赤道に対して23.4度）
    dl = math.radians(-23.44); ux, uy = math.cos(dl), -math.sin(dl)
    asun = appear(t, at('why', '冬', pre))
    if asun > 0:
        sx, sy = cx + 1100 * ux * 1.0, cy + 1100 * math.sin(-dl)
        R.glow(im, int(min(sx, W - 80)), int(min(sy, H - 60)), 90, (255, 210, 120), 200 * asun)
        alpha_text(im, (int(min(sx, W - 80)) - 40, int(min(sy, H - 60)) - 120), '太陽（低い）', Fo(40), (255, 220, 150), asun, sw=2)
    ar = appear(t, at('why', 'そのあいだ', pre), 1.0)
    if ar > 0:
        L = 1.466 * r / math.sin(23.44 * math.pi / 180) * math.sin(23.44 * math.pi / 180)
        tt_ = r * math.sin(p) / math.sin(-dl); ix, iy = tx + tt_ * math.cos(dl), ty + tt_ * math.sin(-dl)
        ex, ey = tx + (ix - tx) * min(1, ar * 1.3), ty + (iy - ty) * min(1, ar * 1.3)
        d.line((tx, ty, ex, ey), fill=(255, 210, 120, 255), width=5)
        if ar > 0.75:
            d.line((ix, iy, ix + 700 * math.cos(dl), iy + 700 * math.sin(-dl)), fill=(255, 210, 120, 90), width=5)
            R.glow(im, int(ix), int(iy), 40, (255, 70, 60), 220)
    stamp(im, 1450, 300, '太陽が 輪の後ろに', RED2, appear(t, at('why', 'つまり', pre), 0.4), size=74, rot=-3)
    return finish(im, gt, src='12月の昼、東京から太陽を見る線は、輪を通りぬける（計算）')
INS = json.load(open(f'{G}/ins.json'))
DAYS = list(range(304, 365)) + list(range(0, 59))   # 11/1〜2/28
def chart(im, t, lines, title, t0):
    d = ImageDraw.Draw(im, 'RGBA')
    x0, x1, y0, y1 = 220, 1700, 260, 900
    d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0, 120))
    for v in (0, 0.5, 1.0):
        y = y1 - (y1 - y0) * v; d.line((x0, y, x1, y), fill=(200, 200, 210, 90 if v != 0.5 else 170), width=2)
        alpha_text(im, (x0 - 20, y), f'{int(v * 100)}%', Fb(32), GREY, 1.0, anchor='rm', sw=0)
    for lab, di in [('11月', 0), ('12月', 30), ('1月', 61), ('2月', 92)]:
        x = x0 + (x1 - x0) * di / len(DAYS); d.line((x, y1, x, y1 + 12), fill=(200, 200, 210, 200), width=2)
        alpha_text(im, (x + 60, y1 + 40), lab, Fb(34), GREY, 1.0, sw=0)
    alpha_text(im, (W / 2, 120), title, Fo(60), WHITE, 1.0, sw=3)
    alpha_text(im, (x0, y0 - 40), 'ふだんの日差しを100%としたとき（1日の合計）', Fb(30), GREY, 1.0, anchor='lm', sw=0)
    for name, col, ts, width in lines:
        u = max(0.0, min(1.0, (t - ts) / 2.5))
        if u <= 0: continue
        n = max(2, int(len(DAYS) * u)); v = INS[name]
        pts = [(x0 + (x1 - x0) * i / len(DAYS), y1 - (y1 - y0) * v[DAYS[i]]) for i in range(n)]
        d.line(pts, fill=col + (255,), width=width, joint='curve')
    return d, (x0, x1, y0, y1)
def dx(day, box_):
    x0, x1, y0, y1 = box_; return x0 + (x1 - x0) * DAYS.index(day) / len(DAYS)
def dy(v, box_):
    x0, x1, y0, y1 = box_; return y1 - (y1 - y0) * v
def s_tkwinter(t, Tt, gt, pre):
    im = base('nt3.jpg', t, Tt, 0.3, blur=6, z0=1.1, z1=1.15)
    d, bx = chart(im, t, [('Tokyo', ORG, pre, 7)], '輪がある地球の 冬の日差し', pre)
    a = appear(t, at('tkwinter', '四十七', pre))
    if a > 0:
        xa, xb = dx(332, bx), dx(13, bx); d.rectangle((xa, bx[2], xb, bx[3]), fill=(255, 70, 60, int(50 * a)))
        stamp(im, (xa + xb) / 2, 380, '47日間 半分以下', RED2, a, size=64, rot=0)
    b = appear(t, at('tkwinter', 'いちばん', pre))
    if b > 0:
        x, y = dx(334, bx), dy(0.28, bx); d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=WHITE + (int(255 * b),), width=5)
        alpha_text(im, (x - 30, y + 70), '12月はじめ 約3割', Fo(48), WHITE, b, sw=3)
    alpha_text(im, (bx[1], bx[2] - 40), '東京（11/29〜1/14）', Fo(40), ORG, appear(t, pre), anchor='rm', sw=2)
    return finish(im, gt, src='計算：輪の濃さはカッシーニの観測をもとにした目安')
def s_naha(t, Tt, gt, pre):
    im = base('nt3.jpg', t, Tt, 0.25, blur=6, z0=1.15, z1=1.2)
    d, bx = chart(im, t, [('Tokyo', ORG, -5, 5), ('Naha', RED2, at('naha', '沖縄', pre), 8)], '沖縄は もっと暗い', pre)
    a = appear(t, at('naha', '十二月八日', pre))
    if a > 0:
        xa, xb = dx(341, bx), dx(4, bx); d.rectangle((xa, dy(0.1, bx), xb, bx[3]), fill=(255, 70, 60, int(70 * a)))
        stamp(im, (xa + xb) / 2 + 250, 560, '12/8〜1/5 1割以下', RED2, a, size=60, rot=0)
    b = appear(t, at('naha', '冬至', pre))
    if b > 0:
        x, y = dx(354, bx), dy(0.01, bx); d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=WHITE + (int(255 * b),), width=5)
        alpha_text(im, (x + 260, y - 70), '冬至 約1%', Fo(56), WHITE, b, sw=3)
    alpha_text(im, (bx[1] - 200, bx[2] - 40), '東京', Fo(40), ORG, 1.0, anchor='rm', sw=2)
    dk = appear(t, at('naha', '昼なのに', pre), 0.8)
    if dk > 0:
        ov = Image.new('RGB', im.size, (0, 0, 0)); im.paste(Image.blend(im, ov, 0.55 * dk))
        alpha_text(im, (W / 2, 560), '昼なのに 夕方の暗さが', Fo(84), WHITE, dk, sw=4)
        alpha_text(im, (W / 2, 700), '約1か月 続く', Fo(110), RED2, appear(t, at('naha', '一か月', pre), 0.5), sw=5)
    alpha_text(im, (bx[1], bx[2] - 40), '那覇', Fo(40), RED2, appear(t, at('naha', '沖縄', pre)), anchor='rm', sw=2)
    return finish(im, gt, src='計算：輪の濃さはカッシーニの観測をもとにした目安')
def s_sapporo(t, Tt, gt, pre):
    im = base('nt3.jpg', t, Tt, 0.25, blur=6, z0=1.2, z1=1.25)
    d, bx = chart(im, t, [('Tokyo', ORG, -5, 5), ('Naha', RED2, -5, 5), ('Sapporo', TEAL, at('sapporo', '札幌', pre), 8)], '北の町のほうが 明るい', pre)
    b = appear(t, at('sapporo', '冬至', pre))
    if b > 0:
        x, y = dx(354, bx), dy(0.64, bx); d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=WHITE + (int(255 * b),), width=5)
        alpha_text(im, (x, y - 70), '札幌 冬至でも約6割', Fo(50), TEAL, b, sw=3)
    stamp(im, W / 2, 1000 - 40, 'ふしぎな逆転', ORG, appear(t, at('sapporo', 'ふしぎ', pre), 0.4), size=56, rot=0)
    for i, (n, c) in enumerate([('東京', ORG), ('那覇', RED2), ('札幌', TEAL)]): alpha_text(im, (bx[1] - 400 + i * 180, bx[2] - 40), n, Fo(40), c, 1.0, anchor='lm', sw=2)
    return finish(im, gt, src='計算：輪の濃さはカッシーニの観測をもとにした目安')
def s_cold(t, Tt, gt, pre):
    t2 = at('cold', 'そして夏', pre)
    if t < t2:
        im = base('iss073e0842595.jpg', t, Tt, 0.9, z0=1.0, z1=1.1)
        fact(im, '日差しが減る → 地面が温まりにくい', appear(t, pre), 120, 200, 56)
        fact(im, '日本の冬は 今より寒くなる（目安）', appear(t, at('cold', '輪のある', pre)), 120, 360, 56, col=ICE, bcol=BLUE)
        return finish(im, gt, caption=cap('iss073e0842595.jpg'))
    im = base('iss073e0824492.jpg', t, Tt, 0.9, z0=1.05, z1=1.12)
    fact(im, '夏（6〜7月）は 南半球が影に', appear(t, t2), 120, 200, 60, col=SAND, bcol=SAND)
    alpha_text(im, (W / 2, 900), 'オーストラリアなど', Fo(60), WHITE, appear(t, at('cold', 'オーストラリア', pre)), sw=3)
    return finish(im, gt, caption=cap('iss073e0824492.jpg'))
def s_outro(t, Tt, gt, pre):
    im = base('c_night.jpg', t, Tt, 0.4, blur=3, z0=1.15, z1=1.25)
    alpha_text(im, (W / 2, 130), '厚さ たった10mの輪が', Fo(76), WHITE, appear(t, pre), sw=4)
    alpha_text(im, (W / 2, 260), '東京の冬を 47日間 暗くする', Fo(90), RED2, appear(t, at('outro', '東京', pre)), sw=5)
    alpha_text(im, (W / 2, 560), '輪のある空', Fo(90), WHITE, appear(t, at('outro', 'あなたは', pre)), sw=5)
    alpha_text(im, (W / 2, 720), '見てみたい？', Fo(130), ORG, appear(t, at('outro', '見てみたい', pre)), sw=6)
    alpha_text(im, (W / 2, 900), 'コメントで 教えてね', Fo(60), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, gt, caption=cap('nt3.jpg'), image=True)
def s_end(t, Tt, gt, pre):
    im = base('c_night.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.2, 0.5), ('size', s_size, 0.3, 1.0), ('parts', s_parts, 0.3, 0.8), ('rule', s_rule, 0.3, 1.0), ('q1', s_q1, 0.3, 1.6),
         ('tokyo', s_tokyo, 0.3, 1.0), ('cities', s_cities, 0.3, 1.0), ('day', s_day, 0.3, 0.8), ('rh', s_rh, 0.2, 0.5), ('satshadow', s_satshadow, 0.3, 0.8), ('why', s_why, 0.3, 1.0),
         ('tkwinter', s_tkwinter, 0.3, 1.2), ('naha', s_naha, 0.3, 1.2), ('sapporo', s_sapporo, 0.3, 1.0), ('cold', s_cold, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
