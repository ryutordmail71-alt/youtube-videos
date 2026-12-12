"""最強生物決定戦（陸の猛獣16頭トーナメント）：本編の場面（python3 lscn.py main [still [keys]] / main 0|1 / main chap）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
from prnd import Fo, Fb, BE, GREY, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
G = '/home/claude/lbt'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 84, 64); CY = (120, 220, 255); WHITE = (245, 246, 250); SIL = (200, 205, 215); DIM = (120, 124, 135)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は大きなオスの目安。勢いポイント＝体重〔トン〕×速さ〔時速km〕）'
R.PH = f'{G}/ph'
CAP = json.load(open(f'{G}/ph/caps.json'))
def credit(name): return CAP.get(name, '')
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, caption=None, src=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 210, H - 44), caption, font=Fb(22), fill=(225, 228, 235), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(22), fill=(205, 208, 218), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 175, H - 12), NOTE, font=Fb(19), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.8, **kw):
    kw.setdefault('blue', 0.04); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC, fill=(8, 10, 16)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
_SL = {}
def shade_left(im, a=1.0):
    k = round(a, 2)
    if k not in _SL:
        g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
        for x in range(0, 1300, 10): gd.rectangle((x, 0, x + 10, H), fill=int(175 * k * (1 - x / 1300) ** 1.3))
        _SL[k] = g
    im.paste((0, 0, 0), (0, 0), _SL[k])
NM = {k: v[0] for k, v in C.A.items()}
MIDX = {m[0]: i for i, m in enumerate(C.MATCHES)}
def progress(im, done, a=1.0):
    """右上：15試合の進み具合（あと○試合）"""
    d = ImageDraw.Draw(im, 'RGBA'); x0, y = 1290, 52; step = 30
    for i in range(15):
        x = x0 + i * step + (14 if i >= 8 else 0) + (14 if i >= 12 else 0) + (14 if i >= 14 else 0)
        r = 9 if i == done else 7
        col = ACC if i == done else ((110, 115, 128) if i < done else (235, 238, 245))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(240 * a),))
    left = 15 - done
    alpha_text(im, (x0 + 7.6 * step, y + 42), f'優勝まで あと{left}試合' if left > 1 else 'いよいよ決勝', Fb(26), CY, a, sw=2)
# ---- 写真パネル ----
_GR = {}
def panel(im, name, x, y, w, h, t, Tt, lose=0.0, z=(1.0, 1.1), cx=(0.5, 0.5)):
    src = kb(name, w, h, t / max(Tt, 1), z0=z[0], z1=z[1], cx0=cx[0], cx1=cx[1], bright=0.92, blue=0.0, over=1.12)
    if lose > 0.01:
        g = ImageEnhance.Brightness(ImageEnhance.Color(src).enhance(0.0)).enhance(0.45); src = Image.blend(src, g, min(1, lose))
    im.paste(src, (x, y))
def stamp(im, x, y, txt, col, a, size=110, rot=-8):
    if a <= 0.01: return
    f = Fo(size); tw = f.getbbox(txt)[2] + 70; th = int(size * 1.5)
    L = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((4, 4, tw - 4, th - 4), 18, outline=col + (255,), width=10, fill=(0, 0, 0, 120)); d.text((tw / 2, th / 2), txt, font=f, fill=col + (255,), anchor='mm')
    s = 1.6 - 0.6 * ease(a * 1.5); L = L.resize((int(tw * s), int(th * s))).rotate(rot, expand=True, resample=Image.BICUBIC)
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, a * 1.5))))
    im.paste(L, (int(x - L.width / 2), int(y - L.height / 2)), L)
def vs_badge(im, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy = 960, 395; r = 74
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=(255, 255, 255, int(235 * a))); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 22, 30, int(255 * a)))
    alpha_text(im, (cx, cy + 4), 'VS', BE(110), WHITE, a, sw=0)
def stat_row(im, y, label, va, vb, sa, sb, a, g, note_a='', note_b=''):
    """中央から左右へ伸びる棒。va/vb：値、sa/sb：表示文字"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); mx = max(va, vb); L = 440
    la = max(8, L * (va / mx) * g) if va > 0 else 8; lb = max(8, L * (vb / mx) * g) if vb > 0 else 8
    ca = ACC if va > vb else (SIL if va == vb else DIM); cb = CY if vb > va else (SIL if va == vb else DIM)
    d.rounded_rectangle((960 - 120 - la, y - 24, 960 - 120, y + 24), 10, fill=ca + (int(255 * a),))
    d.rounded_rectangle((960 + 120, y - 24, 960 + 120 + lb, y + 24), 10, fill=cb + (int(255 * a),))
    alpha_text(im, (960, y), label, Fo(40), WHITE, a, sw=0)
    alpha_text(im, (960 - 140 - la, y), sa, Fo(46), ca if va >= vb else (210, 212, 220), a, anchor='rm', sw=3)
    alpha_text(im, (960 + 140 + lb, y), sb, Fo(46), cb if vb >= va else (210, 212, 220), a, anchor='lm', sw=3)
    if note_a: alpha_text(im, (960 - 140 - la, y + 38), note_a, Fb(22), GREY, a, anchor='rm', sw=2)
    if note_b: alpha_text(im, (960 + 140 + lb, y + 38), note_b, Fb(22), GREY, a, anchor='lm', sw=2)
