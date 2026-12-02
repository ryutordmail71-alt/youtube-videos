"""人間は何日寝ないでいられる？：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/slp/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/slp'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数値は研究による目安）'
WHITE = (255, 255, 255); RED = (255, 75, 65); NIGHT = (140, 170, 255); SUN = (255, 170, 110); ACC = (130, 235, 225); PINK = (255, 140, 170); GREEN = (140, 220, 120)
CAP = {'yw1': 'ニホンザル Daisuke Tashiro（CC BY-SA）', 'ck1': '目覚まし時計 Santeri Viinamäki（CC BY-SA）', 'ck2': '目覚まし時計 Lankyrider（CC BY-SA）',
       'ck3': '目覚まし時計 Nenad Stojkovic（CC BY）', 'nt3': '夜の東京 fakelvis（CC BY-SA）', 'nt1': '雨の新宿 michael-day（CC BY）', 'sb4': '夜の渋谷 Simon le nippon（CC BY-SA）',
       'sr1': '汐留の朝日 Alexandar Vujadinovic（CC BY-SA）', 'sr2': '朝の東京 Don Ramey Logan（CC BY-SA）', 'rain': '雨の東京 Romain Guy（CC0）', 'bd1': 'ベッド Afifa Afrin（CC BY-SA）',
       'dg1': 'デジタル時計 Tbatb（CC BY-SA）', 'ct1': 'ねむるネコ Umberto Salvagnin（CC BY）', 'ct2': 'ねむるネコ Basile Morin（CC BY-SA）', 'rt1': '実験用のネズミ Leiem（CC0）',
       'rt2': '実験用のネズミ Janet Stephens（パブリックドメイン）', 'iss073e0842595': '宇宙から見た夜の日本 NASA', 'road': '東京の夜 Stéphane Bureau Du Colombier（CC BY）'}
def cap(*names): return '写真：' + '／'.join(CAP[n] for n in names)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.45): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None, image_tag=False):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if image_tag: d.rounded_rectangle((W - 150, 50, W - 24, 92), 8, fill=(0, 0, 0, 150)); d.text((W - 87, 71), 'イメージ', font=Fb(24), fill=(230, 230, 235), anchor='mm')
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.15); return kb(name + '.jpg', W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=ACC):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def bar(d, x0, y, L, u, col, hgt=34, a=235):
    if u > 0: d.rounded_rectangle((x0, y - hgt, x0 + max(2 * hgt, L * u), y + hgt), 14, fill=col + (a,))
# ---- 時計（起きてからの時間）：上の帯 ----
def hud(im, hours, a=1.0, col=ACC):
    """右上：起きてから○時間、時刻（朝7時起き）、日数"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0, w, h = W - 560, 70, 520, 210
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 24, fill=(0, 0, 0, int(170 * a)), outline=col + (int(200 * a),), width=3)
    alpha_text(im, (x0 + 30, y0 + 40), '起きてから', Fb(30), GREY, a, anchor='lm', sw=2)
    hh = int(hours)
    alpha_text(im, (x0 + 30, y0 + 110), f'{hh:d}時間', Fo(80), WHITE, a, anchor='lm', sw=2)
    clock = (7 + hours) % 24
    sub = f'＝ {int(hours // 24)}日と{int(hours % 24)}時間' if hours >= 24 else f'いまの時刻 {int(clock):02d}:{int((clock % 1) * 60):02d}'
    alpha_text(im, (x0 + 30, y0 + 178), sub, Fb(34), col, a, anchor='lm', sw=2)
    # 小さなアナログ時計
    cx, cy, r = x0 + w - 85, y0 + 105, 62; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(10, 14, 24, int(230 * a)), outline=WHITE + (int(220 * a),), width=4)
    for k in range(12):
        ang = 2 * math.pi * k / 12; d.line((cx + r * 0.85 * math.sin(ang), cy - r * 0.85 * math.cos(ang), cx + r * 0.72 * math.sin(ang), cy - r * 0.72 * math.cos(ang)), fill=WHITE + (int(200 * a),), width=3)
    for L, ang, wd in ((0.5, 2 * math.pi * (clock % 12) / 12, 6), (0.78, 2 * math.pi * (clock % 1), 4)):
        d.line((cx, cy, cx + r * L * math.sin(ang), cy - r * L * math.cos(ang)), fill=(RED if wd == 4 else WHITE) + (int(255 * a),), width=wd)
