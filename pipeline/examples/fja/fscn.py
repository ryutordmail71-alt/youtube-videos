"""富士山の灰が東京に積もる日：本編の場面（python3 fscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/fja/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, CYAN, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/fja'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
Mi = Fo   # 2026-11-30〜 明朝体は使わない。極太ゴシック
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（国の想定。将来の予測ではありません）'
SRC = '出典：内閣府「大規模噴火時の広域降灰対策検討WG報告」（2020）・「首都圏における広域降灰対策ガイドライン」（2025）'
RED = (240, 70, 70); ASH = (175, 172, 165); SILV = (205, 215, 230); ACC = (120, 200, 255)
CAP = {'shinjuku': '写真：新宿の高層ビルと富士山 Morio（CC BY-SA 3.0）', 'fuji_sp': '写真：宇宙から見た富士山 NASA（iss074e0459411）', 'fuji_night': '写真：NASA（iss074e0044445）',
       'tokyo_sp': '写真：宇宙から見た東京 NASA（iss073e0918643）', 'tokyo_night': '写真：夜の東京 NASA（iss064e023814）', 'yama': '写真：山手線 MaedaAkihiko（CC BY-SA 4.0）',
       'platform': '写真：東京駅のホーム heiwa4126（CC BY 2.0）', 'ins': '写真：送電線の碍子 Σ64（CC BY 3.0）', 'water': '写真：金町浄水場 Mayuno（CC BY-SA 3.0）',
       'dome': '写真：東京ドーム Syced（CC0）', 'shelf': '写真：パンが売り切れた棚 Syced（CC0）', 'rain': '写真：雨の東京 Romain Guy（CC0）',
       'road': '写真：夜の街のタクシー Stéphane Bureau Du Colombier（CC BY 3.0）', 'hoei': '写真：富士山の宝永火口 Alpsdake（CC BY-SA 4.0）', 'plume': '写真：桜島の噴煙 lumoplank（CC0）',
       'ashg': '写真：桜島の火山灰 Immanuelle（CC BY-SA 4.0）', 'sstreet': '写真：灰が積もった桜島の道 Immanuelle（CC BY-SA 4.0）', 'ashview': '写真：桜島 BirdsEyeLV（CC BY-SA 3.0）'}
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, cap=None, src=SRC, img=False):
    vignette(im, 0.4); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 24, 40), CAP[cap] + ('／イメージ' if img else ''), font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(22), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.6, **kw):
    kw.setdefault('blue', 0.25); return kb(name + '.jpg', W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=SILV, fa=215):
    if a <= 0.01: return
    ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x, y, x + w, y + h), 22, fill=(8, 10, 16, int(fa * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=50, col=PALE, bcol=SILV):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
_DK = {}
def dark(col=(16, 18, 24)):
    if col not in _DK: _DK[col] = R.darkbg(W, H, col)
    return _DK[col].copy()
def ptext(im, xy, t, f, fill, a=1.0, anchor='mm'):
    if a > 0.01: ImageDraw.Draw(im, 'RGBA').text(xy, t, font=f, fill=tuple(fill[:3]) + (int(255 * a),), anchor=anchor)
# ---------- 降る灰（粒の位置は時刻から計算）----------
_RNG = np.random.default_rng(5); PX_ = _RNG.random(420); PY_ = _RNG.random(420); PS_ = _RNG.random(420)
def ashfall(im, t, k=1.0, wind=40):
    if k <= 0.01: return im
    w, h = im.size; L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); n = int(420 * min(1, k))
    for i in range(n):
        sp = 60 + 90 * PS_[i]; y = (PY_[i] * h + t * sp) % h; x = (PX_[i] * w + t * wind * (0.6 + PS_[i]) + 8 * math.sin(t * 1.3 + i)) % w
        r = 1.2 + 2.6 * PS_[i]; c = int(150 + 70 * PS_[i]); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, c - 6, int(110 + 120 * PS_[i])))
    im.paste(L, (0, 0), L); return im
def ashtint(im, k):
    """画面を灰色にかすませる（灰が降っている空気）"""
    if k <= 0.01: return im
    return Image.blend(im, Image.new('RGB', im.size, (120, 118, 112)), min(0.5, k * 0.5))
# ---------- アイコン（電車・電気・水・道路）----------
def icon(im, kind, x, y, s, a=1.0, col=(240, 242, 248)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); c = tuple(col) + (int(255 * a),); r = s / 2; lw = max(3, int(s * 0.06))
    if kind == 'train':
        d.rounded_rectangle((x - r * 0.55, y - r * 0.7, x + r * 0.55, y + r * 0.5), int(r * 0.2), outline=c, width=lw)
        d.rectangle((x - r * 0.38, y - r * 0.5, x + r * 0.38, y - r * 0.05), fill=c)
        for sx in (-0.3, 0.3): d.ellipse((x + r * sx - r * 0.08, y + r * 0.15, x + r * sx + r * 0.08, y + r * 0.31), fill=c)
        d.line((x - r * 0.35, y + r * 0.55, x - r * 0.55, y + r * 0.8), fill=c, width=lw); d.line((x + r * 0.35, y + r * 0.55, x + r * 0.55, y + r * 0.8), fill=c, width=lw)
    elif kind == 'power':
        d.polygon([(x + r * 0.15, y - r * 0.75), (x - r * 0.4, y + r * 0.1), (x - r * 0.02, y + r * 0.1), (x - r * 0.15, y + r * 0.75), (x + r * 0.4, y - r * 0.1), (x + r * 0.02, y - r * 0.1)], fill=c)
    elif kind == 'water':
        d.polygon([(x, y - r * 0.75), (x + r * 0.42, y + r * 0.05), (x - r * 0.42, y + r * 0.05)], fill=c); d.ellipse((x - r * 0.45, y - r * 0.2, x + r * 0.45, y + r * 0.7), fill=c)
    else:   # car
        d.rounded_rectangle((x - r * 0.75, y - r * 0.1, x + r * 0.75, y + r * 0.4), int(r * 0.12), fill=c)
        d.polygon([(x - r * 0.45, y - r * 0.1), (x - r * 0.28, y - r * 0.5), (x + r * 0.28, y - r * 0.5), (x + r * 0.45, y - r * 0.1)], fill=c)
        for sx in (-0.45, 0.45): d.ellipse((x + r * sx - r * 0.18, y + r * 0.25, x + r * sx + r * 0.18, y + r * 0.61), fill=(20, 22, 28, int(255 * a)), outline=c, width=lw)
LIFE = [('train', '電車'), ('power', '電気'), ('water', '水'), ('car', '道路')]
def board(im, x, y, stop, a=1.0, s=1.0, flash=None, t=0.0):
    """ライフラインの表示板。stop={'train':0〜1,...}（1＝止まった）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); cw = int(150 * s); ch = int(170 * s)
    for i, (k, lab) in enumerate(LIFE):
        u = stop.get(k, 0.0); xx = x + i * (cw + int(14 * s)); col = tuple(int(SILV[j] * (1 - u) + RED[j] * u) for j in range(3))
        d.rounded_rectangle((xx, y, xx + cw, y + ch), int(18 * s), fill=(10, 12, 18, int(225 * a)), outline=col + (int(255 * a),), width=max(3, int(5 * s)))
        icon(im, k, xx + cw / 2, y + ch * 0.38, cw * 0.6, a, col)
        ptext(im, (xx + cw / 2, y + ch * 0.8), lab, Fo(int(34 * s)), col, a)
        if u > 0.5:
            tw_ = int(84 * s); th_ = int(36 * s); d.rounded_rectangle((xx + cw / 2 - tw_ / 2, y - th_ / 2, xx + cw / 2 + tw_ / 2, y + th_ / 2), int(10 * s), fill=RED + (int(255 * a),)); ptext(im, (xx + cw / 2, y), '停止', Fo(int(26 * s)), (255, 255, 255), a)
        if u > 0.01 and u < 0.99: d.rounded_rectangle((xx - 6, y - 6, xx + cw + 6, y + ch + 6), int(20 * s), outline=RED + (int(255 * a * (1 - u)),), width=6)