MCAP = {   # 勝ったあとに出す一言（ナレーションの要点）
 'm1': 'オオカミは 群れで狩る動物', 'm2': '森の記録では トラの勝ち（前の動画）', 'm3': '体重は 9倍の差', 'm4': '世界最大のトカゲ でも時速18km',
 'm5': 'ゴリラの速さは 目安', 'm6': 'カバは 陸でも時速35km', 'm7': '体重は ホッキョクグマが2倍以上', 'm8': '速さは2.5倍 でも体重は46倍',
 'm9': '体重 15倍の差', 'm10': '体重も速さも キリンが上', 'm11': 'この大会 いちばんの接戦', 'm12': '肉食の動物は ここで0頭に',
 'm13': '速さはキリン 体重はゾウが5倍', 'm14': '速さも体重も サイが上', 'm15': '差をつけたのは 体重',
}
MCAP2 = {'m2': ('待ちぶせ', 'トラは 待ちぶせで勝つ動物'), 'm4': ('勢いポイントは、十六頭', '勢いポイント 16頭で最小'), 'm5': ('スイギュウは', 'スイギュウは ライオンの群れにも立ち向かう'),
         'm7': ('百獣の王ライオン', '百獣の王 1回戦で敗退'), 'm8': ('速さだけ', '速さだけでは 勝てない')}
def s_match(key):
    _, rnd, no, a, b = C.MATCHES[MIDX[key]]; A, B = C.A[a], C.A[b]; w = C.win(a, b); idx = MIDX[key]
    def fn(t, Tt, gt, pre):
        tw_ = at(key, '体重は', pre); ts = at(key, '速さは', pre); tp = at(key, '勢いポイントは', pre); tv = at(key, '勝ったのは', pre)
        sw2 = t > tv + 3.0
        im = R.darkbg(W, H, (20, 24, 34)).copy()
        lose_a = appear(t, tv + 0.4, 0.6) if w != a else 0; lose_b = appear(t, tv + 0.4, 0.6) if w != b else 0
        pa = A[7][1] if sw2 else A[7][0]; pb = B[7][1] if sw2 else B[7][0]
        t0 = tv + 3.0 if sw2 else 0; T0 = Tt - t0 if sw2 else tv + 3.0
        panel(im, pa, 40, 150, 880, 500, t - t0, T0, lose_a, z=(1.02, 1.12), cx=(0.52, 0.48))
        panel(im, pb, 1000, 150, 880, 500, t - t0, T0, lose_b, z=(1.02, 1.12), cx=(0.48, 0.52))
        d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((40, 150, 920, 650), outline=ACC + (255,), width=6); d.rectangle((1000, 150, 1880, 650), outline=CY + (255,), width=6)
        # 名前
        for (x, nm, col, an) in ((60, A[0], ACC, 'ls'), (1860, B[0], CY, 'rs')):
            sz = 76 if len(nm) <= 6 else 62 if len(nm) <= 8 else 54
            alpha_text(im, (x, 630), nm, Fo(sz), WHITE, appear(t, 0.3 if x < 960 else 0.9), anchor=an, sw=4)
        vs_badge(im, appear(t, 0.6))
        # 見出し
        alpha_text(im, (50, 70), rnd if rnd == '決勝' else f'{rnd}  第{no}試合', Fo(64 if rnd == '決勝' else 54), ACC if rnd == '決勝' else WHITE, appear(t, 0.0), anchor='lm', sw=3)
        progress(im, idx)
        # 3つの勝負
        box(im, 40, 672, 1840, 340, appear(t, tw_ - 0.3, 0.4), col=(90, 96, 110))
        stat_row(im, 728, '体重', A[1], B[1], A[3], B[3], appear(t, tw_, 0.4), ease((t - tw_ - 0.1) / 1.0))
        stat_row(im, 840, '速さ', A[2], B[2], f'時速{A[2]}km', f'時速{B[2]}km', appear(t, ts, 0.4), ease((t - ts - 0.1) / 1.0), A[8], B[8])
        stat_row(im, 952, '勢い', C.pts(a), C.pts(b), C.pstr(a), C.pstr(b), appear(t, tp, 0.4), ease((t - tp - 0.1) / 1.0))
        if t > tv:
            stamp(im, 480 if w == a else 1440, 380, 'WIN', ACC if w == a else CY, appear(t, tv, 0.35))
        tc = tv + 2.2
        if t > tc:
            cap = MCAP[key]
            if key in MCAP2 and t > at(key, MCAP2[key][0], pre) - 0.2: cap = MCAP2[key][1]; tc = at(key, MCAP2[key][0], pre) - 0.2
            f = Fo(50); cw = f.getbbox(cap)[2] + 80; ca = appear(t, tc, 0.4)
            box(im, 960 - cw / 2, 520, cw, 96, ca, col=(255, 255, 255)); alpha_text(im, (960, 568), cap, f, WHITE, ca, sw=0)
        return finish(im, caption=credit(pa).replace('写真：', '写真 左：') + '　' + credit(pb).replace('写真：', '右：'), src=None)
    return fn
