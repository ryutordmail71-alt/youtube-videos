"""指名手配された人は、なぜ何年も見つからないのか？：本編の場面（python3 wscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/wnt/ph'
from prnd import Fo, Fb, BE, PALE, RED, GREY, CYAN, ICE, ease, fade, kb, fog, vignette, alpha_text, darkbg, glow
import pcont as C
G = '/home/claude/wnt'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数値は公的資料・研究による目安）'
WHITE = (255, 255, 255); ACC = (255, 80, 70); BLUE = (120, 190, 255); SIL = (160, 200, 240)
CAP = json.load(open(f'{G}/cap.json'))
REASONS = ['人の数', '顔', '時間と目']
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def chips(im, cur, a=1.0):
    """右上の進み具合：理由1〜3。cur：いまの番号（0〜2）、それより前は済み"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0 = W - 3 * 200 - 40
    d.rounded_rectangle((x0 - 16, 18, W - 24, 112), 20, fill=(0, 0, 0, int(150 * a)))
    for i, nm in enumerate(REASONS):
        x = x0 + i * 200 + 92; done = i < cur; now = i == cur
        col = BLUE if now else ((70, 110, 150) if done else (70, 74, 86))
        d.rounded_rectangle((x - 88, 30, x + 88, 100), 14, fill=col + (int(235 * a),), outline=(255, 255, 255, int((255 if now else 80) * a)), width=3 if now else 2)
        d.text((x, 50), f'{i + 1}', font=Fb(22), fill=(230, 235, 245, int(255 * a)), anchor='mm'); d.text((x, 80), nm, font=Fb(28), fill=(255, 255, 255, int(255 * a)), anchor='mm')
def finish(im, gt, caption=None, src=None, cur=None, fogk=0.0, img=False):
    if fogk: fog(im, gt, fogk, col=(90, 110, 140))
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cur is not None: chips(im, cur)
    if caption: d.text((W - 24, 40 if cur is None else 140), caption + ('（イメージ）' if img else ''), font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.15); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=BLUE, fa=215):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(fa * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=BLUE):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def band(im, y0, y1, a):
    if a > 0.01: ImageDraw.Draw(im, 'RGBA').rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
# ---- 人の形（ピクトグラム）と写真カード ----
def person(im, cx, cy, s, col=SIL, a=1.0):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); c = col + (int(255 * a),)
    d.ellipse((cx - s * 0.22, cy - s * 0.62, cx + s * 0.22, cy - s * 0.18), fill=c)
    d.rounded_rectangle((cx - s * 0.42, cy - s * 0.1, cx + s * 0.42, cy + s * 0.5), int(s * 0.2), fill=c)
def idcard(im, cx, cy, s, a=1.0, age=0.0, mark=None):
    """写真カード（顔の部分はシルエット）。age：0→1 で色あせる。mark：'x'（まちがい）/'o'"""
    if a <= 0.01: return
    w, h = s * 0.8, s; d = ImageDraw.Draw(im, 'RGBA')
    paper = tuple(int(v * (1 - age) + u * age) for v, u in zip((240, 242, 246), (205, 190, 150)))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(s * 0.06), fill=paper + (int(250 * a),), outline=(255, 255, 255, int(255 * a)), width=3)
    pc = tuple(int(v * (1 - age * 0.6) + 170 * age * 0.6) for v in (70, 90, 120))
    d.rectangle((cx - w * 0.38, cy - h * 0.4, cx + w * 0.38, cy + h * 0.28), fill=pc + (int(255 * a),))
    hc = tuple(int(v * (1 - age * 0.5) + 200 * age * 0.5) for v in (190, 205, 225))
    d.ellipse((cx - s * 0.14, cy - h * 0.3, cx + s * 0.14, cy - h * 0.02), fill=hc + (int(255 * a),))
    d.pieslice((cx - s * 0.3, cy - h * 0.02, cx + s * 0.3, cy + h * 0.5), 180, 360, fill=hc + (int(255 * a),))
    d.rectangle((cx - w * 0.38, cy + h * 0.28, cx + w * 0.38, cy + h * 0.29), fill=paper + (255,))
    for k in range(2): d.rounded_rectangle((cx - w * 0.36, cy + h * (0.33 + k * 0.07), cx + w * (0.3 - k * 0.2), cy + h * (0.36 + k * 0.07)), 3, fill=(150, 155, 165, int(220 * a)))
    if mark == 'x':
        r = s * 0.42; d.line((cx - r, cy - r, cx + r, cy + r), fill=ACC + (int(255 * a),), width=max(4, int(s * 0.07))); d.line((cx - r, cy + r, cx + r, cy - r), fill=ACC + (int(255 * a),), width=max(4, int(s * 0.07)))
    elif mark == 'o': d.ellipse((cx - s * 0.36, cy - s * 0.36, cx + s * 0.36, cy + s * 0.36), outline=(110, 230, 160, int(255 * a)), width=max(4, int(s * 0.06)))
