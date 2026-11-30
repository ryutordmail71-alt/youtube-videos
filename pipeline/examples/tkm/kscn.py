"""クマムシ vs 人間 5つの限界テスト：本編の場面（python3 kscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/tkm/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text, darkbg, glow
import ddraw as S
import pcont as C
G = '/home/claude/tkm'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数値は研究・資料による目安）'
KUMA = (110, 230, 220); HUM = (255, 170, 90); WHITE = (255, 255, 255)
CAP = json.load(open(f'{G}/cap.json'))
TESTS = ['寒さ', '水圧', '放射線', '宇宙', '暑さ']
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, fogk=0.0, caption=None, src=None, chips=None):
    if fogk: fog(im, gt, fogk, col=(90, 110, 140))
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if chips is not None: score(im, *chips)
    if caption: d.text((W - 24, 40 if chips is None else 150), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def cap(*names): return '／'.join(CAP[n] if i == 0 else CAP[n].replace('写真：', '') for i, n in enumerate(names))
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.1); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=GOLD):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def score(im, res, cur=None, a=1.0):
    """右上の進み具合：5つのテスト。res：結果の並び（'k'=クマムシ, 'h'=人間）、cur：いまのテスト番号（0〜4）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0 = W - 5 * 150 - 30; y = 70
    d.rounded_rectangle((x0 - 20, 18, W - 20, 122), 20, fill=(0, 0, 0, int(150 * a)))
    for i, nm in enumerate(TESTS):
        x = x0 + i * 150 + 65; r = res[i] if i < len(res) else None
        col = KUMA if r == 'k' else (HUM if r == 'h' else (90, 96, 110))
        if cur == i and r is None: col = GOLD
        d.rounded_rectangle((x - 62, 30, x + 62, 110), 14, fill=col + (int((235 if r else 120) * a),), outline=(255, 255, 255, int((255 if cur == i else 90) * a)), width=3 if cur == i else 2)
        tc = (10, 14, 20, int(255 * a)) if r else PALE + (int(255 * a),)
        d.text((x, 56 if r else 70), nm, font=Fb(28), fill=tc, anchor='mm')
        if r: d.text((x, 92), 'クマムシ' if r == 'k' else '人間', font=Fb(22), fill=tc, anchor='mm')
def testhead(im, t, no, name, sub=None):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 260), 0); gd = ImageDraw.Draw(g)
    for i in range(260): gd.line((0, i, W, i), fill=int(190 * (1 - i / 260) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 260), g.point(lambda v: int(v * a)))
    alpha_text(im, (70, 75), f'テスト {no}', Mi(56), GOLD, a, anchor='lm'); alpha_text(im, (70, 170), name, Mi(96), PALE, appear(t, 0.2), anchor='lm')