# ---- トーナメント表 ----
_TH = {}
def thumb(name, w, h, bright=0.95, circle=False):
    k = (name, w, h, bright, circle)
    if k not in _TH:
        im = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.0, over=1.0).copy()
        if circle:
            m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse((0, 0, w - 1, h - 1), fill=255); im.putalpha(m)
        _TH[k] = im
    return _TH[k]
def winners_upto(n):
    """最初の n 試合の勝者・敗者"""
    out = {}
    for m in C.MATCHES[:n]: out[m[0]] = C.win(m[3], m[4])
    return out
# 1回戦の並び（表の上から）：左 m1〜m4、右 m5〜m8
LEFT = [x for m in C.R1[:4] for x in m]; RIGHT = [x for m in C.R1[4:] for x in m]
def bracket(im, done, a=1.0, hi=None, top=150, bot=1010):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); wn = winners_upto(done); lost = set()
    for m in C.MATCHES[:done]: lost.add(m[4] if wn[m[0]] == m[3] else m[3])
    ys = [top + (bot - top) * (i + 0.5) / 8 for i in range(8)]
    def line(p, q, col, wd=5): d.line((p, q), fill=col + (int(255 * a),), width=wd)
    for side, arr in ((0, LEFT), (1, RIGHT)):
        sg = 1 if side == 0 else -1; X0 = 60 if side == 0 else W - 60
        for i, k in enumerate(arr):
            y = ys[i]; ph = C.A[k][7][0]; tw = 84
            th_ = thumb(ph, tw, tw, 0.95 if k not in lost else 0.35, circle=True)
            px = X0 if side == 0 else X0 - tw
            if a < 1: th2 = th_.copy(); th2.putalpha(th_.getchannel('A').point(lambda v: int(v * a))); im.paste(th2, (int(px), int(y - tw / 2)), th2)
            else: im.paste(th_, (int(px), int(y - tw / 2)), th_)
            nm = C.A[k][0]; col = WHITE if k not in lost else (110, 114, 124)
            if hi and k in hi: col = ACC
            nx = X0 + sg * (tw + 14)
            alpha_text(im, (nx, y), nm, Fo(30 if len(nm) <= 6 else 25), col, a, anchor='lm' if side == 0 else 'rm', sw=2)
        # 線：R1→QF→SF→F
        cols = [370, 490, 610, 730]
        def X(c): return c if side == 0 else W - c
        mk = ['m1', 'm2', 'm3', 'm4'] if side == 0 else ['m5', 'm6', 'm7', 'm8']
        qk = ['m9', 'm10'] if side == 0 else ['m11', 'm12']; sk = 'm13' if side == 0 else 'm14'
        def clr(k_): return ACC if (k_ in wn) else (90, 95, 108)
        for j in range(4):
            y1, y2 = ys[2 * j], ys[2 * j + 1]; ym = (y1 + y2) / 2
            for yy, kk in ((y1, arr[2 * j]), (y2, arr[2 * j + 1])):
                c_ = ACC if wn.get(mk[j]) == kk else (90, 95, 108); line((X(cols[0] - 20), yy), (X(cols[0] + 40), yy), c_); line((X(cols[0] + 40), yy), (X(cols[0] + 40), ym), c_)
        for j in range(2):
            ya = (ys[4 * j] + ys[4 * j + 1]) / 2; yb = (ys[4 * j + 2] + ys[4 * j + 3]) / 2; ym = (ya + yb) / 2
            for yy, mm in ((ya, mk[2 * j]), (yb, mk[2 * j + 1])):
                c_ = ACC if (mm in wn and wn.get(qk[j]) == wn[mm]) else (90, 95, 108)
                line((X(cols[0] + 40), yy), (X(cols[1] + 60), yy), c_); line((X(cols[1] + 60), yy), (X(cols[1] + 60), ym), c_)
        ya = (ys[1] + ys[2]) / 2 * 0 + (ys[0] + ys[3]) / 2; yb = (ys[4] + ys[7]) / 2; ym = (ya + yb) / 2
        for yy, qq in ((ya, qk[0]), (yb, qk[1])):
            c_ = ACC if (qq in wn and wn.get(sk) == wn[qq]) else (90, 95, 108)
            line((X(cols[1] + 60), yy), (X(cols[2] + 90), yy), c_); line((X(cols[2] + 90), yy), (X(cols[2] + 90), ym), c_)
        c_ = ACC if (sk in wn and wn.get('m15') == wn[sk]) else (90, 95, 108)
        line((X(cols[2] + 90), (top + bot) / 2), (X(860), (top + bot) / 2), c_)
        # 勝ち上がった動物の名前（線の上に小さく）
        for kk, xx, yy in [(mk[0], cols[0] + 40, (ys[0] + ys[1]) / 2), (mk[1], cols[0] + 40, (ys[2] + ys[3]) / 2), (mk[2], cols[0] + 40, (ys[4] + ys[5]) / 2), (mk[3], cols[0] + 40, (ys[6] + ys[7]) / 2),
                           (qk[0], cols[1] + 60, (ys[0] + ys[3]) / 2), (qk[1], cols[1] + 60, (ys[4] + ys[7]) / 2), (sk, cols[2] + 90, (top + bot) / 2)]:
            if kk in wn:
                ph = C.A[wn[kk]][7][0]; tw = 56; th_ = thumb(ph, tw, tw, 0.95, circle=True); im.paste(th_, (int(X(xx) - tw / 2), int(yy - tw / 2)), th_)
    if 'm15' in wn:
        ph = C.A[wn['m15']][7][0]; tw = 200; th_ = thumb(ph, tw, tw, 1.0, circle=True)
        d.ellipse((960 - 110, (top + bot) / 2 - 110, 960 + 110, (top + bot) / 2 + 110), fill=ACC + (int(255 * a),)); im.paste(th_, (860, int((top + bot) / 2 - 100)), th_)
        alpha_text(im, (960, (top + bot) / 2 + 150), '優勝 ' + C.A[wn['m15']][0], Fo(48), ACC, a, sw=3)
    else:
        alpha_text(im, (960, (top + bot) / 2), '優勝', Fo(70), (150, 155, 168), a, sw=3)
