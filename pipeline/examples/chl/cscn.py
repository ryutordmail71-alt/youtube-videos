"""世界一辛い唐辛子：本編の場面（python3 cscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/chl/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/chl'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は目安）'
WHITE = (255, 255, 255); HOT = (255, 90, 60); ORG = (255, 150, 70); LIME = (170, 235, 120); TEAL = (110, 220, 200); BLUE = (120, 180, 255); RED2 = (255, 70, 60)
CRED = {c['file']: c for c in json.load(open(f'{G}/ph/credits.json'))}
def cap(n):
    c = CRED.get(n)
    if not c: return None
    return f"写真：{(c.get('creator') or '?')[:24]}（{c['license'].strip()}）"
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
def dark(col=(30, 14, 12)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=ORG, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(14, 8, 8, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=WHITE, bcol=ORG, center=False, cx=None):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
_RD = {}
def roundph(name, r):
    k = (name, r)
    if k not in _RD:
        im = Image.open(f'{G}/ph/{name}').convert('RGB'); s = min(im.size); im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((2 * r, 2 * r), Image.LANCZOS)
        m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255); _RD[k] = (im, m)
    return _RD[k]
def put_round(im, name, cx, cy, r, a=1.0, ring=WHITE):
    if a <= 0.01: return
    p, m = roundph(name, int(r)); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=ring + (int(255 * a),))
    im.paste(p, (int(cx - r), int(cy - r)), m.point(lambda v: int(v * a)))
def pepx(im, cx, cy, r, a=1.0, t=0.0):
    """ペッパーX：自由に使える写真がないので、光る「？」の札で見せる"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); rr = r + 8 + 6 * math.sin(t * 3)
    R.glow(im, cx, cy, r * 1.5, (200, 255, 120), int(90 * a))
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=LIME + (int(255 * a),), width=8); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 26, 12, int(240 * a)))
    alpha_text(im, (cx, cy - r * 0.08), 'X', BE(int(r * 1.5)), LIME, a, sw=3)
def tub(im, x, y, w, fill, a=1.0, col=BLUE):
    """お風呂（横 w）。fill=0〜1 で水の量"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); h = w * 0.5
    d.rounded_rectangle((x, y, x + w, y + h), int(w * 0.16), fill=(235, 238, 245, int(255 * a)))
    m = w * 0.07; ih = h - 2 * m
    d.rounded_rectangle((x + m, y + m, x + w - m, y + h - m), int(w * 0.11), fill=(40, 46, 60, int(255 * a)))
    if fill > 0:
        top = y + h - m - ih * min(1, fill); d.rounded_rectangle((x + m, top, x + w - m, y + h - m), int(w * 0.1), fill=(255, 110, 70, int(235 * a)))
    d.rectangle((x + w * 0.12, y + h, x + w * 0.2, y + h + w * 0.08), fill=(200, 205, 215, int(255 * a))); d.rectangle((x + w * 0.8, y + h, x + w * 0.88, y + h + w * 0.08), fill=(200, 205, 215, int(255 * a)))
def bucket(im, x, y, w, a=1.0):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); h = w * 0.9
    d.polygon([(x, y), (x + w, y), (x + w * 0.85, y + h), (x + w * 0.15, y + h)], fill=(200, 205, 215, int(255 * a)))
    d.polygon([(x + w * 0.06, y + h * 0.25), (x + w * 0.94, y + h * 0.25), (x + w * 0.85, y + h * 0.95), (x + w * 0.15, y + h * 0.95)], fill=(255, 110, 70, int(230 * a)))
    d.arc((x + w * 0.1, y - w * 0.5, x + w * 0.9, y + w * 0.3), 180, 360, fill=(200, 205, 215, int(255 * a)), width=6)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('reaper4.jpg', 5, 10, 0.6, z0=1.4, z1=1.4)
        alpha_text(im, (W / 2, H / 2), 'ハバネロの 何倍？', Fo(150), RED2, 1.0, sw=6); return finish(im, gt)
    t1 = at('hook', 'いまの', pre); t2 = at('hook', 'ハバネロの、何倍', pre); t3 = at('hook', '答えは', pre)
    if t < t1:
        im = base('hab1.jpg', t, t1 + 2, 0.85, z0=1.0, z1=1.2)
        alpha_text(im, (W / 2, 160), 'ハバネロより ずっと辛い', Fo(110), WHITE, appear(t, 0.3), sw=6)
        alpha_text(im, (W / 2, 330), '唐辛子が ある', Fo(110), ORG, appear(t, 1.0), sw=6)
        return finish(im, gt, caption=cap('hab1.jpg'))
    im = base('reaper4.jpg', t - t1, Tt - t1, 0.35, blur=3, z0=1.2, z1=1.35)
    put_round(im, 'hab1.jpg', 520, 560, 210, appear(t, t1), ring=ORG); alpha_text(im, (520, 850), 'ハバネロ', Fo(64), ORG, appear(t, t1), sw=4)
    pepx(im, 1400, 560, 230, appear(t, t1 + 0.4), t); alpha_text(im, (1400, 870), '世界一：ペッパーX', Fo(64), LIME, appear(t, t1 + 0.4), sw=4)
    if t > t2: alpha_text(im, (W / 2, 180), '何倍 辛い？', Fo(140), RED2, appear(t, t2), sw=7)
    if t > t3: fact(im, '答えは この動画で 数字で出す', appear(t, t3), 0, 990, 50, WHITE, ORG, center=True)
    return finish(im, gt)
def cup(im, x, y, w, k, a=1.0):
    """砂糖水のコップ：k=0（辛い）〜1（うすい）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); h = w * 1.3
    c = tuple(int(255 * (1 - k) + 225 * k) if i == 0 else int((70 + 150 * k) if i == 1 else (50 + 190 * k)) for i in range(3))
    d.polygon([(x, y), (x + w, y), (x + w * 0.88, y + h), (x + w * 0.12, y + h)], fill=c + (int(220 * a),), outline=(240, 240, 250, int(255 * a)))
