"""重力が2倍の地球：本編の場面（python3 cscn.py main [still [key]] / main 0|1）"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/grv'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（数字は目安）'
WHITE = (255, 255, 255); RED2 = (255, 70, 60); ORG = (255, 150, 70); LIME = (150, 230, 120); TEAL = (110, 220, 200); BLUE = (120, 180, 255); BROWN = (150, 95, 50)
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
def dark(col=(12, 20, 34)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=ORG, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(8, 12, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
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
def heart(im, cx, cy, r, a=1.0, t=0.0, col=(235, 60, 70)):
    """心臓：ドクンと脈打つハート"""
    if a <= 0.01: return
    s = r * (1 + 0.06 * max(0, math.sin(t * 7)) ** 8); d = ImageDraw.Draw(im, 'RGBA'); c = col + (int(255 * a),)
    d.ellipse((cx - s, cy - s * 0.75, cx, cy + s * 0.2), fill=c); d.ellipse((cx, cy - s * 0.75, cx + s, cy + s * 0.2), fill=c)
    d.polygon([(cx - s * 0.98, cy - s * 0.12), (cx + s * 0.98, cy - s * 0.12), (cx, cy + s * 1.05)], fill=c)
def round_heart(im, cx, cy, r, a=1.0, t=0.0, ring=WHITE):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=ring + (int(255 * a),)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 12, 18, int(255 * a)))
    heart(im, cx, cy + r * 0.05, r * 0.55, a, t)
def arrows(im, t, a, col=(255, 255, 255), n=7, y0=0, y1=H, alpha=70):
    """下向きの重力の矢印が流れる"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(n):
        x = (i + 0.5) * W / n; y = y0 + ((t * 160 + i * 137) % (y1 - y0))
        c = col + (int(alpha * a),); d.line((x, y - 70, x, y), fill=c, width=8); d.polygon([(x - 22, y - 8), (x + 22, y - 8), (x, y + 24)], fill=c)