# ---- その他の場面 ----
def s_hook(t, Tt, gt, pre):
    tc = at('hook', '優勝する', pre); tj = at('hook', 'じつは', pre); tn = at('hook', 'なぜ', pre)
    if t < tj:
        im = R.darkbg(W, H, (20, 24, 34)).copy()
        panel(im, 'ele3.jpg', 0, 0, 960, H, t, tj, z=(1.05, 1.15)); panel(im, 'hok1.jpg', 960, 0, 960, H, t, tj, z=(1.05, 1.15))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 330), fill=(0, 0, 0, 150)); d.line((960, 330, 960, H), fill=(255, 255, 255, 230), width=8)
        alpha_text(im, (W / 2, 110), '陸の猛獣16頭 トーナメント', Fo(84), WHITE, 1.0 if t < 0.3 else appear(t, 0.0, 0.2), sw=4)
        alpha_text(im, (W / 2, 240), '優勝は どっち？', Fo(96), ACC, 1.0, sw=5)
        alpha_text(im, (480, 960), 'ゾウ？', Fo(130), WHITE, appear(t, at('hook', 'ゾウ', pre), 0.3), sw=6)
        alpha_text(im, (1440, 960), 'ヒグマ？', Fo(130), WHITE, appear(t, at('hook', 'ヒグマ', pre), 0.3), sw=6)
        vs_badge(im, 1.0)
        return finish(im, caption=credit('ele3.jpg').replace('写真：', '写真 左：') + '　' + credit('hok1.jpg').replace('写真：', '右：'))
    im = R.darkbg(W, H, (20, 24, 34)).copy(); cats = ['tig', 'lio', 'jag', 'che']
    for i, k in enumerate(cats):
        a = appear(t, tj + 0.3 + i * 0.35, 0.4); x = 60 + i * 455; y = 300
        if a > 0:
            ph = C.A[k][7][0]; th_ = thumb(ph, 430, 430, 0.95)
            im.paste(Image.blend(Image.new('RGB', th_.size), th_, a), (x, y))
            alpha_text(im, (x + 215, y + 470), C.A[k][0], Fo(48), WHITE, a, sw=3)
    alpha_text(im, (W / 2, 140), 'ネコの仲間の猛獣は…', Fo(90), WHITE, appear(t, tj, 0.4), sw=4)
    ta = at('hook', '一回戦で', pre)
    if t > ta:
        stamp(im, W / 2, 520, '4頭とも 1回戦で負け', ACC, appear(t, ta, 0.4), size=96, rot=-5)
    if t > tn: alpha_text(im, (W / 2, 900), 'なぜ？ 答えは この動画で', Fo(64), CY, appear(t, tn, 0.4), sw=3)
    return finish(im, src='写真：iNaturalist（クレジットは説明欄）')