def s_title(t, Tt, gt, pre):
    t1 = at('title', '千九百', pre); t2 = at('title', '乾かした', pre); t3 = at('title', '砂糖水', pre); t4 = at('title', '何倍に', pre)
    t5 = at('title', 'その倍率', pre); t6 = at('title', 'いまは', pre)
    if t < t2:
        im = base('dried1.jpg', t, t2 + 1, 0.55, z0=1.1, z1=1.3)
        alpha_text(im, (W / 2, 330), '辛さのものさし', Fo(90), WHITE, appear(t, 0.05), sw=5)
        alpha_text(im, (W / 2, 520), 'スコヴィル値', Fo(170), ORG, appear(t, 0.5), sw=7)
        if t > t1: fact(im, '1912年 アメリカの薬剤師が考えた', appear(t, t1), 0, 760, 56, WHITE, ORG, center=True)
        return finish(im, gt, caption=cap('dried1.jpg'))
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    put_round(im, 'dried1.jpg', 260, 330, 150, appear(t, t2)); alpha_text(im, (260, 540), '乾かした唐辛子', Fo(44), WHITE, appear(t, t2), sw=3)
    if t > t2 + 1.5:
        a = appear(t, t2 + 1.5); alpha_text(im, (520, 330), '→', Fo(110), GREY, a, sw=0)
        cup(im, 650, 230, 150, 0.0, a); alpha_text(im, (725, 540), '辛い成分を取り出す', Fo(40), WHITE, a, sw=3); alpha_text(im, (725, 590), '（アルコール）', Fo(34), GREY, a, sw=2)
    if t > t3:
        a = appear(t, t3); alpha_text(im, (930, 330), '→', Fo(110), GREY, a, sw=0)
        n = min(6, 1 + int((t - t3) / 0.8))
        for i in range(n): cup(im, 1050 + i * 130, 250 + i * 6, 100, (i + 1) / 6, appear(t, t3 + i * 0.8, 0.4))
        alpha_text(im, (1440, 540), '砂糖水で うすめていく', Fo(44), WHITE, a, sw=3)
    if t > t4: alpha_text(im, (W / 2, 720), '何倍にうすめたら 辛さが消える？', Fo(72), WHITE, appear(t, t4), sw=4)
    if t > t5: fact(im, 'その倍率 ＝ スコヴィル値', appear(t, t5), 0, 880, 64, WHITE, HOT, center=True)
    if t > t6: fact(im, 'いま：機械で辛い成分の量を測って計算', appear(t, t6), 0, 1000, 40, WHITE, TEAL, center=True)
    return finish(im, gt, src=None if t < t6 else None)
