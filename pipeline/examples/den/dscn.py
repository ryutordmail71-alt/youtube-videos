"""あなたの体を電気で動かすと、1日いくら？：本編の場面（python3 dscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ease, fade, kb, vignette, alpha_text
import pcont as C
G = '/home/claude/den'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は目安）'
WHITE = (255, 255, 255); RED2 = (255, 70, 60); ORG = (255, 150, 70); LIME = (150, 230, 120); TEAL = (110, 220, 200); BLUE = (120, 180, 255); WARM = (255, 200, 120)
CRED = {c['file']: c for c in json.load(open(f'{G}/ph/credits.json'))}
def cap(n):
    c = CRED.get(n)
    if not c: return None
    lic = c['license'].strip()
    if lic.lower().startswith('public'): return f"写真：{(c.get('creator') or '?')[:28]}（パブリックドメイン）"
    return f"写真：{(c.get('creator') or '?')[:24]}（{lic}）"
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, bright=0.8, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, t / max(Tt, 1), bright=bright, **kw).copy()
def dark(col=(16, 20, 34)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=ORG, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(8, 12, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=WHITE, bcol=ORG, center=False, cx=None):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
_RD = {}
def roundph(name, r, cx=0.5, cy=0.5, z=1.0):
    k = (name, r, cx, cy, z)
    if k not in _RD:
        im = Image.open(f'{G}/ph/{name}').convert('RGB'); s = int(min(im.size) / z)
        x0 = int(min(max(0, im.width * cx - s / 2), im.width - s)); y0 = int(min(max(0, im.height * cy - s / 2), im.height - s))
        im = im.crop((x0, y0, x0 + s, y0 + s)).resize((2 * r, 2 * r), Image.LANCZOS)
        m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255); _RD[k] = (im, m)
    return _RD[k]
# 丸い写真の切り抜き位置（主役が真ん中に来るように）
RP = {'mouse.jpg': (0.5, 0.62, 1.3), 'cat.jpg': (0.42, 0.5, 1.0), 'ele.jpg': (0.42, 0.5, 1.0), 'w_blow.jpg': (0.6, 0.55, 1.2), 'brain1.jpg': (0.5, 0.4, 1.2), 'bulb.jpg': (0.5, 0.5, 1.0), 'bike1.jpg': (0.5, 0.55, 1.0), 'power.jpg': (0.6, 0.5, 1.0), 'sj.jpg': (0.5, 0.5, 1.0)}
def put_round(im, name, cx, cy, r, a=1.0, ring=WHITE):
    if a <= 0.01: return
    p, m = roundph(name, int(r), *RP.get(name, (0.5, 0.5, 1.0))); d = ImageDraw.Draw(im, 'RGBA')
    if ring: d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=ring + (int(255 * a),))
    im.paste(p, (int(cx - r), int(cy - r)), m.point(lambda v: int(v * a)))
def person(im, cx, cy, s, a=1.0, col=(235, 238, 245)):
    """人のマーク（丸い頭と体の形だけ）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); c = col + (int(255 * a),)
    d.ellipse((cx - s * 0.22, cy - s * 0.95, cx + s * 0.22, cy - s * 0.51), fill=c)
    d.rounded_rectangle((cx - s * 0.36, cy - s * 0.44, cx + s * 0.36, cy + s * 0.55), int(s * 0.3), fill=c)
def person_round(im, cx, cy, r, a=1.0, ring=WHITE):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=ring + (int(255 * a),))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 60, 95, int(255 * a))); person(im, cx, cy + r * 0.25, r * 1.1, a)
def arrow(d, x0, y0, x1, y1, col, w=8, hw=24):
    d.line((x0, y0, x1, y1), fill=col, width=w); ang = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1 + hw * math.cos(ang), y1 + hw * math.sin(ang)), (x1 + hw * math.cos(ang + 2.4), y1 + hw * math.sin(ang + 2.4)), (x1 + hw * math.cos(ang - 2.4), y1 + hw * math.sin(ang - 2.4))], fill=col)
def counter(t, t0, d, v0, v1): return v0 + (v1 - v0) * ease((t - t0) / d)
def stamp(im, cx, cy, s, col, a, size=120, rot=-8):
    if a <= 0.01: return
    f = Fo(size); bb = f.getbbox(s); w, h = bb[2] + 80, bb[3] + 60
    L = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 24, outline=col + (255,), width=12); d.text((w / 2 + 20, h / 2 + 20), s, font=f, fill=col + (255,), anchor='mm')
    sc = 1 + 0.6 * (1 - ease(a)); L = L.rotate(rot, expand=True, resample=Image.BICUBIC); L = L.resize((int(L.width * sc), int(L.height * sc)))
    L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, a * 1.5)))); im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
def yen(v):
    if v >= 10000: return f'{v / 10000:.1f}万円'.replace('.0万', '万')
    if v >= 100: return f'{int(round(v)):,}円'
    if v >= 10: return f'{int(round(v))}円'
    if v >= 1: return f'{v:.1f}円'
    return f'{v:.2f}円'