# ---- 19万個の点（1つだけ赤）----
GC, GR = 520, 366   # 520×366 ＝ 190,320 ≒ 19万
RC, RR = 341, 152   # 赤い点の位置
SP = 10
_TEX = None
def tex():
    global _TEX
    if _TEX is None:
        a = np.zeros((GR * SP, GC * SP, 3), np.uint8); a[...] = (8, 12, 22)
        yy, xx = np.mgrid[0:SP, 0:SP]; dot = ((xx - (SP - 1) / 2) ** 2 + (yy - (SP - 1) / 2) ** 2) <= (SP * 0.32) ** 2
        tile = np.zeros((SP, SP, 3), np.uint8); tile[...] = (8, 12, 22); tile[dot] = (150, 175, 210)
        a = np.tile(tile, (GR, GC, 1)); y0, x0 = RR * SP, RC * SP; a[y0:y0 + SP, x0:x0 + SP][dot] = (255, 60, 50)
        _TEX = Image.fromarray(a)
    return _TEX
def grid(z, a_ring=1.0):
    """z=0：赤い点のまわり（約30列）、z=1：全体。赤い点にリングを描く"""
    T = tex(); full_w = T.width; full_h = T.height
    fw = full_w * 1.0; aspect = H / W
    vw_min = 30 * SP; vw_max = max(full_w, full_h / aspect) * 1.02
    vw = vw_min * (vw_max / vw_min) ** z; vh = vw * aspect
    rx, ry = (RC + 0.5) * SP, (RR + 0.5) * SP; cx_full, cy_full = full_w / 2, full_h / 2
    cx = rx + (cx_full - rx) * z; cy = ry + (cy_full - ry) * z
    box_ = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    im = Image.new('RGB', (W, H), (4, 6, 12))
    # 切り出し（はみ出しは黒）
    sx0, sy0 = max(0, box_[0]), max(0, box_[1]); sx1, sy1 = min(full_w, box_[2]), min(full_h, box_[3])
    sc = W / vw; dx0, dy0 = int((sx0 - box_[0]) * sc), int((sy0 - box_[1]) * sc); dw, dh = int((sx1 - sx0) * sc), int((sy1 - sy0) * sc)
    if dw > 0 and dh > 0: im.paste(T.resize((dw, dh), Image.BOX if sc < 1 else Image.BILINEAR, box=(sx0, sy0, sx1, sy1)), (dx0, dy0))
    px, py = (rx - box_[0]) * sc, (ry - box_[1]) * sc
    if a_ring > 0.01:
        d = ImageDraw.Draw(im, 'RGBA'); r = max(26, SP * sc * 1.4)
        d.ellipse((px - r, py - r, px + r, py + r), outline=ACC + (int(255 * a_ring),), width=6)
        glow(im, int(px), int(py), int(r * 1.4), (255, 60, 50), 90 * a_ring)
    return im, (px, py)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im, _ = grid(0.75); band(im, 400, 680, 0.55); alpha_text(im, (W / 2, 540), '19万人に 1人', Fo(170), WHITE, 1.0, sw=5); return finish(im, gt)
    im = base('iss073e0842595.jpg', t, Tt, 0.95, blue=0.0, z0=1.05, z1=1.3, cx0=0.55, cy0=0.4, cx1=0.62, cy1=0.42)
    alpha_text(im, (W / 2, 150), 'いま 日本で 指名手配されている人', Fo(66), PALE, appear(t, 0.3))
    tn = at('hook', 'およそ', pre)
    if t > tn: alpha_text(im, (W / 2, 330), '約660人', Fo(190), WHITE, appear(t, tn, 0.35), sw=5)
    tq = at('hook', 'なのに', pre)
    if t > tq: band(im, 470, 640, 0.55 * appear(t, tq)); alpha_text(im, (W / 2, 555), 'なのに 何年も 見つからない人がいる', Fo(76), ACC, appear(t, tq), sw=4)
    tw = at('hook', 'いったい', pre)
    if t > tw: alpha_text(im, (W / 2, 740), 'なぜ？', Fo(140), WHITE, appear(t, tw, 0.3), sw=5)
    td = at('hook', '警察が', pre)
    if t > td: fact(im, '警察の公開データ ＋ 研究の数字で 確かめる', appear(t, td), W / 2 - 600, 930, 56, PALE)
    return finish(im, gt, caption=CAP['iss073e0842595.jpg'])