def s_q1(t, Tt, gt, pre):
    im = base('hab2.jpg', t, Tt, 0.35, blur=3, z0=1.1, z1=1.2)
    alpha_text(im, (W / 2, 150), '予想：ハバネロを「1」とすると 世界一は？', Fo(72), WHITE, appear(t, 0.05), sw=5)
    for i, (s, k, col) in enumerate((('2倍', '二倍', ORG), ('10倍', '十倍', HOT), ('100倍', '百倍', LIME))):
        S.card(im, 560, 320 + i * 190, 800, 150, i + 1, s, appear(t, at('q1', k, pre), 0.4), col=col)
    return finish(im, gt, caption=cap('hab2.jpg'))
LAD = [('ピーマン', 'bell1.jpg', 0, '0', 'ピーマン'), ('ハラペーニョ', 'jal2.jpg', 8000, '2,500〜8,000', 'ハラペーニョ'), ('ハバネロ', 'hab1.jpg', 350000, '10万〜35万', 'ハバネロは'),
       ('ジョロキア（苗）', 'ghost4.jpg', 1000000, '約100万', 'ブート'), ('キャロライナ・リーパー', 'reaper4.jpg', 1640000, '約164万', 'キャロライナ'), ('ペッパーX', None, 2693000, '269万3000', 'そして')]
def ladder(im, t, ts, upto=6, hi=None, y0=780):
    d = ImageDraw.Draw(im, 'RGBA'); x0 = 150; dx = 285; top = 190
    d.line((80, y0, W - 80, y0), fill=PALE + (255,), width=4)
    for i, (nm, ph, v, lab, _) in enumerate(LAD[:upto]):
        a = appear(t, ts[i]);
        if a <= 0: continue
        x = x0 + i * dx; hh = (y0 - top) * v / 2_800_000 * ease((t - ts[i]) / 0.9)
        col = LIME if ph is None else (HOT if v > 400000 else ORG)
        if hi is not None and i not in hi: col = tuple(int(c * 0.45) for c in col)
        d.rectangle((x + 40, y0 - hh, x + 190, y0), fill=col + (240,))
        alpha_text(im, (x + 115, y0 - hh - 46), lab, Fo(48 if len(lab) < 8 else 38), WHITE, a, sw=3)
        if ph: put_round(im, ph, x + 115, y0 + 80, 62, max(a, 0.35))
        else: pepx(im, x + 115, y0 + 80, 62, max(a, 0.35))
        alpha_text(im, (x + 115, y0 + 180), nm, Fo(32 if len(nm) < 8 else 26), PALE, max(a, 0.35), sw=2)
def s_ladder(t, Tt, gt, pre):
    ts = [at('ladder', k, pre) for *_, k in LAD]; tj = at('ladder', 'ここから', pre)
    im = dark((26, 12, 10))
    alpha_text(im, (W / 2, 80), '辛さ（スコヴィル値）くらべ', Fo(64), WHITE, appear(t, 0.05), sw=4)
    ladder(im, t, ts)
    if tj < t < ts[3] + 0.5: alpha_text(im, (1300, 400), 'ここから 一気に はね上がる', Fo(60), HOT, appear(t, tj) * (1 - appear(t, ts[3] + 0.2, 0.3)), sw=4)
    return finish(im, gt, src='ペッパーX・リーパー：ギネス世界記録（平均）／ほか：一般的な目安（実によって幅がある）')