def bulb(im, cx, cy, r, a=1.0, lit=1.0):
    """光る電球の絵（シンプルな形）"""
    if a <= 0.01: return
    if lit > 0.01: R.glow(im, cx, cy, r * 2.4, (255, 210, 120), int(150 * lit * a))
    d = ImageDraw.Draw(im, 'RGBA'); c = (255, 236, 170, int(255 * a)) if lit > 0.3 else (180, 185, 195, int(255 * a))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    d.polygon([(cx - r * 0.55, cy + r * 0.75), (cx + r * 0.55, cy + r * 0.75), (cx + r * 0.38, cy + r * 1.25), (cx - r * 0.38, cy + r * 1.25)], fill=c)
    for k in range(3): d.rounded_rectangle((cx - r * 0.4, cy + r * (1.27 + 0.2 * k), cx + r * 0.4, cy + r * (1.42 + 0.2 * k)), 6, fill=(150, 155, 165, int(255 * a)))
    d.line((cx - r * 0.3, cy + r * 0.2, cx - r * 0.1, cy - r * 0.2, cx + r * 0.1, cy + r * 0.2, cx + r * 0.3, cy - r * 0.2), fill=(255, 140, 40, int(255 * a)), width=max(3, int(r * 0.06)))
def ricebowl(im, cx, cy, s, a=1.0, half=False):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    if not half: d.ellipse((cx - s * 0.48, cy - s * 0.42, cx + s * 0.48, cy + s * 0.12), fill=(250, 250, 245, A))
    else: d.chord((cx - s * 0.48, cy - s * 0.42, cx + s * 0.48, cy + s * 0.12), 0, 360, fill=(250, 250, 245, A)); d.rectangle((cx - s * 0.5, cy - s * 0.45, cx + s * 0.5, cy - s * 0.18), fill=(0, 0, 0, 0))
    d.chord((cx - s * 0.5, cy - s * 0.35, cx + s * 0.5, cy + s * 0.5), 0, 180, fill=(170, 60, 50, A))
    d.rectangle((cx - s * 0.16, cy + s * 0.48, cx + s * 0.16, cy + s * 0.56), fill=(140, 50, 40, A))
# ------------------------------------------------------------------ 場面
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im = base('bike1.jpg', 0, 1, 0.55); alpha_text(im, (W / 2, H / 2), '1時間で3円', Fo(200), WHITE, 1.0, sw=8); return finish(im, gt)
    t2 = at('hook', 'シロナガス', pre); t3 = at('hook', '答えは', pre); t4 = at('hook', 'でも', pre)
    if t < t2:
        im = base('bulb.jpg', t, t2 + 1, 0.85, z0=1.0, z1=1.12); vignette(im, 0.6)
        alpha_text(im, (620, 330), 'あなたの体を', Fo(100), WHITE, appear(t, 0.3), sw=6)
        alpha_text(im, (620, 490), '電気で動かすと', Fo(100), WHITE, appear(t, 0.8), sw=6)
        alpha_text(im, (620, 690), '1日 いくら？', Fo(170), RED2, appear(t, 1.4), sw=8)
        return finish(im, gt, caption=cap('bulb.jpg'))
    im = base('w_blow.jpg', t - t2, Tt - t2, 0.8, z0=1.05, z1=1.2)
    alpha_text(im, (W / 2, 170), 'シロナガスクジラなら？', Fo(120), WHITE, appear(t, t2), sw=7)
    if t > t3 and t < t4: fact(im, '答えは 思ったより ずっと安い', appear(t, t3), 0, 900, 64, WHITE, ORG, center=True)
    if t > t4:
        alpha_text(im, (W / 2, 780), '本当に驚くのは', Fo(90), WHITE, appear(t, t4), sw=6)
        alpha_text(im, (W / 2, 930), '別の数字', Fo(130), RED2, appear(t, t4 + 0.8), sw=7)
    return finish(im, gt, caption=cap('w_blow.jpg'))
def s_rule(t, Tt, gt, pre):
    t1 = at('rule', '体を動かして', pre); t2 = at('rule', 'これを', pre); t3 = at('rule', '電気代は', pre); t4 = at('rule', '家電', pre)
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), 'ルール', Fo(100), WHITE, appear(t, 0.05), sw=6)
    a = appear(t, t1); box(im, 160, 260, 660, 380, a, ORG, 30)
    ricebowl(im, 490, 400, 200, a); alpha_text(im, (490, 560), '食べ物のエネルギー', Fo(54), WHITE, a, sw=0); alpha_text(im, (490, 610), '（キロカロリー）', Fb(36), GREY, a, sw=0)
    a2 = appear(t, t2)
    if a2 > 0:
        arrow(d, 860, 450, 1060, 450, WHITE + (int(255 * a2),), 10, 30); alpha_text(im, (960, 380), 'そのまま', Fo(40), WHITE, a2, sw=2)
        box(im, 1100, 260, 660, 380, a2, TEAL, 30); bulb(im, 1430, 380, 70, a2)
        alpha_text(im, (1430, 560), '電気', Fo(60), WHITE, a2, sw=0); alpha_text(im, (1430, 610), '（キロワットアワー）', Fb(36), GREY, a2, sw=0)
    if t > t3:
        alpha_text(im, (W / 2, 790), '電気代  1kWh ＝ 31円', Fo(96), ORG, appear(t, t3), sw=5)
    if t > t4: alpha_text(im, (W / 2, 920), '家電の電気代の計算に使われる「目安単価」', Fo(48), WHITE, appear(t, t4), sw=3)
    return finish(im, gt, src='目安単価：全国家庭電気製品公正取引協議会（税込）')
