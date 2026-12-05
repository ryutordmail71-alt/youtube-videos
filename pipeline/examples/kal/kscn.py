"""地球46億年カレンダー：本編の場面（python3 kscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import kdraw as K
from kdraw import WHITE, RED2, ORG, LIME, TEAL, BLUE, u_of
import pcont as C
G = '/home/claude/kal'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（年代は研究にもとづく目安）'
CRED = {c['file']: c for c in json.load(open(f'{G}/ph/credits.json'))}
def cap(n):
    c = CRED.get(n)
    if not c: return None
    return f"写真：{(c.get('creator') or '?')[:28]}（{c['license'].strip()}）"
def has(n): return os.path.exists(f'{G}/ph/{n}')
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, bright=0.8, **kw):
    if not has(name): return dark()
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, t / max(Tt, 1), bright=bright, **kw).copy()
def dark(col=(12, 20, 34)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=ORG, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(8, 12, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=WHITE, bcol=ORG, center=False, cx=None):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def shade_left(im, k=0.62, frac_=0.55):
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = (np.clip(1 - np.arange(W) / (W * frac_), 0, 1) ** 1.2 * 255 * k)[None, :].astype(np.uint8)
    im.paste((0, 0, 0), (0, 0), Image.fromarray(g, 'RGBA').getchannel('A')); return im
def shade_bottom(im, k=0.7, h0=0.62):
    g = np.zeros((H, W), np.uint8); g[:] = (np.clip((np.arange(H) / H - h0) / (1 - h0), 0, 1) ** 1.1 * 255 * k)[:, None].astype(np.uint8)
    im.paste((0, 0, 0), (0, 0), Image.fromarray(g, 'L')); return im
_RD = {}
def put_round(im, name, cx, cy, r, a=1.0, ring=WHITE):
    if a <= 0.01 or not has(name): return
    k = (name, int(r))
    if k not in _RD:
        p = Image.open(f'{G}/ph/{name}').convert('RGB'); s = min(p.size); p = p.crop(((p.width - s) // 2, (p.height - s) // 2, (p.width + s) // 2, (p.height + s) // 2)).resize((2 * int(r), 2 * int(r)), Image.LANCZOS)
        m = Image.new('L', p.size, 0); ImageDraw.Draw(m).ellipse((0, 0, p.width - 1, p.height - 1), fill=255); _RD[k] = (p, m)
    p, m = _RD[k]; d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=ring + (int(255 * a),)); im.paste(p, (int(cx - r), int(cy - r)), m.point(lambda v: int(v * a)))
BAR = (120, 980, 1680, 46)
def bar(im, u, a=1.0, marks=()):
    x, y, w, h = BAR; K.yearbar(im, x, y - 30, w, h, u, a, marks=marks)
def sweep(t, t0, t1, u0, u1):
    return u0 + (u1 - u0) * ease((t - t0) / max(0.01, t1 - t0))
# ---------------- 場面 ----------------
def s_hook(t, Tt, gt, pre):
    t1 = at('hook', 'これを', pre); t2 = at('hook', '一月一日', pre); t3 = at('hook', '十二月三十一日', pre); t4 = at('hook', 'では', pre)
    im = base('earth1.jpg', t, Tt, 0.85, z0=1.0, z1=1.18); shade_left(im, 0.7, 0.62)
    if t < 0.35:   # 結果のチラ見せ
        K.digital(im, W / 2, H / 2, '23:26', 260, 1.0, RED2); return finish(im, gt)
    alpha_text(im, (90, 170), '地球の 46億年を', Fo(96), WHITE, appear(t, 0.35), anchor='lm', sw=5)
    alpha_text(im, (90, 320), '1年に 縮めると', Fo(110), WHITE, appear(t, t1), anchor='lm', sw=6)
    if t < t4:
        if t > t2:
            pages = [(1, 1, '0:00', None)] if t < t3 else [(12, 31, '24:00', None)]
            K.calpage(im, 450, 690, 360, *pages[0][:2], time=pages[0][2], a=appear(t, t2 if t < t3 else t3))
            alpha_text(im, (720, 640 if t < t3 else 640), '地球の誕生' if t < t3 else 'いま', Fo(84), ORG if t < t3 else LIME, appear(t, t2 if t < t3 else t3), anchor='lm', sw=5)
    else:
        alpha_text(im, (90, 520), '人類が現れるのは', Fo(96), WHITE, appear(t, t4), anchor='lm', sw=5)
        alpha_text(im, (90, 690), '何月何日の 何時？', Fo(130), RED2, appear(t, t4 + 0.4), anchor='lm', sw=7)
    u = sweep(t, t2, t3 + 0.8, 0.0, 1.0) if t > t2 else 0
    bar(im, u, appear(t, t2), marks=[(0.0, '', ORG), (1.0, '', LIME)])
    return finish(im, gt, cap('earth1.jpg'))
def s_rule(t, Tt, gt, pre):
    t1 = at('rule', 'カレンダー', pre); t2 = at('rule', '一時間', pre); t3 = at('rule', '一秒', pre); t4 = at('rule', '年代', pre)
    im = base('sts052-15-007.jpg', t, Tt, 0.45, blur=3, z0=1.1, z1=1.2)
    alpha_text(im, (W / 2, 110), 'ルール：46億年 ＝ 1年（365日）', Fo(80), WHITE, appear(t, 0.05), sw=4)
    rows = [(t1, 'カレンダーの 1日', '約1260万年', ORG), (t2, '1時間', '約52万年', TEAL), (t3, '1秒', '約146年', RED2)]
    for i, (ts, l, r, c) in enumerate(rows):
        a = appear(t, ts); y = 300 + i * 190
        if a <= 0: continue
        box(im, 260, y - 75, 1400, 150, a, c); alpha_text(im, (330, y), l, Fo(76), WHITE, a, anchor='lm', sw=0); alpha_text(im, (1600, y), '＝ ' + r, Fo(92), c, a, anchor='rm', sw=0)
    if t > t3:   # 1秒の点滅：時計の秒針が1つ進むたびに146年
        K.clock(im, 1750, 840, 110, 0, 0, (t - t3) * 1.0, appear(t, t3), sec=True)
    bar(im, 1.0, appear(t, 0.2) * 0.9)
    if t > t4: alpha_text(im, (W / 2, 880), '年代は 研究にもとづく目安', Fo(48), PALE, appear(t, t4), sw=3)
    return finish(im, gt, cap('sts052-15-007.jpg'))
def s_q1(t, Tt, gt, pre):
    ts = [at('q1', '一、', pre), at('q1', '二、', pre), at('q1', '三、', pre)]
    im = dark((14, 22, 40))
    alpha_text(im, (W / 2, 120), '予想：人類が現れるのは どこ？', Fo(86), WHITE, appear(t, 0.05), sw=4)
    ch = [('①', '6月（夏）', u_of(6, 15), ORG), ('②', '12月1日', u_of(12, 1), TEAL), ('③', '12月31日', u_of(12, 31, 12), RED2)]
    for i, (n, l, u, c) in enumerate(ch):
        a = appear(t, ts[i]); x = 330 + i * 630
        if a <= 0: continue
        box(im, x - 270, 260, 540, 380, a, c, 30)
        alpha_text(im, (x, 350), n, Fo(110), c, a, sw=0); alpha_text(im, (x, 520), l, Fo(84), WHITE, a, sw=0)
    marks = [(u, n, c) for (n, l, u, c), ts_ in zip(ch, ts) if t > ts_]
    bar(im, 1.0, appear(t, 0.1), marks=marks)
    if t > Tt - 1.5:
        alpha_text(im, (W / 2, 760), 'カレンダーをめくって 確かめよう', Fo(56), PALE, appear(t, Tt - 1.5), sw=3)
    return finish(im, gt)
def s_jan(t, Tt, gt, pre):
    t1 = at('jan', '一月八日', pre); t2 = at('jan', 'そして', pre)
    if t < t1:
        im = base('lava.jpg', t, t1 + 1, 0.85, z0=1.0, z1=1.12) if has('lava.jpg') else dark((60, 20, 10))
        shade_left(im, 0.55, 0.5); c = cap('lava.jpg')
        alpha_text(im, (90, 520), 'マグマの海', Fo(120), ORG, appear(t, at('jan', 'マグマ', pre)), anchor='lm', sw=6)
        alpha_text(im, (1820, 900), '想像図（生まれたばかりの地球）', Fb(30), PALE, 1.0, anchor='rm', sw=2)
    elif t < t2:
        im = dark((8, 10, 18)); c = cap('moon.jpg')
        put_round(im, 'moon.jpg', 1300, 470, 300 * (0.85 + 0.15 * appear(t, t1, 1.2)), appear(t, t1))
        alpha_text(im, (90, 520), '月ができる', Fo(120), WHITE, appear(t, t1), anchor='lm', sw=6)
        alpha_text(im, (90, 650), '約45億年前', Fo(64), PALE, appear(t, t1 + 0.3), anchor='lm', sw=3)
    else:
        im = base('iss051e039977.jpg', t - t2, Tt - t2, 0.8, z0=1.05, z1=1.15); shade_left(im, 0.55, 0.5); c = cap('iss051e039977.jpg')
        alpha_text(im, (90, 520), '海が生まれる', Fo(120), BLUE, appear(t, t2), anchor='lm', sw=6)
        alpha_text(im, (90, 650), '約44億年前', Fo(64), PALE, appear(t, t2 + 0.3), anchor='lm', sw=3)
    pages = [(1, 1, None, '約46億年前'), (1, 8, None, '約45億年前'), (1, 16, None, '約44億年前')]
    k = 0 if t < t1 else (1 if t < t2 else 2); tk = [0, t1, t2][k]
    K.calpage(im, 330, 250, 330, *pages[k][:2], sub=pages[k][3], a=1.0)
    if k > 0 and t < tk + 0.4: K.calpage(im, 330, 250, 330, *pages[k - 1][:2], sub=pages[k - 1][3], flip=(t - tk) / 0.4)
    bar(im, sweep(t, 0, Tt, 0.0, u_of(1, 17)), 1.0, marks=[(0, '', ORG)])
    return finish(im, gt, c)
def s_life(t, Tt, gt, pre):
    t1 = at('life', '大きさ', pre)
    im = base('strom1.jpg', t, Tt, 0.85, z0=1.0, z1=1.15); shade_left(im, 0.6, 0.55)
    K.calpage(im, 330, 250, 330, 3, 5, sub='約38億年前', a=appear(t, 0.05))
    alpha_text(im, (90, 560), '最初の 小さな生命', Fo(104), LIME, appear(t, at('life', '最初', pre)), anchor='lm', sw=6)
    if t > t1:
        fact(im, '髪の毛の太さ（約0.08mm）より ずっと小さい', appear(t, t1), 90, 720, 50, WHITE, LIME)
    alpha_text(im, (1820, 830), '写真：生き物がつくった岩「ストロマトライト」の化石（イメージ）', Fb(30), PALE, appear(t, 1.0), anchor='rm', sw=2)
    bar(im, sweep(t, 0, 1.5, u_of(1, 17), u_of(3, 5, 11)), 1.0, marks=[(u_of(3, 5), '生命', LIME)])
    return finish(im, gt, cap('strom1.jpg'))
def s_oxy(t, Tt, gt, pre):
    t1 = at('oxy', 'でも', pre)
    im = base('strom2.jpg' if has('strom2.jpg') else 'strom1.jpg', t, Tt, 0.8, z0=1.15, z1=1.0, cx0=0.6, cx1=0.4); shade_left(im, 0.6, 0.55)
    K.calpage(im, 330, 250, 330, 6, 24, sub='約24億年前', a=appear(t, 0.05))
    alpha_text(im, (90, 560), '酸素が たまりはじめる', Fo(96), BLUE, appear(t, at('oxy', '酸素', pre)), anchor='lm', sw=6)
    # 空気にたまる酸素（泡がのぼる）
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(26):
        u = ((t * 0.18 + k * 0.137) % 1.0); x = 1000 + (k * 173) % 860 + 18 * math.sin(t * 1.3 + k); y = 900 - u * 760; r = 7 + (k % 4) * 4
        d.ellipse((x - r, y - r, x + r, y + r), outline=(200, 230, 255, int(200 * (1 - u))), width=3)
    if t > t1: fact(im, '目に見える大きさの生き物：まだ 0', appear(t, t1), 90, 720, 54, WHITE, RED2)
    bar(im, sweep(t, 0, 1.5, u_of(3, 5, 11), u_of(6, 24, 13)), 1.0, marks=[(u_of(3, 5), '', LIME), (u_of(6, 24), '酸素', BLUE)])
    n = 'strom2.jpg'; alpha_text(im, (1820, 900), '写真：今もストロマトライトが育つ シャーク湾（オーストラリア・宇宙から）', Fb(28), PALE, 1.0, anchor='rm', sw=2)
    return finish(im, gt, cap(n))
def s_empty(t, Tt, gt, pre):
    ts = [at('empty', '七月', pre), at('empty', '八月', pre), at('empty', '九月', pre), at('empty', '十月', pre)]; t5 = at('empty', '十一月', pre)
    im = base('iss051e039977.jpg', t, Tt, 0.35, blur=2, z0=1.2, z1=1.35)
    months = [7, 8, 9, 10]
    for i, m in enumerate(months):
        if t > ts[i]:
            a = appear(t, ts[i], 0.3) * (1 - appear(t, ts[i + 1], 0.3) if i < 3 else 1)
            if i == 3 and t > t5 - 0.3: a *= 1 - appear(t, t5 - 0.3, 0.3)
            K.calpage(im, W / 2, 360, 420, m, 1, sub='小さな生き物だけ', a=a)
    if t > t5 - 0.3:
        alpha_text(im, (W / 2, 250), '11月の半ばまで', Fo(96), WHITE, appear(t, t5 - 0.3), sw=5)
        alpha_text(im, (W / 2, 430), '約10か月半', Fo(170), RED2, appear(t, t5), sw=7)
        alpha_text(im, (W / 2, 620), '＝ 1年の 約88%', Fo(96), WHITE, appear(t, t5 + 0.8), sw=5)
        fact(im, '目に見えないほど 小さな生き物だけの世界', appear(t, at('empty', 'そんな', pre)), 0, 790, 54, WHITE, ORG, center=True)
    u = sweep(t, ts[0], t5 + 0.5, u_of(7, 1), u_of(11, 16)) if t > ts[0] else u_of(6, 30)
    bar(im, u, 1.0, marks=[(u_of(11, 16), '', RED2)])
    return finish(im, gt, cap('iss051e039977.jpg'))
def s_rh(t, Tt, gt, pre):
    im = dark((20, 14, 30)); t1 = at('rh', '十一月', pre)
    alpha_text(im, (W / 2, 330), 'ここからが 本番', Fo(140), WHITE, appear(t, 0.1), sw=6)
    alpha_text(im, (W / 2, 560), '11月からの ラストスパート', Fo(100), RED2, appear(t, t1), sw=5)
    x, y, w, h = BAR; y -= 30; u0 = u_of(11, 16); bar(im, u0, 1.0)
    a = appear(t, t1, 0.6); d = ImageDraw.Draw(im, 'RGBA'); bx = x + w * u0
    if a > 0:
        d.rounded_rectangle((bx - 6, y - 60, x + w + 6, y + h - 10), 10, outline=(240, 60, 55, int(255 * a)), width=6)
        alpha_text(im, (bx - 20, y - 130), 'のこり 約1か月半に 動物・恐竜・人類が ぜんぶ入る', Fo(48), WHITE, a, anchor='rm', sw=3)
        alpha_text(im, (bx + (x + w - bx) / 2, y - 100), '↓', Fo(70), RED2, a, sw=3)
    return finish(im, gt)
def s_nov(t, Tt, gt, pre):
    t1 = at('nov', '三葉虫', pre); t2 = at('nov', '十一月二十四日', pre)
    if t < t2:
        nm = 'trilo.jpg'; im = base(nm, t, t2 + 1, 0.85, z0=1.0, z1=1.15); shade_left(im, 0.55, 0.5)
        K.calpage(im, 330, 250, 330, 11, 19, sub='約5億4000万年前', a=appear(t, 0.05))
        alpha_text(im, (90, 560), 'カンブリア爆発', Fo(110), ORG, appear(t, at('nov', 'カンブリア', pre)), anchor='lm', sw=6)
        alpha_text(im, (90, 690), '目・かたいから を持つ生き物が一気に', Fo(54), WHITE, appear(t, at('nov', '目や', pre)), anchor='lm', sw=3)
        if t > t1: fact(im, '三葉虫も その仲間', appear(t, t1), 90, 820, 56, WHITE, ORG)
        alpha_text(im, (1820, 900), '写真：ダイオウグソクムシ（三葉虫に形が似た 今の深海の生き物・イメージ）', Fb(28), PALE, 1.0, anchor='rm', sw=2)
    else:
        nm = 'fern.jpg'; im = base(nm, t - t2, Tt - t2, 0.85, z0=1.0, z1=1.12); shade_left(im, 0.55, 0.5)
        K.calpage(im, 330, 250, 330, 11, 24, sub='約4億7000万年前', a=1.0)
        alpha_text(im, (90, 560), '植物が 陸へ', Fo(120), LIME, appear(t, t2), anchor='lm', sw=6)
        if has(nm): R.tag_image(ImageDraw.Draw(im, 'RGBA'), W, H)
    u = sweep(t, 0, 1.0, u_of(11, 16), u_of(11, 19, 4)) if t < t2 else sweep(t, t2, t2 + 1, u_of(11, 19, 4), u_of(11, 24, 17))
    bar(im, u, 1.0, marks=[(u_of(11, 19), '', ORG), (u_of(11, 24), '', LIME)])
    return finish(im, gt, cap(nm))
def meteor(im, t, t0, x1, y1):
    if t < t0: return
    u = min(1, (t - t0) / 0.8); d = ImageDraw.Draw(im, 'RGBA')
    x0, y0 = x1 - 900, y1 - 700; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
    for k in range(12):
        f = k / 12; d.line((x - (x - x0) * 0.25 * (1 - f) - 120 * (1 - f), y - (y - y0) * 0.25 * (1 - f) - 90 * (1 - f), x, y), fill=(255, 200, 120, int(40 + 15 * k)), width=int(30 - 2 * k))
    d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(255, 240, 200, 255))
    if u >= 1:
        g = min(1, (t - t0 - 0.8) / 1.0); R.glow(im, x1, y1, 260 * (0.5 + g), (255, 160, 80), int(200 * (1 - g * 0.6)))
def s_dec(t, Tt, gt, pre):
    t1 = at('dec', '十二月十三日', pre); t2 = at('dec', 'そして', pre); t3 = at('dec', '巨大な', pre); t4 = at('dec', '恐竜の時代', pre)
    if t < t1:
        im = base('fern.jpg', t, t1 + 1, 0.6, z0=1.15, z1=1.25, cx0=0.7); shade_left(im, 0.55, 0.5); nm = 'fern.jpg'
        K.calpage(im, 330, 250, 330, 12, 2, sub='約3億7000万年前', a=appear(t, 0.05))
        alpha_text(im, (90, 560), '魚の仲間が 陸へ', Fo(110), TEAL, appear(t, 0.3), anchor='lm', sw=6)
        alpha_text(im, (90, 690), 'ひれを 足にして', Fo(64), WHITE, appear(t, at('dec', 'ひれ', pre)), anchor='lm', sw=3)
        u = sweep(t, 0, 1, u_of(11, 24, 17), u_of(12, 2, 15))
    else:
        nm = 'skel1.jpg'; bright = 0.85 if t < t3 + 0.8 else 0.85 - 0.45 * appear(t, t3 + 0.8, 1.5)
        im = base(nm, t - t1, Tt - t1, bright, z0=1.0, z1=1.15); shade_left(im, 0.55, 0.5)
        if t < t2:
            K.calpage(im, 330, 250, 330, 12, 13, sub='約2億3000万年前', a=1.0)
            alpha_text(im, (90, 560), '恐竜が 登場', Fo(120), ORG, appear(t, t1), anchor='lm', sw=6)
            u = sweep(t, t1, t1 + 1, u_of(12, 2, 15), u_of(12, 13, 18))
        else:
            K.calpage(im, 330, 250, 330, 12, 26, '18:18', a=1.0)
            meteor(im, t, t3, 1500, 520)
            alpha_text(im, (90, 560), '巨大な隕石', Fo(110), RED2, appear(t, t3), anchor='lm', sw=6)
            alpha_text(im, (90, 690), '恐竜が 姿を消す（約6600万年前）', Fo(58), WHITE, appear(t, at('dec', '恐竜は', pre)), anchor='lm', sw=3)
            if t > t4: fact(im, '恐竜の時代：カレンダーで 約13日間', appear(t, t4), 90, 830, 56, WHITE, ORG)
            u = sweep(t, t2, t2 + 1, u_of(12, 13, 18), u_of(12, 26, 18))
    marks = [(u_of(12, 2), '', TEAL)] + ([(u_of(12, 13), '', ORG)] if t > t1 else []) + ([(u_of(12, 26), '', RED2)] if t > t2 else [])
    bar(im, u, 1.0, marks=marks)
    return finish(im, gt, cap(nm))
def s_japan(t, Tt, gt, pre):
    t1 = at('japan', '日本海', pre); t2 = at('japan', 'およそ', pre)
    im = base('japan.jpg', t, Tt, 1.0, z0=1.0, z1=1.06, cx0=0.55, cy0=0.58, cx1=0.55, cy1=0.55); shade_left(im, 0.55, 0.5)
    K.calpage(im, 330, 250, 330, 12, 30, '19:26', a=appear(t, 0.05))
    alpha_text(im, (90, 560), '日本列島が', Fo(104), WHITE, appear(t, t1), anchor='lm', sw=6)
    alpha_text(im, (90, 700), '大陸から はなれる', Fo(104), TEAL, appear(t, t1 + 0.6), anchor='lm', sw=6)
    if t > t2: fact(im, '約1500万年前（目安）', appear(t, t2), 90, 840, 54, WHITE, TEAL)
    bar(im, sweep(t, 0, 1, u_of(12, 26, 18), u_of(12, 30, 19)), 1.0, marks=[(u_of(12, 26), '', RED2), (u_of(12, 30, 19), '', TEAL)])
    return finish(im, gt, cap('japan.jpg') + ' 衛星写真')
def s_d31(t, Tt, gt, pre):
    t1 = at('d31', '午前十時', pre)
    nm = 'savanna.jpg'; im = base(nm, t, Tt, 0.75, z0=1.0, z1=1.12) if has(nm) else dark((30, 24, 14)); shade_left(im, 0.55, 0.5)
    K.calpage(im, 330, 250, 330, 12, 31, sub='大みそか', a=appear(t, 0.05))
    h = 10 * ease(min(1, (t - t1 + 1) / 1.2)) if t > t1 - 1 else 0; mm = 40 * ease(min(1, max(0, t - t1 + 1) / 1.2))
    K.clock(im, 1450, 420, 270, h, mm, a=appear(t, 0.3))
    if t > t1: K.digital(im, 1450, 800, '10:40', 100, appear(t, t1), ORG)
    alpha_text(im, (90, 560), '人類の祖先が', Fo(96), WHITE, appear(t, t1), anchor='lm', sw=5)
    alpha_text(im, (90, 690), '2本の足で歩く', Fo(100), ORG, appear(t, at('d31', '二本', pre)), anchor='lm', sw=6)
    alpha_text(im, (90, 820), '約700万年前・アフリカ', Fo(54), PALE, appear(t, at('d31', 'アフリカ', pre)), anchor='lm', sw=3)
    x, y, w, h_ = BAR; K.zoombar(im, x, y - 30, w, h_, (10 + 40 / 60) / 24 * appear(t, t1, 1.0), 1.0, n=24, lab=lambda i: f'{i}時', every=2, title='12月31日（24時間）', col=(200, 140, 80))
    if has(nm): R.tag_image(ImageDraw.Draw(im, 'RGBA'), W, H)
    return finish(im, gt, cap(nm) if has(nm) else None)
def s_answer(t, Tt, gt, pre):
    t1 = at('answer', '十二月三十一日', pre); t2 = at('answer', '一年が', pre)
    im = base('crowd1.jpg', t, Tt, 0.55, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 90), '答え：ホモ・サピエンス（わたしたち）', Fo(70), WHITE, appear(t, 0.05), sw=4)
    u = ease(min(1, max(0, t - 0.5) / 2.5)); hh = (10 + 40 / 60) + ((23 + 26 / 60) - (10 + 40 / 60)) * u; _tm = hh * 60 + 1e-6; H_ = int(_tm // 60); M_ = _tm - H_ * 60
    K.clock(im, 560, 520, 300, H_, M_, a=appear(t, 0.2), hi=(26, 60, (240, 60, 55)) if t > t2 else None)
    K.digital(im, 1320, 400, f'{H_:02d}:{int(M_):02d}', 230, appear(t, 0.3), RED2 if u >= 1 else WHITE)
    alpha_text(im, (1320, 600), '12月31日 夜', Fo(80), WHITE, appear(t, t1), sw=5)
    if t > t2:
        alpha_text(im, (1320, 790), '一年が終わる', Fo(72), WHITE, appear(t, t2), sw=4)
        alpha_text(im, (1320, 920), 'たった34分前', Fo(110), RED2, appear(t, t2 + 0.6), sw=6)
    return finish(im, gt, cap('crowd1.jpg'))
def s_sec(t, Tt, gt, pre):
    t1 = at('sec', '農業', pre); t2 = at('sec', 'エジプト', pre); t3 = at('sec', '江戸', pre); t4 = at('sec', '東京タワー', pre)
    if t < t2:
        im = dark((20, 26, 16)); nm = None
        alpha_text(im, (W / 2, 120), 'ここからは 秒の世界', Fo(90), WHITE, appear(t, 0.05), sw=5)
        if t > t1:
            K.digital(im, W / 2, 420, '23:58:51', 200, appear(t, t1), LIME)
            alpha_text(im, (W / 2, 640), '農業が始まる（約1万年前）', Fo(80), WHITE, appear(t, t1 + 0.3), sw=4)
    elif t < t4:
        nm = 'pyr.jpg'; im = base(nm, t - t2, t4 - t2 + 1, 0.75, z0=1.0, z1=1.12) if has(nm) else dark((40, 30, 14)); shade_left(im, 0.5, 0.6)
        if t < t3:
            K.digital(im, 560, 300, '23:59:29', 150, appear(t, t2), ORG)
            alpha_text(im, (560, 470), 'ピラミッド（約4500年前）', Fo(66), WHITE, appear(t, t2 + 0.3), sw=4)
        else:
            K.digital(im, 560, 300, '23:59:57', 150, appear(t, t3), ORG)
            alpha_text(im, (560, 470), '江戸時代の始まり（1603年）', Fo(62), WHITE, appear(t, t3 + 0.2), sw=4)
            alpha_text(im, (560, 590), 'のこり 3秒', Fo(90), RED2, appear(t, at('sec', 'のこり、三', pre)), sw=5)
    else:
        nm = 'tt2.jpg'; im = base(nm, t - t4, Tt - t4, 0.8, z0=1.0, z1=1.12, cy0=0.4, cy1=0.35); shade_left(im, 0.55, 0.6)
        K.digital(im, 560, 300, 'のこり 0.5秒', 130, appear(t, t4), RED2, jp=True)
        alpha_text(im, (560, 470), '東京タワーが建った（1958年）', Fo(62), WHITE, appear(t, t4 + 0.2), sw=4)
    x, y, w, h = BAR
    u = (51 / 60 if t > t1 else 0.75) if t < t2 else ((89 / 120 + 0.5) if False else 0)
    su = 0.0
    if t > t1: su = 51 / 120
    if t > t2: su = (60 + 29) / 120
    if t > t3: su = (60 + 57) / 120
    if t > t4: su = 119.5 / 120
    marks = [(51 / 120, '', LIME)] + ([(89 / 120, '', ORG)] if t > t2 else []) + ([(117 / 120, '', ORG)] if t > t3 else [])
    K.zoombar(im, x, y - 30, w, h, su, 1.0, n=24, lab=lambda i: ('23:58' if i == 0 else ('23:59' if i == 12 else '')), every=1, title='最後の2分（5秒ずつ）', col=(110, 170, 110), marks=marks)
    return finish(im, gt, cap(nm) if nm and has(nm) else None)
def s_you(t, Tt, gt, pre):
    t1 = at('you', '八十年', pre); t2 = at('you', 'およそ', pre); t3 = at('you', 'ほんの', pre)
    im = base('crowd1.jpg', t, Tt, 0.3, blur=4, z0=1.2, z1=1.3)
    alpha_text(im, (W / 2, 160), 'あなたの一生', Fo(110), WHITE, appear(t, 0.1), sw=5)
    if t > t1: alpha_text(im, (W / 2, 330), '80年生きても', Fo(80), PALE, appear(t, t1), sw=4)
    if t > t2:
        alpha_text(im, (W / 2, 560), '約0.5秒', Fo(260), RED2, appear(t, t2), sw=8)
    if t > t3: alpha_text(im, (W / 2, 790), 'ほんの 一瞬', Fo(90), WHITE, appear(t, t3), sw=5)
    x, y, w, h = BAR; K.zoombar(im, x, y - 30, w, h, 1 - 0.55 / 10 * appear(t, t2, 0.6) if t > t2 else 1.0, 1.0, n=10, lab=lambda i: f'のこり{10 - i}秒', every=1, title='最後の10秒', col=(200, 90, 90),
                                  marks=[(1 - 0.55 / 10, '', RED2)] if t > t2 else [])
    return finish(im, gt, cap('crowd1.jpg'))
def s_law(t, Tt, gt, pre):
    t1 = at('law', '人類の歴史', pre); t2 = at('law', '文字', pre)
    im = dark((12, 18, 32))
    alpha_text(im, (W / 2, 110), 'まとめ：地球の歴史を 1年にすると', Fo(76), WHITE, appear(t, 0.05), sw=4)
    x, y, w, h = 120, 330, 1680, 90
    K.yearbar(im, x, y, w, h, 1.0, appear(t, 0.1), life=[(0, u_of(11, 19), (120, 200, 140), '小さな生き物だけ（約88%）'), (u_of(11, 19), 1.0, (255, 170, 90), '')])
    alpha_text(im, (x + w * 0.44, 560), '約9割は 目に見えない生き物だけの時代', Fo(60), LIME, appear(t, 0.6), sw=3)
    if t > t1:
        fact(im, '人類（ホモ・サピエンス）の歴史：最後の 34分', appear(t, t1), 0, 760, 60, WHITE, RED2, center=True)
    if t > t2:
        fact(im, '文字で書かれた歴史：最後の 約35秒', appear(t, t2), 0, 920, 60, WHITE, ORG, center=True)
    d = ImageDraw.Draw(im, 'RGBA'); d.line((x + w - 2, y - 40, x + w - 2, y + h + 40), fill=(255, 60, 55, 255), width=6)
    alpha_text(im, (x + w - 10, y - 60), '人類はここ →', Fo(40), RED2, appear(t, t1), anchor='rm', sw=2)
    return finish(im, gt)
def s_outro(t, Tt, gt, pre):
    im = base('earth1.jpg', t, Tt, 0.35, blur=3, z0=1.3, z1=1.4)
    alpha_text(im, (W / 2, 130), '地球46億年を 1年にすると', Fo(80), WHITE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 280), '人類が現れるのは 大みそかの 夜11時26分', Fo(76), RED2, appear(t, at('outro', '人類が', pre)), sw=5)
    alpha_text(im, (W / 2, 420), 'あなたの一生は 約0.5秒', Fo(76), ORG, appear(t, at('outro', 'あなたの', pre)), sw=4)
    alpha_text(im, (W / 2, 640), 'いちばん驚いた日付は？', Fo(120), WHITE, appear(t, at('outro', 'このカレンダー', pre)), sw=6)
    alpha_text(im, (W / 2, 820), 'コメントで 教えてね', Fo(64), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, gt, cap('earth1.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('earth1.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.6), ('rule', s_rule, 0.3, 0.6), ('q1', s_q1, 0.3, 2.0), ('jan', s_jan, 0.3, 0.8), ('life', s_life, 0.3, 0.8), ('oxy', s_oxy, 0.3, 0.8),
         ('empty', s_empty, 0.3, 1.0), ('rh', s_rh, 0.3, 1.0), ('nov', s_nov, 0.3, 0.8), ('dec', s_dec, 0.3, 1.0), ('japan', s_japan, 0.3, 0.8), ('d31', s_d31, 0.3, 0.8),
         ('answer', s_answer, 0.3, 1.2), ('sec', s_sec, 0.3, 1.0), ('you', s_you, 0.3, 1.2), ('law', s_law, 0.3, 1.0), ('outro', s_outro, 0.3, 1.0)]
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