def meter(im, x, y, w, val, a, label='頭の働き', vmax=0.12, marks=((0.05, '0.05%'), (0.10, '0.10%'))):
    """お酒の量（血中アルコール）に置きかえたメーター"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); h = 56
    d.rounded_rectangle((x - 20, y - 120, x + w + 20, y + 120), 22, fill=(0, 0, 0, int(170 * a)))
    alpha_text(im, (x, y - 78), label + ' ＝ お酒を飲んだときの 血中アルコール', Fb(32), WHITE, a, anchor='lm', sw=2)
    d.rounded_rectangle((x, y - h / 2, x + w, y + h / 2), 28, fill=(40, 44, 56, int(230 * a)))
    u = min(1, val / vmax); n = 40
    for i in range(int(n * u)):
        c = tuple(int(GREEN[j] + (RED[j] - GREEN[j]) * (i / n)) for j in range(3)); x1 = x + 8 + i * (w - 16) / n
        d.rounded_rectangle((x1, y - h / 2 + 8, x1 + (w - 16) / n - 3, y + h / 2 - 8), 4, fill=c + (int(250 * a),))
    for v, lab in marks:
        xx = x + w * v / vmax; d.line((xx, y - h / 2 - 10, xx, y + h / 2 + 10), fill=WHITE + (int(230 * a),), width=4)
        alpha_text(im, (xx, y + h / 2 + 40), lab, Fb(32), WHITE, a, sw=2)
    alpha_text(im, (x, y + h / 2 + 40), '0', Fb(32), GREY, a, sw=2)
def pill_days(im, x, y, n, done, a, w=130, gap=14, lab=True, hi=None):
    """日数のマス（1日目〜n日目）。done までを塗る"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(n):
        xx = x + i * (w + gap); f = max(0, min(1, done - i))
        col = RED if hi is not None and i + 1 == hi else NIGHT
        d.rounded_rectangle((xx, y, xx + w, y + w * 0.8), 14, fill=(20, 24, 40, int(200 * a)), outline=(200, 210, 230, int(160 * a)), width=3)
        if f > 0: d.rounded_rectangle((xx + 6, y + 6, xx + 6 + (w - 12) * f, y + w * 0.8 - 6), 10, fill=col + (int(220 * a),))
        if lab: alpha_text(im, (xx + w / 2, y + w * 0.4), f'{i + 1}', BE(int(w * 0.5)), WHITE, a, sw=2)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im = base('dg1', 1, 2, 0.5, blue=0.1, z0=1.1, z1=1.1); alpha_text(im, (W / 2, H / 2), '264時間', Fo(260), RED, 1.0, sw=8); return finish(im, gt)
    im = base('yw1', t, Tt, 1.0, blue=0.02, z0=1.0, z1=1.12, cx0=0.45, cx1=0.42)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 260), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 130), '人間は 何日 寝ないでいられる？', Fo(104), WHITE, 1.0, sw=4)
    tr = at('hook', '記録に残る', pre)
    if t > tr:
        a = appear(t, tr); fact(im, '記録に残る答え', a, 90, 480, 56)
        alpha_text(im, (110, 640), '11日', Fo(170), WHITE, appear(t, at('hook', '十一日', pre)), anchor='lm', sw=6)
    tk = at('hook', '本当に怖い', pre)
    if t > tk:
        a = appear(t, tk); d.rectangle((0, 790, W, 1010), fill=(0, 0, 0, int(170 * a)))
        alpha_text(im, (W / 2, 850), '本当に怖いのは もっと手前', Fo(64), WHITE, a, sw=3)
        alpha_text(im, (W / 2, 955), 'たった17時間', Fo(100), RED, appear(t, at('hook', 'たった', pre)), sw=4)
    return finish(im, gt, caption=cap('yw1'))