OPTS = ['7円', '72円', '720円']
def s_q1(t, Tt, gt, pre):
    im = base('bulb2.jpg', t, Tt, 0.35, z0=1.1, z1=1.2)
    alpha_text(im, (W / 2, 150), '予想：大人ひとりの 1日の電気代は？', Fo(84), WHITE, appear(t, 0.05), sw=5)
    ts = [at('q1', '一、', pre), at('q1', '二、', pre), at('q1', '三、', pre)]
    for i in range(3):
        a = appear(t, ts[i])
        if a <= 0: continue
        x = W / 2 + (i - 1) * 580; col = [BLUE, ORG, RED2][i]; box(im, x - 250, 360, 500, 360, a, col, 30)
        alpha_text(im, (x, 460), str(i + 1), BE(140), col, a, sw=0); alpha_text(im, (x, 630), OPTS[i], Fo(100), WHITE, a, sw=3)
    return finish(im, gt, caption=cap('bulb2.jpg'))
def s_kcal(t, Tt, gt, pre):
    t1 = at('kcal', '二千', pre); t2 = at('kcal', 'これを', pre); t3 = at('kcal', '一日、二十四', pre); t4 = at('kcal', 'およそ九十七', pre)
    im = dark((20, 18, 30)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), '大人が1日に食べるエネルギー', Fo(70), WHITE, appear(t, 0.05), sw=4)
    for k in range(int(min(8, max(0, (t - t1) * 6)))):   # ごはんが並んでいく（約250kcal × 8）
        ricebowl(im, 260 + k * 200, 330, 150, 1.0)
    if t > t1:
        v = counter(t, t1, 1.2, 0, 2000); alpha_text(im, (W / 2, 500), f'約{int(v):,} kcal', Fo(120), ORG, appear(t, t1), sw=6)
    if t > t2:
        a = appear(t, t2); arrow(d, W / 2, 580, W / 2, 640, WHITE + (int(255 * a),), 8, 22)
        alpha_text(im, (W / 2, 700), '＝ 約2.3 kWh', Fo(100), TEAL, a, sw=5)
    if t > t3:
        a = appear(t, t3); alpha_text(im, (W / 2, 810), '÷ 24時間', Fo(70), WHITE, a, sw=4)
    if t > t4: fact(im, 'ならすと 約97ワット', appear(t, t4), 0, 930, 64, WHITE, RED2, center=True)
    return finish(im, gt, src='1kcal ＝ 4.184kJ、1kWh ＝ 3600kJ で換算。2,000kcalは大人の1日の目安')
def s_watt(t, Tt, gt, pre):
    t1 = at('watt', '百ワット', pre); t2 = at('watt', '寝ている', pre); t3 = at('watt', '起きている', pre)
    im = base('bulb.jpg', t, Tt, 0.75, z0=1.0, z1=1.18, cx1=0.5, cy1=0.45)
    alpha_text(im, (W / 2, 140), 'あなたの体は', Fo(90), WHITE, appear(t, 0.1), sw=5)
    alpha_text(im, (W / 2, 300), '100ワットの電球 1個分', Fo(120), WARM, appear(t, t1), sw=7)
    if t > t2:
        a = appear(t, t2); fact(im, '寝ていても', a, 260, 880, 64, WHITE, BLUE)
    if t > t3:
        a = appear(t, t3); fact(im, '起きていても', a, 1180, 880, 64, WHITE, ORG)
        alpha_text(im, (W / 2, 1000), '24時間 光り続けるのと同じ', Fo(54), WHITE, appear(t, t3 + 1.0), sw=4)
    return finish(im, gt, caption=cap('bulb.jpg'))
def s_answer(t, Tt, gt, pre):
    t1 = at('answer', '一日、およそ', pre); t2 = at('answer', '正解は', pre); t3 = at('answer', '一年', pre)
    im = dark((26, 20, 16)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), '答え', Fo(90), WHITE, appear(t, 0.05), sw=5)
    alpha_text(im, (W / 2, 270), '2.3kWh × 31円', Fo(84), WHITE, appear(t, 0.4), sw=4)
    if t > t1:
        v = counter(t, t1, 1.0, 0, 72); alpha_text(im, (W / 2, 470), f'1日 約{int(v)}円', Fo(190), ORG, appear(t, t1, 0.3), sw=8)
    if t > t2:
        for i in range(3):
            x = W / 2 + (i - 1) * 420; a = appear(t, t2); col = ORG if i == 1 else GREY
            box(im, x - 170, 640, 340, 150, a * (1 if i == 1 else 0.5), col, 24); alpha_text(im, (x, 715), f'{i + 1}  {OPTS[i]}', Fo(64), WHITE if i == 1 else GREY, a, sw=0)
        stamp(im, W / 2 + 230, 700, '正解', RED2, appear(t, t2 + 0.2, 0.4), 70, -10)
    if t > t3: fact(im, '1年でも 約2万6000円', appear(t, t3), 0, 940, 68, WHITE, TEAL, center=True)
    return finish(im, gt)