def wanted_card(im, cx, cy, s, a):
    """手配ポスターのイメージ（実在のものではない。名前・顔なし）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); w, h = s * 0.75, s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 12, fill=(238, 238, 232, int(245 * a)))
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.13), fill=(180, 30, 30, int(255 * a)))
    alpha_text(im, (cx, cy - h / 2 + h * 0.065), '情報をお寄せください', Fb(int(s * 0.055)), WHITE, a, sw=0, blur=2)
    for k in range(3):
        x = cx - w * 0.3 + k * w * 0.3; idcard(im, x, cy - h * 0.06, s * 0.26, a)
    for k in range(4): d.rounded_rectangle((cx - w * 0.4, cy + h * (0.16 + k * 0.07), cx + w * (0.4 - (k % 2) * 0.2), cy + h * (0.19 + k * 0.07)), 4, fill=(150, 150, 155, int(220 * a)))
    alpha_text(im, (cx, cy + h / 2 + 40), '（イメージ）', Fb(30), GREY, a, sw=0)
def s_intro(t, Tt, gt, pre):
    tc = at('intro', 'この動画', pre)
    if t < tc:
        im = base('kb2.jpg', t, tc, 0.6, z0=1.0, z1=1.12, cx0=0.5, cy0=0.45, cx1=0.5, cy1=0.4)
        band(im, 0, H, 0.35)
        alpha_text(im, (90, 140), '指名手配とは？', Fo(84), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        ta = at('intro', '逮捕状', pre); fact(im, '逮捕状が出ている　でも 居場所がわからない', appear(t, ta), 90, 330, 52)
        tz = at('intro', '全国の', pre); fact(im, '→ 全国の警察で 探す', appear(t, tz), 90, 490, 52, PALE, CYAN)
        tp = at('intro', '中でも', pre)
        if t > tp:
            wanted_card(im, 1430, 600, 560, appear(t, tp))
            fact(im, 'とくに重要な人は 駅・交番のポスターで 顔写真を公開', appear(t, tp + 0.6), 90, 700, 46)
        return finish(im, gt, caption=CAP['kb2.jpg'], src='参考：警察庁・政府広報オンライン（指名手配被疑者の捜査）')
    im = base('nt3.jpg', t - tc, Tt - tc, 0.35, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 400), '特定の事件・人物は 扱いません', Fo(84), WHITE, appear(t, tc), sw=4)
    alpha_text(im, (W / 2, 600), '数字だけで 考えます', Fo(110), BLUE, appear(t, at('intro', '数字だけ', pre)), sw=5)
    return finish(im, gt, caption=CAP['nt3.jpg'])
def s_r1(t, Tt, gt, pre):
    im = base('st1.jpg', t, Tt, 0.4, z0=1.05, z1=1.15, blur=3)
    alpha_text(im, (90, 190), '全国で 指名手配されている人', Fo(72), WHITE, appear(t, 0.2), anchor='lm', sw=4)
    d = ImageDraw.Draw(im, 'RGBA'); base_y = 930; sc = 0.75
    items = [('2022年8月末', 530, at('r1', '二〇二二年', pre)), ('2025年8月末', 590, at('r1', '二〇二五年', pre)), ('2026年8月末', 660, at('r1', '二〇二六年', pre))]
    for i, (lab, v, t0) in enumerate(items):
        if t < t0: continue
        u = ease((t - t0) / 1.6); x = 420 + i * 470; hh = v * sc * u
        col = ACC if i == 2 else BLUE
        d.rounded_rectangle((x - 120, base_y - hh, x + 120, base_y), 16, fill=col + (235,))
        alpha_text(im, (x, base_y + 50), lab, Fb(40), PALE, 1.0, sw=0)
        alpha_text(im, (x, base_y - hh - 60), f'約{int(v * u)}人', Fo(76), WHITE, 1.0, sw=4)
    tz = at('r1', '少しずつ', pre)
    if t > tz: fact(im, '少しずつ 増えている', appear(t, tz), 1230, 250, 56, WHITE, ACC)
    return finish(im, gt, caption=CAP['st1.jpg'], cur=0, src='出典：警察庁の公表値（宮城県警察・富山県警察・秋田県警察の広報より）')
def s_r2(t, Tt, gt, pre):
    tg = at('r2', 'この画面', pre); tr = at('r2', 'この中に', pre)
    if t < tg:
        im = base('iss073e0918643.jpg', t, tg, 0.85, blue=0.0, z0=1.0, z1=1.25)
        alpha_text(im, (W / 2, 250), '日本の人口', Fo(80), PALE, appear(t, 0.1), sw=4)
        tp = at('r2', '一億', pre)
        if t > tp: alpha_text(im, (W / 2, 420), '約1億2243万人', Fo(150), WHITE, appear(t, tp), sw=5)
        tm = at('r2', '六百六十人を', pre)
        if t > tm: fact(im, 'の中に 約660人', appear(t, tm), W / 2 - 300, 600, 70, WHITE, ACC)
        tk = at('r2', '計算すると', pre)
        if t > tk:
            band(im, 720, 960, 0.6 * appear(t, tk))
            alpha_text(im, (W / 2, 790), '1億2243万 ÷ 660 ＝', Fo(56), PALE, appear(t, tk), sw=3)
            alpha_text(im, (W / 2, 890), '約19万人に 1人', Fo(110), ACC, appear(t, at('r2', '十九万人', pre)), sw=5)
        return finish(im, gt, caption=CAP['iss073e0918643.jpg'], cur=0, src='人口：総務省統計局 人口推計（2026年11月 概算値）')
    z = ease((t - tg - 0.3) / max(1.0, tr - tg + 1.5)) if t > tg + 0.3 else 0.0
    im, (px, py) = grid(z, 1.0)
    band(im, 0, 150, 0.6); alpha_text(im, (80, 80), '点 1つ ＝ 1人（約19万個）', Fo(64), WHITE, 1.0, anchor='lm', sw=4)
    if t > tr:
        band(im, H - 230, H - 40, 0.65 * appear(t, tr)); alpha_text(im, (W / 2, H - 140), '赤い点は たった1つ', Fo(96), ACC, appear(t, tr), sw=5)
    return finish(im, gt, src='520列×366行＝190,320個の点（1億2243万÷660＝約18万5千）')
def s_rh1(t, Tt, gt, pre):
    im = base('sb1.jpg', t, Tt, 0.4, z0=1.15, z1=1.3, blur=6)
    alpha_text(im, (W / 2, 420), 'でも 本当に難しいのは', Fo(90), WHITE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 620), '人の数では ない', Fo(130), ACC, appear(t, at('rh1', '人の数', pre)), sw=5)
    return finish(im, gt, caption=CAP['sb1.jpg'], cur=0)
def s_face(t, Tt, gt, pre):
    im = Image.new('RGB', (W, H)); im.paste(darkbg(W, H, (16, 24, 44)))
    alpha_text(im, (90, 170), '顔', Fo(140), ACC, appear(t, 0.0, 0.3), anchor='lm', sw=5)
    tx = at('face', '二〇一四年', pre); alpha_text(im, (300, 160), '2014年 オーストラリアの実験', Fo(56), PALE, appear(t, tx), anchor='lm')
    tp = at('face', 'パスポート', pre); alpha_text(im, (300, 240), 'パスポートを発行する プロの係員', Fo(52), BLUE, appear(t, tp), anchor='lm')
    tm = at('face', '目の前', pre); ts = at('face', 'すると', pre); tn = at('face', 'およそ', pre)
    if t > tm and t < ts + 0.5:
        a = appear(t, tm); person(im, 640, 640, 420, SIL, a); alpha_text(im, (640, 900), '目の前の人', Fo(52), PALE, a)
        idcard(im, 1280, 600, 330, a); alpha_text(im, (1280, 900), '写真', Fo(52), PALE, a)
        alpha_text(im, (960, 600), '＝？', Fo(150), WHITE, appear(t, tm + 0.8), sw=4)
    if t > ts + 0.5:
        a = appear(t, ts + 0.5); alpha_text(im, (W / 2, 400), '別人の写真なのに「本人」と判断', Fo(64), WHITE, a, sw=3)
        for i in range(7):
            b = appear(t, ts + 0.7 + i * 0.18, 0.25); x = 330 + i * 210
            bad = i == 3 and t > tn
            idcard(im, x, 620, 230, b, mark='x' if bad else None)
        if t > tn:
            alpha_text(im, (W / 2, 850), '約14%', Fo(130), ACC, appear(t, tn), sw=5)
            alpha_text(im, (W / 2, 970), '＝ 7回に 1回', Fo(80), WHITE, appear(t, at('face', '七回', pre)), sw=4)
    return finish(im, gt, cur=1, src='出典：White ほか（2014）PLOS ONE「Passport Officers’ Errors in Face Matching」（図はイメージ）')
def s_face2(t, Tt, gt, pre):
    tp = at('face2', 'そのうえ', pre)
    if t < tp:
        im = Image.new('RGB', (W, H)); im.paste(darkbg(W, H, (16, 24, 44)))
        a = appear(t, 0.1); alpha_text(im, (W / 2, 250), 'まちがいの多さは', Fo(70), PALE, a, sw=3)
        alpha_text(im, (W / 2, 390), '経験の長さと 関係なし', Fo(110), BLUE, appear(t, at('face2', '経験', pre)), sw=4)
        ts = at('face2', '知らない人', pre)
        if t > ts:
            b = appear(t, ts); person(im, 700, 720, 300, SIL, b); idcard(im, 1220, 690, 250, b)
            alpha_text(im, (960, 700), '⇄', Fo(120), WHITE, b, sw=3)
            fact(im, '知らない人の顔と 写真 → プロでも 難しい', appear(t, at('face2', 'プロでも', pre)), W / 2 - 560, 960, 54, WHITE, ACC)
        return finish(im, gt, cur=1, src='出典：White ほか（2014）PLOS ONE')
    im = base('nt1.jpg', t - tp, Tt - tp, 0.35, z0=1.05, z1=1.15, blur=4)
    alpha_text(im, (W / 2, 240), '手配写真の顔は 撮った日のまま', Fo(76), WHITE, appear(t, tp), sw=4)
    ty = at('face2', '何年も', pre); u = fade((t - ty) / 4.0) if t > ty else 0.0
    yrs = int(round(15 * u))
    idcard(im, 700, 600, 420, 1.0, age=u * 0.9)
    alpha_text(im, (1300, 520), f'{yrs}年後', Fo(150), BLUE if yrs < 10 else ACC, appear(t, ty), sw=5)
    alpha_text(im, (1300, 700), '人は 年をとって 顔が変わる', Fo(56), PALE, appear(t, at('face2', '年をとって', pre)), sw=3)
    return finish(im, gt, caption=CAP['nt1.jpg'], cur=1, img=True)
def reticle(im, x, y, r, a, col=BLUE):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); c = col + (int(230 * a),)
    d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=4)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): d.line((x + dx * r * 0.7, y + dy * r * 0.7, x + dx * r * 1.25, y + dy * r * 1.25), fill=c, width=4)
def s_mita(t, Tt, gt, pre):
    im = base('sb4.jpg', t, Tt, 0.45, z0=1.05, z1=1.2, cx0=0.45, cx1=0.55, blur=6)
    alpha_text(im, (W / 2, 210), '顔を覚える 専門の捜査', Fo(72), PALE, appear(t, 0.1), sw=4)
    tm = at('mita', '見当たり', pre)
    if t > tm: alpha_text(im, (W / 2, 340), '見当たり捜査', Fo(130), BLUE, appear(t, tm), sw=5)
    tk = at('mita', 'たくさんの', pre)
    if t > tk:
        a = appear(t, tk)
        for i in range(6): idcard(im, 260 + i * 120, 520, 140, appear(t, tk + i * 0.15, 0.3))
        alpha_text(im, (560, 660), '手配写真の特徴を 覚える', Fo(48), WHITE, a, sw=3)
    te = at('mita', '駅や', pre)
    if t > te:
        for k in range(3):
            ph_ = gt * 0.6 + k * 2.1; x = 1250 + 380 * math.sin(ph_); y = 600 + 120 * math.sin(ph_ * 1.3 + k)
            reticle(im, x, y, 70, appear(t, te + k * 0.3))
        alpha_text(im, (1350, 820), '人ごみの中から 探す', Fo(56), WHITE, appear(t, te), sw=3)
    tw = at('mita', '警察白書', pre)
    if t > tw: fact(im, '2013年：14の都道府県警察に 専門の班', appear(t, tw), W / 2 - 560, 960, 54, WHITE, CYAN)
    return finish(im, gt, caption=CAP['sb4.jpg'], cur=1, src='出典：平成26年 警察白書（コラム「見当たり捜査」）')
def s_rh2(t, Tt, gt, pre):
    im = base('nt1.jpg', t, Tt, 0.4, z0=1.2, z1=1.3, blur=3)
    alpha_text(im, (W / 2, 360), '捜査員の目の数は 限られている', Fo(80), WHITE, appear(t, 0.1), sw=4)
    tz = at('rh2', '大事に', pre)
    if t > tz:
        alpha_text(im, (W / 2, 560), '大事になるのは', Fo(70), PALE, appear(t, tz), sw=3)
        alpha_text(im, (W / 2, 720), '時間 と あなたの目', Fo(130), BLUE, appear(t, at('rh2', '時間と', pre)), sw=5)
    return finish(im, gt, caption=CAP['nt1.jpg'], cur=2)
def s_jikou(t, Tt, gt, pre):
    im = base('nt3.jpg', t, Tt, 0.35, z0=1.0, z1=1.1, blur=2)
    alpha_text(im, (90, 170), 'まず 時間', Fo(90), BLUE, appear(t, 0.1), anchor='lm', sw=4)
    d = ImageDraw.Draw(im, 'RGBA'); y = 560; x0 = 160; x25 = 1000
    tb = at('jikou', 'それまで', pre); t10 = at('jikou', '二〇一〇年', pre); tn = at('jikou', 'いまは', pre)
    if t > t10: fact(im, '2010年 法律が変わった', appear(t, t10), 90, 330, 56, WHITE, CYAN)
    if t > t10 + 1.5:
        a = appear(t, t10 + 1.5); u = ease((t - t10 - 1.5) / 1.5)
        d.rounded_rectangle((x0, y - 30, x0 + (x25 - x0) * u, y + 30), 14, fill=GREY + (int(220 * a),))
        alpha_text(im, (x0, y - 80), '以前：殺人の時効', Fo(46), PALE, a, anchor='lm', sw=2)
        if t > tb: alpha_text(im, (x25 + 30, y), '25年で 終わり', Fo(60), WHITE, appear(t, tb), anchor='lm', sw=3)
    tz = at('jikou', '時効が', pre)
    if t > tz:
        a = appear(t, tz); y2 = 800; u = (t - tz) * 380
        d.rounded_rectangle((x0, y2 - 34, min(W + 50, x0 + 300 + u), y2 + 34), 14, fill=BLUE + (int(235 * a),))
        alpha_text(im, (x0, y2 - 86), 'いま：命をうばう とくに重い罪', Fo(46), PALE, a, anchor='lm', sw=2)
        alpha_text(im, (1350, y2 + 110), '時効なし ─ 捜査は 続く', Fo(64), WHITE, appear(t, tn), sw=3)
    return finish(im, gt, caption=CAP['nt3.jpg'], cur=2, src='出典：警察庁 犯罪被害者白書（2011）コラム「公訴時効制度の改正について」')
def s_reward(t, Tt, gt, pre):
    im = base('kb2.jpg', t, Tt, 0.5, z0=1.15, z1=1.25, cx0=0.5, cy0=0.45, cx1=0.5, cy1=0.42)
    band(im, 0, H, 0.35)
    alpha_text(im, (90, 170), 'そして あなたの目', Fo(84), BLUE, appear(t, 0.1), anchor='lm', sw=4)
    ts = at('reward', '警察庁には', pre)
    if t > ts: fact(im, '2007年〜　捜査特別報奨金', appear(t, ts), 90, 330, 58, WHITE, CYAN)
    ti = at('reward', '逮捕に', pre)
    if t > ti: alpha_text(im, (90, 470), '逮捕につながる 有力な情報を寄せた人へ', Fo(48), PALE, appear(t, ti), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); sc = 1.25
    t3 = at('reward', '原則', pre); t10 = at('reward', 'とくに', pre)
    if t > t3:
        u = ease((t - t3) / 1.2); d.rounded_rectangle((110, 600, 110 + 300 * sc * u, 700), 16, fill=BLUE + (235,))
        alpha_text(im, (110 + 300 * sc * u + 30, 650), '原則 300万円まで', Fo(60), WHITE, appear(t, t3), anchor='lm', sw=3)
    if t > t10:
        u = ease((t - t10) / 1.6); d.rounded_rectangle((110, 760, 110 + 1000 * sc * u, 860), 16, fill=ACC + (235,))
        alpha_text(im, (110 + min(1000 * sc * u, 1000 * sc) - 20, 810), 'とくに必要なとき 1,000万円まで', Fo(56), WHITE, appear(t, t10 + 1.2), anchor='rm', sw=3)
    return finish(im, gt, caption=CAP['kb2.jpg'], cur=2, src='出典：警察庁「捜査特別報奨金制度の実施」')
def card(im, x, y, w, h, no, txt, a, col=BLUE):
    if a <= 0.01: return
    L = Image.new('RGBA', (int(w) + 40, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 22, fill=(8, 12, 22, 220), outline=col + (255,), width=4)
    d.ellipse((44, 20 + h / 2 - 40, 124, 20 + h / 2 + 40), fill=col + (255,)); d.text((84, 20 + h / 2), str(no), font=BE(72), fill=(20, 20, 20, 255), anchor='mm')
    d.text((156, 20 + h / 2), txt, font=Fo(int(h * 0.34)), fill=PALE + (255,), anchor='lm')
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (int(x - 20 + (1 - a) * 40), int(y - 20)), L)
def s_matome(t, Tt, gt, pre):
    tm = at('matome', 'もし', pre)
    if t < tm:
        im = base('st1.jpg', t, tm, 0.35, z0=1.1, z1=1.2, blur=4)
        alpha_text(im, (W / 2, 140), 'なぜ 何年も 見つからない？', Fo(80), WHITE, appear(t, 0.1), sw=4)
        card(im, 200, 270, 1500, 140, 1, '19万人に 1人という 数', appear(t, at('matome', '十九万人', pre)))
        card(im, 200, 450, 1500, 140, 2, 'プロでも 7回に1回 顔をまちがえる', appear(t, at('matome', 'プロでも', pre)), ACC)
        card(im, 200, 630, 1500, 140, 3, 'だから 見る人が増えるほど 手がかりが増える', appear(t, at('matome', 'だからこそ', pre)), CYAN)
        return finish(im, gt, caption=CAP['st1.jpg'])
    im = base('kb2.jpg', t - tm, Tt - tm, 0.45, z0=1.0, z1=1.1)
    band(im, 0, H, 0.3)
    alpha_text(im, (W / 2, 300), '似た人を 見かけたら', Fo(100), WHITE, appear(t, tm), sw=5)
    alpha_text(im, (W / 2, 500), '近くの 警察署へ', Fo(130), BLUE, appear(t, at('matome', '近くの', pre)), sw=5)
    alpha_text(im, (W / 2, 720), '緊急のときは 110番', Fo(120), ACC, appear(t, at('matome', '緊急', pre)), sw=5)
    alpha_text(im, (W / 2, 860), '自分で追いかけたり 声をかけたりしないでください', Fb(40), PALE, appear(t, at('matome', '緊急', pre) + 0.8), sw=2)
    return finish(im, gt, caption=CAP['kb2.jpg'])
def s_outro(t, Tt, gt, pre):
    im = base('sb1.jpg', t, Tt, 0.4, z0=1.0, z1=1.1, blur=6)
    alpha_text(im, (W / 2, 300), '駅や 交番の 手配ポスター', Fo(84), PALE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 480), 'じっくり 見たこと ある？', Fo(120), BLUE, appear(t, at('outro', 'じっくり', pre)), sw=5)
    alpha_text(im, (W / 2, 720), 'コメントで 教えてください！', Fo(80), WHITE, appear(t, at('outro', 'コメント', pre)), sw=4)
    return finish(im, gt, caption=CAP['sb1.jpg'])
def endscreen(im, t, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA')
    fw = int(W * 0.45); fh = int(fw * 9 / 16); fx = int(W * 0.08); fy = int((H - fh) / 2)
    d.rounded_rectangle((fx - 4, fy - 4, fx + fw + 4, fy + fh + 4), 16, outline=BLUE + (int(255 * a),), width=6)
    d.rounded_rectangle((fx, fy, fx + fw, fy + fh), 12, fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (fx, fy - 60), '次に見るならコレ ▶', Fo(64), PALE, a, anchor='lm')
    r = int(H * 0.25 / 2); ccx = int(W * 0.76); ccy = int(H / 2); rr = r + 6 + 4 * math.sin(t * 2.5)
    d.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=BLUE + (int(255 * a),), width=6); d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (ccx, ccy + r + 70), 'チャンネル登録', Fo(60), PALE, a)
    alpha_text(im, (W / 2, H - 70), 'ご視聴ありがとうございました', Fb(34), GREY, a, sw=0)
def s_end(t, Tt, gt, pre):
    im = base('iss073e0918643.jpg', t, Tt, 0.4, z0=1.2, z1=1.3, blur=8); im = vignette(im, 0.6)
    endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('intro', s_intro, 0.3, 0.6), ('r1', s_r1, 0.3, 0.8), ('r2', s_r2, 0.3, 1.6), ('rh1', s_rh1, 0.3, 0.6), ('face', s_face, 0.3, 1.0),
         ('face2', s_face2, 0.3, 0.8), ('mita', s_mita, 0.3, 0.8), ('rh2', s_rh2, 0.3, 0.6), ('jikou', s_jikou, 0.3, 0.8), ('reward', s_reward, 0.3, 1.0), ('matome', s_matome, 0.3, 1.2), ('outro', s_outro, 0.3, 1.0)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k, fn, pre, post in ORDER:
        Tt = pre + D[k] + post + 0.4; out.append((k, fn, pre, off, Tt)); off += Tt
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