def s_title(t, Tt, gt, pre):
    im = base('ck2', t, Tt, 0.45, z0=1.05, z1=1.18, blur=2)
    alpha_text(im, (W / 2, 140), '朝7時に起きた人の 時計を進める', Fo(84), WHITE, appear(t, 0.1))
    t0 = at('title', '時計を', pre); u = ease((t - t0) / 3.0) if t > t0 else 0
    d = ImageDraw.Draw(im, 'RGBA'); x0, x1, y = 180, 1740, 560
    d.line((x0, y, x1, y), fill=(220, 225, 235, int(220 * appear(t, t0))), width=8)
    d.line((x0, y, x0 + (x1 - x0) * u, y), fill=ACC + (255,), width=14)
    for i, (p, lab, col) in enumerate(((0.0, '朝7時\n起きる', GREEN), (0.12, '17時間', NIGHT), (0.30, '24時間\n徹夜', SUN), (0.55, '3日目', PINK), (1.0, '11日目', RED))):
        a = appear(t, t0 + p * 3.0); x = x0 + (x1 - x0) * p
        if a > 0:
            d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=col + (int(255 * a),))
            for j, ln in enumerate(lab.split('\n')): alpha_text(im, (x, (y - 80 - (len(lab.split(chr(10))) - 1 - j) * 62) if i == 1 else (y + 80 + j * 62)), ln, Fo(52), col if j == 0 else WHITE, a, sw=3)
    tq = at('title', '実際の', pre)
    if t > tq: alpha_text(im, (W / 2, 900), '頭と体に 何が起きる？ 実際の研究の数字で', Fo(66), ICE, appear(t, tq))
    return finish(im, gt, caption=cap('ck2'))
def s_t17(t, Tt, gt, pre):
    im = base('nt3', t, Tt, 0.7, z0=1.0, z1=1.12); u = ease(t / 2.0); hud(im, 17 * u if t < 2.0 else 17, appear(t, 0.0), NIGHT)
    alpha_text(im, (90, 150), '起きてから 17時間', Fo(96), NIGHT, appear(t, 0.1), anchor='lm', sw=3)
    alpha_text(im, (90, 255), '＝ 夜中の12時', Fo(64), WHITE, appear(t, at('t17', '夜中', pre)), anchor='lm', sw=3)
    tm = at('t17', '血液中', pre)
    if t > tm: meter(im, 160, 520, 1100, 0.05 * ease((t - tm) / 1.5), appear(t, tm))
    ts = at('t17', 'お酒を', pre)
    if t > ts and t < at('t17', '反応の', pre): fact(im, 'お酒を飲んだ人と 同じくらい', appear(t, ts), 160, 800, 64, WHITE, RED)
    tr = at('t17', '反応の', pre)
    if t > tr:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, tr); d.rounded_rectangle((140, 700, 1780, 1010), 22, fill=(0, 0, 0, int(180 * a)))
        alpha_text(im, (180, 745), '反応の速さ（かかる時間）', Fb(34), GREY, a, anchor='lm', sw=2); ppx = 640
        bar(d, 520, 830, ppx, 1, GREEN, 30, int(235 * a)); alpha_text(im, (490, 830), 'よく寝た人', Fo(42), GREEN, a, anchor='rm')
        uu = ease((t - tr - 0.4) / 1.2); bar(d, 520, 935, ppx * 1.5, uu, RED, 30); alpha_text(im, (490, 935), '17時間', Fo(42), RED, a, anchor='rm')
        alpha_text(im, (520 + ppx * 1.5 * max(uu, 0.1) + 30, 935), '約5割 遅い', Fo(54), WHITE, appear(t, tr + 1.4), anchor='lm')
    return finish(im, gt, caption=cap('nt3'), src='出典：米国 CDC/NIOSH、ハーバード大学 睡眠医学部門（目安）')