# ---------- 灰の厚さメーター（対数の目盛り）----------
MARKS = [(0.5, '0.5mm', '電車'), (3, '3mm', '停電（雨）'), (30, '3cm', '車（雨）'), (100, '10cm', '車（乾）'), (300, '30cm', '木造の家（雨）')]
def ylog(mm, y0, y1): return y0 - (math.log10(mm) - math.log10(0.1)) / (math.log10(600) - math.log10(0.1)) * (y0 - y1)
def gauge(im, x, mm_now, a=1.0, y0=950, y1=210, upto=None, hl=None):
    """左が目盛りの柱。mm_now まで灰色が積もる。upto 個目までの線を表示"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 30, 120, x + 520, 1020), 26, fill=(8, 10, 16, int(225 * a)))
    alpha_text(im, (x, 160), '灰の厚さ', Fo(44), PALE, a, anchor='lm', sw=0)
    d.rounded_rectangle((x + 10, y1 - 10, x + 70, y0 + 10), 14, fill=(36, 40, 50, int(240 * a)))
    if mm_now > 0.1:
        yy = ylog(min(mm_now, 600), y0, y1); d.rounded_rectangle((x + 10, yy, x + 70, y0 + 10), 14, fill=ASH + (int(255 * a),))
    # 1円玉の厚さ（1.5mm）
    yc = ylog(1.5, y0, y1); d.line((x + 74, yc, x + 120, yc), fill=(150, 200, 255, int(200 * a)), width=3)
    alpha_text(im, (x + 128, yc), '1円玉の厚さ 1.5mm', Fb(24), (150, 200, 255), a, anchor='lm', sw=2)
    n = len(MARKS) if upto is None else upto
    for i, (mm, lab, what) in enumerate(MARKS[:n]):
        yy = ylog(mm, y0, y1); on = (hl == i); col = RED if on else PALE
        d.line((x + 74, yy, x + 120, yy), fill=col + (int(255 * a),), width=5)
        alpha_text(im, (x + 130, yy - 2), lab, Fo(48 if on else 38), col, a, anchor='lm', sw=2)
        alpha_text(im, (x + 300, yy - 2), what, Fo(36 if on else 30), col if on else GREY, a, anchor='lm', sw=2)
def coin_compare(im, cx, cy, a, mm=0.5, sc=120):
    """1円玉（厚さ1.5mm）と灰（mm）を横から見た図。1mm＝sc px"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); w = 520
    d.rounded_rectangle((cx - w / 2 - 40, cy - 240, cx + w / 2 + 40, cy + 130), 24, fill=(8, 10, 16, int(215 * a)))
    h1 = 1.5 * sc; d.rounded_rectangle((cx - w / 2, cy - h1, cx - 20, cy), 10, fill=(205, 210, 218, int(255 * a)))
    ptext(im, (cx - w / 4 - 10, cy - h1 / 2), '1.5mm', Fo(44), (30, 32, 40), a)
    h2 = mm * sc; d.rectangle((cx + 20, cy - h2, cx + w / 2, cy), fill=ASH + (int(255 * a),))
    for k in range(40): xx = cx + 30 + (k * 37) % (w / 2 - 20); yy = cy - h2 - 4 - (k * 13) % 9; d.ellipse((xx, yy, xx + 6, yy + 6), fill=ASH + (int(255 * a),))
    alpha_text(im, (cx + w / 4 + 10, cy - h2 - 50), f'{mm}mm', Fo(48), RED, a, sw=3)
    alpha_text(im, (cx - w / 4 - 10, cy + 60), '1円玉（横から）', Fb(30), GREY, a, sw=0); alpha_text(im, (cx + w / 4 + 10, cy + 60), '灰', Fb(30), GREY, a, sw=0)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    t0 = at('hook', '答えは', pre); t1 = at('hook', '富士山が', pre); t2 = at('hook', '電車、', pre); t3 = at('hook', '国の', pre)
    if t < 0.3:
        im = base('yama', 2, 4, 0.55, blue=0.1); ashtint(im, 0.6); ashfall(im, 2.0, 1.0)
        alpha_text(im, (W / 2, H / 2), '0.5mm', Fo(300), RED, 1.0, sw=8); return finish(im, None, None)
    if t < t1:
        im = base('yama', t, t1, 0.6 if t < t0 else 0.45, blue=0.1, z0=1.05, z1=1.2); ashtint(im, 0.15 + 0.4 * ease(t / t1)); ashfall(im, t, 0.4 + 0.6 * ease(t / t1))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 150))
        alpha_text(im, (W / 2, 80), '東京の電車は', Fo(70), PALE, 1.0)
        alpha_text(im, (W / 2, 180), '灰が 何mm積もると 止まる？', Fo(84), SILV, appear(t, 0.4))
        if t > t0:
            s = 1 + 0.4 * (1 - appear(t, t0, 0.3)); alpha_text(im, (560, 560), '0.5mm', Fo(int(220 * s)), RED, appear(t, t0, 0.3), sw=6)
            coin_compare(im, 1380, 700, appear(t, at('hook', '1円玉', pre) - 0.2))
            if t > at('hook', '3分の1', pre): alpha_text(im, (560, 760), '1円玉の 3分の1', Fo(80), PALE, appear(t, at('hook', '3分の1', pre)))
        return finish(im, 'yama', None)
    im = base('shinjuku', t - t1, Tt - t1, 0.62, blue=0.15, z0=1.0, z1=1.15, cx0=0.4, cx1=0.42)
    ashtint(im, 0.1 + 0.3 * ease((t - t1) / 6)); ashfall(im, t, 0.3 + 0.5 * ease((t - t1) / 6))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 230), fill=(0, 0, 0, 140))
    alpha_text(im, (W / 2, 115), '富士山が 大きく噴火した日', Fo(90), PALE, appear(t, t1))
    if t > t2:
        board(im, 340, 560, {}, appear(t, t2), 1.25)
        alpha_text(im, (W / 2, 420), 'それぞれ 何mmで止まる？', Fo(80), SILV, appear(t, at('hook', 'それぞれ', pre)))
    if t > t3: fact(im, '国の想定の数字で 順番に', appear(t, t3), 640, 900, 52)
    return finish(im, 'shinjuku', SRC)