def s_answer(t, Tt, gt, pre):
    t1 = at('answer', 'ハバネロは、実', pre); t2 = at('answer', 'ハラペーニョと', pre); t3 = at('answer', 'ペッパーXは、二〇', pre); t4 = at('answer', '前の記録', pre)
    im = dark((26, 12, 10)); d = ImageDraw.Draw(im, 'RGBA')
    if t < t2:
        alpha_text(im, (W / 2, 120), 'ペッパーXは ハバネロの', Fo(76), WHITE, appear(t, 0.05), sw=4)
        alpha_text(im, (W / 2, 290), '約8〜27倍', Fo(190), RED2, appear(t, 0.8), sw=8)
        if t > t1:
            a = appear(t, t1); y = 820
            alpha_text(im, (W / 2, 470), 'いちばん辛いハバネロ（35万）でも 約8倍', Fo(56), ORG, a, sw=3)
            for i in range(8):
                u = appear(t, t1 + 0.6 + i * 0.25, 0.3); put_round(im, 'hab1.jpg', 300 + i * 110, y, 48, u, ring=ORG)
            alpha_text(im, (750, y + 100), 'ハバネロ×8', Fo(44), ORG, appear(t, t1 + 0.6), sw=3)
            alpha_text(im, (1300, y), '＝', Fo(110), WHITE, appear(t, t1 + 2.6), sw=3); pepx(im, 1550, y, 90, appear(t, t1 + 2.6), t)
        return finish(im, gt, src='269万3000÷35万＝約7.7倍／269万3000÷10万＝約27倍')
    if t < t3:
        alpha_text(im, (W / 2, 300), 'ハラペーニョと比べると', Fo(76), WHITE, appear(t, t2), sw=4)
        alpha_text(im, (W / 2, 520), '300倍以上', Fo(200), RED2, appear(t, t2 + 0.6), sw=8)
        put_round(im, 'jal2.jpg', 520, 820, 110, appear(t, t2)); alpha_text(im, (960, 820), '→', Fo(110), GREY, appear(t, t2 + 0.6), sw=0); pepx(im, 1400, 820, 110, appear(t, t2 + 0.6), t)
        return finish(im, gt, caption=cap('jal2.jpg'), src='269万3000÷8,000＝約337倍')
    im = base('reaper4.jpg', t - t3, Tt - t3, 0.4, blur=2, z0=1.1, z1=1.25)
    fact(im, '2023年 ギネス世界記録に認められた', appear(t, t3), 0, 200, 64, WHITE, LIME, center=True)
    if t > t4:
        a = appear(t, t4); d = ImageDraw.Draw(im, 'RGBA')
        for i, (lab, v, col) in enumerate((('キャロライナ・リーパー（前の記録） 約164万', 1641183, ORG), ('ペッパーX 269万3000', 2693000, LIME))):
            y = 480 + i * 200; w = 1300 * v / 2693000 * ease((t - t4 - i * 0.6) / 0.8)
            d.rectangle((300, y, 300 + w, y + 110), fill=col + (int(240 * a),)); alpha_text(im, (320, y - 40), lab, Fo(48), WHITE, a, anchor='lm', sw=3)
        alpha_text(im, (W / 2, 960), '約1.6倍', Fo(110), LIME, appear(t, t4 + 1.6), sw=5)
    return finish(im, gt, caption=cap('reaper4.jpg'), src='ギネス世界記録（2023年10月）：平均269万3000 SHU、ウィンスロップ大学の測定')
def s_rh(t, Tt, gt, pre):
    im = base('reaper4.jpg', t, Tt, 0.3 + 0.2 * appear(t, 0.8, 1.5), blur=1, z0=1.5, z1=1.8)
    alpha_text(im, (W / 2, 400), 'でも 本当にすごいのは', Fo(84), PALE, appear(t, 0.05), sw=4)
    alpha_text(im, (W / 2, 620), '水の量に 直したとき', Fo(140), HOT, appear(t, at('rh', '水の量', 0.3)), sw=6)
    return finish(im, gt, caption=cap('reaper4.jpg'))