def s_t24(t, Tt, gt, pre):
    im = base('sr1', t, Tt, 0.75, blue=0.05, z0=1.0, z1=1.12); hud(im, 17 + 7 * ease(t / 2.0), 1.0, SUN)
    alpha_text(im, (90, 150), '起きてから 24時間', Fo(96), SUN, appear(t, 0.1), anchor='lm', sw=3)
    alpha_text(im, (90, 255), '次の日の朝7時 ＝ 徹夜', Fo(64), WHITE, appear(t, at('t24', '次の日', pre)), anchor='lm', sw=3)
    tm = at('t24', '頭の働き', pre); tk = at('t24', 'しかも', pre)
    if t > tm: meter(im, 160, 520, 1100, 0.05 + 0.05 * ease((t - tm) / 1.5), appear(t, tm))
    tv = at('t24', 'かなり', pre)
    if tv < t < tk: fact(im, 'かなり 酔っぱらった状態', appear(t, tv), 160, 820, 70, WHITE, RED)
    if t > tk:
        fact(im, '寝不足のときは', appear(t, tk), 160, 780, 52)
        fact(im, '自分の疲れに 気づきにくい', appear(t, at('t24', '自分が', pre)), 160, 930, 66, WHITE, RED)
    return finish(im, gt, caption=cap('sr1'), src='出典：米国 CDC/NIOSH、ハーバード大学 睡眠医学部門（目安）')
def s_why(t, Tt, gt, pre):
    im = base('sb4', t, Tt, 0.35, blue=0.2, z0=1.05, z1=1.15, blur=2); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), 'なぜ 頭の働きが落ちる？', Fo(84), WHITE, appear(t, 0.05))
    tf = at('why', '起きている時間', pre); tz = at('why', 'とくに', pre)
    if tf < t < tz + 0.3:
        a = appear(t, tf); x0, x1, y0, y1 = 260, 1660, 300, 860
        d.rounded_rectangle((x0 - 120, y0 - 60, x1 + 60, y1 + 110), 22, fill=(0, 0, 0, int(170 * a)))
        d.line((x0, y1, x1, y1), fill=WHITE + (int(220 * a),), width=4); d.line((x0, y0, x0, y1), fill=WHITE + (int(220 * a),), width=4)
        for hh in (0, 6, 12, 18, 24): xx = x0 + (x1 - x0) * hh / 24; alpha_text(im, (xx, y1 + 45), f'{hh}時間', Fb(30), GREY, a, sw=2)
        u = ease((t - tf) / 3.0)
        pts1 = [(x0 + (x1 - x0) * k / 40 * u, y1 - 40 - (y1 - y0 - 80) * (k / 40 * u) ** 0.8) for k in range(41)]
        pts2 = [(x0 + (x1 - x0) * k / 40 * u, y0 + 40 + (y1 - y0 - 80) * (k / 40 * u) ** 1.4) for k in range(41)]
        d.line(pts1, fill=RED + (255,), width=12); d.line(pts2, fill=ACC + (255,), width=12)
        alpha_text(im, (pts1[-1][0] - 20, pts1[-1][1] - 50), '眠りたい力', Fo(50), RED, a, anchor='rm', sw=3)
        alpha_text(im, (x0 + 40, y0 + 0), '頭のさえ', Fo(50), ACC, appear(t, at('why', '頭のさえ', pre)), anchor='lm', sw=3)
    if t > tz:
        a = appear(t, tz); cx, cy = 700, 600
        d.ellipse((cx - 420, cy - 300, cx + 420, cy + 280), fill=(235, 170, 185, int(200 * a)), outline=WHITE + (int(230 * a),), width=6)
        g = 0.6 + 0.4 * math.sin(gt * 4); d.ellipse((cx - 420, cy - 230, cx - 120, cy + 150), fill=RED + (int(170 * a * g),))
        alpha_text(im, (cx - 270, cy - 40), '前頭前野', Fo(54), WHITE, a, sw=3)
        alpha_text(im, (cx, cy + 360), '← おでこ側', Fb(34), GREY, a, sw=2)
        fact(im, '考える・判断する 場所', appear(t, at('why', '考えたり', pre)), 1200, 450, 52)
        fact(im, '寝不足に とくに弱い', appear(t, at('why', '考えたり', pre) + 0.6), 1200, 620, 52, WHITE, RED)
        fact(im, '→ 疲れに 気づきにくい', appear(t, at('why', 'だから', pre)), 1200, 790, 52)
    return finish(im, gt, caption=cap('sb4'), src='出典：ハーバード大学 睡眠医学部門')