def s_sting(t, Tt, gt, pre): return ST.sting(min(t, ST.DUR - 1e-3), None, W, H)
def s_rule(t, Tt, gt, pre):
    tf = at('rule', '体重と', pre); te = at('rule', 'たとえば', pre); tx = at('rule', 'ろくかける', pre); tn = at('rule', '数字は', pre); tk = at('rule', 'かむ力', pre)
    im = base('ele2.jpg', t, Tt, 0.55, z0=1.05, z1=1.18, cx0=0.6, cx1=0.62); shade_left(im, 0.95)
    alpha_text(im, (90, 150), 'ルールは 1つだけ', Fo(90), WHITE, appear(t, 0.1), anchor='lm', sw=4)
    a = appear(t, tf, 0.4)
    if a > 0:
        box(im, 70, 250, 1300, 170, a, col=CY); alpha_text(im, (110, 335), '勢いポイント ＝ 体重（トン）× 速さ（時速km）', Fo(54), WHITE, a, anchor='lm', sw=0)
        alpha_text(im, (110, 470), '大きいほうが 勝ち', Fo(60), CY, appear(t, at('rule', '大きいほう', pre)), anchor='lm', sw=3)
    if t > te:
        alpha_text(im, (110, 600), 'アフリカゾウ  6トン × 時速40km', Fo(60), WHITE, appear(t, te, 0.4), anchor='lm', sw=3)
    if t > tx:
        alpha_text(im, (110, 720), '＝ 240', Fo(110), ACC, appear(t, tx, 0.4), anchor='lm', sw=4)
    if t > tn:
        alpha_text(im, (110, 860), '数字：動物園・研究の資料にある 大きなオスの目安', Fo(40), SIL, appear(t, tn, 0.4), anchor='lm', sw=3)
    if t > tk:
        alpha_text(im, (110, 940), 'かむ力・きばは 比べない', Fo(48), WHITE, appear(t, tk, 0.4), anchor='lm', sw=3)
    return finish(im, caption=credit('ele2.jpg'))
def s_brk(t, Tt, gt, pre):
    im = R.darkbg(W, H, (20, 24, 34)).copy()
    alpha_text(im, (W / 2, 70), '組み合わせ（体重の重い順に 1番と16番、2番と15番…）', Fo(46), WHITE, appear(t, 0.1), sw=3)
    bracket(im, 0, appear(t, 0.2, 0.6))
    return finish(im, src='写真：iNaturalist（クレジットは説明欄）')
def s_sum1(t, Tt, gt, pre):
    im = R.darkbg(W, H, (20, 24, 34)).copy()
    tc = at('sum1', 'トラ', pre); tl = at('sum1', 'ここから', pre)
    if t < tl:
        alpha_text(im, (W / 2, 120), '1回戦が終わって…', Fo(84), WHITE, appear(t, 0.1), sw=4)
        for i, (k, cue) in enumerate([('tig', 'トラ'), ('lio', 'ライオン'), ('jag', 'ジャガー'), ('che', 'チーター')]):
            a = appear(t, at('sum1', cue, pre), 0.4); x = 60 + i * 455; y = 260
            if a > 0:
                th_ = thumb(C.A[k][7][1], 430, 430, 0.95); g = ImageEnhance.Brightness(ImageEnhance.Color(th_).enhance(0)).enhance(0.5)
                im.paste(Image.blend(th_, g, appear(t, at('sum1', cue, pre) + 0.5, 0.5)), (x, y))
                alpha_text(im, (x + 215, y + 470), C.A[k][0], Fo(48), WHITE, a, sw=3)
                stamp(im, x + 215, y + 215, '敗退', ACC, appear(t, at('sum1', cue, pre) + 0.4, 0.3), size=80)
        if t > at('sum1', 'ネコの', pre): alpha_text(im, (W / 2, 900), 'ネコの仲間は 全員 1回戦で負け', Fo(70), ACC, appear(t, at('sum1', 'ネコの', pre)), sw=4)
        return finish(im, src='写真：iNaturalist（クレジットは説明欄）')
    bracket(im, 8, 1.0, hi={'tig', 'lio', 'jag', 'che'})
    alpha_text(im, (W / 2, 70), 'ここから先は もっと重い勝負', Fo(56), CY, appear(t, tl, 0.4), sw=3)
    return finish(im)