def s_brain(t, Tt, gt, pre):
    t1 = at('brain', '二十パーセント', pre); t2 = at('brain', '体重の', pre); t3 = at('brain', '二十ワット', pre); t4 = at('brain', '十四円', pre)
    im = base('brain1.jpg', t, Tt, 0.7, z0=1.0, z1=1.12, cx0=0.35, cx1=0.35, cy0=0.35, cy1=0.35)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((W * 0.52, 0, W, H), fill=(6, 10, 20, 170))
    alpha_text(im, (1450, 130), '脳が使うのは', Fo(80), WHITE, appear(t, 0.1), sw=5)
    if t > t1:   # 100W のうち 20%
        a = appear(t, t1); cx, cy, r = 1450, 400, 170; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 70, 90, int(255 * a)))
        d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 72 * ease((t - t1) / 0.8), fill=ORG + (int(255 * a),))
        alpha_text(im, (cx, cy), '20%', Fo(90), WHITE, a, sw=5)
    if t > t2: alpha_text(im, (1450, 660), '体重では たった約2%', Fo(56), WHITE, appear(t, t2), sw=3)
    if t > t3: alpha_text(im, (1450, 790), '約20ワット', Fo(110), ORG, appear(t, t3), sw=6)
    if t > t4: alpha_text(im, (1450, 930), '1日 約14円分', Fo(80), WHITE, appear(t, t4), sw=4)
    return finish(im, gt, caption=cap('brain1.jpg'), src='写真は脳の模型')
ANI = [('mouse.jpg', 'ハツカネズミ', '20g', 0.02, 0.18, 0.134, BLUE), ('cat.jpg', 'ネコ', '4kg', 4, 9.6, 7.1, TEAL), (None, '人間', '60kg', 60, 73, 54, WHITE),
       ('ele.jpg', 'アフリカゾウ', '6トン', 6000, 2310, 1720, ORG), ('w_blow.jpg', 'シロナガスクジラ', '100トン', 100000, 19060, 14180, RED2)]
def animal_row(im, t, t0, gap=0.35, y=560, r=120, labels=True):
    for i, (ph, nm, wt, *_r, col) in enumerate(ANI):
        a = appear(t, t0 + i * gap); x = 230 + i * 365
        if ph: put_round(im, ph, x, y, r * (0.7 + 0.3 * i / 4) if not labels else r, a, col)
        else: person_round(im, x, y, r if labels else r * 0.79, a, col)
        if labels: alpha_text(im, (x, y + r + 60), nm, Fo(44 if len(nm) < 7 else 36), WHITE, a, sw=3); alpha_text(im, (x, y + r + 120), wt, Fo(50), col, a, sw=3)
def s_rh(t, Tt, gt, pre):
    t1 = at('rh', '小さな', pre)
    im = dark((14, 22, 30)); alpha_text(im, (W / 2, 170), 'では、動物は？', Fo(110), WHITE, appear(t, 0.05), sw=6)
    animal_row(im, t, t1, 0.45)
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t1 + 2.2)
    if a > 0: arrow(d, 200, 960, 1720, 960, WHITE + (int(200 * a),), 6, 22); alpha_text(im, (W / 2, 1010), '小さい → 大きい', Fo(40), WHITE, a, sw=2)
    return finish(im, gt)
def s_rule2(t, Tt, gt, pre):
    t1 = at('rule2', '体重から', pre); t2 = at('rule2', '体重が十倍', pre); t3 = at('rule2', 'エネルギーは', pre)
    im = dark((14, 22, 30)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), 'じっとしているときのエネルギー', Fo(80), WHITE, appear(t, 0.05), sw=5)
    if t > t1:
        a = appear(t, t1); alpha_text(im, (W / 2, 270), 'クライバーの法則', Fo(90), ORG, a, sw=5)
        alpha_text(im, (W / 2, 380), '1日のエネルギー ＝ 70 ×（体重kg）の0.75乗 キロカロリー', Fo(46), WHITE, a, sw=3)
    if t > t2:   # 体重の棒とエネルギーの棒
        a = appear(t, t2); u = ease((t - t2) / 1.2)
        for j, (lab, v, col) in enumerate((('体重', 10.0, BLUE), ('エネルギー', 5.6, ORG))):
            y = 560 + j * 200; alpha_text(im, (380, y), lab, Fo(56), WHITE, a, anchor='rm', sw=3)
            w1 = 120; d.rounded_rectangle((420, y - 45, 420 + w1, y + 45), 12, fill=GREY + (int(200 * a),))
            if t > (t2 if j == 0 else t3):
                uu = ease((t - (t2 if j == 0 else t3)) / 1.2); d.rounded_rectangle((420, y - 45, 420 + w1 * (1 + (v - 1) * uu), y + 45), 12, fill=col + (int(255 * a),))
                alpha_text(im, (420 + w1 * (1 + (v - 1) * uu) + 30, y), f'{1 + (v - 1) * uu:.1f}倍', Fo(64), col, a, anchor='lm', sw=4)
    return finish(im, gt, src='Kleiber (1947) の式。動物の大きさをくらべるための単純化した目安')