def s_title(t, Tt, gt, pre):
    im = base('fuji_sp', t, Tt, 0.7, blue=0.1, z0=1.0, z1=1.25, cx0=0.5, cy0=0.45, cx1=0.55, cy1=0.42)
    alpha_text(im, (90, 120), '使う資料', Fo(56), SILV, appear(t, 0.05), anchor='lm')
    box(im, 80, 180, 1100, 230, appear(t, 0.3))
    alpha_text(im, (120, 245), '内閣府「大規模噴火時の広域降灰対策」報告（2020年）', Fo(40), PALE, appear(t, 0.4), anchor='lm', sw=0)
    alpha_text(im, (120, 340), '「首都圏における広域降灰対策ガイドライン」（2025年）', Fo(40), PALE, appear(t, at('title', '首都圏', pre)), anchor='lm', sw=0)
    tf = at('title', '富士山が', pre)
    if t > tf:
        alpha_text(im, (90, 700), '富士山が', Fo(70), PALE, appear(t, tf), anchor='lm')
        alpha_text(im, (90, 820), '宝永噴火と 同じ規模で 噴火したら', Fo(80), SILV, appear(t, at('title', '宝永噴火', pre)), anchor='lm')
        alpha_text(im, (90, 920), '（約300年前の噴火）', Fo(44), GREY, appear(t, at('title', '三百年前', pre)), anchor='lm', sw=0)
    return finish(im, 'fuji_sp', SRC)