def s_best4(t, Tt, gt, pre):
    im = R.darkbg(W, H, (20, 24, 34)).copy(); tz = at('best4', 'じつは', pre); tm = at('best4', '肉食の', pre)
    alpha_text(im, (W / 2, 110), 'ベスト4', Fo(96), WHITE, appear(t, 0.1), sw=4)
    for i, (k, cue) in enumerate([('ele', 'ゾウ'), ('gir', 'キリン'), ('hip', 'カバ'), ('rhi', 'サイ')]):
        a = appear(t, at('best4', cue, pre), 0.4); x = 60 + i * 455; y = 230
        if a > 0:
            th_ = thumb(C.A[k][7][1], 430, 430, 0.95); im.paste(Image.blend(Image.new('RGB', th_.size), th_, a), (x, y))
            alpha_text(im, (x + 215, y + 470), C.A[k][0], Fo(48), WHITE, a, sw=3)
            if t > tz: stamp(im, x + 215, y + 380, '草食', (120, 230, 140), appear(t, tz + i * 0.25, 0.3), size=60, rot=0)
    if t > tm: alpha_text(im, (W / 2, 900), '肉食の猛獣は 0頭', Fo(84), ACC, appear(t, tm, 0.4), sw=4)
    return finish(im, src='写真：iNaturalist（クレジットは説明欄）')
def s_quiz(t, Tt, gt, pre):
    im = R.darkbg(W, H, (20, 24, 34)).copy(); tq = at('quiz', 'どちらが', pre)
    panel(im, 'ele2.jpg', 0, 0, 960, H, t, Tt, z=(1.05, 1.15)); panel(im, 'rhi3.jpg', 960, 0, 960, H, t, Tt, z=(1.05, 1.15))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 230), fill=(0, 0, 0, 160)); d.line((960, 230, 960, H), fill=(255, 255, 255, 230), width=8)
    alpha_text(im, (W / 2, 115), '決勝', Fo(120), ACC, appear(t, 0.0), sw=5)
    alpha_text(im, (480, 960), 'アフリカゾウ', Fo(90), WHITE, appear(t, 0.3), sw=5); alpha_text(im, (1440, 960), 'シロサイ', Fo(90), WHITE, appear(t, 0.8), sw=5)
    vs_badge(im)
    if t > tq: alpha_text(im, (W / 2, 640), '予想してみて', Fo(90), WHITE, appear(t, tq, 0.4), sw=5)
    progress(im, 14)
    return finish(im, caption=credit('ele2.jpg').replace('写真：', '写真 左：') + '　' + credit('rhi3.jpg').replace('写真：', '右：'))
def s_champ(t, Tt, gt, pre):
    tr = at('champ', '陸で', pre)
    if t < tr + 0.8:
        im = base('ele3.jpg', t, Tt, 0.85, z0=1.05, z1=1.15); shade_left(im, 0.9)
        alpha_text(im, (90, 300), '優勝', Fo(150), ACC, appear(t, 0.0, 0.3), anchor='lm', sw=6)
        alpha_text(im, (90, 490), 'アフリカゾウ', Fo(120), WHITE, appear(t, 0.4, 0.3), anchor='lm', sw=5)
        alpha_text(im, (90, 640), '勢いポイント 240', Fo(70), CY, appear(t, 0.9, 0.3), anchor='lm', sw=3)
        return finish(im, caption=credit('ele3.jpg'))
    im = R.darkbg(W, H, (20, 24, 34)).copy(); bracket(im, 15, 1.0)
    alpha_text(im, (W / 2, 70), '陸でいちばん重い動物が いちばん強い', Fo(54), WHITE, appear(t, tr + 0.8, 0.4), sw=3)
    return finish(im)