def animal_scene(t, Tt, gt, pre, key, ph, name, wt, watt, yen_, col, extra=None, kbkw=None):
    sw = [s for s in ('体重', 'およそ', '使うのは', '電気代', '一日') if s in C.NAR[key]]
    tw = at(key, '体重', pre); tW = at(key, 'ワット', pre) - 1.2; tY = max(at(key, '円', pre) - 1.4, tW + 1.0)
    im = base(ph, t, Tt, 0.8, **(kbkw or {})) if ph else base('sj.jpg', t, Tt, 0.55, z0=1.0, z1=1.15)
    if not ph: alpha_text(im, (560, 560), 'あなた', Fo(160), WHITE, appear(t, 0.1), sw=7)
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((1180, 150, 1860, 900), 30, fill=(6, 10, 20, 190), outline=col + (255,), width=4)
    alpha_text(im, (1520, 230), name, Fo(74 if len(name) < 7 else 58), col, appear(t, 0.05), sw=4)
    alpha_text(im, (1520, 360), f'体重 {wt}', Fo(64), WHITE, appear(t, tw), sw=3)
    if t > tW: alpha_text(im, (1520, 500), watt, Fo(90 if len(watt) < 8 else 72), WARM, appear(t, tW), sw=5)
    if t > tY:
        alpha_text(im, (1520, 640), '1日の電気代', Fo(48), WHITE, appear(t, tY), sw=3); alpha_text(im, (1520, 760), yen_, Fo(110), RED2 if col == RED2 else ORG, appear(t, tY + 0.2), sw=6)
    if extra: extra(im, t)
    return im
def s_mouse(t, Tt, gt, pre):
    t1 = at('mouse', '一円で', pre)
    def ex(im, t):
        if t > t1: fact(im, '1円で 約1週間', appear(t, t1), 1240, 990, 60, WHITE, TEAL)
    return finish(animal_scene(t, Tt, gt, pre, 'mouse', 'mouse.jpg', 'ハツカネズミ', '20g', '0.18ワット', '約0.13円', BLUE, ex, dict(z0=1.0, z1=1.15, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6)), gt, caption=cap('mouse.jpg'))
def s_cat(t, Tt, gt, pre):
    return finish(animal_scene(t, Tt, gt, pre, 'cat', 'cat.jpg', 'ネコ', '4kg', '約10ワット', '約7円', TEAL, None, dict(z0=1.0, z1=1.12, cx0=0.35, cx1=0.35)), gt, caption=cap('cat.jpg'))
def s_human(t, Tt, gt, pre):
    t1 = at('human', '食べた分', pre)
    def ex(im, t):
        if t > t1:
            a = appear(t, t1); d = ImageDraw.Draw(im, 'RGBA'); cx, cy, r = 220, 220, 120
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 70, 90, int(255 * a))); d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 270 * ease((t - t1) / 0.8), fill=ORG + (int(255 * a),))
            alpha_text(im, (cx, cy), '3/4', Fo(64), WHITE, a, sw=4); fact(im, '食べた分の約4分の3は 生きているだけで使う', a, 0, 990, 50, WHITE, ORG, center=True)
    return finish(animal_scene(t, Tt, gt, pre, 'human', None, '人間', '60kg', '73ワット', '約54円', WHITE, ex), gt, caption=cap('sj.jpg'))
def s_ele(t, Tt, gt, pre):
    t1 = at('ele', '人間の', pre)
    def ex(im, t):
        if t > t1: fact(im, '人間の 約30倍', appear(t, t1), 1300, 990, 60, WHITE, RED2)
    return finish(animal_scene(t, Tt, gt, pre, 'ele', 'ele.jpg', 'アフリカゾウ', '6トン', '約2,300ワット', '約1,700円', ORG, ex, dict(z0=1.0, z1=1.12, cx0=0.35, cx1=0.35)), gt, caption=cap('ele.jpg'))
def s_whale(t, Tt, gt, pre):
    t0 = at('whale', '体重を', pre)
    def ex(im, t):
        if t > t0: alpha_text(im, (1520, 860), '体重は仮定（大きい個体は150トン以上）', Fb(28), GREY, appear(t, t0), sw=2)
    ph = 'w_back.jpg' if t < t0 else 'w_blow.jpg'
    return finish(animal_scene(t, Tt, gt, pre, 'whale', ph, 'シロナガスクジラ', '100トン', '約1万9000ワット', '約1万4000円', RED2, ex, dict(z0=1.05, z1=1.2, cx0=0.3, cx1=0.3)), gt, caption=cap(ph))