def s_hoei(t, Tt, gt, pre):
    tp = at('hoei', '国の', pre)
    im = base('hoei' if t < tp else 'plume', t if t < tp else t - tp, tp if t < tp else Tt - tp, 0.6, blue=0.1, z0=1.0, z1=1.15)
    if t > tp: ashfall(im, t, 0.5)
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((60, 60, 1000, 1000), 26, fill=(8, 10, 16, 200))
    alpha_text(im, (110, 140), '宝永噴火', Fo(80), SILV, appear(t, 0.05), anchor='lm')
    rows = [('千七百七年', '1707年', ''), ('十六日間', '16日間', '灰が 降り続いた'), ('十七億', '約17億m³', '噴き出した量（見かけの体積）')]
    for i, (sub, big, small) in enumerate(rows):
        a = appear(t, at('hoei', sub, pre) - 0.1); y = 300 + i * 190
        alpha_text(im, (110, y), big, Fo(96), PALE, a, anchor='lm'); alpha_text(im, (110, y + 80), small, Fo(36), GREY, a, anchor='lm', sw=0)
    if t > tp:
        a = appear(t, tp); y = 900; alpha_text(im, (110, y - 40), '国の想定：噴火は15日間 続く', Fo(46), ACC, a, anchor='lm', sw=0)
        u = ease((t - tp - 0.5) / max(1, Tt - tp - 1.2))
        for k in range(15):
            on = k < u * 15; d.rounded_rectangle((110 + k * 56, y + 20, 110 + k * 56 + 46, y + 66), 8, fill=(ASH if on else (50, 54, 64)) + (int(255 * a),))
    return finish(im, 'hoei' if t < tp else 'plume', '出典：首都圏における広域降灰対策具体化協議会 資料（宝永噴火）、内閣府 広域降灰対策検討WG報告')
# 地図の位置（簡単な図。縮尺は目安）
FX, FY, SX, SY = 520, 590, 1380, 430
_PF = []
def _puff(im, x, y, r=46):
    if not _PF:
        L = Image.new('RGBA', (r * 4, r * 4), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse((r, r, r * 3, r * 3), fill=(150, 148, 140, 90)); _PF.append(L.filter(ImageFilter.GaussianBlur(r * 0.45)))
    im.paste(_PF[0], (int(x - r * 2), int(y - r * 2)), _PF[0])
def s_wind(t, Tt, gt, pre):
    tk = at('wind', '富士山から', pre); tw = at('wind', '上空の西風', pre); tq = at('wind', '上空の風は', pre)
    im = base('fuji_night', t, Tt, 0.5, blue=0.2, z0=1.25, z1=1.35, cx0=0.48, cy0=0.48, cx1=0.5, cy1=0.5, blur=2)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(6, 10, 20, 120))
    alpha_text(im, (90, 110), '灰は 何時間で東京に届く？', Fo(76), PALE, appear(t, 0.05), anchor='lm')
    # 富士山と新宿
    a1 = appear(t, 0.3)
    d.polygon([(FX - 90, FY + 40), (FX, FY - 50), (FX + 90, FY + 40)], fill=(220, 225, 235, int(255 * a1))); d.polygon([(FX - 30, FY - 20), (FX, FY - 50), (FX + 30, FY - 20)], fill=(255, 255, 255, int(255 * a1)))
    alpha_text(im, (FX, FY + 90), '富士山', Fo(52), PALE, a1)
    d.ellipse((SX - 22, SY - 22, SX + 22, SY + 22), fill=ACC + (int(255 * a1),)); alpha_text(im, (SX, SY + 70), '新宿', Fo(52), PALE, a1)
    a2 = appear(t, at('wind', '九十五キロ', pre) - 0.3)
    if a2 > 0.01:
        d.line((FX + 60, FY - 20, SX - 30, SY + 10), fill=SILV + (int(255 * a2),), width=4)
        alpha_text(im, ((FX + SX) / 2, (FY + SY) / 2 - 60), '約95km', Fo(64), SILV, a2)
    if t > tw:
        u = min(1.0, (t - tw) / max(2.5, tq - tw - 0.5)); cxp = FX + (SX - FX) * u; cyp = FY - 60 + (SY - FY + 60) * u
        for k in range(26):
            q = max(0, u - k * 0.018); xx = FX + (SX - FX) * q + 30 * math.sin(k * 2.1); yy = FY - 60 + (SY - FY + 60) * q + 26 * math.cos(k * 1.7)
            _puff(im, xx, yy)
        for k in range(4):
            ax = 200 + ((t - tw) * 160 + k * 420) % 1600; d.line((ax, 330, ax + 140, 330), fill=ACC + (200,), width=6); d.polygon([(ax + 160, 330), (ax + 136, 316), (ax + 136, 344)], fill=ACC + (200,))
        alpha_text(im, (W / 2, 260), '上空の西風 秒速10m なら', Fo(52), ACC, appear(t, tw), sw=2)
        hrs = 95000 / 10 / 3600 * u; box(im, 1240, 760, 560, 170, appear(t, tw + 0.3))
        alpha_text(im, (1520, 845), f'{int(hrs)}時間{int(hrs % 1 * 60):02d}分', Fo(84), PALE if u < 1 else RED, appear(t, tw + 0.3), sw=0)
        if u >= 1: alpha_text(im, (1520, 980), '約2時間半（目安の計算）', Fo(40), PALE, 1.0)
    if t > tq:
        a = appear(t, tq); box(im, 80, 820, 900, 190, a, ACC)
        alpha_text(im, (120, 875), '上空の風は 一年の大半の時期', Fo(40), PALE, a, anchor='lm', sw=0)
        alpha_text(im, (120, 950), 'およそ9割が 西寄り → 灰は東へ', Fo(52), ACC, appear(t, at('wind', '九割', pre)), anchor='lm', sw=0)
    return finish(im, 'fuji_night', '距離：地図からの目安。風：内閣府 広域降灰対策検討WG 別添資料1（館野の上空の風 10年分）。到着時間は 95km÷秒速10m の単純な計算', img=True)