def s_water(t, Tt, gt, pre):
    t1 = at('water', '目安で', pre); tj = at('water', 'ハラペーニョなら', pre); th = at('water', 'ハバネロなら', pre); tx = at('water', 'ペッパーXは', pre); tt = at('water', 'たった', pre)
    im = dark((14, 18, 30)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 80), '乾かした唐辛子 1グラムの辛さを 消すには？', Fo(64), WHITE, appear(t, 0.05), sw=4)
    if t < tj:
        put_round(im, 'dried1.jpg', W / 2, 450, 170, appear(t, 0.3)); alpha_text(im, (W / 2, 700), '1グラム', Fo(110), ORG, appear(t, 0.6), sw=5)
        if t > t1: fact(im, '何リットルの水で うすめればいい？（目安）', appear(t, t1), 0, 880, 54, WHITE, BLUE, center=True)
        return finish(im, gt, caption=cap('dried1.jpg'))
    # 左：ハラペーニョ・ハバネロ、右：ペッパーX
    put_round(im, 'jal2.jpg', 180, 250, 85, appear(t, tj)); bucket(im, 330, 190, 120, appear(t, tj + 0.4))
    alpha_text(im, (500, 250), 'ハラペーニョ：最大 8L（バケツ1杯ほど）', Fo(52), WHITE, appear(t, tj + 0.4), anchor='lm', sw=3)
    if t > th:
        put_round(im, 'hab1.jpg', 180, 470, 85, appear(t, th), ring=ORG)
        tub(im, 330, 415, 210, 1.0, appear(t, th + 0.6)); tub(im, 560, 415, 210, 0.75, appear(t, th + 1.0))
        alpha_text(im, (810, 470), 'ハバネロ：最大 350L（お風呂 約2杯）', Fo(52), WHITE, appear(t, th + 0.6), anchor='lm', sw=3)
    if t > tx:
        pepx(im, 180, 720, 85, appear(t, tx), t)
        n = min(13, int((t - tx - 0.8) / 0.35) + 1) if t > tx + 0.8 else 0
        for i in range(n): tub(im, 330 + (i % 7) * 175, 650 + (i // 7) * 115, 155, 1.0, appear(t, tx + 0.8 + i * 0.35, 0.3))
        if n: alpha_text(im, (1650, 740), f'お風呂', Fo(60), HOT, 1.0, sw=4); alpha_text(im, (1650, 840), f'{n}杯', Fo(110), HOT, 1.0, sw=5)
        alpha_text(im, (330, 610), 'ペッパーX：約2,700L', Fo(52), LIME, appear(t, tx + 0.5), anchor='lm', sw=3)
    if t > tt: fact(im, 'たった1グラムで お風呂13杯の水が辛くなる', appear(t, tt), 0, 950, 54, WHITE, HOT, center=True)
    return finish(im, gt, src='目安：スコヴィル値×1g を水の量にたとえた（お風呂1杯＝約200L）。仮定の計算')
def thermo(im, x, y, h, lvl, a):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 18, y, x + 18, y + h), 18, outline=(240, 240, 250, int(255 * a)), width=5)
    d.ellipse((x - 34, y + h - 20, x + 34, y + h + 48), fill=RED2 + (int(255 * a),)); d.rectangle((x - 9, y + h - h * lvl, x + 9, y + h), fill=RED2 + (int(255 * a),))