def logx(v, lo=0.1, hi=20000): return (math.log10(v) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
def s_law(t, Tt, gt, pre):
    t1 = at('law', 'クジラの体重', pre); t2 = at('law', '電気代は', pre); t3 = at('law', '体重一キロ', pre); t4 = at('law', '大きい動物', pre)
    im = dark((14, 22, 30)); d = ImageDraw.Draw(im, 'RGBA')
    if t < t3:
        alpha_text(im, (W / 2, 90), '1日の電気代（目盛りは10倍ずつ）', Fo(64), WHITE, appear(t, 0.05), sw=4)
        x0, x1 = 520, 1820
        for k, v in enumerate((0.1, 1, 10, 100, 1000, 10000)):
            x = x0 + (x1 - x0) * logx(v); d.line((x, 170, x, 820), fill=(80, 90, 110, 255), width=2); d.text((x, 845), yen(v).replace('.00', '').replace('0.10円', '0.1円'), font=Fb(30), fill=GREY, anchor='mm')
        for i, (ph, nm, wt, kg, wv, yv, col) in enumerate(ANI):
            y = 230 + i * 140; a = appear(t, 0.2 + i * 0.25)
            if ph: put_round(im, ph, 90, y, 52, a, col)
            else: person_round(im, 90, y, 52, a, col)
            alpha_text(im, (170, y), nm, Fo(40 if len(nm) < 7 else 32), WHITE, a, anchor='lm', sw=2)
            u = ease((t - 0.3 - i * 0.25) / 1.0); xe = x0 + (x1 - x0) * logx(yv) * u
            if u > 0: d.rounded_rectangle((x0, y - 34, max(x0 + 4, xe), y + 34), 10, fill=col + (230,)); alpha_text(im, (min(xe + 20, 1700), y), yen(yv) if yv < 100 else f'約{yen(yv)}', Fo(40), WHITE, u, anchor='lm', sw=3)
        if t > t1:
            a = appear(t, t1); box(im, 260, 900, 640, 140, a, BLUE); alpha_text(im, (580, 970), 'クジラの体重：人間の約1,700倍', Fo(40), WHITE, a, sw=0)
        if t > t2:
            a = appear(t, t2); box(im, 1000, 900, 680, 140, a, RED2); alpha_text(im, (1340, 970), 'なのに電気代は 約260倍', Fo(48), RED2, a, sw=0)
        return finish(im, gt)
    alpha_text(im, (W / 2, 110), '体重1kgあたりの 1日の電気代', Fo(76), WHITE, appear(t, t3), sw=5)
    per = [(a_[0], a_[1], a_[5] / a_[3], a_[6]) for a_ in ANI]; mx = per[0][2]
    for i, (ph, nm, v, col) in enumerate(per):
        x = 300 + i * 330; a = appear(t, t3 + 0.2 + i * 0.15); hgt = 560 * (v / mx) * ease((t - t3 - 0.2 - i * 0.15) / 1.0)
        d.rounded_rectangle((x - 80, 820 - max(6, hgt), x + 80, 820), 12, fill=col + (int(240 * a),))
        if ph: put_round(im, ph, x, 900, 55, a, col)
        else: person_round(im, x, 900, 55, a, col)
        alpha_text(im, (x, 790 - max(6, hgt)), f'{v:.2f}円', Fo(40), WHITE, a, sw=3)
    if t > t3 + 2.5: fact(im, 'ネズミは クジラの 約50倍 大食い', appear(t, t3 + 2.5), 860, 330, 56, WHITE, BLUE)
    if t > t4: fact(im, '大きい動物ほど 省エネ', appear(t, t4), 860, 480, 64, WHITE, ORG)
    return finish(im, gt, src='クライバーの法則で計算した目安')
def s_rh2(t, Tt, gt, pre):
    t1 = at('rh2', 'こんどは', pre)
    im = base('bike1.jpg', t, Tt, 0.6, z0=1.0, z1=1.1)
    alpha_text(im, (W / 2, 300), '本当に驚くのは ここから', Fo(110), WHITE, appear(t, 0.1), sw=7)
    alpha_text(im, (W / 2, 520), 'こんどは 人間が 電気を作る', Fo(110), ORG, appear(t, t1), sw=7)
    return finish(im, gt, caption=cap('bike1.jpg'))
def meter(im, cx, cy, r, v, vmax, a=1.0, label='W'):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(8, 12, 20, int(220 * a)), outline=WHITE + (A,), width=5)
    for k in range(11):
        ang = math.radians(210 - 240 * k / 10); d.line((cx + r * 0.82 * math.cos(ang), cy - r * 0.82 * math.sin(ang), cx + r * 0.95 * math.cos(ang), cy - r * 0.95 * math.sin(ang)), fill=WHITE + (A,), width=4)
    ang = math.radians(210 - 240 * min(1, v / vmax)); d.line((cx, cy, cx + r * 0.78 * math.cos(ang), cy - r * 0.78 * math.sin(ang)), fill=RED2 + (A,), width=8)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=RED2 + (A,)); alpha_text(im, (cx, cy + r * 0.5), f'{int(v)}{label}', Fo(int(r * 0.3)), WHITE, a, sw=3)
