"""光合成の皮膚：本編の場面（python3 pscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, vignette, alpha_text, glow
import sdraw as S
import pdraw as P
from pdraw import GREEN, SKIN
import pcont as C
G = '/home/claude/pho'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NEED = 2000.0; DAY = 12.7 * 1e6 / 4184; BODY = 0.9
KC = lambda eff, area=BODY, mj=12.7: mj * 1e6 / 4184 * eff * area
def ap(t, t0, d=0.5): return ease((t - t0) / d)
class Sc:
    def __init__(s, keys, pre, gap, post):
        s.keys = keys; s.cue = {}; t = pre
        for k in keys: s.cue[k] = t; t += D[k] + gap
        s.T = t - gap + post
    def at(s, key, sub=None):
        if sub is None: return s.cue[key]
        x = C.NAR[key]; return s.cue[key] + D[key] * x.index(sub) / len(x)
def base(name, t, Tt, bright=0.75, blue=0.12, **kw): return kb(name, W, H, t / max(Tt, 1), bright=bright, blue=blue, **kw).copy()
def cap(im, s): ImageDraw.Draw(im).text((W - 24, 40), s, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
def finish(im, caption=None, src=None, vig=0.55):
    vignette(im, vig); d = ImageDraw.Draw(im, 'RGBA')
    if caption: cap(im, caption)
    if src: d.text((24, 1040), src, font=Fb(22), fill=(190, 195, 205), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    R.note(d, W, H); return im
def dark(col=(14, 22, 30)): return R.darkbg(W, H, col).copy()
CAP = {'sun.jpg': '写真：太陽（NASA/SDO）', 'leaf2.jpg': '写真：サクラの葉 Fermion（CC0）', 'leaf3.jpg': '写真：葉 Md.Farhan Nabil（CC BY-SA 4.0）',
       'leaf1.jpg': '写真：ゴムの木の葉 Julian Herzog（CC BY 4.0）', 'canopy.jpg': '写真：森の木々 Thevellichord（CC BY-SA 4.0）', 'forest.jpg': '写真：森 Z3lvs（CC0）',
       'panel.jpg': '写真：国際宇宙ステーションの太陽電池パネル（NASA）', 'veggie.jpg': '写真：宇宙ステーションで育つ野菜（NASA）',
       'tennis1.jpg': '写真：テニスコート（ドイツ・ケルン）dronepicr（CC BY 2.0）', 'slug1.jpg': '写真：エリシア・クロロティカ Karen N. Pelletreau ほか（CC BY 4.0）'}
# ---------- 場面 ----------
def s_hook(t, sc):
    T = sc.T
    if t < 0.3:   # 結果のチラ見せ：テニスコートほどの皮膚
        im = base('tennis1.jpg', 3, 4, 0.7, z0=1.25, z1=1.25, cx0=0.55, cy0=0.62)
        ctext(ImageDraw.Draw(im), (W / 2, 540), '約210m²', Mi(200), GOLD, sw=8); return finish(im)
    tb = sc.at('hook', 'ごはん'); tn = sc.at('hook', '日なた'); tc = sc.at('hook', 'その答え')
    if t < tn:
        im = base('leaf2.jpg', t, tn, 0.85, z0=1.0, z1=1.15)
        g = ap(t, 0.6, 2.5); P.body(im, 1450, 600, 760, green=g, glow_a=0.5 * g)
        alpha_text(im, (110, 300), 'もし 人間の皮膚で', Mi(78), PALE, ap(t, 0.3, 0.3), anchor='lm')
        alpha_text(im, (110, 450), '光合成ができたら', Mi(110), GOLD, ap(t, sc.at('hook', '光合成'), 0.3), anchor='lm')
        alpha_text(im, (110, 650), 'ごはんは いらない？', Mi(96), PALE, ap(t, tb), anchor='lm')
        return finish(im, CAP['leaf2.jpg'])
    im = Image.new('RGB', (W, H)); hr = 9 + 4 * fade((t - tn) / max(T - tn, 1)); P.sky(im, hr)
    x, y = P.sunpos(W / 2, 900, 820, hr); P.sundisk(im, x, y, 60)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 880, W, H), fill=(60, 120, 60, 255))
    P.body(im, W / 2, 850, 520, green=1.0, lying=True, glow_a=0.6)
    alpha_text(im, (W / 2, 160), '日なたで寝ころがるだけで おなかいっぱい？', Mi(66), PALE, ap(t, tn))
    alpha_text(im, (W / 2, 330), '実データで 計算！', Mi(110), GOLD, ap(t, tc), sw=4)
    return finish(im, src='絵：イメージ')
def s_title(t, sc):
    im = base('leaf2.jpg', t, sc.T, 0.45, z0=1.1, z1=1.2, blur=2)
    alpha_text(im, (W / 2, 170), '実データでシミュレーション', Mi(56), GOLD, ap(t, 0.0), sw=0)
    alpha_text(im, (W / 2, 400), '光合成できる皮膚なら', Mi(110), PALE, ap(t, 0.2, 0.7))
    alpha_text(im, (W / 2, 580), '何も食べなくていい？', Mi(140), GOLD, ap(t, 0.6, 0.7))
    alpha_text(im, (W / 2, 760), 'CAN PHOTOSYNTHETIC SKIN FEED YOU?', BE(76), PALE, ap(t, 1.0, 0.8), sw=0)
    return finish(im, CAP['leaf2.jpg'])
def pop(t, t0=0.0, d=0.3): u = fade((t - t0) / d); return 1.25 - 0.25 * (1 - (1 - u) ** 3)
def insert(name, big, col, small='', sub='', bg='sun.jpg', size=200):
    def fn(t, sc):
        im = base(bg, t, sc.T, 0.45, z0=1.2, z1=1.3, blur=4)
        glow(im, W / 2, H / 2, 600, col, int(120 * (1 - fade(t / 0.7)) + 40)); d = ImageDraw.Draw(im, 'RGBA'); s = pop(t)
        if small: ctext(d, (W / 2, 330), small, Mi(int(90 * min(s, 1.15))), PALE, sw=6)
        ctext(d, (W / 2, 560), big, Mi(int(size * s)), col, sw=10)
        if sub and t > 0.3: ctext(d, (W / 2, 800), sub, Fo(52), PALE, sw=4)
        return finish(im)
    return fn
s_jingle = insert('jingle', '実データで 検証！', GOLD, size=170)
s_rh1 = insert('rh1', 'ここからが本番', ICE, small='でも…', sub='条件を変えて くらべてみる', bg='leaf3.jpg')
s_rh2 = insert('rh2', '決勝戦', RED, small='そして…', sub='いちばんきびしい「冬」', bg='forest.jpg')
s_wow3 = insert('wow3', 'テニスコート', GOLD, small='えっ!?', sub='ほぼ1面ぶん', bg='tennis1.jpg')
def s_need(t, sc):
    tw = sc.at('need', 'ワット'); tb = sc.at('need', '電球')
    im = dark((18, 22, 34))
    alpha_text(im, (W / 2, 110), '人間に必要なエネルギー', Mi(70), PALE, ap(t, 0.1))
    P.body(im, 430, 600, 640, green=0.0, a=ap(t, 0.3))
    alpha_text(im, (1200, 360), '大人 1日に', Mi(60), PALE, ap(t, sc.at('need', '大人')))
    alpha_text(im, (1200, 500), '約2,000kcal', Mi(140), GOLD, ap(t, sc.at('need', '二千')), sw=4)
    if t > tw:
        alpha_text(im, (1200, 680), '＝ 約100W', Mi(110), ICE, ap(t, tw), sw=4)
    if t > tb:
        a = ap(t, tb); P.bulb(im, 1200, 860, 60, on=0.6 + 0.4 * abs(math.sin(t * 1.5)), a=a)
        alpha_text(im, (1440, 880), '24時間 つけっぱなし', Mi(46), PALE, ap(t, sc.at('need', '一日中')), anchor='lm')
        h = int(24 * fade((t - sc.at('need', '一日中')) / 2.5)); alpha_text(im, (960, 880), f'{h:02d}:00', BE(80), GOLD, ap(t, sc.at('need', '一日中')), anchor='rm', sw=0)
    return finish(im, src='目安：日本人の食事摂取基準（厚生労働省）の推定エネルギー必要量をもとにした大人の目安。2,000kcal÷24時間＝約97W')
def s_sun(t, sc):
    tt = sc.at('sun', '東京で')
    if t < tt:
        im = base('sun.jpg', t, tt, 0.95, blue=0.0, z0=1.0, z1=1.15)
        alpha_text(im, (110, 220), '晴れた日のお昼', Mi(72), PALE, ap(t, sc.at('sun', '晴れた')), anchor='lm')
        alpha_text(im, (110, 380), '1m²に 約1,000W', Mi(120), GOLD, ap(t, sc.at('sun', 'およそ千')), anchor='lm', sw=4)
        # 1m²の板と光の線
        a = ap(t, sc.at('sun', '一平方')); d = ImageDraw.Draw(im, 'RGBA')
        if a > 0:
            pts = [(300, 880), (700, 880), (820, 960), (180, 960)]; d.polygon(pts, fill=(255, 210, 80, int(90 * a)), outline=GOLD + (int(255 * a),))
            for k in range(7):
                x = 220 + k * 85; ph = (t * 300 + k * 60) % 420
                d.line((x + 160 - ph * 0.38, 480 + ph, x + 160 - (ph + 60) * 0.38, 540 + ph), fill=(255, 235, 160, int(200 * a)), width=5)
            alpha_text(im, (500, 1000), '1m²（1m×1m）', Fb(36), PALE, a)
        return finish(im, CAP['sun.jpg'], src='晴れた日の正午ごろの日射 約1,000W/m²（目安）')
    im = dark((22, 24, 30)); u = t - tt
    alpha_text(im, (W / 2, 100), '東京の1年の平均（1m²・1日あたり）', Mi(62), PALE, ap(t, tt))
    # 12か月の棒グラフ（気象庁 平年値 MJ/m²）
    mon = [9.4, 11.5, 13.3, 16.1, 17.3, 14.8, 15.6, 15.8, 11.9, 9.8, 8.6, 8.1]
    d = ImageDraw.Draw(im, 'RGBA'); x0, yb, bw = 200, 860, 72
    for i, v in enumerate(mon):
        k = ap(u, 0.3 + i * 0.12, 0.4); h = v * 26 * k; x = x0 + i * 100
        d.rounded_rectangle((x, yb - h, x + bw, yb), 8, fill=(255, 200, 90, int(230 * k)))
        alpha_text(im, (x + bw / 2, yb + 34), f'{i + 1}月', Fb(30), GREY, k, sw=0)
    ya = yb - 12.7 * 26; a = ap(u, 2.2)
    d.line((x0 - 20, ya, x0 + 1200, ya), fill=ICE + (int(255 * a),), width=5)
    alpha_text(im, (x0 + 1230, ya), '平均 12.7MJ', Fb(38), ICE, a, anchor='lm')
    alpha_text(im, (1560, 280), '約3,000kcal', Mi(96), GOLD, ap(t, sc.at('sun', '三千')), sw=4)
    alpha_text(im, (1560, 380), 'ぶんの光', Mi(56), PALE, ap(t, sc.at('sun', '三千')) * ap(t, sc.at('sun', '三千') + 0.3))
    return finish(im, src='全天日射量の平年値（1991〜2020年、東京）：気象庁。年平均 12.7MJ/m²・日＝約3,035kcal')
def s_rule(t, sc):
    th = sc.at('rule', 'そのうち'); tl = sc.at('rule', 'この皮膚'); tq = sc.at('rule', '一日中')
    if t < tl:
        im = dark((16, 24, 30))
        alpha_text(im, (W / 2, 100), 'ルール', Mi(64), GOLD, ap(t, 0.1))
        P.body(im, 560, 610, 760, green=0.0)
        if t > th:   # 上半分（日が当たる側）を光らせる
            a = ap(t, th, 0.8); L = im.copy(); P.body(L, 560, 610, 760, green=1.0, glow_a=0.6)
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((560 - 400, 0, 560, H), fill=int(255 * a)); im.paste(L, (0, 0), m)
            alpha_text(im, (560, 975), '日が当たるのは 体の半分（仮定）', Fb(38), GOLD, a)
        alpha_text(im, (1300, 360), '大人の皮膚', Mi(64), PALE, ap(t, sc.at('rule', '大人')))
        alpha_text(im, (1300, 490), '約1.8m²', Mi(130), PALE, ap(t, sc.at('rule', '一・八')), sw=4)
        alpha_text(im, (1300, 680), '日が当たるのは', Mi(56), PALE, ap(t, th))
        alpha_text(im, (1300, 810), '0.9m²', Mi(150), GOLD, ap(t, sc.at('rule', '〇・九')), sw=4)
        return finish(im, src='体の表面積：大人 約1.6〜1.9m²（身長・体重による目安）')
    im = base('leaf3.jpg', t - tl, sc.T - tl, 0.6, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 240), 'この皮膚が 葉っぱと同じように', Mi(76), PALE, ap(t, tl))
    alpha_text(im, (W / 2, 390), '光合成をする', Mi(120), GOLD, ap(t, sc.at('rule', '光合成')), sw=4)
    alpha_text(im, (W / 2, 700), '1日 日なたで寝ころがって', Mi(66), PALE, ap(t, tq))
    alpha_text(im, (W / 2, 840), '何kcal とれる？', Mi(110), GOLD, ap(t, sc.at('rule', '何キロ')), sw=4)
    return finish(im, CAP['leaf3.jpg'])
def hour_r1(t, sc):
    t0 = sc.at('r1a', 'スタート') + 0.6; t1 = sc.at('r1b', 'お昼') + 0.2; t2 = sc.at('r1c', '二千七百') - 0.3
    if t < t0: return 6.0
    if t < t1: return 6 + 6 * ease((t - t0) / (t1 - t0)) * 0.98 + 0.12 * ((t - t0) / (t1 - t0))
    return 12 + 6 * min(1, (t - t1) / (t2 - t1))
def daysim(im, hr, show_store=False, store_a=1.0):
    P.sky(im, hr); x, y = P.sunpos(W / 2, 760, 860, hr)
    if 6 <= hr <= 18: P.sundisk(im, x, y, 55)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 740, W, H), fill=(50, 110, 55, 255)); d.rectangle((0, 740, W, 760), fill=(70, 140, 70, 255))
    # 光の線（日射が強いほど多く）
    e = P.irr(hr)
    for k in range(int(10 * e) + 1):
        bx = W / 2 - 250 + k * 50; ph = (hr * 900 + k * 37) % 200
        if 6 < hr < 18: d.line((bx + (x - bx) * (1 - ph / 260) * 0.3, 560 + ph * 0.6, bx, 700), fill=(255, 240, 170, int(120 * e)), width=3)
    P.body(im, W / 2, 712, 300, green=1.0, lying=True, glow_a=0.3 + 0.5 * e)
    gathered = DAY * BODY * P.cum(hr)
    P.meter(im, 120, 880, 760, 56, gathered, 3000, (255, 200, 90), '体に当たった光', mark=NEED, mark_label='必要 2,000')
    if show_store: P.meter(im, 1040, 880, 760, 56, gathered * 0.01, 3000, GREEN, 'たまったエネルギー（1%）', mark=NEED, a=store_a)
    hh = int(hr); mm = int((hr - hh) * 60) // 10 * 10
    ImageDraw.Draw(im).text((W - 60, 70), f'{hh:02d}:{mm:02d}', font=BE(110), fill=(255, 255, 255), anchor='rm', stroke_width=4, stroke_fill=(0, 0, 0))
def s_r1(t, sc):
    im = Image.new('RGB', (W, H)); hr = hour_r1(t, sc); daysim(im, hr)
    alpha_text(im, (80, 80), '1回戦　葉っぱと同じ皮膚で 1日 日なたぼっこ', Mi(54), PALE, ap(t, 0.1), anchor='lm')
    if t > sc.at('r1c', '必要な'):
        a = ap(t, sc.at('r1c', '必要な')); alpha_text(im, (W / 2, 330), '必要な2,000を こえた！', Mi(100), GOLD, a, sw=5)
    elif t > sc.at('r1b', 'お昼'):
        alpha_text(im, (W / 2, 330), 'お昼で 1,000kcal 突破！', Mi(90), PALE, ap(t, sc.at('r1b', 'お昼')), sw=5)
    return finish(im, src='東京の年平均の日射（12.7MJ/m²・日）を、晴れの日の形（朝6時〜夕方6時）にふり分けた目安')
def s_res1(t, sc):
    tp = sc.at('res1', '必要な'); tr = sc.at('res1', 'ごはん')
    im = Image.new('RGB', (W, H)); daysim(im, 18.0, show_store=True, store_a=1.0)
    ImageDraw.Draw(im, 'RGBA').rectangle((0, 0, W, 800), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 120), '体にたまったエネルギーは…', Mi(66), PALE, ap(t, 0.1))
    alpha_text(im, (W / 2, 300), 'たった27kcal', Mi(170), GREEN, ap(t, sc.at('res1', 'たった'), 0.3), sw=6)
    alpha_text(im, (560, 560), '必要な量の 1.4%', Mi(80), GOLD, ap(t, tp), sw=4)
    if t > tr:
        a = ap(t, tr); P.bowl(im, 1400, 640, 100, fill=1.0 - 8 / 9 * ap(t, tr + 0.8, 1.5), a=a)
        alpha_text(im, (1400, 500), 'ごはん茶わん1杯の 約1/9', Mi(50), PALE, a)
    return finish(im, src='0.9m² × 12.7MJ × 1%＝約0.114MJ＝約27kcal。ごはん茶わん1杯（150g）約234kcal（日本食品標準成分表 八訂）')
def s_reveal(t, sc):
    t1 = sc.at('reveal', 'まず'); tg = sc.at('reveal', '緑色の'); th = sc.at('reveal', 'そして'); tl = sc.at('reveal', 'どんなに')
    if t < t1:
        im = base('leaf1.jpg', t, t1, 0.75, z0=1.0, z1=1.15, cy0=0.4, cy1=0.45)
        alpha_text(im, (W / 2, 330), '植物が使える光は', Mi(84), PALE, ap(t, sc.at('reveal', 'じつは')))
        alpha_text(im, (W / 2, 520), 'たったの 約1%', Mi(150), GOLD, ap(t, sc.at('reveal', 'およそ一')), sw=5)
        return finish(im, CAP['leaf1.jpg'], src='ふつうの作物の効率 約1〜2%、植物全体では 0.2〜2%（Wikipedia「Photosynthetic efficiency」）')
    im = dark((14, 18, 26)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), '100の光が とどいたら…', Mi(62), PALE, ap(t, t1))
    # 段々の棒：100 → 約45（使える色）→ 約1（ふつうの植物）
    bars = [('とどいた光', 100, (255, 200, 90), t1), ('使える色の光', 45, (120, 200, 255), sc.at('reveal', '光合成に使える')), ('葉っぱにたまる', 1, GREEN, th)]
    for i, (lab, v, col, t0) in enumerate(bars):
        a = ap(t, t0, 0.8); x = 300 + i * 480; h = 6.0 * v * a; yb = 820
        if a <= 0: continue
        d.rounded_rectangle((x, yb - max(h, 6), x + 260, yb), 10, fill=col + (230,))
        alpha_text(im, (x + 130, yb + 50), lab, Fb(40), PALE, a, sw=0)
        alpha_text(im, (x + 130, yb - max(h, 6) - 50), f'{v}' if i == 0 else f'約{v}', Mi(84), col, a, sw=0)
    if t > tg and t < th:   # 緑ははね返す
        a = ap(t, tg); alpha_text(im, (1260, 300), '緑の光は はね返す', Mi(56), GREEN, a, sw=3)
        alpha_text(im, (1260, 380), '→ だから葉っぱは緑に見える', Fb(40), PALE, ap(t, sc.at('reveal', 'だから')), sw=2)
    if t > th:
        alpha_text(im, (1260, 300), '残りは ほとんど熱になる', Mi(56), RED, ap(t, sc.at('reveal', 'ほとんど')), sw=3)
    if t > tl:
        a = ap(t, tl); d.rounded_rectangle((1280, 400, 1840, 560), 24, fill=(8, 12, 22, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (1560, 445), '理論の限界でも', Fb(38), PALE, a, sw=0); alpha_text(im, (1560, 515), '約4.6%', Mi(70), GOLD, ap(t, sc.at('reveal', '四・六')), sw=0)
    return finish(im, src='光合成に使える光（400〜700nm）は約45〜50%。理論の限界 4.6%（C3植物）：Zhu, Long, Ort（2008）')
def area_view(im, t, sides, ppm, ox=160, oy=960, gridm=1.0, a_grid=0.5):
    P.grid(im, ox, 140, W - 60, oy, ppm * gridm, a_grid)
def s_area1(t, sc):
    t66 = sc.at('area1', '効率'); tc = sc.at('area1', '学校')
    im = dark((14, 22, 28)); ppm = 88; ox, oy = 180, 1000
    P.grid(im, ox, 200, W - 60, oy, ppm, 0.6)
    s09 = math.sqrt(0.9) * ppm
    P.square(im, ox, oy, s09, (255, 200, 90), 1.0, '体 0.9m²', f=Fb(32))
    if t > t66:
        u = ap(t, t66, 2.5); side = (math.sqrt(0.9) + (math.sqrt(66) - math.sqrt(0.9)) * u) * ppm
        P.square(im, ox, oy, side, GREEN, 1.0, f'{0.9 + (66 - 0.9) * u:.0f}m²', f=Fb(44))
    if t > tc:
        a = ap(t, tc); d = ImageDraw.Draw(im, 'RGBA'); x1 = ox + 9 * ppm
        d.rectangle((ox, oy - 7 * ppm, x1, oy), outline=ICE + (int(255 * a),), width=4)
        alpha_text(im, (x1 + 40, oy - 3.5 * ppm), '教室（7m×9m＝63m²）', Mi(52), ICE, a, anchor='lm', sw=3)
    alpha_text(im, (W / 2, 90), '食べずに生きるには どれだけの皮膚？', Mi(62), PALE, ap(t, 0.1))
    if t > t66: alpha_text(im, (1450, 330), '約66m²', Mi(150), GOLD, ap(t, sc.at('area1', '六十六')), sw=5)
    return finish(im, src='8.37MJ（2,000kcal）÷（12.7MJ × 1%）＝約66m²。教室の広さは 7m×9m とした目安。マス目は1m')
def s_table(t, sc):
    t46 = sc.at('table', 'もし、理論'); tp = sc.at('table', 'そして'); tl = sc.at('table', 'それでも')
    if tp < t < sc.at('table', '必要なのは'):
        im = base('panel.jpg', t - tp, 6, 0.8, blue=0.0, z0=1.0, z1=1.12)
        alpha_text(im, (W / 2, 160), 'もし 皮膚がソーラーパネルなら', Mi(76), PALE, ap(t, tp))
        alpha_text(im, (W / 2, 330), '効率 約20%', Mi(120), GOLD, ap(t, sc.at('table', '効率')), sw=5)
        return finish(im, CAP['panel.jpg'], src='市販の太陽電池パネルの効率 約20%（目安）')
    im = dark((14, 22, 28)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 80), '条件を変えると、必要な皮膚は？', Mi(62), PALE, ap(t, 0.1))
    rows = [('ふつうの植物', '1%', 66, '教室1つぶん', 0.2), ('理論の限界', '4.6%', 14.3, 'たたみ 約9枚', t46), ('ソーラーパネル', '20%', 3.3, 'たたみ 約2枚', sc.at('table', '必要なのは'))]
    for i, (nm, ef, ar, cmp_, t0) in enumerate(rows):
        a = ap(t, t0); y = 260 + i * 230
        if a <= 0: continue
        d.rounded_rectangle((80, y - 90, 1100, y + 90), 22, fill=(8, 12, 22, int(210 * a)), outline=(GOLD if i == 2 and t > tl else (90, 100, 120)) + (int(255 * a),), width=4)
        alpha_text(im, (120, y - 30), nm, Fb(40), GREY, a, anchor='lm', sw=0); alpha_text(im, (120, y + 35), f'効率 {ef}', Mi(56), PALE, a, anchor='lm', sw=0)
        alpha_text(im, (560, y), f'{ar:g}m²', Mi(84), GOLD, a, anchor='lm', sw=0); alpha_text(im, (850, y + 45), cmp_, Fb(32), ICE, a, anchor='lm', sw=0)
        ppm = 26; side = math.sqrt(ar) * ppm * a; P.square(im, 1250, y + 95, side, GREEN, a, None, fill_a=90, lw=3)
        P.square(im, 1250, y + 95, math.sqrt(0.9) * ppm, (255, 200, 90), a, None, fill_a=160, lw=2)
    if t > tl:
        a = ap(t, tl); d.rounded_rectangle((1180, 900, 1860, 1010), 20, fill=(8, 12, 22, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (1520, 955), '日が当たる皮膚（0.9m²）の 3倍以上', Fb(36), GOLD, a, sw=0)
    alpha_text(im, (1690, 230), '緑：必要な広さ／黄：体（0.9m²）', Fb(28), PALE, ap(t, 0.5), sw=0)
    return finish(im, src='必要な広さ＝8.37MJ÷（12.7MJ×効率）。たたみ1枚 約1.62m²。理論の限界 4.6%：Zhu ほか（2008）')
def s_r3(t, sc):
    tb = sc.cue['r3b']; tc = sc.cue['r3c']; td = sc.cue['r3d']; t5 = sc.at('r3a', 'そして'); tq = sc.at('r3a', 'この条件')
    if t < t5:
        im = base('forest.jpg', t, t5, 0.5, blue=0.35, z0=1.0, z1=1.15, cy0=0.3, cy1=0.35); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 120), '決勝戦　いちばんきびしい「冬」', Mi(70), ICE, ap(t, 0.1))
        for i, (lab, v, col) in enumerate((('1年の平均', 12.7, (255, 200, 90)), ('12月', 8.1, ICE))):
            a = ap(t, sc.at('r3a', '十二月') + i * 0.6, 0.8); y = 420 + i * 200; w = v * 70 * a
            d.rounded_rectangle((520, y - 50, 520 + w, y + 50), 14, fill=col + (int(230 * a),))
            alpha_text(im, (480, y), lab, Mi(56), PALE, a, anchor='rm'); alpha_text(im, (540 + w, y), f'{v}MJ', BE(80), col, a, anchor='lm', sw=0)
        alpha_text(im, (W / 2, 880), '日の光は 約2/3', Mi(84), GOLD, ap(t, sc.at('r3a', '三分の二')), sw=4)
        return finish(im, CAP['forest.jpg'], src='東京の全天日射量の平年値：年 12.7MJ/m²・日、12月 8.1MJ/m²・日（気象庁）')
    if t < tb - 0.3:
        im = base('veggie.jpg', t - t5, tb - t5, 0.6, z0=1.0, z1=1.12, cy0=0.45, cy1=0.5)
        alpha_text(im, (W / 2, 260), '作物が 実や体に たくわえるのは', Mi(66), PALE, ap(t, t5))
        alpha_text(im, (W / 2, 450), '約0.5%', Mi(170), GOLD, ap(t, sc.at('r3a', '〇・五')), sw=6)
        alpha_text(im, (W / 2, 760), 'この条件で 食べずに生きるには？', Mi(70), PALE, ap(t, tq))
        return finish(im, CAP['veggie.jpg'], src='作物が実にたくわえる光：約0.25〜0.5%（Wikipedia「Photosynthetic efficiency」）')
    im = dark((14, 22, 28)); ppm = 36; ox, oy = 420, 1010
    P.grid(im, ox, 150, W - 60, oy, ppm * 2, 0.45)
    court = P.tennis(im, ox + 23.77 * ppm / 2, oy - 10.97 * ppm / 2 - 0, ppm, a=0.0)
    # 面積の増え方：r3b で 50、r3c で 100、r3d で 200、そのあと 207
    key = [(tb - 0.3, 0.9), (tb + 0.4, 50), (tc + 0.4, 100), (td + 0.4, 200), (sc.T - 0.3, 207)]
    ar = 0.9
    for (ta, va), (tb_, vb) in zip(key, key[1:]):
        if ta <= t <= tb_: ar = va + (vb - va) * ease((t - ta) / (tb_ - ta))
        elif t > tb_: ar = vb
    side = math.sqrt(ar) * ppm
    a_ct = ap(t, td + 0.2, 1.0); tennis_y = oy - 10.97 * ppm
    if a_ct > 0: P.tennis(im, ox + 23.77 * ppm / 2, oy - 10.97 * ppm / 2, ppm, a=a_ct)
    P.square(im, ox, oy, side, GREEN, 1.0, None, fill_a=100)
    P.square(im, ox, oy, math.sqrt(0.9) * ppm, (255, 200, 90), 1.0, None, fill_a=200, lw=2)
    alpha_text(im, (W - 100, 260), f'{ar:,.0f}m²', Mi(170), GOLD, 1.0, anchor='rm', sw=4)
    alpha_text(im, (W - 100, 400), '必要な皮膚', Mi(54), PALE, 1.0, anchor='rm')
    if t > tc: alpha_text(im, (W - 100, 500), 'まだ 半分！' if t < td else '200m²をこえた！', Mi(60), ICE, 1.0, anchor='rm')
    if a_ct > 0: alpha_text(im, (ox + 23.77 * ppm + 30, tennis_y + 30), 'テニスコート（約261m²）', Fb(36), PALE, a_ct, anchor='lm', sw=2)
    return finish(im, src='冬（12月 8.1MJ/m²・日）× 0.5% で計算。マス目は2m。テニスコートはダブルス 23.77m×10.97m')
def s_res3(t, sc):
    tn = sc.at('res3', 'つまり')
    if t < tn:
        im = base('tennis1.jpg', t, tn, 0.75, blue=0.05, z0=1.6, z1=1.9, cx0=0.53, cy0=0.63, cx1=0.53, cy1=0.66)
        alpha_text(im, (W / 2, 150), '答えは 約210m²', Mi(110), GOLD, ap(t, 0.1), sw=5)
        alpha_text(im, (W / 2, 830), 'テニスコートの 約8割', Mi(84), PALE, ap(t, sc.at('res3', 'テニス')), sw=4)
        alpha_text(im, (W / 2, 950), '日が当たる皮膚（0.9m²）の 200倍以上', Mi(56), ICE, ap(t, sc.at('res3', '日が当たる')), sw=3)
        return finish(im, CAP['tennis1.jpg'], src='8.37MJ ÷（8.1MJ × 0.5%）＝約207m²。ダブルスのコート 約261m²')
    im = base('leaf2.jpg', t - tn, sc.T - tn, 0.45, z0=1.15, z1=1.25, blur=3)
    alpha_text(im, (W / 2, 420), '光合成の皮膚だけでは', Mi(90), PALE, ap(t, tn))
    alpha_text(im, (W / 2, 600), '食べずに生きられない', Mi(130), GOLD, ap(t, sc.at('res3', '食べずに')), sw=5)
    return finish(im, CAP['leaf2.jpg'])
def s_slug(t, sc):
    tb = sc.at('slug', 'でも')
    im = dark((10, 16, 20)); ph = Image.open(f'{G}/ph/slug1.jpg').convert('RGB'); z = 1.0 + 0.08 * t / sc.T
    hh = int(900 * z); ww = int(ph.width * hh / ph.height); ph = ph.resize((ww, hh), Image.LANCZOS)
    cx = 1390; im.paste(ph, (int(cx - ww / 2), int(540 - hh / 2) + 20)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (70, 150), 'じつは 海には…', Mi(60), PALE, ap(t, 0.1), anchor='lm')
    alpha_text(im, (70, 290), '光合成を借りる', Mi(70), PALE, ap(t, sc.at('slug', '食べた')), anchor='lm')
    alpha_text(im, (70, 410), 'ウミウシ', Mi(120), GREEN, ap(t, sc.at('slug', 'ウミウシ')), anchor='lm', sw=4)
    alpha_text(im, (70, 520), '食べた海藻の葉緑体を 体にためる', Fb(36), PALE, ap(t, sc.at('slug', '葉緑体')), anchor='lm')
    if t > tb:
        alpha_text(im, (70, 680), 'でも 暗い所でも', Mi(56), PALE, ap(t, tb), anchor='lm')
        alpha_text(im, (70, 780), 'すぐには弱らない', Mi(70), GOLD, ap(t, sc.at('slug', 'すぐには')), anchor='lm')
        alpha_text(im, (70, 880), '→ 光合成だけで 生きているわけではない', Fb(34), ICE, ap(t, sc.at('slug', '光合成だけ')), anchor='lm')
    return finish(im, CAP['slug1.jpg'], src='参考：Christa ほか（2014）Proc. R. Soc. B「葉緑体をもつウミウシは光で炭素を固定するが、生きるのに光合成は必要ない」')
def s_law(t, sc):
    tp = sc.at('law', 'だから'); ta = sc.at('law', '動き回る')
    if t < tp:
        im = base('sun.jpg', t, tp, 0.6, blue=0.0, z0=1.1, z1=1.2)
        alpha_text(im, (W / 2, 380), 'ひとつの法則', Mi(70), PALE, ap(t, 0.1))
        alpha_text(im, (W / 2, 560), '太陽の光は うすいエネルギー', Mi(110), GOLD, ap(t, sc.at('law', '太陽')), sw=5)
        return finish(im, CAP['sun.jpg'])
    if t < ta:
        im = base('canopy.jpg', t - tp, ta - tp, 0.75, z0=1.0, z1=1.15)
        for i, (s_, k) in enumerate((('平たく', '平たく'), ('広く', '広く'), ('動かずに', '動かず'), ('何か月もかけて', '何か月'))):
            alpha_text(im, (140, 240 + i * 170), s_, Mi(90), GOLD if i == 3 else PALE, ap(t, sc.at('law', k)), anchor='lm', sw=4)
        return finish(im, CAP['canopy.jpg'])
    im = base('forest.jpg', t - ta, sc.T - ta, 0.55, z0=1.0, z1=1.1, cy0=0.4, cy1=0.45)
    alpha_text(im, (W / 2, 260), '動物は 植物を食べて', Mi(80), PALE, ap(t, ta))
    alpha_text(im, (W / 2, 440), '何か月ぶんもの光を', Mi(100), PALE, ap(t, sc.at('law', '何か月ぶん')), sw=4)
    alpha_text(im, (W / 2, 620), 'ひと口で受け取る', Mi(130), GOLD, ap(t, sc.at('law', 'ひと口')), sw=5)
    return finish(im, CAP['forest.jpg'])
def s_outro(t, sc):
    tq = sc.at('outro', 'それでも'); ta = sc.at('outro', 'あなたは')
    if t < tq:
        im = dark((14, 22, 28))
        alpha_text(im, (W / 2, 110), 'まとめ', Mi(70), GOLD, ap(t, 0.1))
        S.card(im, 220, 260, 1480, 160, 1, '1日にとれるのは 約27kcal', ap(t, sc.at('outro', '一日に')), sub='光合成の皮膚（0.9m²・効率1%）')
        S.card(im, 220, 470, 1480, 160, 2, '必要な皮膚 約66m²（教室1つ）', ap(t, sc.at('outro', '食べずに')), sub='1年の平均の日の光')
        S.card(im, 220, 680, 1480, 160, 3, '冬は 約210m²（テニスコート約8割）', ap(t, sc.at('outro', '冬は')), sub='作物と同じ 0.5% なら')
        return finish(im)
    im = Image.new('RGB', (W, H)); P.sky(im, 12.5); x, y = P.sunpos(W / 2, 900, 820, 12.5); P.sundisk(im, x, y, 60)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 880, W, H), fill=(60, 120, 60, 255))
    g = ap(t, tq + 0.5, 2.5); P.body(im, 1500, 560, 640, green=g, glow_a=0.5 * g)
    sh_ = np.clip((1300 - np.arange(W)) / 500, 0, 1) * 150; im.paste((0, 0, 0), (0, 0), Image.fromarray(np.repeat(sh_[None, :], H, 0).astype(np.uint8)))
    d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (100, 150), 'もし 光合成の皮膚が もらえたら', Mi(56), PALE, ap(t, tq), anchor='lm')
    alpha_text(im, (100, 300), '体が緑色になっても', Mi(76), PALE, ap(t, sc.at('outro', '体が')), anchor='lm')
    alpha_text(im, (100, 460), 'ほしい？', Mi(150), GOLD, ap(t, ta), anchor='lm', sw=5)
    for i, s in enumerate(['ほしい', 'いらない']):
        a = ap(t, ta + 0.8 + i * 0.3)
        if a > 0:
            xx = 100 + i * 440; d.rounded_rectangle((xx, 620, xx + 400, 730), 20, fill=(10, 12, 20, int(220 * a)), outline=GOLD + (int(255 * a),), width=4); ctext(d, (xx + 200, 675), s, Mi(56), PALE + (int(255 * a),))
    alpha_text(im, (100, 800), 'コメントで教えてください', Fo(44), PALE, ap(t, sc.at('outro', 'コメント')), anchor='lm')
    return finish(im, src='絵：イメージ')
def s_end(t, sc):
    im = base('leaf2.jpg', t, sc.T, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, t, ap(t, 0.0, 0.6)); R.note(ImageDraw.Draw(im, 'RGBA'), W, H); return im
ORDER = [('hook', s_hook, ['hook'], 0.35, 0, 0.5), ('title', s_title, ['title'], 0.2, 0, 0.6), ('jingle', s_jingle, ['jingle'], 0.1, 0, 0.4),
         ('need', s_need, ['need'], 0.3, 0, 0.6), ('sun', s_sun, ['sun'], 0.3, 0, 0.6), ('rule', s_rule, ['rule'], 0.3, 0, 0.6),
         ('r1', s_r1, ['r1a', 'r1b', 'r1c'], 0.3, 0.4, 0.5), ('res1', s_res1, ['res1'], 0.3, 0, 0.8), ('reveal', s_reveal, ['reveal'], 0.3, 0, 0.6),
         ('area1', s_area1, ['area1'], 0.3, 0, 0.8), ('rh1', s_rh1, ['rh1'], 0.1, 0, 0.4), ('table', s_table, ['table'], 0.3, 0, 0.8),
         ('rh2', s_rh2, ['rh2'], 0.1, 0, 0.4), ('r3', s_r3, ['r3a', 'r3b', 'r3c', 'r3d'], 0.3, 0.6, 0.6), ('wow3', s_wow3, ['wow3'], 0.1, 0, 0.4),
         ('res3', s_res3, ['res3'], 0.3, 0, 0.6), ('slug', s_slug, ['slug'], 0.3, 0, 0.6), ('law', s_law, ['law'], 0.3, 0, 0.6), ('outro', s_outro, ['outro'], 0.3, 0, 1.2)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for name, fn, keys, pre, gap, post in ORDER:
        sc = Sc(keys, pre, gap, post); out.append((name, fn, sc, off)); off += sc.T
    sc = Sc(['end'], 0.6, 0, 0); sc.T = ENDT; out.append(('end', s_end, sc, off)); off += ENDT
    return out, off
if __name__ == '__main__':
    PL, total = plan()
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        only = sys.argv[3] if len(sys.argv) > 3 else None
        for name, fn, sc, off in PL:
            if only and name != only: continue
            for j, u in enumerate((0.2, 0.45, 0.7, 0.95)):
                fn(sc.T * u, sc).convert('RGB').resize((960, 540)).save(f'{G}/still/{name}_{j}.jpg', quality=85)
        print('stills', total); sys.exit()
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    json.dump({'scenes': [(name, off, sc.T, sc.cue) for name, fn, sc, off in PL], 'total': total}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(total * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
    for i in rng_:
        gt = i / 30
        while idx + 1 < len(PL) and gt >= PL[idx + 1][3]: idx += 1
        name, fn, sc, off = PL[idx]
        p.stdin.write(fn(gt - off, sc).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', total)