def s_q(t, Tt, gt, pre):
    im = base('tokyo_sp', t, Tt, 0.45, blue=0.2, z0=1.1, z1=1.2, blur=2)
    alpha_text(im, (W / 2, 220), '東京で 最初に止まるのは？', Fo(96), PALE, appear(t, 0.05))
    board(im, 330, 420, {}, 1.0, 1.6)
    k = int(t * 3) % 4 if t < Tt - 0.6 else None
    if k is not None and t > at('q', 'どれ', pre):
        d = ImageDraw.Draw(im, 'RGBA'); xx = 330 + k * (240 + 22); d.rounded_rectangle((xx - 10, 410, xx + 250, 702), 30, outline=ACC + (255,), width=8)
    alpha_text(im, (W / 2, 860), 'コメントで 予想してみて', Fo(56), ACC, appear(t, at('q', 'どれ', pre)))
    return finish(im, 'tokyo_sp', None)
def level_scene(photo, key, mm, hl, stop, lines, t, Tt, pre, tint=0.3, fall=0.8, title=None, upto=None, extra=None):
    im = base(photo, t, Tt, 0.62, blue=0.15, z0=1.02, z1=1.15, cx0=0.4, cx1=0.45)
    ashtint(im, tint); ashfall(im, t, fall)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, 1330, 150), fill=(0, 0, 0, 150))
    alpha_text(im, (60, 78), title or f'灰の厚さ {MARKS[hl][1]}', Fo(80), RED if title is None else PALE, appear(t, 0.0), anchor='lm')
    u = ease(t / 1.2); gauge(im, 1380, 0.1 + (mm - 0.1) * u if mm else 0, 1.0, upto=upto, hl=hl)
    board(im, 60, 820, stop(t), 1.0, 0.95)
    for i, (sub, txt) in enumerate(lines):
        a = appear(t, at(key, sub, pre) - 0.15)
        fact(im, txt, a, 60, 250 + i * 125, 46)
    if extra: extra(im, t)
    return im
def ramp(t, t0): return ease((t - t0) / 0.6)
def s_l1(t, Tt, gt, pre):
    ts = at('l1', '電車です', pre)
    im = level_scene('yama', 'l1', 0.5, 0, lambda t: {'train': ramp(t, ts)}, [('レールの上', 'レールの上が 灰でおおわれると 地上の電車は止まる'),
                     ('線路を', '線路を切りかえる ポイントも 動かなくなるおそれ'), ('最初の噴火', '最初の噴火のときは ほんのわずかな灰でも 止まる')], t, Tt, pre, upto=1)
    return finish(im, 'yama', '出典：内閣府 広域降灰対策検討WG 別添資料2（鉄道：降灰0.05cm以上で運行停止、初回の噴火は微量でも停止）')
def s_l1b(t, Tt, gt, pre):
    im = base('platform', t, Tt, 0.5, blue=0.2, z0=1.0, z1=1.12); ashtint(im, 0.15)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 150), fill=(0, 0, 0, 150))
    alpha_text(im, (60, 78), '地下鉄なら 大丈夫？', Fo(80), PALE, appear(t, 0.0), anchor='lm')
    steps = [('地上の路線', '地上の路線が止まる'), ('地下鉄に人', '地下鉄に 人が集まる'), ('車両や', '車両や 働く人が 足りない'), ('止まったり', '運休・本数が減る')]
    for i, (sub, txt) in enumerate(steps):
        a = appear(t, at('l1b', sub, pre) - 0.1); x = 60 + i * 460
        box(im, x, 330, 420, 170, a, RED if i == 3 else SILV); alpha_text(im, (x + 210, 415), txt, Fo(36 if len(txt) < 11 else 30), PALE, a, sw=0)
        if i: alpha_text(im, (x - 22, 415), '▶', Fo(40), GREY, a, sw=0)
    if t > at('l1b', '駅や', pre): fact(im, '駅や道に 帰れない人が あふれる', appear(t, at('l1b', '駅や', pre)), 60, 680, 60, PALE, RED)
    board(im, 60, 820, {'train': 1.0}, 1.0, 0.95)
    return finish(im, 'platform', '出典：内閣府 広域降灰対策検討WG報告の概要（鉄道・人の移動）')