def s_tane(t, Tt, gt, pre):
    tl = at('tane', '本物の', pre); tt = at('tane', 'トラは', pre); tc = at('tane', 'チーターは', pre); ts = at('tane', '肉食の動物の', pre)
    if t < tl:
        im = base('lio5.jpg', t, tl, 0.45, z0=1.1, z1=1.2, blur=4)
        alpha_text(im, (W / 2, 420), 'でも これは', Fo(90), WHITE, appear(t, 0.1), sw=4)
        alpha_text(im, (W / 2, 600), 'ぶつかる勢いだけの 単純なシミュレーション', Fo(70), CY, appear(t, 0.8), sw=4)
        return finish(im, credit('lio5.jpg'))
    if t < tt: p, txt, sub, tt0, T0 = 'lio1.jpg', 'ライオン', '群れで狩り（スイギュウやキリンも）', tl, tt - tl
    elif t < tc: p, txt, sub, tt0, T0 = 'tig3.jpg', 'トラ', '待ちぶせ', tt, tc - tt
    elif t < ts: p, txt, sub, tt0, T0 = 'che3.jpg', 'チーター', '速さで つかまえる', tc, ts - tc
    else:
        im = base('lio1.jpg', t - ts, Tt - ts, 0.4, z0=1.2, z1=1.3, blur=4)
        alpha_text(im, (W / 2, 380), '肉食の動物の強さは', Fo(84), WHITE, appear(t, ts), sw=4)
        alpha_text(im, (W / 2, 560), '重さではなく 作戦', Fo(120), ACC, appear(t, at('tane', '作戦', pre) - 0.6), sw=5)
        return finish(im, credit('lio1.jpg'))
    im = base(p, t - tt0, T0, 0.85, z0=1.03, z1=1.14); shade_left(im, 0.9)
    alpha_text(im, (90, 160), '本物の野生では', Fo(56), CY, 1.0, anchor='lm', sw=3)
    alpha_text(im, (90, 330), txt, Fo(130), WHITE, appear(t, tt0, 0.35), anchor='lm', sw=5)
    alpha_text(im, (90, 500), sub, Fo(70), ACC, appear(t, tt0 + 0.4, 0.35), anchor='lm', sw=4)
    return finish(im, credit(p))
def s_table(t, Tt, gt, pre):
    ts = at('table', '速さだけ', pre); tw = at('table', '体重だけ', pre); tk = at('table', '強さは', pre)
    im = R.darkbg(W, H, (20, 24, 34)).copy()
    alpha_text(im, (W / 2, 80), 'ルールを変えると 優勝も変わる', Fo(70), WHITE, appear(t, 0.1), sw=3)
    mode = 0 if t < tw else 1
    t0 = ts if mode == 0 else tw; a = appear(t, t0, 0.4)
    if a > 0:
        ks = sorted(C.A, key=lambda k: -(C.A[k][2] if mode == 0 else C.A[k][1]))[:8]
        mx = C.A[ks[0]][2 if mode == 0 else 1]; d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 190), '速さだけなら（上位8頭）' if mode == 0 else '体重だけなら（上位8頭）', Fo(54), CY, a, sw=3)
        for i, k in enumerate(ks):
            y = 280 + i * 88; v = C.A[k][2 if mode == 0 else 1]; L = 900 * v / mx * ease((t - t0 - 0.1 - i * 0.06) / 0.8)
            col = ACC if i == 0 else SIL
            th_ = thumb(C.A[k][7][0], 70, 70, 0.95, circle=True); im.paste(th_, (300, int(y - 35)), th_)
            alpha_text(im, (380, y), C.A[k][0], Fo(36), WHITE, a, anchor='lm', sw=0)
            d.rounded_rectangle((740, y - 26, 740 + max(8, L), y + 26), 10, fill=col + (int(255 * a),))
            lab = (f'時速{v}km' + ('（目安）' if C.A[k][8] == '目安' else '')) if mode == 0 else C.A[k][3]
            alpha_text(im, (760 + max(8, L), y), lab, Fo(36), col, a, anchor='lm', sw=2)
        alpha_text(im, (1500, 190), '優勝：' + C.A[ks[0]][0], Fo(54), ACC, appear(t, t0 + 1.0, 0.4), sw=3)
    if t > tk:
        box(im, 460, 975, 1000, 0.1, 0)
        alpha_text(im, (W / 2, 1000), '強さは ルールで決まる', Fo(56), ACC, appear(t, tk, 0.4), sw=3)
    return finish(im)