def s_rh(t, Tt, gt, pre):
    im = R.darkbg(W, H, (20, 16, 40)).copy()
    alpha_text(im, (W / 2, 200), 'このまま 何日も 起き続けたら？', Fo(88), WHITE, appear(t, 0.1))
    pill_days(im, 170, 450, 11, 11 * ease((t - 0.6) / (Tt * 0.6)), appear(t, 0.5), 128, 14)
    alpha_text(im, (W / 2, 820), 'ここからは 実際の記録', Fo(92), PINK, appear(t, at('rh', 'ここから', pre)), sw=3)
    return finish(im, gt)
def s_rec(t, Tt, gt, pre):
    im = base('ck1', t, Tt, 0.4, blue=0.2, z0=1.05, z1=1.15, blur=3)
    alpha_text(im, (W / 2, 260), '1963年12月 〜 1964年1月', Fo(90), WHITE, appear(t, 0.1), sw=3)
    alpha_text(im, (W / 2, 400), 'アメリカ', Fo(80), PINK, appear(t, at('rec', 'アメリカ', pre)), sw=3)
    fact(im, '研究者が見守る中で 寝ないでいる記録に挑戦', appear(t, at('rec', '研究者', pre)), W / 2 - 640, 620, 56)
    pill_days(im, 170, 800, 11, 1 * ease((t - at('rec', '挑戦', pre)) / 1.0), appear(t, at('rec', '寝ないで', pre)), 128, 14)
    return finish(im, gt, caption=cap('ck1'), src='出典：NPR（2024年1月28日）')
def s_d3(t, Tt, gt, pre):
    im = base('bd1', t, Tt, 0.6, blue=0.25, z0=1.0, z1=1.15); hud(im, 48 + 24 * ease(t / 1.5), 1.0, PINK)
    alpha_text(im, (90, 150), '3日目', Fo(120), PINK, appear(t, 0.1), anchor='lm', sw=4)
    pill_days(im, 90, 250, 11, 3, appear(t, 0.3), 70, 10, lab=False)
    fact(im, '吐き気がする', appear(t, at('d3', '吐き気', pre)), 90, 500, 62, WHITE, PINK)
    fact(im, '物を覚えておくのが 難しい', appear(t, at('d3', '物を', pre)), 90, 680, 62, WHITE, PINK)
    tb = at('d3', '体は', pre)
    if t > tb: fact(im, '体は動くのに 頭の働きが 落ちていく', appear(t, tb), 90, 880, 58, WHITE, RED)
    return finish(im, gt, caption=cap('bd1'), src='出典：NPR（2024）', image_tag=True)
def s_d7(t, Tt, gt, pre):
    im = base('ck3', t, Tt, 0.55, blue=0.2, z0=1.0, z1=1.2); day = 4 + 6 * ease(t / (Tt * 0.7)); hud(im, int(day) * 24, 1.0, PINK)
    alpha_text(im, (90, 150), f'{int(day)}日目', Fo(120), PINK, appear(t, 0.1), anchor='lm', sw=4)
    pill_days(im, 90, 250, 11, day, appear(t, 0.2), 70, 10, lab=False)
    fact(im, 'いらいら・怒りっぽく', appear(t, at('d7', 'いらいら', pre)), 90, 470, 66, WHITE, RED)
    tb = at('d7', '体は', pre)
    if t > tb:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, tb); d.rounded_rectangle((70, 620, 1560, 980), 22, fill=(0, 0, 0, int(180 * a)))
        bar(d, 330, 720, 900, 1, GREEN, 32, int(235 * a)); alpha_text(im, (300, 720), '体', Fo(52), GREEN, a, anchor='rm'); alpha_text(im, (1260, 720), '元気', Fo(46), WHITE, a, anchor='lm', sw=3)
        tk = at('d7', '心と頭', pre); v = 1 - 0.65 * ease((t - tk) / 1.5) if t > tk else 1
        bar(d, 330, 880, 900, v, PINK if v > 0.6 else RED, 32, int(235 * a)); alpha_text(im, (300, 880), '心と頭', Fo(52), PINK, a, anchor='rm')
        if t > tk: alpha_text(im, (330 + 900 * v + 30, 880), '変わっていく', Fo(46), WHITE, appear(t, tk + 0.8), anchor='lm')
    return finish(im, gt, caption=cap('ck3'), src='出典：NPR（2024）')