def s_l2(t, Tt, gt, pre):
    im = base('shelf', t, Tt, 0.6, blue=0.1, z0=1.0, z1=1.15, cy0=0.4, cy1=0.5)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 150), fill=(0, 0, 0, 150))
    alpha_text(im, (60, 78), '同じころ お店では', Fo(80), PALE, appear(t, 0.0), anchor='lm')
    fact(im, '人の多い地域では 少しの灰でも', appear(t, at('l2', '人の多い', pre)), 60, 330, 54)
    fact(im, '買いだめで 食べ物・飲み水が 売り切れ', appear(t, at('l2', '買いだめ', pre)), 60, 480, 60, PALE, RED)
    board(im, 60, 820, {'train': 1.0}, 1.0, 0.95)
    return finish(im, 'shelf', '出典：内閣府 広域降灰対策検討WG報告の概要（物資）。写真は年末に売り切れた棚で、噴火とは関係ありません')
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'でも', pre)
    if t < tb:
        im = dark(); coin_compare(im, W / 2, 620, appear(t, 0.1), 0.5)
        alpha_text(im, (W / 2, 220), 'ここまでの灰は まだ 1円玉より薄い', Fo(76), PALE, appear(t, 0.05))
        return finish(im, None, None)
    im = base('rain', t - tb, Tt - tb, 0.55, blue=0.3, z0=1.0, z1=1.15, cy0=0.45, cy1=0.55)
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(120):
        x = (k * 173 + (t * 900) * 0.3) % W; y = (k * 97 + t * 1400) % H; d.line((x, y, x - 8, y + 40), fill=(200, 215, 235, 120), width=2)
    alpha_text(im, (W / 2, 420), 'でも 雨が降ると', Fo(110), ACC, appear(t, tb)); alpha_text(im, (W / 2, 580), '話が変わる', Fo(110), PALE, appear(t, at('rh', '話が', pre)))
    return finish(im, 'rain', None)
def s_l3(t, Tt, gt, pre):
    ts = at('l3', '停電が', pre)
    def ex(im, t):
        tg = at('l3', '碍子', pre)
        if t > tg:
            a = appear(t, tg); d = ImageDraw.Draw(im, 'RGBA'); cx, cy = 980, 560
            box(im, cx - 170, cy - 210, 340, 400, a, ACC)
            for k in range(5): d.ellipse((cx - 70, cy - 150 + k * 50, cx + 70, cy - 120 + k * 50), fill=(200, 205, 215, int(255 * a)), outline=(120, 125, 140, int(255 * a)), width=3)
            for k in range(30): xx = cx - 60 + (k * 41) % 120; yy = cy - 150 + (k * 29) % 250; d.ellipse((xx, yy, xx + 9, yy + 9), fill=(110, 108, 100, int(255 * a * appear(t, tg + 0.6))))
            alpha_text(im, (cx, cy + 150), '碍子（イメージ）', Fb(30), PALE, a, sw=2)
    im = level_scene('ins', 'l3', 3, 1, lambda t: {'train': 1.0, 'power': ramp(t, ts)}, [('雨が降って', '雨が降っていると 停電'), ('碍子', '電線を支える「碍子」に ぬれた灰'),
                     ('乾いた', '乾いた灰より ぬれた灰が やっかい')], t, Tt, pre, tint=0.25, upto=2, extra=ex)
    return finish(im, 'ins', '出典：内閣府 広域降灰対策検討WG 別添資料2・ガイドライン概要（電力：降雨時0.3cm以上で碍子の絶縁低下による停電）')
def s_l4(t, Tt, gt, pre):
    tw = at('l4', '断水', pre); tn = at('l4', '電気が来て', pre)
    im = base('water', t, Tt, 0.6, blue=0.15, z0=1.0, z1=1.15); ashtint(im, 0.25); ashfall(im, t, 0.6)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 150), fill=(0, 0, 0, 150))
    alpha_text(im, (60, 78), '停電すると 次は 水', Fo(80), PALE, appear(t, 0.0), anchor='lm')
    chain = [('浄水場や', 'power', '停電'), ('水を送る', 'water', 'ポンプが止まる'), ('断水', 'water', '断水')]
    for i, (sub, k, lab) in enumerate(chain):
        a = appear(t, at('l4', sub, pre) - 0.1); x = 120 + i * 560
        box(im, x, 260, 440, 300, a, RED if i == 2 else SILV); icon(im, k, x + 220, 370, 130, a, RED if i != 1 else SILV); alpha_text(im, (x + 220, 500), lab, Fo(50), PALE, a, sw=0)
        if i: alpha_text(im, (x - 60, 410), '▶', Fo(60), GREY, a, sw=0)
    if t > tn: fact(im, '電気が来ていても 川の水が灰でにごると 飲めなくなることも', appear(t, tn), 120, 690, 46)
    board(im, 60, 820, {'train': 1.0, 'power': 1.0, 'water': ramp(t, tw)}, 1.0, 0.95)
    return finish(im, 'water', '出典：内閣府 広域降灰対策検討WG報告の概要・ガイドライン概要（上水道）')