def s_why(t, Tt, gt, pre):
    t1 = at('why', '舌には', pre); t2 = at('why', 'カプサイシンは、この', pre); t3 = at('why', 'だから', pre); t4 = at('why', '辛いは', pre); t5 = at('why', 'このセンサーの発見', pre)
    im = dark((30, 14, 14)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), '辛さの正体：カプサイシン', Fo(78), ORG, appear(t, 0.05), sw=4)
    if t < t1:
        put_round(im, 'dried1.jpg', W / 2, 520, 220, appear(t, 0.2)); alpha_text(im, (W / 2, 840), '唐辛子の 辛い成分', Fo(64), WHITE, appear(t, 0.6), sw=4)
        return finish(im, gt, caption=cap('dried1.jpg'))
    if t < t4:
        # センサー
        sx, sy = 960, 520; on = (t > t1 + 2.0 and t < t2) or t > t2 + 0.8
        a1 = appear(t, t1)
        if a1 > 0:
            R.glow(im, sx, sy, 160, (255, 80, 60) if on else (80, 90, 110), int(110 * a1))
            d.ellipse((sx - 120, sy - 120, sx + 120, sy + 120), fill=(20, 20, 26, int(240 * a1)), outline=((255, 90, 60) if on else (150, 155, 170)) + (int(255 * a1),), width=8)
            alpha_text(im, (sx, sy - 20), 'ON' if on else 'OFF', BE(110), HOT if on else GREY, a1, sw=2); alpha_text(im, (sx, sy + 170), '舌の「熱さセンサー」', Fo(48), WHITE, a1, sw=3)
            thermo(im, 400, 300, 360, 0.75 if t > t1 + 2.0 else 0.3, a1); alpha_text(im, (400, 770), '約43℃より熱い', Fo(46), WHITE, appear(t, t1 + 1.5), sw=3)
            alpha_text(im, (620, 520), '→', Fo(90), GREY, appear(t, t1 + 2.0), sw=0)
        if t > t2:
            a = appear(t, t2); put_round(im, 'dried1.jpg', 1480, 520, 120, a); alpha_text(im, (1480, 700), 'カプサイシン', Fo(48), ORG, a, sw=3)
            alpha_text(im, (1300, 520), '←', Fo(90), GREY, a, sw=0); alpha_text(im, (1480, 760), '直接 ON にする', Fo(40), WHITE, appear(t, t2 + 0.8), sw=3)
        if t > t3: fact(im, '脳は「熱い！」と勘違い', appear(t, t3), 0, 930, 60, WHITE, HOT, center=True)
        return finish(im, gt, src='熱さを感じるセンサー（TRPV1）は約43℃以上で反応（目安）')
    alpha_text(im, (W / 2, 330), '辛い ＝ 味ではない', Fo(120), HOT, appear(t, t4), sw=6)
    alpha_text(im, (W / 2, 520), '熱さや痛みの しくみで 感じている', Fo(70), WHITE, appear(t, t4 + 1.0), sw=4)
    if t > t5: fact(im, 'このセンサーの発見 → 2021年 ノーベル賞', appear(t, t5), 0, 780, 60, WHITE, LIME, center=True)
    return finish(im, gt, src='2021年ノーベル生理学・医学賞（温度と触覚の受容体の発見）')
def s_eye(t, Tt, gt, pre):
    t1 = at('eye', '唐辛子をさわった', pre)
    im = base('dried2.jpg', t, Tt, 0.45, z0=1.1, z1=1.3, blur=1)
    alpha_text(im, (W / 2, 200), 'センサーは 舌だけじゃない', Fo(90), WHITE, appear(t, 0.05), sw=5)
    alpha_text(im, (W / 2, 380), '目・ひふ にもある', Fo(120), ORG, appear(t, at('eye', '目や', pre)), sw=6)
    if t > t1: fact(im, '唐辛子をさわった手で 目をこすると 痛い', appear(t, t1), 0, 760, 60, WHITE, HOT, center=True)
    return finish(im, gt, caption=cap('dried2.jpg'))
def s_bird(t, Tt, gt, pre):
    t1 = at('bird', '鳥のセンサー', pre); t2 = at('bird', '鳥は、激辛', pre); t3 = at('bird', '唐辛子の辛さ', pre)
    im = base('birdb2.jpg', t, Tt, 0.8, z0=1.0, z1=1.1, cy0=0.12, cy1=0.22)
    alpha_text(im, (W / 2, 130), 'ふしぎなのは 鳥', Fo(100), WHITE, appear(t, 0.05), sw=6)
    if t > t1: fact(im, '鳥のセンサーは カプサイシンに ほとんど反応しない', appear(t, t1), 0, 330, 50, WHITE, TEAL, center=True)
    if t > t2: fact(im, '激辛でも平気で食べて 種を遠くへ運ぶ', appear(t, t2), 0, 800, 54, WHITE, ORG, center=True)
    if t > t3: fact(im, '辛さ ＝ 種をかみくだく動物を 遠ざけるため（と考えられている）', appear(t, t3), 0, 960, 42, WHITE, HOT, center=True)
    return finish(im, gt, caption=cap('birdb2.jpg'), src='写真の鳥はイメージ（ムネアカイカル）')