def s_d11(t, Tt, gt, pre):
    im = base('dg1', t, Tt, 0.3, blue=0.1, z0=1.0, z1=1.15, blur=2); hud(im, 240 + 24 * ease(t / 2), 1.0, RED)
    alpha_text(im, (90, 150), '11日目', Fo(120), RED, appear(t, 0.1), anchor='lm', sw=4)
    pill_days(im, 90, 250, 11, 11, appear(t, 0.2), 70, 10, lab=False, hi=11)
    tn = at('d11', '二百', pre)
    if t > tn:
        h = int(min(264, 200 + (t - tn) * 60)); alpha_text(im, (W / 2, 580), f'{h}時間', Fo(250), WHITE, appear(t, tn), sw=8)
    tk = at('d11', 'これが', pre)
    if t > tk: fact(im, '記録に残る 人間の答え', appear(t, tk), W / 2 - 400, 880, 72, WHITE, RED)
    return finish(im, gt, caption=cap('dg1'), src='出典：NPR（2024）／Gulevich ほか（1966）')
def s_sleep(t, Tt, gt, pre):
    im = base('ct1', t, Tt, 0.85, blue=0.05, z0=1.0, z1=1.12)
    fact(im, 'そのあと 眠ったのは', appear(t, 0.2), 90, 200, 56)
    th = at('sleep', 'およそ', pre)
    if t > th: alpha_text(im, (110, 400), '約14時間', Fo(170), ACC, appear(t, th), anchor='lm', sw=6)
    tg = at('sleep', '目が', pre)
    if t > tg: fact(im, '少しぼんやりする程度', appear(t, tg), 90, 660, 56)
    tm = at('sleep', '医学的', pre)
    if t > tm: fact(im, '医学的には 健康だった', appear(t, tm), 90, 840, 64, WHITE, GREEN)
    return finish(im, gt, caption=cap('ct1'), src='出典：NPR（2024）', image_tag=True)
def s_gn(t, Tt, gt, pre):
    im = base('ck1', t, Tt, 0.35, z0=1.1, z1=1.2, blur=3); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.1)
    d.rounded_rectangle((200, 170, W - 200, 900), 30, fill=(40, 0, 0, int(200 * a)), outline=RED + (int(255 * a),), width=6)
    alpha_text(im, (W / 2, 280), '⚠ まねは 絶対にしないで', Fo(84), RED, a, sw=3)
    alpha_text(im, (W / 2, 470), 'ギネス世界記録は 1996年に', Fo(66), WHITE, appear(t, at('gn', 'ギネス', pre)))
    alpha_text(im, (W / 2, 580), '寝ない記録を 数えるのをやめた', Fo(66), WHITE, appear(t, at('gn', '数える', pre)))
    alpha_text(im, (W / 2, 760), '体に害がある 危険な挑戦', Fo(84), RED, appear(t, at('gn', '体に害', pre)), sw=3)
    return finish(im, gt, caption=cap('ck1'), src='出典：NPR（2024）')