def s_l5(t, Tt, gt, pre):
    ts = at('l5', '走れなく', pre); td = at('l5', '乾いて', pre)
    im = level_scene('road', 'l5', 30 if t < td else 100, 2 if t < td else 3, lambda t: {'train': 1.0, 'power': 1.0, 'water': 1.0, 'car': ramp(t, ts)},
                     [('雨にぬれた', '雨にぬれた灰は すべりやすい'), ('ふつうの車', 'ふつうの車（二輪駆動車）が 走れない'), ('乾いて', '乾いていても 10cmで 通れない'), ('灰が降って', '降っているあいだは 前も見えにくい')],
                     t, Tt, pre, tint=0.35, fall=1.0, upto=4, title='灰の厚さ 3cm（雨）／10cm（乾）')
    return finish(im, 'road', '出典：ガイドライン概要（道路：乾燥時10cm以上、降雨時3cm以上で二輪駆動車が通行不能）')
def s_l5b(t, Tt, gt, pre):
    im = base('tokyo_night', t, Tt, 0.55, blue=0.2, z0=1.0, z1=1.2); ashtint(im, 0.2)
    alpha_text(im, (W / 2, 220), '電車も 車も 動けない', Fo(96), PALE, appear(t, 0.05))
    board(im, 330, 380, {'train': 1.0, 'power': 1.0, 'water': 1.0, 'car': 1.0}, 1.0, 1.6)
    alpha_text(im, (W / 2, 860), '人や物を運ぶ方法が ほとんどなくなる', Fo(64), RED, appear(t, at('l5b', '東京で', pre)))
    return finish(im, 'tokyo_night', SRC)
def s_l6(t, Tt, gt, pre):
    tn = at('l6', 'ただ', pre)
    im = level_scene('sstreet', 'l6', 300, 4, lambda t: {'train': 1.0, 'power': 1.0, 'water': 1.0, 'car': 1.0}, [('雨をふくんだ', '雨をふくんだ灰は とても重い'), ('木造の家', '木造の家が 重さで こわれるおそれ'),
                     ('ただ', 'ここまで積もるのは 富士山に近い地域の想定')], t, Tt, pre, tint=0.15, fall=0.7, upto=5)
    return finish(im, 'sstreet', '出典：ガイドライン概要（降雨時30cm以上で木造家屋が倒壊するおそれ）。写真は桜島（鹿児島）の灰が積もった道')
def s_key(t, Tt, gt, pre):
    im = dark((16, 18, 26)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (90, 110), '最初の問いの答え', Fo(70), PALE, appear(t, 0.05), anchor='lm')
    t1 = at('key', '何時間後', pre); t2 = at('key', '灰が何ミリ', pre)
    if t < t1 + 0.3: board(im, 380, 380, {'train': 1, 'power': 1, 'water': 1, 'car': 1}, 1 - appear(t, t1 - 0.2, 0.4), 1.6)
    if t < t2:
        alpha_text(im, (500, 420), '何時間後？', Fo(110), GREY, appear(t, t1)); alpha_text(im, (500, 600), '何日後？', Fo(110), GREY, appear(t, t1 + 0.6))
        if t > t1 + 1.6:
            a = appear(t, t1 + 1.6, 0.3); d.line((180, 330, 820, 700), fill=RED + (int(255 * a),), width=14)
    else:
        alpha_text(im, (500, 380), '灰の厚さ', Fo(120), PALE, appear(t, t2)); alpha_text(im, (500, 540), '＋ 雨かどうか', Fo(100), ACC, appear(t, at('key', '雨が降るか', pre)))
    rows = [('0.5ミリで', 'train', '0.5mm', '電車'), ('3ミリで', 'power', '3mm（雨）', '停電'), ('断水', 'water', '停電すると', '断水'), ('3センチ', 'car', '3cm（雨）', '車')]
    for i, (sub, k, th, lab) in enumerate(rows):
        a = appear(t, at('key', sub, pre) - 0.1); y = 300 + i * 160; x = 1060
        box(im, x, y - 65, 780, 130, a, RED); icon(im, k, x + 80, y, 90, a, RED)
        alpha_text(im, (x + 160, y), th, Fo(56), PALE, a, anchor='lm', sw=0); alpha_text(im, (x + 740, y), lab, Fo(56), RED, a, anchor='rm', sw=0)
    return finish(im, None, SRC)