def s_outro(t, Tt, gt, pre):
    im = R.darkbg(W, H, (20, 24, 34)).copy(); tq = at('outro', '十六頭', pre)
    alpha_text(im, (W / 2, 110), 'あなたの予想は 当たった？', Fo(76), WHITE, appear(t, 0.1), sw=3)
    tw, th = 300, 169
    for i, k in enumerate(C.SEED):
        a = appear(t, tq + i * 0.05, 0.3)
        if a <= 0: continue
        x = 140 + (i % 4) * 420; y = 200 + (i // 4) * 195; im.paste(thumb(C.A[k][7][0], tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        alpha_text(im, (x + tw + 10, y + th - 20), C.A[k][0], Fo(26 if len(C.A[k][0]) < 7 else 22), WHITE, a, anchor='ls', sw=2) if False else alpha_text(im, (x + tw / 2, y + th - 22), C.A[k][0], Fo(28 if len(C.A[k][0]) < 7 else 24), WHITE, a, sw=3)
    alpha_text(im, (W / 2, 1000), '本当にいちばん強いのは？ コメントで教えてね', Fo(52), ACC, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('ele3.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
def s_intro(key):
    items = C.INTRO[:8] if key == 'intro1' else C.INTRO[8:]
    def fn(t, Tt, gt, pre):
        cues = [at(key, C.A[k][0], pre) for k, *_ in items]
        j = max([i for i, c in enumerate(cues) if t >= c - 0.6] or [0])
        k, n, line, _ = items[j]; t0 = cues[j] - 0.6 if j else 0; t1 = cues[j + 1] - 0.6 if j + 1 < len(cues) else Tt
        ph = C.A[k][7][0]; im = base(ph, t - t0, t1 - t0, 0.85, z0=1.03, z1=1.12, cx0=0.55, cx1=0.5); shade_left(im, 0.95)
        no = C.SEED.index(k) + 1; a = appear(t, t0 + 0.15, 0.35)
        alpha_text(im, (90, 200), f'エントリー {no}', Fo(56), CY, a, anchor='lm', sw=3)
        nm = C.A[k][0]; alpha_text(im, (90, 330), nm, Fo(120 if len(nm) <= 6 else 96), WHITE, a, anchor='lm', sw=5)
        alpha_text(im, (90, 470), line, Fo(56), ACC, appear(t, t0 + 0.5, 0.35), anchor='lm', sw=3)
        sp = f'時速{C.A[k][2]}km' + ('（' + C.A[k][8] + '）' if C.A[k][8] else '')
        alpha_text(im, (90, 600), f'体重 {C.A[k][3]}　速さ {sp}', Fo(50), WHITE, appear(t, t0 + 0.8, 0.35), anchor='lm', sw=3)
        # 下に16頭の列（いま紹介中を赤）
        d = ImageDraw.Draw(im, 'RGBA')
        for i, kk in enumerate(C.SEED):
            x = 110 + i * 106; y = 800; th_ = thumb(C.A[kk][7][0], 88, 88, 0.95 if kk == k else 0.55, circle=True); im.paste(th_, (x - 44, y - 44), th_)
            if kk == k: d.ellipse((x - 50, y - 50, x + 50, y + 50), outline=ACC + (255,), width=6)
            alpha_text(im, (x, y + 70), str(i + 1), BE(40), ACC if kk == k else (200, 204, 214), 1.0, sw=2)
        if key == 'intro2' and t < cues[0] - 0.6:
            alpha_text(im, (W / 2, 120), 'ここからは 肉食の猛獣', Fo(70), WHITE, appear(t, 0.1), sw=4)
        return finish(im, caption=credit(ph), src='数字：San Diego Zoo・Smithsonian・NPS・円山動物園 ほか（説明欄）')
    return fn
ORDER = [('hook', s_hook, 0.15, 0.4), ('sting', s_sting, 0.0, 0.0), ('rule', s_rule, 0.3, 0.6), ('intro1', s_intro('intro1'), 0.3, 0.6), ('intro2', s_intro('intro2'), 0.3, 0.6), ('brk', s_brk, 0.3, 0.8)]
UMA_POST = {'m7': 1.3, 'sum1': 0.0, 'm11': 1.3, 'best4': 1.3, 'champ': 1.3, 'm2': 1.2}
for m in C.MATCHES[:8]: ORDER.append((m[0], s_match(m[0]), 0.3, 0.7 + UMA_POST.get(m[0], 0)))
ORDER.append(('sum1', s_sum1, 0.3, 1.6))
for m in C.MATCHES[8:12]: ORDER.append((m[0], s_match(m[0]), 0.3, 0.8 + UMA_POST.get(m[0], 0)))
ORDER.append(('best4', s_best4, 0.3, 0.6 + 1.3))
for m in C.MATCHES[12:14]: ORDER.append((m[0], s_match(m[0]), 0.3, 0.8))
ORDER += [('quiz', s_quiz, 0.3, 1.6), ('m15', s_match('m15'), 0.3, 0.8), ('champ', s_champ, 0.3, 0.6 + 1.3), ('tane', s_tane, 0.3, 0.8), ('table', s_table, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
D['sting'] = ST.DUR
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
        only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
        for k, fn, pre, off, Tt in P:
            if only and k not in only: continue
            for j, u in enumerate((0.15, 0.4, 0.65, 0.92)):
                fn(Tt * u, Tt, off + Tt * u, pre).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', total); sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == 'chap':
        for k, fn, pre, off, Tt in P: print(f'{int(off // 60)}:{int(off % 60):02d}', k, round(off, 2), round(Tt, 2))
        print(total); sys.exit()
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