def winner(im, t, t0, who, x=W * 0.5, y=560):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = 'WIN！ クマムシ' if who == 'k' else 'WIN！ 人間'; col = (10, 90, 95) if who == 'k' else (140, 70, 10)
    d.rounded_rectangle((x - 265 * s, y - 75 * s, x + 265 * s, y + 75 * s), 30, fill=col + (int(225 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, y), txt, Mi(int(68 * s)), WHITE, a)
# ---- クマムシの絵（動いているとき k=0 → 乾眠のたる k=1）----
def tardi(im, cx, cy, L, k, t, col=(225, 200, 160), a=1.0):
    if a <= 0.01: return
    L2 = Image.new('RGBA', (int(L * 1.6), int(L * 1.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(L2); ox, oy = L2.width / 2, L2.height / 2
    bl = L * (0.5 - 0.17 * k); bh = L * (0.22 + 0.04 * k); c = col + (255,); c2 = tuple(int(v * 0.75) for v in col) + (255,)
    for i in range(4):   # 足（乾眠でひっこむ）
        x = ox - bl * 0.75 + i * bl * 0.5; ll = L * 0.14 * (1 - k) * (1 + 0.15 * math.sin(t * 6 + i * 1.7))
        if ll > 2: d.rounded_rectangle((x - L * 0.045, oy + bh * 0.6, x + L * 0.045, oy + bh * 0.6 + ll), int(L * 0.04), fill=c2)
    d.ellipse((ox - bl, oy - bh, ox + bl, oy + bh), fill=c)
    for i in range(1, 5):   # 体のふし
        x = ox - bl + 2 * bl * i / 5; hh = bh * math.sqrt(max(0, 1 - ((x - ox) / bl) ** 2)); d.line((x, oy - hh * 0.9, x, oy + hh * 0.9), fill=c2, width=max(2, int(L * 0.012)))
    if k < 0.6: d.ellipse((ox - bl * 0.92 - L * 0.02, oy - bh * 0.35, ox - bl * 0.92 + L * 0.03, oy - bh * 0.35 + L * 0.05), fill=(30, 30, 30, 255))
    if a < 1: L2.putalpha(L2.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L2, (int(cx - ox), int(cy - oy)), L2)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('t6.jpg', 1, 2, 0.9, blue=0.0, z0=1.3, z1=1.3); alpha_text(im, (W / 2, 540), '4勝1敗', Mi(200), KUMA, 1.0, sw=5); return finish(im, gt)
    im = base('t6.jpg', t, Tt, 0.85, blue=0.05, z0=1.0, z1=1.25, cx0=0.5, cx1=0.48)
    alpha_text(im, (W / 2, 110), '1ミリもない この生き物は', Mi(80), PALE, appear(t, 0.3))
    tn = at('hook', '南極で', pre)
    if t > tn and t < at('hook', '地球最強', pre) + 0.3: fact(im, '南極で 30年 凍ったあと 生き返った', appear(t, tn), W / 2 - 520, 300, 60, PALE, KUMA)
    tk = at('hook', '地球最強', pre)
    if t > tk:
        a = appear(t, tk); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 210, W, 470), fill=(0, 0, 0, int(140 * a)))
        alpha_text(im, (W / 2, 290), '地球最強生物', Mi(80), PALE, a); alpha_text(im, (W / 2, 400), 'クマムシ', Mi(130), KUMA, appear(t, tk + 0.3))
    tq = at('hook', '本当は', pre)
    if t > tq: alpha_text(im, (W / 2, 590), 'どこまで 耐えられる？', Mi(96), GOLD, appear(t, tq))
    th = at('hook', '人間と', pre)
    if t > th:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, th); d.rectangle((0, 700, W, 1010), fill=(0, 0, 0, int(160 * a)))
        alpha_text(im, (W / 2, 760), '人間 vs クマムシ　5つの限界テスト', Mi(64), PALE, a)
        for i, nm in enumerate(TESTS):
            b = appear(t, th + 0.6 + i * 0.25, 0.3); x = 330 + i * 315; box(im, x - 135, 830, 270, 120, b, GOLD); alpha_text(im, (x, 890), nm, Mi(62), PALE, b)
    return finish(im, gt, caption=cap('t6.jpg'))
def s_intro(t, Tt, gt, pre):
    tm = at('intro', '顕微鏡', pre); tw = at('intro', 'そして', pre)
    if t < tm:
        im = base('t3.jpg', t, tm, 0.45, z0=1.0, z1=1.1, blur=4)
        alpha_text(im, (W / 2, 110), '足が8本の 小さな生き物', Mi(76), PALE, appear(t, 0.1))
        ts = at('intro', '体長は', pre); a = appear(t, ts)
        if a > 0:
            d = ImageDraw.Draw(im, 'RGBA'); cx, cy, r = 600, 620, 300   # 一円玉：直径20mm → 1mm = 30px
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 205, 212, int(235 * a)), outline=(240, 240, 245, int(255 * a)), width=6)
            d.ellipse((cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30), outline=(170, 175, 185, int(255 * a)), width=3)
            alpha_text(im, (cx, cy), '1', BE(300), (150, 155, 165), a, sw=0, blur=2)
            alpha_text(im, (cx, cy + r + 60), '一円玉（直径 2cm）', Fb(40), PALE, a)
            tq = at('intro', '一円玉', pre); b = appear(t, tq)
            if b > 0:   # クマムシ 1mm＝30px
                x0 = cx + r + 160; tardi(im, x0, cy, 34, 0, gt, a=b)
                d.line((x0 - 15, cy + 40, x0 + 15, cy + 40), fill=KUMA + (int(255 * b),), width=4)
                d.line((x0, cy - 30, x0 + 160, cy - 160), fill=KUMA + (int(255 * b),), width=3)
                alpha_text(im, (x0 + 170, cy - 200), 'クマムシ 0.1〜1mm', Mi(60), KUMA, b, anchor='lm')
                alpha_text(im, (x0 + 170, cy - 100), '一円玉の はばの 1/20ほど', Mi(50), PALE, appear(t, tq + 0.8), anchor='lm')
                alpha_text(im, (x0 + 170, cy + 120), '↑ 同じ倍率で描いた大きさ', Fb(32), GREY, appear(t, tq + 1.2), anchor='lm', sw=0)
        return finish(im, gt, caption=cap('t3.jpg'))
    if t < tw:
        im = base('t8.jpg', t - tm, tw - tm, 0.85, blue=0.0, z0=1.0, z1=1.2, cx0=0.48, cx1=0.5)
        alpha_text(im, (W / 2, 120), '顕微鏡で見ると…', Mi(72), PALE, appear(t, tm))
        tk = at('intro', 'クマのように', pre); fact(im, 'クマのように のそのそ歩く → クマムシ', appear(t, tk), W / 2 - 560, 930, 60, PALE, KUMA)
        return finish(im, gt, caption=cap('t8.jpg'))
    im = base('m6.jpg', t - tw, Tt - tw, 0.8, blue=0.0, z0=1.0, z1=1.15)
    alpha_text(im, (W / 2, 140), '道ばたや 公園の コケの中に', Mi(80), PALE, appear(t, tw))
    ty = at('intro', 'あなたの', pre)
    if t > ty: fact(im, 'あなたの家の すぐ近くにも いるかも', appear(t, ty), W / 2 - 560, 920, 62, PALE, KUMA)
    return finish(im, gt, caption=cap('m6.jpg') + '（イメージ）')