def s_vol(t, Tt, gt, pre):
    tv = at('vol', '国の', pre); td = at('vol', '東京ドーム', pre)
    im = base('dome' if t > td - 0.3 else 'ashg', t, Tt, 0.55, blue=0.1, z0=1.0, z1=1.12)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 150), fill=(0, 0, 0, 150))
    alpha_text(im, (60, 78), '灰は とけて消えない', Fo(80), PALE, appear(t, 0.0), anchor='lm')
    if t > tv:
        fact(im, '片づけが必要な灰（西南西の風のケース）', appear(t, tv), 60, 260, 44)
        alpha_text(im, (420, 430), '約4.9億m³', Fo(120), PALE, appear(t, at('vol', '四億', pre)), sw=4)
    if t > td:
        a = appear(t, td); d.rounded_rectangle((900, 200, 1880, 1000), 26, fill=(8, 10, 16, int(220 * a)))
        n = int(400 * ease((t - td) / 2.2))
        for k in range(n):
            x = 940 + (k % 25) * 37; y = 260 + (k // 25) * 42; d.chord((x, y, x + 30, y + 40), 180, 360, fill=(225, 228, 235, int(255 * a)))
        alpha_text(im, (420, 640), '東京ドーム', Fo(90), PALE, a); alpha_text(im, (420, 790), f'約{max(n, 1) if n < 400 else 400}杯分', Fo(120), RED, a, sw=4)
        alpha_text(im, (1390, 960), '東京ドーム1杯＝約124万m³ で割った目安', Fb(28), GREY, a, sw=2)
    return finish(im, 'dome' if t > td - 0.3 else 'ashg', '出典：内閣府 広域降灰対策検討WG報告の概要（処理が必要な火山灰量 約4.9億m³）')
def s_matome(t, Tt, gt, pre):
    im = base('shinjuku', t, Tt, 0.35, blue=0.2, z0=1.1, z1=1.2, blur=3); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (90, 110), 'まとめ', Fo(70), PALE, appear(t, 0.05), anchor='lm')
    fact(im, '東京の電車は 0.5mm（1円玉の3分の1）の灰で止まる', appear(t, at('matome', '東京の', pre)), 90, 300, 52, PALE, RED)
    fact(im, '雨が降れば 3mmで停電', appear(t, at('matome', '雨が', pre)), 90, 470, 52, PALE, ACC)
    fact(im, 'いちばんの備え：水と食べ物を 少し多めに', appear(t, at('matome', '水や', pre)), 90, 640, 56, PALE, SILV)
    coin_compare(im, 1500, 920, appear(t, at('matome', '1円玉', pre)), 0.5, 100)
    return finish(im, 'shinjuku', SRC)
def s_outro(t, Tt, gt, pre):
    im = base('shinjuku', t, Tt, 0.45, blue=0.15, z0=1.0, z1=1.12, blur=2); ashfall(im, t, 0.3)
    alpha_text(im, (W / 2, 120), '最後に 質問', Fo(64), ACC, appear(t, 0.05))
    alpha_text(im, (W / 2, 260), '灰が降った日', Fo(90), PALE, appear(t, at('outro', '灰が', pre)))
    alpha_text(im, (W / 2, 400), 'あなたが いちばん困るのは？', Fo(100), SILV, appear(t, at('outro', 'あなたが', pre)))
    board(im, 470, 520, {}, appear(t, at('outro', '電車', pre)), 1.25)
    alpha_text(im, (W / 2, 880), 'コメントで 教えてね！', Fo(72), ACC, appear(t, at('outro', 'コメント', pre)))
    return finish(im, 'shinjuku', None)
def s_end(t, Tt, gt, pre):
    im = base('tokyo_night', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.25, 0.4), ('hoei', s_hoei, 0.25, 0.5), ('wind', s_wind, 0.25, 0.6), ('q', s_q, 0.2, 1.0),
         ('l1', s_l1, 0.3, 0.5), ('l1b', s_l1b, 0.25, 0.5), ('l2', s_l2, 0.25, 0.5), ('rh', s_rh, 0.2, 0.5), ('l3', s_l3, 0.3, 0.5), ('l4', s_l4, 0.25, 0.5),
         ('l5', s_l5, 0.3, 0.5), ('l5b', s_l5b, 0.2, 0.5), ('l6', s_l6, 0.3, 0.5), ('key', s_key, 0.25, 0.6), ('vol', s_vol, 0.25, 0.8), ('matome', s_matome, 0.25, 0.6), ('outro', s_outro, 0.25, 0.8)]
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
    part = sys.argv[2] if len(sys.argv) > 2 else None
    if part and '/' in part:
        a_, n_ = map(int, part.split('/')); n = int(round(total * 30)); rng_ = range(n * a_ // n_, n * (a_ + 1) // n_)
        p = R.writer(f'{G}/main_q{a_}.mp4', W, H); idx = 0
        for i in rng_:
            gt = i / 30
            while idx + 1 < len(P) and gt >= P[idx + 1][3]: idx += 1
            k, fn, pre, off, Tt = P[idx]
            p.stdin.write(fn(gt - off, Tt, gt, pre).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('q done', part); sys.exit()
    part = int(part) if part else None
    json.dump({'scenes': [(k, off, Tt, pre) for k, fn, pre, off, Tt in P], 'total': total}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(total * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
    for i in rng_:
        gt = i / 30
        while idx + 1 < len(P) and gt >= P[idx + 1][3]: idx += 1
        k, fn, pre, off, Tt = P[idx]
        p.stdin.write(fn(gt - off, Tt, gt, pre).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', total)