def s_gen(t, Tt, gt, pre):
    t1 = at('gen', 'ふつうの人', pre); t2 = at('gen', '一時間で', pre); t3 = at('gen', '電気代にすると', pre)
    im = base('bike1.jpg', t, Tt, 0.62, z0=1.05, z1=1.18, cx0=0.4, cx1=0.6)
    alpha_text(im, (W / 2, 110), '自転車の発電機を 1時間こぐ', Fo(80), WHITE, appear(t, 0.05), sw=5)
    v = 100 * ease((t - t1) / 1.2) + (3 * math.sin(t * 7) if t > t1 + 1.2 else 0)
    meter(im, 420, 560, 230, max(0, v), 200, appear(t, 0.5))
    if t > t1: alpha_text(im, (420, 860), '続けて出せる力 約100ワット', Fo(44), WHITE, appear(t, t1), sw=3)
    if t > t2: fact(im, '1時間で 0.1kWh', appear(t, t2), 1000, 420, 70, WHITE, TEAL)
    if t > t3:
        alpha_text(im, (1350, 640), '電気代にすると', Fo(60), WHITE, appear(t, t3), sw=4); alpha_text(im, (1350, 820), 'たった3円分', Fo(150), RED2, appear(t, t3 + 0.6), sw=8)
    return finish(im, gt, caption=cap('bike1.jpg'), src='ふつうの人が1時間続けられる力を約100Wとした目安')
def s_gen2(t, Tt, gt, pre):
    t1 = at('gen2', '百ワットの電気', pre); t2 = at('gen2', '一時間で', pre); t3 = at('gen2', 'ごはん', pre)
    im = dark((26, 20, 16)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), '筋肉が力に変えられるのは 約4分の1', Fo(76), WHITE, appear(t, 0.05), sw=5)
    if t > 0.6:   # 400W の棒 → 100W が電気、300W は熱
        u = ease((t - 0.6) / 1.2); x0, w0 = 200, 1520
        d.rounded_rectangle((x0, 260, x0 + w0 * u, 400), 16, fill=(255, 120, 60, 230))
        if t > t1:
            a = appear(t, t1); d.rounded_rectangle((x0, 260, x0 + w0 * 0.25, 400), 16, fill=TEAL + (int(255 * a),))
            alpha_text(im, (x0 + w0 * 0.125, 330), '電気 100W', Fo(50), WHITE, a, sw=3)
            alpha_text(im, (x0 + w0 * 0.625, 330), '体の熱になる 300W', Fo(50), WHITE, a, sw=0)
            alpha_text(im, (W / 2, 470), '体が使うのは 約400ワット分', Fo(64), ORG, appear(t, t1 + 0.8), sw=4)
    if t > t2:
        v = counter(t, t2, 1.0, 0, 340); alpha_text(im, (W / 2, 620), f'1時間で 約{int(v)}キロカロリー', Fo(84), WHITE, appear(t, t2), sw=5)
    if t > t3:
        a = appear(t, t3); ricebowl(im, 760, 860, 220, a); ricebowl(im, 990, 885, 150, appear(t, t3 + 0.4))
        alpha_text(im, (1420, 860), 'ごはん 約1杯半', Fo(84), WARM, a, sw=5)
    return finish(im, gt, src='筋肉の効率 約25%（目安）。ごはん茶わん1杯 150g＝約234kcal（日本食品標準成分表）')
def s_gen3(t, Tt, gt, pre):
    t1 = at('gen3', '一時間こいで', pre); t2 = at('gen3', 'やっと', pre); t3 = at('gen3', 'コンセント', pre)
    im = base('bulb2.jpg', t, Tt, 0.5, z0=1.0, z1=1.1); d = ImageDraw.Draw(im, 'RGBA')
    ricebowl(im, 380, 460, 220, appear(t, 0.1)); alpha_text(im, (380, 660), 'ごはん1杯半', Fo(54), WHITE, appear(t, 0.1), sw=3)
    if t > t1: a = appear(t, t1); arrow(d, 560, 460, 760, 460, WHITE + (int(255 * a),), 10, 28); alpha_text(im, (960, 460), '1時間こぐ', Fo(70), WHITE, a, sw=4)
    if t > t2: a = appear(t, t2); arrow(d, 1160, 460, 1320, 460, WHITE + (int(255 * a),), 10, 28); alpha_text(im, (1570, 460), 'やっと3円', Fo(100), RED2, a, sw=6)
    if t > t3: fact(im, 'コンセントの電気は 安くて すごい', appear(t, t3), 0, 860, 70, WHITE, TEAL, center=True)
    return finish(im, gt, caption=cap('bulb2.jpg'))