def s_rat(t, Tt, gt, pre):
    tn = at('rat', 'ネズミ', pre); tt = at('rat', 'たくさん', pre)
    im = base('rt2' if t < tt else 'rt1', t, Tt, 0.7, blue=0.08, z0=1.0, z1=1.12)
    fact(im, 'もっと続けたら？', appear(t, 0.1), 90, 170, 60)
    if t > tn: fact(im, 'ネズミの実験（1989年）', appear(t, tn), 90, 330, 56, WHITE, PINK)
    t10 = at('rat', '十匹', pre)
    if t > t10:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t10); d.rounded_rectangle((70, 560, 1850, 900), 22, fill=(0, 0, 0, int(190 * a)))
        x0, x1, y = 200, 1700, 760; ppd = (x1 - x0) / 35
        d.line((x0, y, x1, y), fill=(220, 225, 235, int(220 * a)), width=6)
        for dd in (0, 10, 20, 30): xx = x0 + dd * ppd; d.line((xx, y - 14, xx, y + 14), fill=WHITE + (int(220 * a),), width=4); alpha_text(im, (xx, y + 50), f'{dd}日', Fb(32), GREY, a, sw=2)
        ta = at('rat', '十一日から', pre)
        if t > ta:
            u = ease((t - ta) / 1.2); d.rounded_rectangle((x0 + 11 * ppd, y - 30, x0 + (11 + 21 * u) * ppd, y + 30), 14, fill=RED + (220,))
            alpha_text(im, (x0 + 21.5 * ppd, y - 80), '11〜32日', Fo(64), RED, appear(t, ta), sw=3)
        alpha_text(im, (110, 620), '眠らせないネズミ 10匹すべて', Fo(46), WHITE, a, anchor='lm')
    if t > tt: fact(im, 'たくさん食べても 体重が減った', appear(t, tt), 90, 990, 56, WHITE, RED)
    return finish(im, gt, caption=cap('rt2' if t < tt else 'rt1'), src='出典：Rechtschaffen ほか（1989）Sleep 12: 68-87')
def s_six(t, Tt, gt, pre):
    im = base('bd1', t, Tt, 0.35, blue=0.3, z0=1.15, z1=1.25, blur=3); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), 'もう1つ 身近で怖い数字', Fo(80), WHITE, appear(t, 0.1))
    tb = at('six', '毎晩', pre)
    if t > tb:
        a = appear(t, tb); alpha_text(im, (W / 2, 260), '毎晩 6時間しか寝ない生活を 10日', Fo(62), ICE, a)
        x0, yb = 260, 760; bw = 110; ph = 50
        for i in range(10):
            aa = appear(t, tb + 0.25 * i, 0.3); x = x0 + i * (bw + 30)
            d.rounded_rectangle((x, yb - 9 * ph, x + bw, yb), 12, outline=(200, 210, 230, int(120 * aa)), width=3)
            d.rounded_rectangle((x + 6, yb - 6 * ph, x + bw - 6, yb - 4), 10, fill=NIGHT + (int(230 * aa),))
            alpha_text(im, (x + bw / 2, yb + 40), f'{i + 1}日', Fb(30), GREY, aa, sw=2)
        alpha_text(im, (x0 - 30, yb - 7 * ph), '7時間', Fb(30), GREEN, a, anchor='rm', sw=2); d.line((x0 - 20, yb - 7 * ph, x0 + 10 * (bw + 30), yb - 7 * ph), fill=GREEN + (int(220 * a),), width=4)
        alpha_text(im, (x0 - 30, yb - 6 * ph), '6時間', Fb(30), NIGHT, a, anchor='rm', sw=2)
    te = at('six', '徹夜を一回', pre)
    if t > te: fact(im, '＝ 徹夜を1回したのと 同じくらい', appear(t, te), W / 2 - 560, 950, 66, WHITE, RED)
    return finish(im, gt, caption=cap('bd1'), src='出典：ハーバード大学 睡眠医学部門（目安）')
def s_jp(t, Tt, gt, pre):
    im = base('iss073e0842595', t, Tt, 0.85, blue=0.05, z0=1.0, z1=1.15)
    alpha_text(im, (90, 150), '日本人の 平均の睡眠時間', Fo(76), WHITE, appear(t, 0.1), anchor='lm', sw=3)
    tn = at('jp', '七時間', pre)
    if t > tn: alpha_text(im, (110, 330), '7時間22分', Fo(170), ACC, appear(t, tn), anchor='lm', sw=6)
    to = at('jp', 'オーイー', pre)
    if t > to:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, to); d.rounded_rectangle((70, 500, 1060, 820), 22, fill=(0, 0, 0, int(180 * a)))
        alpha_text(im, (110, 550), 'OECD 33か国の 長い順', Fb(36), GREY, a, anchor='lm', sw=2)
        for i in range(33):
            u = appear(t, to + 0.04 * i, 0.3); x = 110 + i * 28; hh = 170 - i * 2.2
            d.rectangle((x, 790 - hh, x + 20, 790), fill=(RED if i == 32 else (120, 140, 170)) + (int(230 * u),))
        alpha_text(im, (1000, 600), '日本', Fo(50), RED, appear(t, at('jp', 'いちばん', pre)), anchor='rm', sw=3)
        alpha_text(im, (1000, 670), 'いちばん短い', Fo(46), WHITE, appear(t, at('jp', 'いちばん', pre)), anchor='rm', sw=3)
    tp = at('jp', '一億', pre)
    if t > tp: fact(im, '1億2600万人の多くが 少しずつ寝不足？', appear(t, tp), 90, 940, 60, WHITE, RED)
    return finish(im, gt, caption=cap('iss073e0842595'), src='出典：OECD（2021年公表の各国の平均睡眠時間）')