def s_tun(t, Tt, gt, pre):
    im = base('m7.jpg', t, Tt, 0.3, z0=1.1, z1=1.2, blur=8)
    alpha_text(im, (W / 2, 120), '強さのひみつ：乾眠（かんみん）', Mi(80), GOLD, appear(t, 0.1))
    tw = at('tun', 'まわりが', pre); tr = at('tun', 'たるの', pre); k = ease((t - tr) / 1.6) if t > tr else 0.0
    tardi(im, 700, 520, 560, k, gt if k < 0.9 else 0, a=1.0)
    alpha_text(im, (700, 790), 'ふだん' if k < 0.5 else '乾眠（たるの形）', Mi(60), KUMA, 1.0)
    u = ease((t - at('tun', '八十五', pre)) / 2.5) if t > at('tun', '八十五', pre) else 0.0
    a = appear(t, tw); d = ImageDraw.Draw(im, 'RGBA'); x0, y0, bw, bh = 1260, 280, 200, 520
    if a > 0:
        alpha_text(im, (x0 + bw / 2, y0 - 50), '体の水', Mi(56), ICE, a)
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 20, outline=(220, 230, 245, int(255 * a)), width=5)
        v = 85 - (85 - 3) * u; hh = bh * v / 100
        d.rounded_rectangle((x0 + 8, y0 + bh - hh, x0 + bw - 8, y0 + bh - 8), 14, fill=(70, 150, 255, int(230 * a)))
        alpha_text(im, (x0 + bw + 40, y0 + bh - hh), f'約{v:.0f}%', Mi(70), ICE, a, anchor='lm')
    tz = at('tun', 'この、', pre)
    if t > tz and t < at('tun', 'では', pre): fact(im, 'からからのまま 眠ったように止まる', appear(t, tz), W / 2 - 520, 930, 60)
    ts = at('tun', 'では', pre)
    if t > ts:
        a = appear(t, ts, 0.3); d.rectangle((0, 840, W, 1020), fill=(0, 0, 0, int(190 * a))); alpha_text(im, (W / 2, 930), 'では、テスト開始！', Mi(96), GOLD, a)
    return finish(im, gt, caption=cap('m7.jpg') + '（イメージ）', src='水分：体重の約85%→約3%（目安）')
def thermo(im, t, x, ytop, ybot, tmin, marks, a=1.0):
    """縦の温度計。marks：[(温度, ラベル, 色, 出る時刻)]"""
    d = ImageDraw.Draw(im, 'RGBA'); P = lambda v: ytop + (0 - v) / (0 - tmin) * (ybot - ytop) if tmin < 0 else ybot - v / tmin * (ybot - ytop)
    d.rounded_rectangle((x - 30, ytop - 20, x + 30, ybot + 20), 30, fill=(10, 14, 24, int(210 * a)), outline=(220, 230, 245, int(255 * a)), width=4)
    return P