def counter(t, t0, d, v0, v1): return v0 + (v1 - v0) * ease((t - t0) / d)
def gauge(im, x, y, w, lo, hi, a, label, col, t0, t, vmax=5.0, mark=True):
    """余裕メーター：0〜vmax 倍。lo〜hi を帯で、2倍に赤い線"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); h = 70; A = int(255 * a)
    d.rounded_rectangle((x, y, x + w, y + h), 14, fill=(30, 36, 50, int(230 * a)))
    k = ease((t - t0) / 1.0); xl = x + w * lo / vmax * k; xh = x + w * hi / vmax * k
    d.rounded_rectangle((x, y, max(x + 28, xh), y + h), 14, fill=col + (int(90 * a),))
    d.rounded_rectangle((x, y, max(x + 28, xl), y + h), 14, fill=col + (A,))
    for v in range(1, int(vmax) + 1):
        xx = x + w * v / vmax; d.line((xx, y + h, xx, y + h + 16), fill=PALE + (A,), width=3); d.text((xx, y + h + 20), f'{v}倍', font=Fb(28), fill=PALE + (A,), anchor='ma')
    if mark:
        xx = x + w * 2 / vmax; d.line((xx, y - 24, xx, y + h + 10), fill=RED2 + (A,), width=8)
    alpha_text(im, (x - 30, y + h / 2), label, Fo(52), WHITE, a, anchor='rm', sw=3)
def stamp(im, cx, cy, s, col, a, size=120, rot=-8):
    if a <= 0.01: return
    f = Fo(size); bb = f.getbbox(s); w, h = bb[2] + 80, bb[3] + 60
    L = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 24, outline=col + (255,), width=12); d.text((w / 2 + 20, h / 2 + 20), s, font=f, fill=col + (255,), anchor='mm')
    sc = 1 + 0.6 * (1 - ease(a)); L = L.rotate(rot, expand=True, resample=Image.BICUBIC); L = L.resize((int(L.width * sc), int(L.height * sc)))
    L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, a * 1.5)))); im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
# ---------- 場面 ----------
CANDS = [('心臓', None), ('骨', 'skel1.jpg'), ('世界一高い木', 'tree2.jpg')]
def cands(im, t, ts, y=560, r=170, dim=None, t2=None):
    for i, (nm, ph) in enumerate(CANDS):
        a = appear(t, ts[i]) if ts else 1.0
        if a <= 0: continue
        x = W / 2 + (i - 1) * 560
        if dim is not None and i != dim: a *= 0.4
        if ph: put_round(im, ph, x, y, r, a)
        else: round_heart(im, x, y, r, a, t)
        alpha_text(im, (x, y + r + 70), f'{i + 1}  {nm}', Fo(64), WHITE, a, sw=4)
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('tree2.jpg', 5, 10, 0.5, z0=1.3, z1=1.3)
        alpha_text(im, (W / 2, H / 2), '限界！', Fo(220), RED2, 1.0, sw=8); return finish(im, gt)
    t1 = at('hook', '体重', pre); t2 = at('hook', 'この地球', pre); t3 = at('hook', '候補', pre); t4 = at('hook', '答えは', pre)
    if t < t2:
        im = base('earth1.jpg', t, t2 + 2, 0.9, z0=1.0, z1=1.15)
        arrows(im, t, appear(t, 0.3), alpha=90)
        alpha_text(im, (W / 2, 200), '重力が いきなり', Fo(100), WHITE, appear(t, 0.3), sw=6)
        alpha_text(im, (W / 2, 400), '2倍', Fo(240), RED2, appear(t, 0.8), sw=9)
        if t > t1:
            v = counter(t, t1 + 0.6, 1.6, 60, 120)
            fact(im, f'体重 60kg の人 → {v:.0f}kg', appear(t, t1), 0, 760, 80, WHITE, RED2, center=True)
        return finish(im, gt, caption=cap('earth1.jpg'))
    im = base('tree1.jpg', t - t2, Tt - t2, 0.35, blur=3, z0=1.2, z1=1.35)
    alpha_text(im, (W / 2, 140), '最初に 限界がくるのは？', Fo(110), WHITE, appear(t, t2), sw=6)
    if t > t3: cands(im, t, [t3 + 0.2 + 0.4 * i for i in range(3)], y=520, r=160)
    if t > t4: fact(im, '答えは 意外なもの', appear(t, t4), 0, 990, 56, WHITE, RED2, center=True)
    return finish(im, gt, caption=cap('tree1.jpg'))
def s_rule(t, Tt, gt, pre):
    im = base('sts052-15-007.jpg', t, Tt, 0.45, blur=2, z0=1.1, z1=1.2); arrows(im, t, 1, alpha=40)
    alpha_text(im, (W / 2, 140), 'ルール', Fo(110), WHITE, appear(t, 0.05), sw=6)
    fact(im, '変わるのは 重力だけ（2倍）', appear(t, at('rule', '変わるのは', pre)), 0, 380, 72, WHITE, RED2, center=True)
    fact(im, '地球の大きさ・空気の量は そのまま', appear(t, at('rule', '地球の', pre)), 0, 580, 64, WHITE, BLUE, center=True)
    fact(im, '数字は 実データをもとにした 目安の計算', appear(t, at('rule', '数字は', pre)), 0, 780, 60, WHITE, TEAL, center=True)
    return finish(im, gt, caption=cap('sts052-15-007.jpg'))
def s_q1(t, Tt, gt, pre):
    im = base('tree1.jpg', t, Tt, 0.3, blur=4, z0=1.3, z1=1.4)
    alpha_text(im, (W / 2, 150), '予想：最初に 限界がくるのは どれ？', Fo(84), WHITE, appear(t, 0.05), sw=5)
    ts = [at('q1', '一、', pre), at('q1', '二、', pre), at('q1', '三、', pre)]
    cands(im, t, ts, y=520, r=180)
    subs = ['脳に血を送る', '体を支える', '高さ 約116m']
    for i in range(3): alpha_text(im, (W / 2 + (i - 1) * 560, 880), subs[i], Fo(44), PALE, appear(t, ts[i] + 0.3), sw=3)
    return finish(im, gt)
def s_body(t, Tt, gt, pre):
    t1 = at('body', 'ランドセル', pre); t2 = at('body', '同じ速さ', pre); t3 = at('body', '五十センチ', pre); t4 = at('body', '投げた', pre)
    if t < t2:
        im = base('scale1.jpg', t, t2 + 1, 0.6, z0=1.0, z1=1.2)
        alpha_text(im, (W / 2, 150), '体重計の数字', Fo(90), WHITE, appear(t, 0.1), sw=5)
        v = counter(t, 0.8, 1.2, 60, 120)
        alpha_text(im, (W / 2, 470), f'{v:.0f} kg', BE(300), RED2 if v > 61 else WHITE, appear(t, 0.3), sw=6)
        if t > t1: fact(im, 'ランドセルも 2倍の重さ', appear(t, t1), 0, 860, 66, WHITE, ORG, center=True)
        return finish(im, gt, caption=cap('scale1.jpg'))
    if t < t4:
        im = base('crowd1.jpg', t - t2, t4 - t2 + 1, 0.4, blur=2, z0=1.1, z1=1.2); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 120), '同じ速さで ジャンプすると', Fo(80), WHITE, appear(t, t2), sw=5)
        y0 = 900; sc = 9.0
        for i, (lab, cm, col) in enumerate((('今の地球', 50, BLUE), ('重力2倍', 25, RED2))):
            x = 640 + i * 640; ts = t3 + i * 0.8; a = appear(t, ts)
            if a <= 0: continue
            hh = cm * sc * ease((t - ts) / 0.8)
            d.rectangle((x - 110, y0 - hh, x + 110, y0), fill=col + (230,))
            alpha_text(im, (x, y0 - hh - 60), f'{cm}cm', Fo(84), WHITE, a, sw=4); alpha_text(im, (x, y0 + 60), lab, Fo(56), PALE, a, sw=3)
        d.line((300, y0, 1620, y0), fill=PALE + (255,), width=5)
        return finish(im, gt, caption=cap('crowd1.jpg'))
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), '投げたボールが とぶ距離', Fo(84), WHITE, appear(t, t4), sw=5)
    gy = 880; x0 = 200
    for i, (L, col, lab) in enumerate(((1500, BLUE, '今の地球'), (750, RED2, '重力2倍：半分'))):
        ts = t4 + 0.6 + i * 1.0; u = fade((t - ts) / 1.6)
        if u <= 0: continue
        pts = [(x0 + L * s, gy - 4 * 420 * (s * (1 - s))) for s in np.linspace(0, u, 40)]
        if len(pts) > 1: d.line(pts, fill=col + (255,), width=8)
        bx, by = pts[-1]; d.ellipse((bx - 22, by - 22, bx + 22, by + 22), fill=WHITE + (255,))
        if u >= 1: alpha_text(im, (x0 + L, gy + 60), lab, Fo(52), col, 1.0, sw=3)
    d.line((100, gy, W - 100, gy), fill=PALE + (255,), width=5)
    return finish(im, gt, src='空気の抵抗を考えない、単純な計算')
def thermo(im, x, y, h, v, a, lab):
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.rounded_rectangle((x - 26, y, x + 26, y + h), 26, fill=(230, 232, 240, A)); d.ellipse((x - 50, y + h - 30, x + 50, y + h + 70), fill=(230, 232, 240, A))
    lv = h * (v - 0) / 140; d.rounded_rectangle((x - 14, y + h - lv, x + 14, y + h + 20), 14, fill=RED2 + (A,)); d.ellipse((x - 38, y + h - 18, x + 38, y + h + 58), fill=RED2 + (A,))
    alpha_text(im, (x + 90, y + h - lv), lab, Fo(80), WHITE, a, anchor='lm', sw=4)
def s_rain(t, Tt, gt, pre):
    t1 = at('rain', '地面の', pre); t2 = at('rain', 'すると', pre); t3 = at('rain', 'およそ百二十', pre); t4 = at('rain', '雨つぶは', pre); t5 = at('rain', '大きなつぶ', pre)
    if t < t4:
        im = base('iss051e039977.jpg', t, t4 + 1, 0.45, z0=1.0, z1=1.2); arrows(im, t, appear(t, 0.2), alpha=45)
        alpha_text(im, (W / 2, 120), '空気が ぎゅっと押される', Fo(84), WHITE, appear(t, 0.1), sw=5)
        if t > t1:
            v = counter(t, t1 + 0.3, 1.2, 1, 2)
            alpha_text(im, (560, 420), '地面の気圧', Fo(64), PALE, appear(t, t1), sw=3); alpha_text(im, (560, 570), f'約{v:.1f}気圧', Fo(110), ORG, appear(t, t1), sw=5)
        if t > t2:
            v = counter(t, t3, 1.0, 100, 120); thermo(im, 1300, 300, 480, v, appear(t, t2), f'{v:.0f}℃')
            alpha_text(im, (1400, 900), 'お湯が わく温度', Fo(56), WHITE, appear(t, t2), sw=3)
        return finish(im, gt, caption=cap('iss051e039977.jpg'), src='2気圧で水がわく温度：約120℃')
    im = base('rain1.jpg', t - t4, Tt - t4, 0.5, z0=1.0, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 120), '雨つぶの 落ちる速さ 約1.4倍', Fo(84), WHITE, appear(t, t4), sw=5)
    for i, (lab, v, col, sp) in enumerate((('今の地球', '秒速 9m', BLUE, 9), ('重力2倍', '秒速 13m', RED2, 13))):
        x = 560 + i * 800; a = appear(t, t5 + i * 0.8)
        if a <= 0: continue
        d.rectangle((x - 240, 260, x + 240, 860), fill=(0, 0, 0, int(120 * a)))
        for k in range(6):
            yy = 270 + ((t * sp * 55 + k * 100) % 560); xx = x - 180 + k * 72
            d.ellipse((xx - 10, yy - 16, xx + 10, yy + 16), fill=(180, 215, 255, int(230 * a)))
        alpha_text(im, (x, 920), f'{lab}：{v}', Fo(60), col, a, sw=4)
    return finish(im, gt, caption=cap('rain1.jpg'), src='大きな雨つぶ（直径約5mm）の落ちる速さ：約9m/秒。重力2倍では約1.4倍（目安）')
def s_meter(t, Tt, gt, pre):
    im = dark(); t1 = at('meter', '今の重さ', pre); t2 = at('meter', '二倍より', pre)
    alpha_text(im, (W / 2, 140), 'ものさし：余裕の倍率', Fo(100), WHITE, appear(t, 0.1), sw=5)
    alpha_text(im, (W / 2, 330), '今の重さの 何倍まで たえられる？', Fo(72), ORG, appear(t, t1), sw=4)
    gauge(im, 360, 560, 1300, 3, 3, appear(t, t1 + 0.5), '例', GREY, t1 + 0.5, t)
    if t > t2:
        alpha_text(im, (360 + 1300 * 2 / 5, 470), '2倍', Fo(64), RED2, appear(t, t2), sw=4)
        fact(im, '2倍より小さいと → アウト', appear(t, t2 + 0.3), 0, 860, 80, WHITE, RED2, center=True)
    return finish(im, gt)
def s_blood(t, Tt, gt, pre):
    t1 = at('blood', '心臓は', pre); t2 = at('blood', '心臓の高さ', pre); t3 = at('blood', '脳まで上げる', pre); t4 = at('blood', '重力が二倍', pre); t5 = at('blood', '計算では', pre); t6 = at('blood', 'セーフ', pre); t7 = at('blood', 'ただし', pre)
    im = dark((34, 12, 18)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 80), '1人目：心臓', Fo(80), WHITE, appear(t, 0.05), sw=4)
    if t < t5:
        # 体の中：心臓→脳 30cm
        hx = 380; heart(im, hx, 760, 90, appear(t, 0.2), t); alpha_text(im, (hx, 900), '心臓', Fo(52), WHITE, appear(t, 0.2), sw=3)
        put_round(im, 'brain1.jpg', hx, 290, 95, appear(t, t1)); alpha_text(im, (hx - 130, 290), '脳', Fo(56), WHITE, appear(t, t1), anchor='rm', sw=3)
        if t > t1:
            a = appear(t, t1); u = ((t * 0.8) % 1.0)
            d.line((hx, 680, hx, 390), fill=(220, 50, 60, int(255 * a)), width=24)
            for k in range(3):
                yy = 680 - ((u + k / 3) % 1) * 290; d.ellipse((hx - 18, yy - 18, hx + 18, yy + 18), fill=(255, 120, 120, int(255 * a)))
            alpha_text(im, (hx - 60, 530), '約30cm 上', Fo(48), ORG, a, anchor='rm', sw=3)
        if t > t2:
            x0, y0, bw = 820, 300, 900; a = appear(t, t2)
            alpha_text(im, (x0, y0 - 60), '心臓の高さの血圧：約100', Fo(56), WHITE, a, anchor='lm', sw=3)
            for row, (lab, used, tt) in enumerate((('今の地球', 25, t3), ('重力2倍', 50, t4))):
                if t < tt: continue
                yy = y0 + 60 + row * 230; aa = appear(t, tt); k = ease((t - tt) / 0.8)
                d.rectangle((x0, yy, x0 + bw, yy + 110), fill=(60, 70, 90, int(255 * aa)))
                d.rectangle((x0, yy, x0 + bw * used / 100 * k, yy + 110), fill=(RED2 if row else ORG) + (int(255 * aa),))
                alpha_text(im, (x0 + 20, yy + 55), f'上げるのに使う分 {used}', Fo(46), WHITE, aa, anchor='lm', sw=3)
                alpha_text(im, (x0 + bw - 20, yy + 55), f'残り {100 - used}', Fo(46), WHITE, aa, anchor='rm', sw=3)
                alpha_text(im, (x0, yy + 160), lab, Fo(46), PALE, aa, anchor='lm', sw=2)
        return finish(im, gt, src='血圧は目安（mmHg）。脳への血の柱 約30cm × 重力 で計算')
    gauge(im, 560, 420, 1200, 4, 4, appear(t, t5), '心臓', ORG, t5, t)
    alpha_text(im, (W / 2, 260), '計算では 約4倍の重力まで 脳に血が届く', Fo(66), WHITE, appear(t, t5), sw=4)
    if t > t6: stamp(im, W / 2 + 300, 700, 'セーフ', LIME, appear(t, t6, 0.35), 130)
    if t > t7: fact(im, 'ただし 急に立つと 立ちくらみしやすい', appear(t, t7), 0, 960, 56, WHITE, ORG, center=True)
    return finish(im, gt, src='計算の目安（血圧の単位は mmHg）')
def s_bone(t, Tt, gt, pre):
    t1 = at('bone', '研究では', pre); t2 = at('bone', '余裕は、二倍', pre); t3 = at('bone', '重力が二倍', pre); t4 = at('bone', '歩くのは', pre); t5 = at('bone', 'でも', pre)
    if t < t2:
        im = base('skel1.jpg', t, t2 + 1, 0.55, z0=1.1, z1=1.3)
        alpha_text(im, (W / 2, 110), '2人目：骨', Fo(90), WHITE, appear(t, 0.05), sw=5)
        if t > t1:
            fact(im, '走る・とぶとき 骨にかかる力', appear(t, t1), 0, 700, 60, WHITE, ORG, center=True)
            fact(im, '＝ こわれる力の 1/4 〜 1/2', appear(t, at('bone', '四分の一', pre)), 0, 880, 76, WHITE, RED2, center=True)
        return finish(im, gt, caption=cap('skel1.jpg'), src='動物の骨の研究：Biewener（1990, Science）')
    im = base('skel1.jpg', t, Tt, 0.25, blur=6, z0=1.3, z1=1.4)
    alpha_text(im, (W / 2, 110), '2人目：骨', Fo(90), WHITE, 1.0, sw=5)
    gauge(im, 560, 330, 1200, 2, 4, appear(t, t2), '今', BLUE, t2, t, mark=False)
    if t > t3: gauge(im, 560, 560, 1200, 1, 2, appear(t, t3), '重力2倍', RED2, t3, t)
    if t > t4: fact(im, '歩く：大丈夫', appear(t, t4), 300, 900, 64, WHITE, LIME)
    if t > t5: fact(im, '全力で走る・とぶ：ぎりぎり', appear(t, t5), 900, 900, 64, WHITE, RED2)
    return finish(im, gt, src='余裕（安全率）2〜4倍：Biewener（1990）。重力2倍では半分に（単純化）')
def treebar(im, x, y0, px_per_m, a, lim=None, water=None, dead=False, t=0, wlabel=True):
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a); h116 = 116 * px_per_m
    d.rectangle((x - 30, y0 - h116, x + 30, y0), fill=(110, 70, 40, A))
    for k in range(12):
        yy = y0 - h116 + k * h116 / 12; w = 60 + k * 14; col = (60, 140, 70)
        if dead and water is not None and (y0 - yy) > water * px_per_m: col = (130, 100, 60)
        d.polygon([(x, yy - 20), (x - w, yy + h116 / 10), (x + w, yy + h116 / 10)], fill=col + (A,))
    if lim:
        for v, lab in lim:
            yy = y0 - v * px_per_m; d.line((x - 260, yy, x + 260, yy), fill=ORG + (A,), width=5); alpha_text(im, (x + 280, yy), lab, Fo(44), ORG, a, anchor='lm', sw=3)
    if water is not None:
        yy = y0 - water * px_per_m; d.line((x - 300, yy, x + 300, yy), fill=BLUE + (A,), width=8); alpha_text(im, (x - 310, yy), '水が届くのは ここまで', Fo(40), BLUE, a, anchor='rm', sw=3)
def s_tree(t, Tt, gt, pre):
    t1 = at('tree', 'アメリカ', pre); t2 = at('tree', '木は、根', pre); t3 = at('tree', '研究では', pre); t4 = at('tree', '今の余裕', pre)
    if t < t3:
        im = base('tree2.jpg', t, t3 + 1, 0.75, z0=1.0, z1=1.25, cy0=0.7, cy1=0.25)
        alpha_text(im, (W / 2, 110), '3人目：世界一高い木', Fo(90), WHITE, appear(t, 0.05), sw=5)
        if t > t1: fact(im, 'セコイアの仲間（アメリカ）高さ 約116m', appear(t, t1), 0, 330, 60, WHITE, LIME, center=True)
        if t > t2: fact(im, '根から てっぺんの葉まで 水を引き上げる', appear(t, t2), 0, 900, 60, WHITE, BLUE, center=True)
        return finish(im, gt, caption=cap('tree2.jpg'), src='写真はイメージ（セコイアの仲間の森）')
    im = dark((10, 26, 18))
    treebar(im, 700, 960, 6.2, 1.0, lim=[(122, '限界 122m'), (130, '130m')])
    alpha_text(im, (700, 1010), '世界一高い木 約116m', Fo(44), WHITE, 1.0, sw=3)
    alpha_text(im, (1450, 400), '水を引き上げられる限界', Fo(60), WHITE, appear(t, t3), sw=4); alpha_text(im, (1450, 520), '122〜130m', Fo(110), ORG, appear(t, t3 + 0.3), sw=5)
    if t > t4: gauge(im, 1150, 660, 650, 1.1, 1.1, appear(t, t4), '', LIME, t4, t, vmax=3); alpha_text(im, (1475, 860), '余裕 たった 1.1倍', Fo(76), RED2, appear(t, t4 + 0.5), sw=4)
    return finish(im, gt, src='Koch ほか（2004, Nature）')
def s_answer(t, Tt, gt, pre):
    t1 = at('answer', '重力が二倍', pre); t2 = at('answer', '水が届く', pre); t3 = at('answer', '百十六', pre)
    if t < t1:
        im = base('tree1.jpg', t, t1 + 1, 0.6, z0=1.1, z1=1.25)
        alpha_text(im, (W / 2, 250), '最初に 限界がくるのは', Fo(90), WHITE, appear(t, 0.1), sw=5)
        alpha_text(im, (W / 2, 500), '世界一高い木', Fo(190), RED2, appear(t, at('answer', '世界一', pre)), sw=8)
        return finish(im, gt, caption=cap('tree1.jpg'))
    im = dark((10, 26, 18)); arrows(im, t, 1, alpha=35)
    treebar(im, 760, 960, 6.2, 1.0, water=80 if t > t2 else None, dead=t > t3, lim=[(116, '116m')])
    alpha_text(im, (1420, 340), '重力2倍：水を上げる', Fo(60), WHITE, appear(t, t1), sw=4); alpha_text(im, (1420, 450), '大変さが ぐんと増える', Fo(60), ORG, appear(t, t1 + 0.4), sw=4)
    if t > t2: alpha_text(im, (1420, 610), '届くのは 約80m', Fo(100), BLUE, appear(t, t2), sw=5)
    if t > t3: alpha_text(im, (1420, 770), '上の約30mは', Fo(76), WHITE, appear(t, t3), sw=4); alpha_text(im, (1420, 880), 'てっぺんから かれる', Fo(76), RED2, appear(t, t3 + 0.4), sw=4)
    return finish(im, gt, src='重力の分と、木の中のまさつの分を合わせた、単純化した目安')
def s_rh(t, Tt, gt, pre):
    im = base('crowd1.jpg', t, Tt, 0.3, blur=3, z0=1.2, z1=1.35)
    alpha_text(im, (W / 2, 380), 'でも 人間にとって', Fo(90), WHITE, appear(t, 0.1), sw=5)
    alpha_text(im, (W / 2, 580), '本当に怖いのは', Fo(150), RED2, appear(t, at('rh', '本当に', pre)), sw=7)
    alpha_text(im, (W / 2, 780), '毎日の ある動き', Fo(90), WHITE, appear(t, at('rh', '毎日', pre)), sw=5)
    return finish(im, gt, caption=cap('crowd1.jpg'))
def s_fall(t, Tt, gt, pre):
    t1 = at('fall', '一メートル', pre); t2 = at('fall', '重力が二倍', pre); t3 = at('fall', 'ぶつかるエネルギー', pre); t4 = at('fall', '重力二倍の地球で', pre); t5 = at('fall', 'いすから', pre)
    im = dark(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), 'それは「転ぶ」こと', Fo(90), RED2, appear(t, 0.05), sw=5)
    if t < t4:
        gy = 900; sc = 520
        for i, (lab, g, col, ts) in enumerate((('今の地球', 9.8, BLUE, t1), ('重力2倍', 19.6, RED2, t2))):
            if t < ts: continue
            x = 560 + i * 800; a = appear(t, ts); d.line((x - 200, gy, x + 200, gy), fill=PALE + (int(255 * a),), width=5)
            d.line((x - 230, gy - sc, x - 230, gy), fill=GREY + (int(255 * a),), width=3); alpha_text(im, (x - 250, gy - sc), '1m', Fo(44), GREY, a, anchor='rm', sw=2)
            tt = (t - ts - 0.5) % 3.0; fall_t = math.sqrt(2 / g); s = min(1.0, 0.5 * g * max(0, tt) ** 2) if tt < 2.2 else 1.0
            y = gy - sc + sc * s - 40; d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=col + (int(255 * a),))
            v = math.sqrt(2 * g); alpha_text(im, (x, gy + 70), f'{lab}：秒速 {v:.1f}m', Fo(58), col, a, sw=3)
        if t > t3: fact(im, 'ぶつかるエネルギー 2倍', appear(t, t3), 0, 230, 64, WHITE, RED2, center=True)
        return finish(im, gt, src='落ちる速さ＝（2×重力×高さ）の平方根')
    alpha_text(im, (W / 2, 300), '重力2倍で 1mから落ちる', Fo(90), WHITE, appear(t, t4), sw=5)
    alpha_text(im, (W / 2, 440), '＝', Fo(110), GREY, appear(t, t4 + 0.6), sw=0)
    alpha_text(im, (W / 2, 590), '今の地球で 2mから落ちる', Fo(100), RED2, appear(t, t4 + 0.9), sw=5)
    if t > t5: fact(im, 'いすから落ちる → 2階の窓から落ちる衝撃に近づく', appear(t, t5), 0, 850, 56, WHITE, ORG, center=True)
    return finish(im, gt, src='単純化した計算（空気の抵抗は考えない）')
def cube(d, cx, cy, s, col, a):
    A = int(255 * a); o = s * 0.35
    d.polygon([(cx - s / 2, cy - s / 2), (cx + s / 2, cy - s / 2), (cx + s / 2, cy + s / 2), (cx - s / 2, cy + s / 2)], fill=col + (A,), outline=WHITE + (A,))
    d.polygon([(cx - s / 2, cy - s / 2), (cx - s / 2 + o, cy - s / 2 - o), (cx + s / 2 + o, cy - s / 2 - o), (cx + s / 2, cy - s / 2)], fill=tuple(min(255, c + 40) for c in col) + (A,), outline=WHITE + (A,))
    d.polygon([(cx + s / 2, cy - s / 2), (cx + s / 2 + o, cy - s / 2 - o), (cx + s / 2 + o, cy + s / 2 - o), (cx + s / 2, cy + s / 2)], fill=tuple(max(0, c - 40) for c in col) + (A,), outline=WHITE + (A,))
def s_law(t, Tt, gt, pre):
    t1 = at('law', '体の大きさ', pre); t2 = at('law', '重さは', pre); t3 = at('law', 'でも', pre); t4 = at('law', 'だから', pre); t5 = at('law', '世界一高い木も', pre); t6 = at('law', '反対に', pre)
    if t < t5:
        im = dark(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 100), '法則：大きいものほど 重力に弱い', Fo(80), WHITE, appear(t, 0.05), sw=4)
        if t > t1: cube(d, 420, 600, 160, BLUE, appear(t, t1)); alpha_text(im, (420, 800), '大きさ 1', Fo(52), PALE, appear(t, t1), sw=2)
        if t > t1 + 0.6: cube(d, 900, 560, 320, ORG, appear(t, t1 + 0.6)); alpha_text(im, (900, 800), '大きさ 2倍', Fo(52), PALE, appear(t, t1 + 0.6), sw=2)
        if t > t2: alpha_text(im, (1500, 400), '重さ 8倍', Fo(110), RED2, appear(t, t2), sw=5)
        if t > t3: alpha_text(im, (1500, 600), '強さ 4倍', Fo(110), BLUE, appear(t, t3), sw=5); alpha_text(im, (1500, 700), '（骨・茎の太さで決まる）', Fo(40), PALE, appear(t, t3), sw=2)
        if t > t4: fact(im, '大きいものほど 重力に弱い', appear(t, t4), 0, 950, 66, WHITE, RED2, center=True)
        return finish(im, gt)
    if t < t6:
        im = base('tree3.jpg', t - t5, t6 - t5 + 1, 0.55, z0=1.0, z1=1.2, cy0=0.7, cy1=0.3)
        fact(im, '世界一高い木も 大きな動物も', appear(t, t5), 0, 420, 70, WHITE, LIME, center=True)
        fact(im, 'もともと 限界ぎりぎり', appear(t, t5 + 1.2), 0, 640, 90, WHITE, RED2, center=True)
        return finish(im, gt, caption=cap('tree3.jpg'))
    im = base('ant1.jpg', t - t6, Tt - t6, 0.75, z0=1.0, z1=1.2)
    alpha_text(im, (W / 2, 160), '小さなアリは', Fo(100), WHITE, appear(t, t6), sw=6)
    alpha_text(im, (W / 2, 900), '重力2倍でも ほとんど困らない', Fo(90), LIME, appear(t, at('law', '重力が二倍でも', pre)), sw=5)
    return finish(im, gt, caption=cap('ant1.jpg'))
def s_outro(t, Tt, gt, pre):
    im = base('tree1.jpg', t, Tt, 0.3, blur=3, z0=1.3, z1=1.4)
    alpha_text(im, (W / 2, 120), '重力2倍で 最初に限界：世界一高い木', Fo(76), WHITE, appear(t, at('outro', '最初に', pre)), sw=4)
    alpha_text(im, (W / 2, 250), 'てっぺんまで 水が届かなくなる', Fo(70), BLUE, appear(t, at('outro', 'てっぺん', pre)), sw=4)
    alpha_text(im, (W / 2, 400), '人間：歩けるけれど 走る・とぶ・転ぶ が危ない', Fo(64), ORG, appear(t, at('outro', '人間は', pre)), sw=4)
    alpha_text(im, (W / 2, 620), '重力2倍の地球で', Fo(80), WHITE, appear(t, at('outro', 'あなたが', pre) - 1.5), sw=5)
    alpha_text(im, (W / 2, 780), 'あなたが いちばん困ることは？', Fo(110), RED2, appear(t, at('outro', 'あなたが', pre)), sw=6)
    alpha_text(im, (W / 2, 950), 'コメントで 教えてね', Fo(60), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, gt, caption=cap('tree1.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('earth1.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('rule', s_rule, 0.3, 0.5), ('q1', s_q1, 0.3, 1.6), ('body', s_body, 0.3, 1.0), ('rain', s_rain, 0.3, 0.8), ('meter', s_meter, 0.3, 0.8),
         ('blood', s_blood, 0.3, 1.0), ('bone', s_bone, 0.3, 1.0), ('tree', s_tree, 0.3, 1.2), ('answer', s_answer, 0.3, 1.0), ('rh', s_rh, 0.3, 0.6),
         ('fall', s_fall, 0.3, 1.0), ('law', s_law, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
