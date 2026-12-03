"""時空のおっさん：本編の場面（python3 jscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
from prnd import Fo, Fb, Mi, PALE, GOLD, RED, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import sdraw as S
import jdraw as J
import pcont as C
G = '/home/claude/jko'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
CAPS = json.load(open(f'{G}/ph/caps.json'))
WHITE = (245, 246, 250); ORG = (255, 150, 70)
ILL = '絵：うわさの姿のイメージ（実在の人物ではありません）'
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def header(im, no, title, t):
    a = appear(t, 0.0, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle((0, 0, W, 150), fill=(0, 0, 0, int(150 * a)))
    alpha_text(im, (70, 58), f'言い伝え その{no}', Fb(40), GOLD, a, anchor='lm', sw=0)
    alpha_text(im, (70, 112), title, Mi(54), PALE, a, anchor='lm', sw=0)
def bullet(im, x, y, txt, t, t0, f=None, col=PALE, anchor='lm'):
    a = appear(t, t0, 0.6)
    if a <= 0: return
    alpha_text(im, (x + (1 - a) * 30, y), txt, f or Mi(58), col, a, anchor=anchor)
def base(name, t, Tt, dark=0.62, **kw): return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def cap(im, s): ImageDraw.Draw(im, 'RGBA').text((W - 24, 40), s, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
def finish(im, gt, fogk=0.2, caption=None, src=None):
    fog(im, gt, fogk); vignette(im, 0.8); d = ImageDraw.Draw(im, 'RGBA')
    if caption: cap(im, caption)
    if src: d.text((24, 1040), src, font=Fb(22), fill=(180, 185, 195), anchor='ls')
    R.note(d, W, H); return im
def C_(n): return CAPS[n]
def box(im, txt, a, y=910, f=None, col=GOLD, w=520):
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - w, y - 70, W / 2 + w, y + 70), 24, fill=(8, 10, 18, int(220 * a)), outline=col + (int(255 * a),), width=4)
    alpha_text(im, (W / 2, y), txt, f or Mi(74), col, a, sw=0)
def blend(a, b, k):
    return Image.blend(a.convert('RGB'), b.convert('RGB'), max(0.0, min(1.0, k)))
def corridor(t, Tt, gt, x=760, h=300, a=1.0, dark=0.55, phone=False, z0=1.0, z1=1.1):
    im = base('passage1.jpg', t, Tt, dark, blue=0.4, z0=z0, z1=z1, cx0=0.3, cx1=0.3)
    if a > 0: J.oji(im, x, 830 + h * 0.02, h, gt, a, phone=phone)
    return im
def quote(im, t, t0, y=800):
    a = appear(t, t0, 0.4)
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y - 95, W, y + 95), fill=(0, 0, 0, int(150 * a)))
    alpha_text(im, (W / 2, y), '「お前、なんでここにいるんだ」', Mi(96), WHITE, a, sw=3)
# ---------- 各場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ：だれもいない通路に立つ男
        im = corridor(t, 1, gt + 2, 900, 520, 1.0, 0.6, z0=1.25, z1=1.25)
        ctext(ImageDraw.Draw(im), (W / 2, 160), 'なんでここにいるんだ', Mi(100), WHITE, sw=5); return finish(im, gt, 0.15, caption=ILL)
    tp = at('hook', '人が', pre); th = at('hook', 'ひとりも', pre); ts = at('hook', 'そこへ', pre); tq = at('hook', '「お前', pre); tn = at('hook', 'この男', pre); ta = at('hook', '答えは', pre)
    if t < ts:
        a = base('esc.jpg', t, ts, 0.8, blue=0.2, z0=1.0, z1=1.08)
        b = base('passage1.jpg', t, ts, 0.62, blue=0.4, z0=1.0, z1=1.08, cx0=0.3, cx1=0.3)
        im = blend(a, b, (t - th + 0.3) / 1.0)
        alpha_text(im, (110, 230), '気づくと', Mi(80), PALE, appear(t, 0.3, 0.3), anchor='lm')
        alpha_text(im, (110, 380), '街から 人が', Mi(110), WHITE, appear(t, tp, 0.3), anchor='lm')
        alpha_text(im, (110, 540), 'ひとりも いない', Mi(140), RED, appear(t, th, 0.4), anchor='lm', sw=4)
        return finish(im, gt, 0.1, caption=C_('esc.jpg') if t < th + 0.2 else C_('passage1.jpg'))
    if t < tn:
        u = fade((t - ts) / max(0.1, tn - ts)); im = corridor(t, Tt, gt, 760, 260 + 200 * u, appear(t, ts, 1.2), 0.6, phone=False)
        alpha_text(im, (1100, 250), '作業着の男が', Mi(90), WHITE, appear(t, ts + 0.3), anchor='lm')
        quote(im, t, tq, 960)
        return finish(im, gt, 0.15, caption=ILL)
    im = corridor(t, Tt, gt, 760, 470, 1.0, 0.45).filter(ImageFilter.GaussianBlur(3))
    alpha_text(im, (W / 2, 330), 'この男は', Mi(80), PALE, appear(t, tn))
    alpha_text(im, (W / 2, 500), '何者なのか？', Mi(170), RED, appear(t, at('hook', '何者', pre), 0.4), sw=4)
    box(im, '答えは この動画の中で', appear(t, ta), 800, Mi(64))
    return finish(im, gt, 0.2, caption=ILL)
def band(im, name, y, h, t, Tt, a=1.0, cy=0.45):
    src = R.photo(name, W, h, bright=0.8, blue=0.3, over=1.0); u = t / max(Tt, 1)
    x0 = (src.width - W) * (0.2 + 0.6 * u); yy = int((src.height - h) * cy)
    part = src.crop((int(x0), yy, int(x0) + W, yy + h)).copy()
    if a < 1: part = Image.blend(im.crop((0, y, W, y + h)), part, a)
    im.paste(part, (0, y))
    d = ImageDraw.Draw(im, 'RGBA'); d.line((0, y, W, y), fill=GOLD + (int(160 * a),), width=2); d.line((0, y + h, W, y + h), fill=GOLD + (int(160 * a),), width=2)
def s_title(t, Tt, gt, pre):
    im = R.darkbg(W, H, (16, 22, 36)).copy(); band(im, 'kplat2.jpg', 560, 330, t, Tt, appear(t, 0.0, 1.0), cy=0.6)
    alpha_text(im, (W / 2, 150), 'ネットで語りつがれる都市伝説', Mi(56), GREY, appear(t, 0.1), sw=0)
    alpha_text(im, (W / 2, 350), '時空のおっさん', Mi(170), WHITE, appear(t, at('title', '「時空', pre), 0.8))
    alpha_text(im, (W / 2, 960), 'だれもいない街に 現れる男', Mi(64), PALE, appear(t, at('title', '都市伝説', pre), 0.6))
    return finish(im, gt, 0.18, caption=C_('kplat2.jpg'))
def s_where(t, Tt, gt, pre):
    te = at('where', '駅の', pre); tk = at('where', '交差点', pre); ti = at('where', '家の近く', pre); th = at('where', '北海道', pre); tr = at('where', 'いつもの', pre)
    if t < tk:
        im = base('kplat2.jpg', t, tk, 0.72, blue=0.3, z0=1.0, z1=1.12)
        alpha_text(im, (110, 240), '舞台は ごくふつうの街', Mi(76), WHITE, appear(t, 0.2), anchor='lm')
        bullet(im, 110, 880, '駅のホーム', t, te, Mi(110), GOLD)
        return finish(im, gt, 0.08, caption=C_('kplat2.jpg'))
    if t < ti:
        im = base('sakurada.jpg', t - tk, ti - tk, 0.72, blue=0.3, z0=1.95, z1=2.05, cy0=1.0, cy1=1.0, cx0=0.4, cx1=0.45)
        bullet(im, 110, 880, '交差点', t, tk, Mi(120), GOLD); return finish(im, gt, 0.08, caption=C_('sakurada.jpg'))
    if t < th:
        im = base('fogstreet.jpg', t - ti, th - ti, 0.7, blue=0.4, z0=1.0, z1=1.1)
        bullet(im, 110, 880, '家の近くの道', t, ti, Mi(120), GOLD); return finish(im, gt, 0.1, caption=C_('fogstreet.jpg'))
    if t < tr:
        im = R.darkbg(W, H, (12, 22, 40)).copy(); u = ease((t - th) / 2.0)
        P = S.worldmap(im, W * 0.36, H * 0.52, 30 + 8 * u, 37.5, 137.5, hi=('Japan',), hi_col=(70, 90, 140))
        for i, (la, lo) in enumerate(((43.06, 141.35), (38.27, 140.87), (35.68, 139.76), (35.18, 136.91), (34.69, 135.5), (34.39, 132.46), (33.59, 130.4))):
            a = appear(t, th + 0.3 + i * 0.25); d = ImageDraw.Draw(im, 'RGBA'); x, y = P(la, lo); r = 14 + 4 * math.sin(gt * 3 + i)
            d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD + (int(255 * a),), width=4); alpha_text(im, (x, y - 2), '?', Fb(26), GOLD, a, sw=0)
        bullet(im, 1150, 420, 'どこか1つの', t, at('where', 'どこか', pre), Mi(72), PALE)
        bullet(im, 1150, 560, '場所ではない', t, at('where', '場所', pre), Mi(96), WHITE)
        return finish(im, gt, 0.04, src='地図：Natural Earth（点は「どこでも」のイメージで、体験談の場所ではありません）')
    k = appear(t, at('where', 'ちがう', pre), 1.2)
    a = base('fogstreet.jpg', t - tr, Tt - tr, 0.8, blue=0.1, z0=1.1, z1=1.2)
    b = base('fogstreet.jpg', t - tr, Tt - tr, 0.5, blue=0.8, z0=1.1, z1=1.2)
    im = blend(a, b, k)
    bullet(im, 110, 260, 'いつもの帰り道が', t, tr, Mi(76), PALE)
    bullet(im, 110, 410, 'ある日とつぜん', t, at('where', 'ある日', pre), Mi(76), WHITE)
    bullet(im, 110, 580, 'ちがう世界に', t, at('where', 'ちがう', pre), Mi(120), ICE)
    return finish(im, gt, 0.1 + 0.2 * k, caption=C_('fogstreet.jpg'))
def board(im, x, y, w, h, t, a, nl=8):
    """ネットの掲示板の画面（内容は伏せたイメージ）"""
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((x, y, x + w, y + h), 18, fill=(235, 236, 230, int(240 * a)), outline=(120, 120, 120, int(255 * a)), width=3)
    d.rectangle((x, y, x + w, y + 60), fill=(60, 70, 90, int(255 * a))); alpha_text(im, (x + 30, y + 30), '匿名の掲示板（イメージ）', Fb(30), PALE, a, anchor='lm', sw=0)
    for i in range(nl):
        k = fade(t * 3 - i)
        if k <= 0: continue
        yy = y + 100 + i * ((h - 130) / nl); d.rectangle((x + 30, yy, x + 30 + 220, yy + 18), fill=(40, 110, 60, int(200 * a * k)))
        L = int((w - 120) * (0.5 + 0.45 * math.sin(i * 2.3)) * k); d.rectangle((x + 30, yy + 30, x + 30 + L, yy + 46), fill=(90, 90, 90, int(170 * a * k)))
        if i % 3 == 1 and k > 0.5:   # どの書きこみにも「作業着の男」
            d.rounded_rectangle((x + w - 330, yy - 4, x + w - 40, yy + 50), 10, fill=(255, 150, 70, int(220 * a * k)))
            alpha_text(im, (x + w - 185, yy + 23), '作業着の男', Fb(30), (20, 20, 20), a * k, sw=0)
def s_origin(t, Tt, gt, pre):
    ti = at('origin', 'インターネット', pre); tg = at('origin', 'どの話', pre); td = at('origin', 'だから', pre)
    if t < td:
        im = R.darkbg(W, H, (18, 20, 30)).copy()
        alpha_text(im, (W / 2, 110), '広まったのは 2000年代の前半', Mi(70), WHITE, appear(t, 0.2))
        board(im, 360, 220, 1200, 640, (t - 0.8) * (0.35 if t < tg else 1.0), appear(t, 0.8))
        bullet(im, W / 2, 960, '似た体験談が いくつも書きこまれた', t, at('origin', '似た', pre), Mi(60), GOLD, anchor='mm')
        return finish(im, gt, 0.03, src='テレ東プラス（2025年5月）：2000年代前半の匿名掲示板「2ちゃんねる」が起源とされる')
    im = base('kplat.jpg', t - td, Tt - td, 0.45, blue=0.4, z0=1.05, z1=1.15, blur=3)
    J.oji(im, 1450, 900, 520, gt, appear(t, td, 1.0))
    alpha_text(im, (720, 400), 'だから', Mi(70), PALE, appear(t, td))
    alpha_text(im, (720, 580), '「時空のおっさん」', Mi(120), WHITE, appear(t, at('origin', '「時空', pre)))
    alpha_text(im, (720, 760), 'と呼ばれるように', Mi(70), GOLD, appear(t, at('origin', '呼ばれる', pre)))
    return finish(im, gt, 0.1, caption=ILL)
def wave(im, x0, y, w, amp, gt, a=1.0, col=ICE):
    d = ImageDraw.Draw(im, 'RGBA'); pts = []
    for i in range(0, int(w), 6):
        v = i / w; pts.append((x0 + i, y + amp * math.sin(i * 0.11 + gt * 9) * math.sin(i * 0.023 + gt * 2) * (0.5 + 0.5 * math.sin(v * 3.1))))
    d.line(pts, fill=col + (int(230 * a),), width=6)
def s_l1(t, Tt, gt, pre):
    to = at('l1', 'ふと', pre); tc = at('l1', '車も', pre); ts = at('l1', '信号も', pre); tw = at('l1', 'その日', pre)
    if t < tc:
        im = base('passage1.jpg', t, tc, 0.62, blue=0.4, z0=1.05, z1=1.2, cx0=0.3, cx1=0.3)
        header(im, 1, '人が消えた街', t)
        bullet(im, 110, 300, 'いつもの道を 歩いていると', t, at('l1', 'いつもの', pre), Mi(64), PALE)
        amp = 60 * (1 - appear(t, at('l1', '消える', pre), 0.8))
        a = appear(t, to)
        if a > 0:
            wave(im, 1000, 820, 800, amp, gt, a); alpha_text(im, (1400, 920), '音が 消える', Mi(80), WHITE, appear(t, at('l1', '音が', pre)))
        return finish(im, gt, 0.1, caption=C_('passage1.jpg'))
    if t < ts:
        im = base('sakurada.jpg', t - tc, ts - tc, 0.6, blue=0.4, z0=1.95, z1=2.05, cy0=1.0, cy1=1.0, cx0=0.3, cx1=0.4)
        header(im, 1, '人が消えた街', t)
        bullet(im, 110, 330, '車も', t, tc, Mi(100), WHITE); bullet(im, 110, 480, '人も', t, at('l1', '人も', pre), Mi(100), WHITE)
        bullet(im, 110, 660, 'いない', t, at('l1', 'いない', pre), Mi(140), RED)
        return finish(im, gt, 0.1, caption=C_('sakurada.jpg'))
    if t < tw:
        im = base('maru_night.jpg', t - ts, tw - ts, 0.8, blue=0.25, z0=1.1, z1=1.25, cx0=0.4, cx1=0.5, cy0=0.6, cy1=0.6)
        header(im, 1, '人が消えた街', t)
        bullet(im, 110, 300, '信号も お店の明かりも', t, ts, Mi(70), PALE)
        bullet(im, 110, 430, 'ついているのに', t, at('l1', 'ついて', pre), Mi(80), WHITE)
        bullet(im, 110, 880, 'だれも いない', t, at('l1', 'だれも', pre), Mi(120), RED)
        return finish(im, gt, 0.06, caption=C_('maru_night.jpg'))
    im = base('fogstreet.jpg', t - tw, Tt - tw, 0.7, blue=0.45, z0=1.0, z1=1.1)
    header(im, 1, '人が消えた街', t)
    bullet(im, 110, 330, 'よく晴れた日ではなく', t, at('l1', 'よく晴れた', pre), Mi(66), PALE)
    bullet(im, 110, 480, 'どんよりした日が多い', t, at('l1', 'どんより', pre), Mi(90), WHITE)
    return finish(im, gt, 0.3, caption=C_('fogstreet.jpg'))
def s_l2(t, Tt, gt, pre):
    tf = at('l2', '服は', pre); tq = at('l2', 'そして', pre); tp = at('l2', '男は、携帯', pre)
    if t < tf:
        u = fade(t / max(0.1, tf)); im = base('fogstreet.jpg', t, tf, 0.6, blue=0.45, z0=1.0, z1=1.12)
        J.oji(im, 1250, 800, 200 + 80 * u, gt, appear(t, at('l2', 'ひとりだけ', pre), 1.5))
        header(im, 2, '作業着の男', t)
        bullet(im, 110, 330, 'だれもいない街に', t, at('l2', 'だれも', pre), Mi(66), PALE)
        bullet(im, 110, 480, 'ひとりだけ 男が現れる', t, at('l2', 'ひとりだけ', pre), Mi(84), WHITE)
        return finish(im, gt, 0.25, caption=C_('fogstreet.jpg') + '／人物は' + ILL[2:])
    if t < tq:
        im = R.darkbg(W, H, (16, 18, 28)).copy(); R.glow(im, 1300, 420, 520, (255, 200, 150), 110); J.oji(im, 1300, 1000, 820, gt, 1.0, lit=0.2)
        header(im, 2, '作業着の男', t); d = ImageDraw.Draw(im, 'RGBA')
        a = appear(t, at('l2', 'オレンジ', pre))
        if a > 0:
            d.line((1180, 560, 900, 560), fill=ORG + (int(255 * a),), width=4); alpha_text(im, (870, 560), 'オレンジ色などの 作業着', Mi(64), ORG, a, anchor='rm')
        a = appear(t, at('l2', 'ヘルメット', pre))
        if a > 0:
            d.line((1240, 230, 900, 300), fill=PALE + (int(255 * a),), width=4); alpha_text(im, (870, 300), 'ヘルメットや 帽子', Mi(64), PALE, a, anchor='rm')
        return finish(im, gt, 0.08, caption=ILL)
    if t < tp:
        im = corridor(t - tq, tp - tq, gt, 900, 520, 1.0, 0.5, z0=1.15, z1=1.25)
        header(im, 2, '作業着の男', t)
        bullet(im, 110, 330, '少し 乱暴な口ぶりで', t, tq + 0.2, Mi(66), PALE); quote(im, t, at('l2', '「お前', pre), 900)
        return finish(im, gt, 0.12, caption=ILL)
    im = R.darkbg(W, H, (14, 16, 26)).copy(); R.glow(im, 1350, 420, 520, (160, 200, 255), 100); J.oji(im, 1350, 1000, 820, gt, 1.0, phone=True, lit=0.18)
    header(im, 2, '作業着の男', t)
    bullet(im, 110, 420, '携帯電話で', t, tp + 0.2, Mi(84), WHITE)
    bullet(im, 110, 570, 'どこかと 連絡をとっている', t, at('l2', 'どこかと', pre), Mi(72), GOLD)
    return finish(im, gt, 0.08, caption=ILL)
def s_rh(t, Tt, gt, pre):
    im = corridor(t, Tt, gt, 800, 360, 1.0, 0.35).filter(ImageFilter.GaussianBlur(5))
    alpha_text(im, (W / 2, 420), 'でも、本当に不思議なのは', Mi(96), PALE, appear(t, 0.1, 0.5))
    alpha_text(im, (W / 2, 620), 'ここから', Mi(150), RED, appear(t, at('rh', 'ここから', pre), 0.5), sw=4)
    return finish(im, gt, 0.35, caption=ILL)
def s_l3(t, Tt, gt, pre):
    tb = at('l3', 'でも', pre); tf = at('l3', 'ふと気づく', pre); td = at('l3', 'だから', pre)
    if t < tf:
        im = corridor(t, tf, gt, 850, 440 if t < tb else 470, 1.0, 0.5, z0=1.1, z1=1.2)
        header(im, 3, '気づくと 元の世界', t)
        bullet(im, 110, 300, 'はじめは 怒ったような口ぶり', t, at('l3', 'はじめ', pre), Mi(64), PALE)
        bullet(im, 110, 440, '話しているうちに', t, tb, Mi(64), PALE)
        bullet(im, 110, 580, '少し やさしくなる', t, at('l3', 'やさしく', pre), Mi(84), GOLD)
        return finish(im, gt, 0.15, caption=ILL)
    if t < td:
        k = appear(t, at('l3', 'いつもの', pre), 0.8)
        a = corridor(t, Tt, gt, 850, 470, 1 - k, 0.5, z0=1.2, z1=1.2); b = base('esc.jpg', t - tf, td - tf, 0.85, blue=0.1, z0=1.0, z1=1.1)
        im = blend(a, b, k)
        if 0 < k < 1: im = ImageEnhance.Brightness(im).enhance(1 + 0.6 * math.sin(math.pi * k))
        header(im, 3, '気づくと 元の世界', t)
        bullet(im, 110, 330, 'ふと気づくと', t, tf, Mi(70), PALE)
        bullet(im, 110, 480, '人であふれた いつもの街', t, at('l3', '人であふれ', pre), Mi(84), WHITE)
        return finish(im, gt, 0.04, caption=C_('esc.jpg') if k > 0.5 else ILL)
    im = R.darkbg(W, H, (10, 12, 20)).copy(); J.oji(im, 1500, 960, 560, gt, 0.8)
    alpha_text(im, (720, 330), '迷いこんだ人を', Mi(76), PALE, appear(t, at('l3', '迷いこんだ', pre)))
    alpha_text(im, (720, 470), '元の世界へ帰す', Mi(90), WHITE, appear(t, at('l3', '元の世界へ', pre)))
    alpha_text(im, (720, 680), '「案内人」', Mi(170), GOLD, appear(t, at('l3', '案内人', pre)))
    return finish(im, gt, 0.2, caption=ILL)
def s_l3b(t, Tt, gt, pre):
    tm = at('l3b', '迷いこんだ', pre)
    if t < tm:
        im = base('kplat.jpg', t, tm, 0.5, blue=0.45, z0=1.0, z1=1.1)
        J.oji(im, 900, 820, 330, gt, appear(t, 0.2)); J.oji(im, 1250, 800, 260, gt + 1, appear(t, at('l3b', 'お姉さん', pre)) * 0.8)
        J.oji(im, 1520, 790, 230, gt + 2, appear(t, at('l3b', 'おばさん', pre)) * 0.7)
        bullet(im, 110, 230, '話によっては', t, 0.2, Mi(60), PALE)
        bullet(im, 110, 370, '時空のお姉さん', t, at('l3b', 'お姉さん', pre), Mi(84), WHITE)
        bullet(im, 110, 510, '時空のおばさんも', t, at('l3b', 'おばさん', pre), Mi(84), WHITE)
        return finish(im, gt, 0.2, caption=C_('kplat.jpg') + '／人物は' + ILL[2:])
    im = R.darkbg(W, H, (14, 16, 26)).copy(); J.phone(im, 1340, 540, 160, gt, appear(t, tm + 0.3))
    bullet(im, 110, 330, '迷いこんだ人の 携帯電話に', t, tm, Mi(62), PALE)
    bullet(im, 110, 480, '「NOBODY」', t, at('l3b', '「ノーバ', pre), Mi(110), WHITE)
    bullet(im, 110, 620, '＝だれでもない', t, at('l3b', 'だれでも', pre), Mi(80), GOLD)
    bullet(im, 110, 800, 'という電話の話も', t, at('l3b', '電話が', pre), Mi(64), PALE)
    return finish(im, gt, 0.05, caption='絵：着信画面のイメージ', src='テレ東プラス（2025年5月）、東スポWEB「現代妖怪図鑑」（2023年1月）')
def s_quiz(t, Tt, gt, pre):
    ts = at('quiz', '一、', pre)
    im = corridor(t, Tt, gt, 800, 360, 1.0, 0.35).filter(ImageFilter.GaussianBlur(4))
    alpha_text(im, (W / 2, 120), '時空のおっさんの正体は？', Mi(84), WHITE, appear(t, at('quiz', '時空', pre)))
    S.card(im, 260, 300, 1400, 150, 1, '時空を守る 警備の人', appear(t, ts), col=GOLD)
    S.card(im, 260, 500, 1400, 150, 2, '手のこんだ いたずら', appear(t, at('quiz', '二、', pre)), col=GOLD)
    S.card(im, 260, 700, 1400, 150, 3, '人がいない時間の街を 見ただけ', appear(t, at('quiz', '三、', pre)), col=GOLD)
    if t < ts: alpha_text(im, (W / 2, 560), 'あなたも 考えてみて', Mi(96), PALE, appear(t, 0.1) * (1 - appear(t, ts - 0.4, 0.4)))
    return finish(im, gt, 0.12, caption=ILL)
def s_why1(t, Tt, gt, pre):
    tg = at('why1', '時空のずれ', pre); ti = at('why1', 'あるいは', pre); tc = at('why1', 'どちらも', pre)
    if t < ti:
        im = base('kplat2.jpg', t, ti, 0.5, blue=0.45, z0=1.0, z1=1.12)
        J.oji(im, 1350, 900, 480, gt, 1.0, phone=True)
        bullet(im, 110, 230, 'ネットや雑誌で 語られる説', t, 0.2, Mi(60), PALE)
        bullet(im, 110, 400, '①時空のずれを見はる', t, tg, Mi(70), WHITE)
        bullet(im, 110, 530, '警備員？ 警察のような組織？', t, at('why1', '警備員', pre), Mi(70), GOLD)
        return finish(im, gt, 0.12, caption=C_('kplat2.jpg') + '／人物は' + ILL[2:])
    im = R.darkbg(W, H, (18, 20, 30)).copy()
    bullet(im, 110, 300, '②まわりの人が 大がかりに仕かけた', t, ti + 0.2, Mi(70), WHITE)
    bullet(im, 110, 440, 'いたずら？', t, at('why1', 'いたずら', pre), Mi(110), GOLD)
    box(im, 'どちらも たしかめた人は いない', appear(t, tc), 800, Mi(72), PALE, 640)
    return finish(im, gt, 0.1, src='テレ東プラス（2025年5月）、東スポWEB「現代妖怪図鑑」（2023年1月）')
def people_bar(im, x, yb, n_rows, a, col, label, val, gt, u):
    d = ImageDraw.Draw(im, 'RGBA'); hgt = 620 * u * n_rows
    d.rectangle((x - 150, yb - hgt, x + 150, yb), fill=col + (int(235 * a),))
    alpha_text(im, (x, yb + 60), label, Mi(56), PALE, a, sw=0); alpha_text(im, (x, yb - hgt - 60), val, Fb(70), WHITE, a)
def s_why2(t, Tt, gt, pre):
    tt = at('why2', '東京の', pre); td = at('why2', '昼間は', pre); tn = at('why2', 'ところが', pre); tr = at('why2', '夜の人口', pre)
    if t < tt:
        im = base('esc.jpg', t, tt, 0.4, blue=0.3, blur=4)
        alpha_text(im, (W / 2, 380), '3つめの「人が消えた街」は', Mi(80), PALE, appear(t, 0.2))
        alpha_text(im, (W / 2, 580), 'じつは 本当にある', Mi(140), WHITE, appear(t, at('why2', 'じつは', pre)))
        return finish(im, gt, 0.04, caption=C_('esc.jpg'))
    if t < td:
        im = R.darkbg(W, H, (12, 22, 40)).copy(); u = ease((t - tt) / 1.6)
        P = S.worldmap(im, W * 0.5, H * 0.5, 34 + 380 * u, 35.69, 139.75, hi=('Japan',), hi_col=(60, 80, 130))
        S.pin(im, P, 35.694, 139.754, '東京・千代田区', gt, appear(t, at('why2', '千代田区', pre) - 0.3), col=GOLD, side='r', size=72)
        return finish(im, gt, 0.03, src='地図：Natural Earth')
    if t < tr:
        im = base('maru_night.jpg', t, Tt, 0.32, blue=0.3, z0=1.0, z1=1.06, blur=3)
        a1 = appear(t, td); a2 = appear(t, tn)
        if a1 > 0: people_bar(im, 620, 880, 1.0, a1, (255, 190, 90), '昼間にいる人', '約117万人', gt, ease((t - td) / 1.5))
        if a2 > 0: people_bar(im, 1300, 880, 6.668 / 116.9, a2, (130, 170, 255), '住んでいる人（夜）', '約6万7千人', gt, ease((t - tn) / 1.0))
        alpha_text(im, (W / 2, 90), '東京・千代田区', Mi(64), WHITE, appear(t, td), sw=0)
        return finish(im, gt, 0.0, caption=C_('maru_night.jpg'), src='総務省「令和2年国勢調査」：千代田区の昼間人口 1,169,399人・常住人口 66,680人（東京都「東京都の昼間人口」）')
    im = base('maru_night.jpg', t - tr, Tt - tr, 0.55, blue=0.3, z0=1.05, z1=1.15)
    alpha_text(im, (W / 2, 330), '夜の人口は 昼の', Mi(84), PALE, appear(t, tr))
    alpha_text(im, (W / 2, 560), '約17分の1', Mi(210), (150, 190, 255), appear(t, at('why2', '十七', pre)), sw=4)
    return finish(im, gt, 0.04, caption=C_('maru_night.jpg'), src='昼夜間人口比率 1,753.7（令和2年国勢調査）。昼にいる人のうち、夜も住んでいる人の割合の目安')
def s_why3(t, Tt, gt, pre):
    tk = at('why3', 'オフィス街', pre); ta = at('why3', '明かりも', pre); ti = at('why3', 'いつもの場所', pre); tj = at('why3', '時空のおっさん', pre)
    if t < ta:
        if t < tk + 1.5:
            im = base('kplat2.jpg', t, tk + 1.5, 0.7, blue=0.3, z0=1.05, z1=1.15)
            cp = C_('kplat2.jpg')
        else:
            im = base('sakurada.jpg', t - tk - 1.5, ta - tk - 1.5, 0.7, blue=0.3, z0=1.95, z1=2.05, cy0=1.0, cy1=1.0, cx0=0.5, cx1=0.6); cp = C_('sakurada.jpg')
        bullet(im, 110, 260, '夜おそく・休みの日の朝', t, 0.4, Mi(70), PALE)
        bullet(im, 110, 400, 'オフィス街の交差点や 駅のホームは', t, tk, Mi(64), WHITE)
        bullet(im, 110, 880, '本当に 人が消えたように', t, at('why3', '本当に', pre), Mi(90), GOLD)
        return finish(im, gt, 0.05, caption=cp)
    if t < tj:
        k = appear(t, at('why3', 'ちがう世界', pre), 1.5)
        a = base('maru_night.jpg', t - ta, tj - ta, 0.75, blue=0.2, z0=1.2, z1=1.35, cx0=0.5, cx1=0.55, cy0=0.65, cy1=0.6)
        b = ImageEnhance.Color(a).enhance(0.2); b = blend(b, Image.new('RGB', (W, H), (40, 70, 120)), 0.35)
        im = blend(a, b, k)
        bullet(im, 110, 260, '明かりも 信号も ついているのに', t, ta, Mi(64), PALE)
        bullet(im, 110, 400, 'だれもいない', t, at('why3', 'だれも', pre), Mi(90), WHITE)
        bullet(im, 110, 820, 'いつもの場所が ちがう世界に見える', t, ti, Mi(72), ICE)
        return finish(im, gt, 0.05 + 0.2 * k, caption=C_('maru_night.jpg'))
    im = corridor(t - tj, Tt - tj, gt, 1000, 150, 0.55 * appear(t, at('why3', 'だれもが', pre), 2.5), 0.55, z0=1.0, z1=1.15)
    bullet(im, 110, 120 + 60, '時空のおっさんの話が', t, tj, Mi(56), GREY)
    bullet(im, 110, 260, 'こんな景色を', t, at('why3', 'こんな', pre), Mi(70), PALE)
    bullet(im, 110, 400, 'だれもが どこかで見たことがある', t, at('why3', 'だれもが', pre), Mi(78), WHITE)
    bullet(im, 110, 560, 'だから 本当っぽく感じる…？', t, at('why3', 'あるから', pre), Mi(72), GOLD)
    return finish(im, gt, 0.15, caption=C_('passage1.jpg'))
def s_now(t, Tt, gt, pre):
    tw = at('now', '書きこみ', pre); tb = at('now', 'でも', pre); tm = at('now', '知らない', pre)
    if t < tb:
        im = R.darkbg(W, H, (14, 20, 34)).copy(); d = ImageDraw.Draw(im, 'RGBA'); u = ease((t - tw) / 2.0)
        alpha_text(im, (W / 2, 150), 'いま、この話は？', Mi(84), WHITE, appear(t, 0.1))
        x0, x1, y = 260, 1660, 560; d.line((x0, y, x0 + (x1 - x0) * u, y), fill=GOLD + (255,), width=8)
        for v, lab in ((0.0, '2000年代前半'), (1.0, 'いま')):
            k = appear(t, tw + v * 1.6)
            if k <= 0: continue
            x = x0 + (x1 - x0) * v; d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=GOLD + (int(255 * k),)); alpha_text(im, (x, y + 90), lab, Mi(52), PALE, k)
        alpha_text(im, (W / 2, 380), '20年以上', Mi(150), WHITE, appear(t, at('now', '二十年', pre)))
        alpha_text(im, (W / 2, 860), 'いまも ネットやテレビで 語りつがれている', Mi(64), GOLD, appear(t, at('now', 'いまも', pre)))
        return finish(im, gt, 0.03, src='例：テレ東プラス（2025年5月）の番組記事')
    if t < tm:
        im = R.darkbg(W, H, (12, 22, 40)).copy()
        P = S.worldmap(im, W * 0.34, H * 0.52, 34, 37.5, 137.5, hi=('Japan',), hi_col=(60, 80, 130))
        alpha_text(im, (1260, 380), 'おっさんに会った場所', Mi(70), PALE, appear(t, tb + 0.3))
        alpha_text(im, (1260, 540), 'たしかめられた話は', Mi(70), PALE, appear(t, at('now', 'たしかめ', pre)))
        alpha_text(im, (1260, 720), 'ひとつもない', Mi(120), RED, appear(t, at('now', 'ひとつも', pre)), sw=3)
        return finish(im, gt, 0.05, src='地図：Natural Earth')
    im = base('diet_day.jpg', t - tm, Tt - tm, 0.85, blue=0.0, z0=1.0, z1=1.1)
    bullet(im, 110, 250, '知らない場所で 道に迷ったら', t, tm, Mi(66), WHITE)
    a = appear(t, at('now', '明るい道', pre))
    if a > 0:
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - 720, 800, W / 2 + 720, 990), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 860), '明るい道を通って', Mi(56), PALE, a, sw=0)
        alpha_text(im, (W / 2, 940), '駅の人や 交番で聞こう', Mi(80), GOLD, appear(t, at('now', '駅の人', pre)), sw=0)
    return finish(im, gt, 0.0, caption=C_('diet_day.jpg'))
def s_outro(t, Tt, gt, pre):
    tn = at('outro', 'その正体', pre); tq = at('outro', 'では', pre); ta = at('outro', 'もし', pre); tk = at('outro', 'すぐに', pre)
    if t < tq:
        im = corridor(t, tq, gt, 820, 380, 1.0, 0.5)
        bullet(im, 110, 230, 'その正体は', t, tn, Mi(64), PALE)
        for i, (s, key) in enumerate((('時空の警備員？', '警備員か'), ('いたずら？', 'いたずらか'), ('夜の街が見せる もう一つの顔？', 'もう一つ'))):
            bullet(im, 110, 380 + i * 130, s, t, at('outro', key, pre) - 0.3, Mi(72), WHITE if i < 2 else GOLD)
        return finish(im, gt, 0.15, caption=ILL)
    im = corridor(t, Tt, gt, 1300, 420, 1.0, 0.4).filter(ImageFilter.GaussianBlur(3))
    alpha_text(im, (W / 2, 110), '最後に、あなたに質問', Mi(60), PALE, appear(t, tq))
    alpha_text(im, (110, 300), 'だれもいない街で 会ったら', Mi(76), PALE, appear(t, ta), anchor='lm')
    alpha_text(im, (110, 470), 'あなたは どうする？', Mi(110), WHITE, appear(t, tk), anchor='lm')
    d = ImageDraw.Draw(im, 'RGBA')
    for i, (s, key) in enumerate((('すぐに帰る', 'すぐに'), ('ここはどこか聞く', 'ここは'))):
        a = appear(t, at('outro', key, pre) + 0.3)
        if a > 0:
            x = 110 + i * 520; d.rounded_rectangle((x, 660, x + 480, 760), 20, fill=(10, 12, 20, int(220 * a)), outline=GOLD + (int(255 * a),), width=4); ctext(d, (x + 240, 710), s, Mi(50), PALE + (int(255 * a),))
    bullet(im, 110, 880, 'コメントで教えてください', t, at('outro', 'コメント', pre), Fo(44), PALE)
    return finish(im, gt, 0.2, caption=ILL)
def s_end(t, Tt, gt, pre):
    im = base('kplat2.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.6), ('title', s_title, 0.4, 0.8), ('where', s_where, 0.4, 0.8), ('origin', s_origin, 0.4, 0.8), ('l1', s_l1, 0.6, 0.6),
         ('l2', s_l2, 0.6, 0.6), ('rh', s_rh, 0.3, 0.6), ('l3', s_l3, 0.6, 1.0), ('l3b', s_l3b, 0.4, 0.8), ('quiz', s_quiz, 0.4, 2.0), ('why1', s_why1, 0.4, 0.6),
         ('why2', s_why2, 0.4, 0.8), ('why3', s_why3, 0.3, 0.8), ('now', s_now, 0.5, 0.8), ('outro', s_outro, 0.4, 1.2)]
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
            us = [0.03, 0.12, 0.25, 0.37, 0.5, 0.62, 0.75, 0.88, 0.97]
            sh = Image.new('RGB', (3 * 640, 3 * 360))
            for j, u in enumerate(us):
                sh.paste(fn(Tt * u, Tt, off + Tt * u, pre).convert('RGB').resize((640, 360)), ((j % 3) * 640, (j // 3) * 360))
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