def s_verdict(t, Tt, gt, pre):
    tb = at('verdict', 'でも', pre)
    im = base('dg1' if t < tb else 'nt3', t, Tt, 0.4, blue=0.15, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 130), '結論', Fo(90), WHITE, appear(t, 0.05))
    alpha_text(im, (W * 0.27, 330), '記録の上では', Fo(54), PINK, appear(t, at('verdict', '記録の上', pre)))
    alpha_text(im, (W * 0.27, 480), '11日', Fo(170), PINK, appear(t, at('verdict', '十一日', pre)), sw=5)
    if t > tb:
        alpha_text(im, (W * 0.70, 330), '本当に怖いのは', Fo(54), RED, appear(t, tb))
        alpha_text(im, (W * 0.70, 480), '17時間', Fo(170), RED, appear(t, at('verdict', 'たった', pre)), sw=5)
        fact(im, 'お酒を飲んだのと 同じくらい 頭の働きが落ちる', appear(t, at('verdict', 'お酒', pre)), 180, 720, 58)
        fact(im, 'しかも 自分では気づきにくい', appear(t, at('verdict', 'そして', pre)), 180, 900, 64, WHITE, RED)
    return finish(im, gt, caption=cap('dg1' if t < tb else 'nt3'))
def s_lesson(t, Tt, gt, pre):
    im = base('ct2', t, Tt, 0.75, blue=0.05, z0=1.0, z1=1.12)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 700, W, 1040), fill=(0, 0, 0, 150))
    alpha_text(im, (W / 2, 780), '眠気は 体からの 大事な合図', Fo(84), WHITE, appear(t, 0.1), sw=3)
    alpha_text(im, (W / 2, 930), '今夜は 少しだけ早く 布団へ', Fo(84), ACC, appear(t, at('lesson', '今夜', pre)), sw=3)
    return finish(im, gt, caption=cap('ct2'))
def s_outro(t, Tt, gt, pre):
    im = base('yw1', t, Tt, 0.55, blue=0.05, z0=1.1, z1=1.2, blur=2)
    alpha_text(im, (W / 2, 330), 'あなたが いちばん長く', Fo(100), WHITE, appear(t, 0.1))
    alpha_text(im, (W / 2, 490), '起きていたのは 何時間？', Fo(110), ACC, appear(t, at('outro', '起きて', pre)), sw=3)
    alpha_text(im, (W / 2, 720), 'コメントで 教えてね！', Fo(76), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, caption=cap('yw1'))
def s_end(t, Tt, gt, pre):
    im = base('nt3', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.8), ('t17', s_t17, 0.5, 1.0), ('t24', s_t24, 0.5, 1.0), ('why', s_why, 0.3, 1.0), ('rh', s_rh, 0.3, 0.8),
         ('rec', s_rec, 0.4, 0.6), ('d3', s_d3, 0.5, 0.8), ('d7', s_d7, 0.4, 1.0), ('d11', s_d11, 0.5, 1.2), ('sleep', s_sleep, 0.4, 0.8), ('gn', s_gn, 0.3, 0.8),
         ('rat', s_rat, 0.4, 1.0), ('six', s_six, 0.4, 1.2), ('jp', s_jp, 0.4, 1.0), ('verdict', s_verdict, 0.4, 1.0), ('lesson', s_lesson, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
        import os; os.makedirs(f'{G}/still', exist_ok=True)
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