def s_safe(t, Tt, gt, pre):
    t1 = at('safe', 'ペッパーXの、およそ', pre); t2 = at('safe', 'お風呂、八十', pre); t3 = at('safe', '激辛の', pre); t4 = at('safe', '辛くて困った', pre); t5 = at('safe', 'カプサイシンは、水', pre)
    if t < t3:
        im = dark((26, 12, 10)); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 100), '辛い成分だけ：純粋なカプサイシン', Fo(70), WHITE, appear(t, 0.05), sw=4)
        alpha_text(im, (W / 2, 250), '1600万', Fo(170), RED2, appear(t, 0.6), sw=7)
        if t > t1:
            for i, (lab, v, col) in enumerate((('ペッパーX 269万', 2693000, LIME), ('カプサイシン 1600万（約6倍）', 16000000, RED2))):
                y = 400 + i * 150; w = 1500 * v / 16000000 * ease((t - t1 - i * 0.5) / 0.8)
                d.rectangle((200, y + 40, 200 + w, y + 120), fill=col + (240,)); alpha_text(im, (210, y + 10), lab, Fo(44), WHITE, appear(t, t1), anchor='lm', sw=3)
        if t > t2:
            n = min(80, int((t - t2) / 0.03) + 1)
            for i in range(n): tub(im, 200 + (i % 20) * 77, 740 + (i // 20) * 52, 62, 1.0)
            alpha_text(im, (W / 2, 990), f'お風呂 {n}杯分（目安）', Fo(52), HOT, 1.0, sw=3)
        return finish(im, gt, src='純粋なカプサイシン：約1600万 SHU（目安）')
    if t < t4:
        im = base('reaper4.jpg', t - t3, t4 - t3, 0.35, blur=4, z0=1.2, z1=1.3)
        alpha_text(im, (W / 2, 380), '激辛の唐辛子は 少しでも', Fo(80), WHITE, appear(t, t3), sw=5)
        alpha_text(im, (W / 2, 540), '体調をくずすことがある', Fo(90), ORG, appear(t, t3 + 0.6), sw=5)
        alpha_text(im, (W / 2, 760), 'まねして 食べないでね', Fo(120), RED2, appear(t, at('safe', 'まねして', pre)), sw=6)
        return finish(im, gt, caption=cap('reaper4.jpg'))
    im = base('milk1.jpg', t - t4, Tt - t4, 0.75, z0=1.0, z1=1.15)
    alpha_text(im, (W / 2, 150), '辛くて困ったら 水より 牛乳', Fo(96), WHITE, appear(t, t4), sw=6)
    if t > t5:
        fact(im, 'カプサイシンは 水にとけにくい', appear(t, t5), 0, 780, 54, WHITE, BLUE, center=True)
        fact(im, '脂肪にとけやすい', appear(t, at('safe', '脂肪', pre)), 0, 940, 64, WHITE, ORG, center=True)
    return finish(im, gt, caption=cap('milk1.jpg'))
def s_outro(t, Tt, gt, pre):
    im = base('hab1.jpg', t, Tt, 0.3, blur=3, z0=1.3, z1=1.4)
    alpha_text(im, (W / 2, 130), 'ペッパーXは ハバネロの 約8〜27倍', Fo(76), WHITE, appear(t, at('outro', '世界一', pre)), sw=4)
    alpha_text(im, (W / 2, 280), '1グラムで お風呂13杯の水が辛くなる', Fo(70), HOT, appear(t, at('outro', '一グラムで', pre)), sw=4)
    for i in range(13): tub(im, 300 + i * 102, 400, 90, 1.0, appear(t, at('outro', '一グラムで', pre) + 0.1 * i, 0.3))
    alpha_text(im, (W / 2, 640), 'あなたが食べた', Fo(80), WHITE, appear(t, at('outro', 'あなたが', pre)), sw=5)
    alpha_text(im, (W / 2, 790), 'いちばん辛いものは？', Fo(110), ORG, appear(t, at('outro', 'いちばん辛い', pre)), sw=6)
    alpha_text(im, (W / 2, 960), 'コメントで 教えてね', Fo(60), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, gt, caption=cap('hab1.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('dried1.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('q1', s_q1, 0.3, 1.6), ('ladder', s_ladder, 0.3, 1.2), ('answer', s_answer, 0.3, 0.8), ('rh', s_rh, 0.3, 0.6),
         ('water', s_water, 0.3, 1.2), ('why', s_why, 0.3, 0.8), ('eye', s_eye, 0.3, 0.8), ('bird', s_bird, 0.3, 0.8), ('safe', s_safe, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