def s_t1(t, Tt, gt, pre):
    im = base('GSFC_20171208_Archive_e000911.jpg', t, Tt, 0.55, blue=0.2, z0=1.0, z1=1.12)
    testhead(im, t, 1, '寒さ'); d = ImageDraw.Draw(im, 'RGBA'); x = 1200; ytop, ybot = 300, 1000
    P = lambda v: ytop + (-v) / 280 * (ybot - ytop)
    a = appear(t, 0.4); d.rectangle((900, 260, W, 1040), fill=(0, 0, 0, int(150 * a)))
    d.rounded_rectangle((x - 26, ytop - 16, x + 26, ybot + 16), 26, fill=(10, 14, 24, int(230 * a)), outline=(220, 230, 245, int(255 * a)), width=4)
    for v in (0, -100, -200):
        d.line((x - 44, P(v), x - 26, P(v)), fill=(220, 230, 245, int(255 * a)), width=3); alpha_text(im, (x - 56, P(v)), f'{v}℃', Fb(32), GREY, a, anchor='rm', sw=0)
    ta = at('t1', '南極の', pre); tk = at('t1', 'でも', pre); tz = at('t1', '絶対零度', pre)
    lv = 0.0
    if t > ta: lv = -89.2 * ease((t - ta) / 1.2)
    if t > tk: lv = -89.2 - (270 - 89.2) * ease((t - tk - 0.8) / 2.0)
    d.rounded_rectangle((x - 14, ytop, x + 14, P(lv)), 12, fill=(110, 180, 255, int(240 * a)))
    th0 = at('t1', '地球で', pre)
    if t > th0:
        alpha_text(im, (440, 420), '地球で いちばん寒い記録は？' if t < tk else 'クマムシ（乾眠）は？', Mi(52), HUM if t < tk else KUMA, appear(t, th0))
        alpha_text(im, (440, 580), f'{lv:.1f}℃' if lv > -89.15 or t < tk else f'{lv:.0f}℃', Mi(150), ICE, appear(t, th0))
    if t > ta:
        b = appear(t, ta + 1.0); d.line((x + 26, P(-89.2), x + 70, P(-89.2)), fill=HUM + (int(255 * b),), width=5)
        alpha_text(im, (x + 90, P(-89.2) - 30), '地球の最低気温（南極）', Fb(36), HUM, b, anchor='lm', sw=0); alpha_text(im, (x + 90, P(-89.2) + 30), '−89.2℃', Mi(64), HUM, b, anchor='lm')
    if t > tk + 2.5:
        b = appear(t, tk + 2.5); d.line((x + 26, P(-270), x + 70, P(-270)), fill=KUMA + (int(255 * b),), width=5)
        alpha_text(im, (x + 90, P(-270) - 60), 'クマムシ（乾眠）', Fb(36), KUMA, b, anchor='lm', sw=0); alpha_text(im, (x + 90, P(-270)), '−270℃より低くても', Mi(56), KUMA, b, anchor='lm')
    if t > tz: fact(im, '絶対零度（−273℃）の すぐ近くまで', appear(t, tz), 60, 760, 46, PALE, KUMA)
    return finish(im, gt, caption=cap('GSFC_20171208_Archive_e000911.jpg'), chips=([], 0), src='最低気温：気象庁・WMO（南極ボストーク基地 1983年）')