def s_japan(t, Tt, gt, pre):
    t1 = at('japan', 'およそ一億', pre); t2 = at('japan', 'およそ千二百', pre); t3 = at('japan', '百万キロワットの', pre); t4 = at('japan', '電気代は', pre)
    if t < t3:
        im = base('sj.jpg', t, t3 + 1, 0.7, z0=1.0, z1=1.12)
        alpha_text(im, (W / 2, 160), '日本の全員の体を 電気で動かすと', Fo(84), WHITE, appear(t, 0.05), sw=5)
        if t > t1: v = counter(t, t1, 1.2, 0, 12300); alpha_text(im, (W / 2, 420), f'約{int(v / 10000)}億{int(v % 10000):,}万人', Fo(130), WHITE, appear(t, t1), sw=7)
        if t > t2: fact(im, '× 約97ワット ＝ 約1,200万キロワット', appear(t, t2), 0, 700, 70, WHITE, ORG, center=True)
        return finish(im, gt, caption=cap('sj.jpg'))
    im = base('power.jpg', t - t3, Tt - t3, 0.6, z0=1.0, z1=1.1); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 140), '100万kWの大きな発電所', Fo(80), WHITE, appear(t, t3), sw=5)
    for k in range(12):
        a = appear(t, t3 + 0.6 + k * 0.12, 0.3); x = 330 + (k % 6) * 252; y = 360 + (k // 6) * 210
        if a > 0:
            d.rounded_rectangle((x - 90, y - 70, x + 90, y + 70), 14, fill=(8, 12, 20, int(200 * a)), outline=ORG + (int(255 * a),), width=4)
            d.rectangle((x - 50, y - 10, x + 20, y + 50), fill=GREY + (int(255 * a),)); d.rectangle((x + 30, y - 55, x + 50, y + 50), fill=GREY + (int(255 * a),))
    alpha_text(im, (W / 2, 700), '約12基分', Fo(120), ORG, appear(t, t3 + 1.8), sw=7)
    if t > t4: fact(im, '電気代は 1日 約89億円', appear(t, t4), 0, 900, 80, WHITE, RED2, center=True)
    return finish(im, gt, caption=cap('power.jpg'), src='人口 約1億2300万人（総務省 人口推計）。発電所は100万kWとした目安')
def s_outro(t, Tt, gt, pre):
    t1 = at('outro', '一日の電気代', pre); t2 = at('outro', 'でも、一時間', pre); t3 = at('outro', 'あなたなら', pre); t4 = at('outro', 'コメント', pre)
    if t < t3:
        im = base('bulb.jpg', t, t3, 0.45, z0=1.1, z1=1.2)
        alpha_text(im, (W / 2, 140), 'まとめ', Fo(90), WHITE, appear(t, 0.05), sw=5)
        fact(im, 'あなたの体 ＝ 100ワットの電球1個分', appear(t, 0.4), 0, 340, 66, WHITE, ORG, center=True)
        if t > t1: fact(im, '1日の電気代 約72円', appear(t, t1), 0, 560, 80, WHITE, TEAL, center=True)
        if t > t2: fact(im, '1時間こいで作れる電気は 3円分', appear(t, t2), 0, 790, 76, RED2, RED2, center=True)
        return finish(im, gt, caption=cap('bulb.jpg'))
    im = dark((16, 20, 32))
    alpha_text(im, (W / 2, 120), '3円のために 1時間 こぐ？', Fo(96), WHITE, appear(t, t3), sw=5)
    for i, (l1, l2, col) in enumerate((('A  こぐ', '体をきたえるついでに', TEAL), ('B  こがない', 'コンセントで十分', ORG))):
        x = W / 2 + (i * 2 - 1) * 440; a = appear(t, t3 + 0.6 + i * 0.6)
        if i == 0: put_round(im, 'bike1.jpg', x, 480, 210, a, col)
        else: put_round(im, 'bulb.jpg', x, 480, 210, a, col)
        alpha_text(im, (x, 770), l1, Fo(80), col, a, sw=4); alpha_text(im, (x, 870), l2, Fo(48), WHITE, a, sw=3)
    alpha_text(im, (W / 2, 1000), 'コメントで 教えてね', Fo(56), ORG, appear(t, t4), sw=3)
    return finish(im, gt)
def endscreen(im, t, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA')
    fw = int(W * 0.45); fh = int(fw * 9 / 16); fx = int(W * 0.08); fy = int((H - fh) / 2)
    d.rounded_rectangle((fx - 4, fy - 4, fx + fw + 4, fy + fh + 4), 16, outline=PALE + (int(255 * a),), width=6)
    d.rounded_rectangle((fx, fy, fx + fw, fy + fh), 12, fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (fx, fy - 60), '次に見るならコレ ▶', Fo(64), PALE, a, anchor='lm')
    r = int(H * 0.25 / 2); ccx = int(W * 0.76); ccy = int(H / 2); rr = r + 6 + 4 * math.sin(t * 2.5)
    d.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=PALE + (int(255 * a),), width=6); d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (ccx, ccy + r + 70), 'チャンネル登録', Fo(60), PALE, a)
    alpha_text(im, (W / 2, H - 70), 'ご視聴ありがとうございました', Fb(34), GREY, a, sw=0)
def s_end(t, Tt, gt, pre):
    im = base('bulb.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('rule', s_rule, 0.3, 0.5), ('q1', s_q1, 0.3, 1.4), ('kcal', s_kcal, 0.3, 0.6), ('watt', s_watt, 0.3, 0.6), ('answer', s_answer, 0.3, 0.9),
         ('brain', s_brain, 0.3, 0.6), ('rh', s_rh, 0.3, 0.6), ('rule2', s_rule2, 0.3, 0.6), ('mouse', s_mouse, 0.3, 0.6), ('cat', s_cat, 0.3, 0.6), ('human', s_human, 0.3, 0.6),
         ('ele', s_ele, 0.3, 0.6), ('whale', s_whale, 0.3, 0.8), ('law', s_law, 0.3, 0.9), ('rh2', s_rh2, 0.3, 0.5), ('gen', s_gen, 0.3, 0.8), ('gen2', s_gen2, 0.3, 0.7),
         ('gen3', s_gen3, 0.3, 0.7), ('japan', s_japan, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