def s_t1b(t, Tt, gt, pre):
    tb = at('t1b', 'とかして', pre); tw = at('t1b', '第一のテスト', pre)
    if t < tb:
        im = base('GSFC_20171208_Archive_e001610.jpg', t, tb, 0.5, blue=0.15, z0=1.0, z1=1.15)
        alpha_text(im, (90, 110), 'さらに：日本の 国立極地研究所', Mi(64), GOLD, appear(t, 0.05), anchor='lm')
        ty = at('t1b', '千九百', pre); a = appear(t, ty)
        if a > 0:
            d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 380, W, 860), fill=(0, 0, 0, int(160 * a)))
            alpha_text(im, (300, 480), '1983年', Mi(80), PALE, a); alpha_text(im, (300, 580), '南極でコケを集める', Fb(40), GREY, a, sw=0)
            tf = at('t1b', 'マイナス二十度', pre); u = ease((t - tf) / 3.5) if t > tf else 0
            d.line((520, 520, 520 + 900 * u, 520), fill=ICE + (255,), width=10)
            yr = 1983 + int(31 * u)
            if u > 0: alpha_text(im, (520 + 900 * u, 440), f'{yr}', BE(80), ICE, 1.0); alpha_text(im, (970, 640), '−20℃で 凍ったまま', Mi(64), ICE, appear(t, tf))
            ty3 = at('t1b', '三十年', pre)
            if t > ty3: alpha_text(im, (970, 770), '30年あまり', Mi(90), WHITE, appear(t, ty3))
        return finish(im, gt, caption=cap('GSFC_20171208_Archive_e001610.jpg'), chips=([], 0), src='出典：国立極地研究所（2016）、Tsujimoto ほか Cryobiology 72')
    im = base('t1.jpg', t - tb, Tt - tb, 0.55, blue=0.0, z0=1.0, z1=1.15)
    alpha_text(im, (90, 300), 'とかすと… 生き返った！', Mi(80), KUMA, appear(t, at('t1b', '生き返り', pre) - 0.3), anchor='lm')
    te = at('t1b', '十九個', pre); th = at('t1b', '十四個', pre); d = ImageDraw.Draw(im, 'RGBA')
    if t > te:
        a = appear(t, te); d.rounded_rectangle((60, 420, 1100, 860), 24, fill=(0, 0, 0, int(170 * a)))
        n = min(19, int((t - te) * 14) + 1)
        for i in range(n):
            x = 130 + (i % 10) * 95; y = 520 + (i // 10) * 130; hat = t > th and i < 14
            d.ellipse((x - 36, y - 44, x + 36, y + 44), fill=((110, 230, 220, 255) if hat else (230, 225, 205, 240)), outline=(255, 255, 255, 255), width=3)
        alpha_text(im, (580, 800), '卵 19個' + ('　→　14個から 赤ちゃん' if t > th else ''), Mi(52), PALE, a)
    winner(im, t, tw + 0.3, 'k', x=1500, y=640)
    res = ['k'] if t > tw + 0.3 else []
    return finish(im, gt, caption=cap('t1.jpg') + '（イメージ）', chips=(res, 0), src='出典：国立極地研究所（2016）。卵の写真は別の種類のクマムシ（イメージ）')
def s_t2(t, Tt, gt, pre):
    im = Image.new('RGB', (W, H)); im.paste(darkbg(W, H, (12, 30, 60)))
    testhead(im, t, 2, '水圧'); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.4); d.rectangle((0, 260, W, 1040), fill=(0, 0, 0, int(130 * a)))
    tm = at('t2', 'マリアナ', pre); tf = at('t2', '指先', pre); tk = at('t2', 'ところが', pre); t7 = at('t2', 'マリアナ海溝の底の', pre)
    # 1マス＝マリアナ海溝の底（約1,070気圧）
    if t > tm:
        b = appear(t, tm); d.rounded_rectangle((120, 400, 200, 480), 10, fill=HUM + (int(250 * b),))
        alpha_text(im, (230, 420), 'マリアナ海溝の底', Mi(52), HUM, b, anchor='lm'); alpha_text(im, (230, 480), '約1,070気圧', Mi(52), PALE, appear(t, tm + 1.0), anchor='lm')
    if t > tf and t < tk + 0.5: fact(im, '指先（1cm²）に 1トン以上', appear(t, tf), 120, 620, 54)
    if t > tk:
        n = min(70, int(70 * ease((t - tk - 0.5) / 4.0)))
        for i in range(n):
            x = 120 + (i % 14) * 85; y = 600 + (i // 14) * 85
            d.rounded_rectangle((x, y, x + 80, y + 75), 10, fill=(KUMA if i else HUM) + (240,))
        alpha_text(im, (1620, 380), 'クマムシ（乾眠）', Mi(52), KUMA, appear(t, tk))
        alpha_text(im, (1620, 490), '7.5GPa', Mi(110), KUMA, appear(t, at('t2', '七・五', pre)))
        alpha_text(im, (1620, 605), '約74,000気圧', Mi(60), PALE, appear(t, at('t2', '七万', pre)))
    if t > t7: alpha_text(im, (1620, 730), '× 約70', Mi(120), GOLD, appear(t, t7))
    tw = at('t2', '第二のテスト、クマムシ', pre); winner(im, t, tw + 0.3, 'k', x=1640, y=930)
    return finish(im, gt, chips=(['k'] + (['k'] if t > tw + 0.3 else []), 1), src='出典：Ono ほか（2016）Cogent Physics。マリアナ海溝：約1万920m')
def s_t3(t, Tt, gt, pre):
    im = Image.new('RGB', (W, H)); im.paste(darkbg(W, H, (18, 26, 22)))
    testhead(im, t, 3, '放射線'); d = ImageDraw.Draw(im, 'RGBA')
    th = at('t3', '人間は', pre); tk = at('t3', 'ところが', pre); tx = at('t3', '人間の、千倍', pre)
    if t > th:
        b = appear(t, th); d.rounded_rectangle((120, 330, 136, 346), 3, fill=HUM + (int(255 * b),))
        alpha_text(im, (170, 338), '人間：約4グレイで 命が危ない', Mi(52), HUM, b, anchor='lm')
        alpha_text(im, (170, 410), '（1マス＝4グレイ）', Fb(32), GREY, b, anchor='lm', sw=0)
    if t > tk:   # 5000グレイ＝1250マス
        n = min(1250, int(1250 * ease((t - tk - 0.3) / 4.5)))
        for i in range(n):
            x = 120 + (i % 50) * 22; y = 470 + (i // 50) * 22
            d.rectangle((x, y, x + 16, y + 16), fill=KUMA + (235,))
        alpha_text(im, (1560, 470), 'クマムシ', Mi(64), KUMA, appear(t, tk)); alpha_text(im, (1560, 580), '約5,000グレイ', Mi(80), KUMA, appear(t, at('t3', '五千', pre)))
        alpha_text(im, (1560, 680), 'あびても 半分が生きのびた', Mi(44), PALE, appear(t, at('t3', '半分', pre)))
    if t > tx: alpha_text(im, (1560, 790), '人間の 1,000倍以上', Mi(70), GOLD, appear(t, tx))
    tw = at('t3', '第三のテスト、クマムシ', pre); winner(im, t, tw + 0.3, 'k', x=1640, y=950)
    glow(im, 1500, 650, 300, (60, 200, 160), 30 * appear(t, tk))
    return finish(im, gt, chips=(['k', 'k'] + (['k'] if t > tw + 0.3 else []), 2), src='出典：Horikawa ほか（2006）Int J Radiat Biol（ガンマ線）。人間の数値は目安')
def s_rh(t, Tt, gt, pre):
    im = base('t5.jpg', t, Tt, 0.4, z0=1.0, z1=1.2, blur=2)
    alpha_text(im, (W / 2, 330), 'クマムシ 3連勝', Mi(110), KUMA, appear(t, 0.1))
    tb = at('rh', 'でも', pre)
    if t > tb: alpha_text(im, (W / 2, 560), 'でも 最後に', Mi(80), PALE, appear(t, tb)); alpha_text(im, (W / 2, 720), 'まさかのテストが…', Mi(110), GOLD, appear(t, at('rh', 'まさか', pre)))
    return finish(im, gt, 0.08, caption=None, chips=(['k', 'k', 'k'], None))
def sat(im, x, y, s, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); c = (220, 225, 235, int(255 * a)); p = (60, 110, 200, int(255 * a))
    d.rounded_rectangle((x - s * 0.3, y - s * 0.3, x + s * 0.3, y + s * 0.3), int(s * 0.08), fill=c)
    for sg in (-1, 1):
        xa, xb = sorted((x + sg * s * 0.35, x + sg * s * 1.1)); d.rectangle((xa, y - s * 0.18, xb, y + s * 0.18), fill=p, outline=c, width=3)
        d.line((x + sg * s * 0.3, y, x + sg * s * 0.35, y), fill=c, width=4)
def s_t4(t, Tt, gt, pre):
    th = at('t4', '人間は', pre); tu = at('t4', 'ただし', pre); tw = at('t4', '第四のテスト、それでも', pre)
    if t < th:
        im = base('iss024e006136.jpg', t, th, 0.75, blue=0.0, z0=1.0, z1=1.1)
        testhead(im, t, 4, '宇宙')
        ts = at('t4', '人工衛星', pre); u = fade((t - ts) / 6.0)
        if t > ts: sat(im, 300 + 1300 * u, 520 - 120 * math.sin(math.pi * u), 70, appear(t, ts))
        if t > ts: alpha_text(im, (W / 2, 330), '2007年 人工衛星で宇宙へ', Mi(66), PALE, appear(t, ts))
        tv = at('t4', '十日間', pre)
        if t > tv:
            day = min(10, 1 + int((t - tv) * 3.2)); a = appear(t, tv); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - 400, 640, W / 2 + 400, 860), 24, fill=(0, 0, 0, int(170 * a)))
            alpha_text(im, (W / 2, 700), '宇宙の真空に さらされて', Mi(52), PALE, a); alpha_text(im, (W / 2, 800), f'{day}日目', Mi(90), KUMA, a)
        tr = at('t4', '地球に戻って', pre)
        if t > tr: fact(im, '水をあげると → 多くが 生き返った', appear(t, tr), W / 2 - 520, 960, 56, PALE, KUMA)
        return finish(im, gt, caption=cap('iss024e006136.jpg'), chips=(['k', 'k', 'k'], 3), src='出典：Jönsson ほか（2008）Current Biology（ESA の衛星 FOTON-M3）')
    if t < tu:
        im = base('iss040e117941.jpg', t - th, tu - th, 0.6, blue=0.0, z0=1.05, z1=1.15)
        alpha_text(im, (W / 2, 330), '人間は 宇宙服がないと', Mi(76), HUM, appear(t, th))
        s = min(15.0, (t - th - 0.6) * 4.0) if t > th + 0.6 else 0
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((W / 2 - 170, 430, W / 2 + 170, 770), fill=(0, 0, 0, 170), outline=HUM + (255,), width=6)
        d.arc((W / 2 - 150, 450, W / 2 + 150, 750), -90, -90 + 360 * s / 15, fill=HUM + (255,), width=16)
        alpha_text(im, (W / 2, 600), f'{s:.0f}秒', Mi(100), WHITE, 1.0)
        alpha_text(im, (W / 2, 880), '約15秒で 意識を失う', Mi(76), HUM, appear(t, at('t4', '意識', pre)))
        return finish(im, gt, caption=cap('iss040e117941.jpg'), chips=(['k', 'k', 'k'], 3), src='人間：NASA などの解説による目安')
    im = base('iss024e006136.jpg', t - tu, Tt - tu, 0.5, blue=0.0, z0=1.1, z1=1.2, cx0=0.6, cx1=0.62)
    glow(im, 1550, 330, 260, (255, 230, 170), 140 * appear(t, tu))
    alpha_text(im, (1550, 520), '太陽の紫外線', Mi(60), (255, 220, 150), appear(t, tu))
    fact(im, 'ただし 紫外線まで そのまま → ほとんど助からず', appear(t, tu + 0.3), 80, 620, 52, PALE, (255, 200, 120))
    winner(im, t, tw + 0.6, 'k', x=W / 2, y=860)
    return finish(im, gt, caption=cap('iss024e006136.jpg'), chips=(['k', 'k', 'k'] + (['k'] if t > tw + 0.6 else []), 3), src='出典：Jönsson ほか（2008）')
def s_t5(t, Tt, gt, pre):
    im = base('t5.jpg', t, Tt, 0.5, blue=0.0, z0=1.0, z1=1.15)
    testhead(im, t, 5, '暑さ'); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.4); d.rectangle((0, 260, W, 1040), fill=(0, 0, 0, int(140 * a)))
    x = 380; ytop, ybot = 320, 980; P = lambda v: ybot - v / 100 * (ybot - ytop)
    d.rounded_rectangle((x - 26, ytop - 16, x + 26, ybot + 16), 26, fill=(10, 14, 24, int(230 * a)), outline=(220, 230, 245, int(255 * a)), width=4)
    for v in (0, 50, 100):
        d.line((x - 44, P(v), x - 26, P(v)), fill=(220, 230, 245, int(255 * a)), width=3); alpha_text(im, (x - 56, P(v)), f'{v}℃', Fb(32), GREY, a, anchor='rm', sw=0)
    t8 = at('t5', '八十三度', pre); t37 = at('t5', '三十七度で', pre); tb = at('t5', '人間の体は', pre)
    lv = 0
    if t > t8: lv = 82.7 * ease((t - t8 + 0.6) / 1.2)
    if t > t37: lv = 82.7 - (82.7 - 37.1) * ease((t - t37 + 0.5) / 1.0)
    d.rounded_rectangle((x - 14, P(lv), x + 14, ybot), 12, fill=(255, 110, 70, int(240 * a)))
    if t > t8:
        b = appear(t, t8); d.line((x + 26, P(82.7), x + 70, P(82.7)), fill=(255, 150, 120, int(255 * b)), width=5)
        alpha_text(im, (x + 90, P(82.7)), '乾眠：約83℃で 1時間 → 半分が死んだ', Mi(52), (255, 170, 140), b, anchor='lm')
    if t > t37:
        b = appear(t, t37); d.line((x + 26, P(37.1), x + 70, P(37.1)), fill=KUMA + (int(255 * b),), width=5)
        alpha_text(im, (x + 90, P(37.1) - 20), 'ふだん：たった37℃で 1日 → 半分が死んだ', Mi(52), KUMA, b, anchor='lm')
        alpha_text(im, (x + 90, P(37.1) + 50), '人間の 体温くらい！', Mi(52), GOLD, appear(t, at('t5', '人間の、体温', pre)), anchor='lm')
    if t > tb: fact(im, '人間の体は 毎日 約37℃で 元気に動く', appear(t, tb), 480, 900, 50, PALE, HUM)
    tw = at('t5', '第五のテスト、人間', pre); winner(im, t, tw + 0.3, 'h', x=1450, y=260)
    return finish(im, gt, caption=cap('t5.jpg'), chips=(['k'] * 4 + (['h'] if t > tw + 0.3 else []), 4), src='出典：Neves ほか（2020）Scientific Reports（Ramazzottius varieornatus、50%が死んだ温度）')
def s_verdict(t, Tt, gt, pre):
    im = base('t6.jpg', t, Tt, 0.5, blue=0.0, z0=1.15, z1=1.0)
    alpha_text(im, (W / 2, 330), '4勝1敗で クマムシの勝ち', Mi(100), KUMA, appear(t, 0.1))
    tk = at('verdict', 'でも', pre)
    if t > tk: alpha_text(im, (W / 2, 470), 'ひみつは 乾眠', Mi(80), GOLD, appear(t, tk))
    S.card(im, 260, 600, 1400, 130, 1, '乾いて 眠っているとき → 最強', appear(t, at('verdict', '乾いて', pre)), col=KUMA)
    S.card(im, 260, 780, 1400, 130, 2, '起きているとき → 意外と 暑さに弱い', appear(t, at('verdict', '起きて', pre)), col=HUM)
    return finish(im, gt, caption=cap('t6.jpg'), chips=(['k'] * 4 + ['h'], None))
def s_dsup(t, Tt, gt, pre):
    im = base('t10.jpg', t, Tt, 0.5, blue=0.0, z0=1.0, z1=1.15, cx0=0.55, cx1=0.55)
    alpha_text(im, (90, 120), '日本で見つかった ヨコヅナクマムシ', Mi(70), PALE, appear(t, 0.1), anchor='lm')
    tp = at('dsup', '体を守る', pre)
    if t > tp: alpha_text(im, (90, 240), '体を守る 特別なタンパク質', Mi(64), KUMA, appear(t, tp), anchor='lm')
    tn = at('dsup', '名前は', pre)
    if t > tn: alpha_text(im, (90, 380), 'Dsup（ディーサップ）', Mi(96), GOLD, appear(t, tn), anchor='lm')
    tc = at('dsup', 'これを', pre)
    if t > tc:
        a = appear(t, tc); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((70, 520, 1300, 980), 24, fill=(0, 0, 0, int(180 * a)))
        alpha_text(im, (110, 580), '人の細胞に入れて エックス線 → DNAの傷', Mi(46), PALE, a, anchor='lm')
        u = ease((t - at('dsup', '減った', pre) + 0.8) / 1.2) if t > at('dsup', '減った', pre) - 0.8 else 0
        for i, (lab, v, col) in enumerate((('入れない', 100, HUM), ('入れた', 100 - 40 * u, KUMA))):
            y = 700 + i * 150; alpha_text(im, (110, y), lab, Mi(48), col, a, anchor='lm')
            d.rounded_rectangle((340, y - 40, 340 + 8.5 * v, y + 40), 14, fill=col + (int(235 * a),))
        if u > 0.5: alpha_text(im, (340 + 8.5 * 60 + 40, 850), '約4割 へった', Mi(60), GOLD, appear(t, at('dsup', '減った', pre)), anchor='lm')
    return finish(im, gt, caption=cap('t10.jpg') + '（イメージ）', src='出典：Hashimoto ほか（2016）Nature Communications（培養した人の細胞での実験）')
def s_outro(t, Tt, gt, pre):
    im = base('m0.jpg', t, Tt, 0.45, blue=0.0, z0=1.0, z1=1.12, blur=2)
    alpha_text(im, (W / 2, 280), '5つのテストで', Mi(90), PALE, appear(t, 0.1))
    alpha_text(im, (W / 2, 420), 'いちばん驚いたのは どれ？', Mi(110), GOLD, appear(t, at('outro', 'いちばん', pre)))
    for i, nm in enumerate(TESTS):
        b = appear(t, at('outro', 'いちばん', pre) + 0.5 + i * 0.2, 0.3); x = 330 + i * 315; box(im, x - 135, 560, 270, 120, b, KUMA if i < 4 else HUM); alpha_text(im, (x, 620), nm, Mi(62), PALE, b)
    alpha_text(im, (W / 2, 820), 'コメントで 教えてください！', Mi(76), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, 0.03, caption=cap('m0.jpg') + '（イメージ）')
def s_end(t, Tt, gt, pre):
    im = base('t6.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('intro', s_intro, 0.3, 0.6), ('tun', s_tun, 0.3, 0.8), ('t1', s_t1, 0.5, 0.4), ('t1b', s_t1b, 0.3, 1.0), ('t2', s_t2, 0.5, 1.0),
         ('t3', s_t3, 0.5, 1.0), ('rh', s_rh, 0.3, 0.6), ('t4', s_t4, 0.5, 0.5), ('t5', s_t5, 0.5, 1.2), ('verdict', s_verdict, 0.4, 0.6), ('dsup', s_dsup, 0.3, 0.6), ('outro', s_outro, 0.3, 1.0)]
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
