"""絶滅した巨大サイ vs アフリカゾウ：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
R.PH = '/home/claude/prh/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/prh'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（化石からの大きさ・重さは推定の目安）'
RHI = (255, 150, 80); ELE = (120, 200, 255); WHITE = (255, 255, 255); NAM = (190, 140, 255)
META = json.load(open(f'{G}/ph/meta.json'))
NAMES = {'para_art': 'パラケラテリウム（復元画）', 'para_model': 'パラケラテリウム（復元模型）', 'para_skull': 'パラケラテリウムの頭骨', 'para_skel': 'パラケラテリウムの全身骨格（複製）',
         'para_skel2': 'パラケラテリウムの全身骨格（複製）', 'para_map': '化石が見つかった場所', 'ele0': 'アフリカゾウ', 'ele1': 'アフリカゾウ', 'ele3': 'アフリカゾウ', 'ele4': 'アフリカゾウ',
         'ele5': 'アフリカゾウ', 'ele_head': 'アフリカゾウ', 'sav': 'アフリカゾウ', 'sav2': 'アフリカゾウ', 'nam_art': 'パレオロクソドン・ナマディクス（復元画）',
         'nam_tusk': 'ナマディクスのあごと牙の化石', 'nau_art': 'ナウマンゾウ（復元画）', 'nau_skel': 'ナウマンゾウの骨格（北海道博物館）', 'nau_skel2': 'ナウマンゾウの骨格',
         'nau_tusk': 'ナウマンゾウの牙', 'ham_plat': '都営新宿線 浜町駅', 'ham_gate': '都営新宿線 浜町駅', 'gobi': 'ゴビ砂漠（イメージ）'}
ART = {'Kohei Futaka (artwork) Takahiro Segawa, Takahiro Yonezawa, H': 'Kohei Futaka ほか', 'This Photo was taken by Timothy A. Gonsalves.': 'Timothy A. Gonsalves'}
def capn(n):
    m = META[n]; a = m['artist'] or 'Wikimedia Commons'
    a = ART.get(a, a); a = 'Timothy A. Gonsalves' if a.startswith('This Photo') else a; a = 'Kohei Futaka ほか' if a.startswith('Kohei') else a
    return f"{a}（{m['lic'].replace('Public domain', 'パブリックドメイン')}）"
def cap(*ns): return '写真・絵：' + '／'.join(f"{NAMES[n.split('.')[0]]} {capn(n if n.endswith('.jpg') else n + '.jpg')}" for n in ns)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.08); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=GOLD):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD, center=False):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = W / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def human(d, x, yb, hp, a=1.0, col=(200, 210, 225)):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
def split(t, Tt, left, right, dark=0.8, gap=8, lkw=None, rkw=None, **kw):
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1); kw.setdefault('blue', 0.05)
    im.paste(kb(left, W // 2 - gap, H, u, bright=dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(kb(right, W // 2 - gap, H, u, bright=dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), no, Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def winner(im, t, t0, who, y=430, x=None):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = x or W / 2; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'rhi': 'WIN！ 巨大サイ', 'ele': 'WIN！ ゾウの仲間…？'}[who]; ww = 380 if who == 'rhi' else 470
    col = (150, 60, 10) if who == 'rhi' else (80, 40, 140)
    d.rounded_rectangle((x - ww * s, y - 85 * s, x + ww * s, y + 85 * s), 30, fill=col + (int(225 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, y), txt, Mi(int(80 * s)), WHITE, a)
def panel(im, name, u, x, y, w, h, a, col, bright=0.95, **kw):
    if a <= 0.01: return
    p = kb(name, w, h, u, bright=bright, blue=0.0, **kw); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=int(255 * a))
    im.paste(p, (int(x), int(y)), m); ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x - 3, y - 3, x + w + 2, y + h + 2), 20, outline=col + (int(255 * a),), width=5)
# ---- 切り抜き（肩の高さを合わせて置く）----
_CUT = {}
# name: (肩の位置の px 高さ（下から）, 画像の高さ)
SHO = {'para_art': 721, 'ele0': 600, 'nam_art': 708, 'nau_art': 600}
def cut(name, flip=False):
    k = (name, flip)
    if k not in _CUT:
        c = Image.open(f'{G}/ph/cut_{name}.png').convert('RGBA'); _CUT[k] = c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c
    return _CUT[k]
_SC = {}
def put(im, name, x, yb, shoulder_px, a=1.0, flip=False, dark=1.0):
    """足もとを yb に、肩の高さが shoulder_px になるように置く（x は中心）"""
    if a <= 0.01: return
    k = (name, flip, int(shoulder_px), round(dark, 2))
    if k not in _SC:
        c = cut(name, flip); s = shoulder_px / SHO[name]; c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.LANCZOS)
        if dark != 1.0: rgb = ImageEnhance.Brightness(c.convert('RGB')).enhance(dark).convert('RGBA'); rgb.putalpha(c.getchannel('A')); c = rgb
        _SC[k] = c
    c = _SC[k]; m = c.getchannel('A')
    if a < 0.99: m = m.point(lambda v: int(v * a))
    im.paste(c.convert('RGB'), (int(x - c.width / 2), int(yb - c.height)), m)
def ground(im, y, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y, W, H), fill=(10, 12, 18, int(200 * a))); d.line((0, y, W, y), fill=(200, 205, 215, int(200 * a)), width=4)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('para_skel.jpg', 1, 2, 0.8, z0=1.15, z1=1.15); alpha_text(im, (W / 2, 880), '17トン ＝ ゾウ 約3頭分', Mi(110), RHI, 1.0, sw=4); return finish(im, gt)
    im = split(t, Tt, 'para_model.jpg', 'ele0.jpg', 0.95, lkw=dict(z0=1.05, z1=1.18), rkw=dict(z0=1.2, z1=1.05))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 140))
    alpha_text(im, (W / 2, 120), '大きいのは どっち？', Mi(110), PALE, 1.0)
    alpha_text(im, (W * 0.25, 930), '絶滅した巨大サイ', Mi(96), RHI, 1.0); alpha_text(im, (W * 0.75, 930), 'アフリカゾウ', Mi(110), ELE, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), WHITE, 1.0, sw=4)
    tn = at('hook', 'じつは', pre)
    if t > tn: fact(im, 'ゾウより ずっと大きなサイが いた', appear(t, tn), 0, 380, 60, GOLD, RHI, center=True)
    return finish(im, gt, caption=cap('para_model', 'ele0'))
def s_title(t, Tt, gt, pre):
    t1 = at('title', 'およそ三千', pre); t2 = at('title', 'いまの中国', pre); t3 = at('title', '角のない', pre); tk = at('title', '今日は', pre); ta = at('title', '予想', pre)
    if t < tk:
        im = base('para_map.jpg', t, tk, 0.55, blue=0.15, z0=1.0, z1=1.08)
        alpha_text(im, (W / 2, 110), 'パラケラテリウム', Mi(100), RHI, appear(t, 0.1))
        if t > t1: fact(im, '約3400万年前 〜 2300万年前', appear(t, t1), 0, 260, 58, PALE, RHI, center=True)
        if t > t2: fact(im, 'いまの中国・モンゴル・パキスタンなど（赤い点）', appear(t, t2), 0, 880, 50, PALE, GOLD, center=True)
        if t > t3: panel(im, 'para_skull.jpg', (t - t3) / 6, 1380, 360, 460, 380, appear(t, t3), RHI); alpha_text(im, (1610, 790), '角のない サイの仲間', Mi(40), RHI, appear(t, t3 + 0.3)) if t > t3 else None
        return finish(im, gt, caption=cap('para_map', 'para_skull') if t > t3 else cap('para_map'), src='分布：Wikipedia「Paraceratherium」')
    im = base('para_skel.jpg', t, Tt, 0.35, blur=3, z0=1.05, z1=1.15)
    alpha_text(im, (W / 2, 120), '化石からわかる数字で 3つの勝負', Mi(76), GOLD, appear(t, tk))
    items = [('一回戦は', '肩の高さ', RHI), ('二回戦は', '体重', ELE), ('決勝は', '陸の哺乳類 史上いちばん大きいのは？', GOLD)]
    for i, (k, s, col) in enumerate(items):
        S.card(im, 220, 220 + i * 170, 1480, 135, i + 1, s, appear(t, at('title', k, pre), 0.4), col=col)
    if t > ta:
        a = appear(t, ta); alpha_text(im, (W / 2, 790), '巨大サイは アフリカゾウ 何頭分？', Mi(70), PALE, a)
        for i, o in enumerate(('A  約1.5頭', 'B  約3頭', 'C  約10頭')):
            b = appear(t, ta + 0.6 + 0.3 * i); x = 330 + i * 450; box(im, x, 860, 380, 110, b, GOLD); alpha_text(im, (x + 190, 915), o, Mi(58), WHITE, b)
    return finish(im, gt, caption=cap('para_skel'))
def s_r1(t, Tt, gt, pre):
    t1 = at('r1', 'いま生きて', pre); t2 = at('r1', '大人のオス', pre); t3 = at('r1', '対する', pre); t4 = at('r1', '身長百七十', pre); t5 = at('r1', 'しかも', pre); tw = at('r1', '一回戦は', pre)
    im = base('sav.jpg', t, Tt, 0.3, blur=6, z0=1.05, z1=1.15); roundhead(im, t, '第1回戦', '肩の高さ')
    YB = 960; PX = 140   # 1m = 140px
    ground(im, YB); d = ImageDraw.Draw(im, 'RGBA')
    for m in range(0, 6):   # ものさし
        y = YB - m * PX; d.line((110, y, 140, y), fill=(220, 225, 235, 230), width=4); alpha_text(im, (95, y), f'{m}m', Fb(30), GREY, 1.0, anchor='rm', sw=2)
    d.line((140, YB, 140, YB - 5.3 * PX), fill=(220, 225, 235, 200), width=4)
    if t > t4: human(d, 260, YB, 1.7 * PX, appear(t, t4), (230, 235, 245)); alpha_text(im, (260, YB + 40), '170cm', Fb(30), PALE, appear(t, t4), sw=2)
    ae = appear(t, t1, 0.6); put(im, 'ele0', 560, YB, 3.2 * PX, ae)
    if t > t2:
        a = appear(t, t2); y = YB - 3.2 * PX; d.line((150, y, 1900, y), fill=ELE + (int(220 * a),), width=4); alpha_text(im, (560, y + 45), 'アフリカゾウ 約3.2m', Mi(48), ELE, a)
    ar = appear(t, t3, 0.8); put(im, 'para_art', 1310, YB, 4.8 * PX * (0.6 + 0.4 * ar), ar, flip=False)
    if t > t3 + 1.0:
        a = appear(t, t3 + 1.0); y = YB - 4.8 * PX; d.line((150, y, 1900, y), fill=RHI + (int(220 * a),), width=5); alpha_text(im, (520, y - 40), 'パラケラテリウム 約4.8m', Mi(52), RHI, a)
    if t > t4:
        for i, (s, ts, col) in enumerate((('ゾウ ＝ 人の約1.9倍', t4 + 2.5, ELE), ('巨大サイ ＝ 人の約2.8倍', t4 + 4.5, RHI))):
            if t > ts and t < t5 and (i == 1 or t < t4 + 4.5): fact(im, s, appear(t, ts), 170, 380, 46, WHITE, col)
    if t > t5 and t < tw:
        a = appear(t, t5); panel(im, 'para_skull.jpg', (t - t5) / 8, 230, 300, 520, 330, a, RHI)
        alpha_text(im, (490, 670), '頭の長さ 約1.3m', Mi(50), RHI, a)
    winner(im, t, tw, 'rhi', y=420, x=1380)
    return finish(im, gt, caption=cap('ele0', 'para_art'), src='アフリカゾウ（オスの平均）・パラケラテリウム：Wikipedia／Larramendi（2016）。肩の高さは推定')
def s_r2(t, Tt, gt, pre):
    t1 = at('r2', '記録に残る', pre); t2 = at('r2', '対する', pre); t3 = at('r2', '二〇一六年', pre); t4 = at('r2', 'アフリカゾウ、およそ三頭', pre); tw = at('r2', '二回戦も', pre)
    im = base('ele4.jpg' if t < t2 else 'para_skel2.jpg', t, Tt, 0.28, blur=5, z0=1.05, z1=1.2); roundhead(im, t, '第2回戦', '体重')
    d = ImageDraw.Draw(im, 'RGBA'); x0 = 680; L = 900; mx = 20.0
    rows = [('アフリカゾウ（オスの平均）', 6.0, None, ELE, 0.6, '約6トン'), ('記録に残る 最大のゾウ（推定）', 10.4, None, ELE, t1 + 0.5, '10.4トン'),
            ('パラケラテリウム（これまでの説）', 15.0, 20.0, RHI, t2 + 0.8, '15〜20トン'), ('2016年の研究で 最大の個体', 17.1, None, RHI, t3 + 1.0, '約17トン')]
    for i, (lab, v, v2, col, ts, txt) in enumerate(rows):
        u = ease((t - ts) / 0.9)
        if u <= 0: continue
        y = 300 + i * 125; alpha_text(im, (x0 - 20, y), lab, Fb(32), col, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 28, x0 + L * v / mx * u, y + 28), 12, fill=col + (240,))
        if v2: d.rounded_rectangle((x0 + L * v / mx * u, y - 28, x0 + L * v2 / mx * u, y + 28), 12, fill=col + (110,), outline=col + (240,), width=3)
        alpha_text(im, (x0 + L * (v2 or v) / mx * u + 20, y), txt, Mi(48), WHITE, fade(u * 2 - 0.5), anchor='lm')
    if t > t4:   # ゾウ3頭分
        a = appear(t, t4); YB = 1010; put(im, 'para_art', 520, YB, 230, a)
        alpha_text(im, (520, YB - 290), '17トン', Mi(56), RHI, a); alpha_text(im, (930, YB - 120), '＝', Mi(90), WHITE, a)
        for i in range(3):
            b = appear(t, t4 + 0.4 + 0.45 * i); put(im, 'ele0', 1150 + i * 250, YB, 150 * (0.95 if i < 2 else 0.85), b)
        alpha_text(im, (1400, YB - 230), 'アフリカゾウ 約3頭分', Mi(52), ELE, appear(t, t4 + 1.6))
    winner(im, t, tw, 'rhi', y=150, x=1500)
    return finish(im, gt, caption=cap('ele4' if t < t2 else 'para_skel2'), src='アフリカゾウ：Wikipedia「African bush elephant」／パラケラテリウム 17.1トン：Larramendi（2016）。いずれも推定')
def s_rh(t, Tt, gt, pre):
    im = base('nam_art.jpg', t, Tt, 0.12 + 0.25 * appear(t, at('rh', 'でも', pre), 1.5), blur=4, z0=1.15, z1=1.3)
    alpha_text(im, (W / 2, 200), '2勝0敗で 巨大サイ', Mi(90), RHI, appear(t, 0.05))
    tb = at('rh', 'でも', pre)
    if t > tb:
        alpha_text(im, (W / 2, 520), 'でも 決勝で', Mi(80), PALE, appear(t, tb)); alpha_text(im, (W / 2, 680), 'まさかの相手が…', Mi(120), NAM, appear(t, tb + 0.8))
        alpha_text(im, (W / 2, 880), '？', Mi(160), WHITE, appear(t, tb + 1.6))
    return finish(im, gt, caption=cap('nam_art'))
def s_final(t, Tt, gt, pre):
    t1 = at('final', 'じつは', pre); t2 = at('final', 'インドに', pre); t3 = at('final', '肩の高さ', pre); t4 = at('final', '体重', pre); t5 = at('final', '巨大サイの', pre)
    im = base('gobi.jpg', t, Tt, 0.25, blur=5, z0=1.05, z1=1.15); roundhead(im, t, '決勝', '陸の哺乳類 史上いちばん大きいのは？')
    YB = 940; PX = 120; ground(im, YB); d = ImageDraw.Draw(im, 'RGBA')
    for m in range(0, 6):
        y = YB - m * PX; d.line((70, y, 100, y), fill=(220, 225, 235, 230), width=4); alpha_text(im, (60, y), f'{m}m', Fb(28), GREY, 1.0, anchor='rm', sw=2)
    put(im, 'para_art', 520, YB, 4.8 * PX, 1.0, dark=0.85); alpha_text(im, (520, YB + 40), '巨大サイ 4.8m・約17トン', Fb(32), RHI, 1.0, sw=2)
    put(im, 'ele0', 1020, YB, 3.2 * PX, 1.0, dark=0.85); alpha_text(im, (1020, YB + 40), 'アフリカゾウ 3.2m・約6トン', Fb(32), ELE, 1.0, sw=2)
    if t > t2:
        a = appear(t, t2, 0.8); put(im, 'nam_art', 1520, YB, 5.2 * PX * (0.7 + 0.3 * a), a, flip=True)
        alpha_text(im, (1560, 255), 'パレオロクソドン・ナマディクス', Mi(44), NAM, a); alpha_text(im, (1560, 1000), 'インドにいた ゾウの仲間', Fb(32), PALE, a, sw=2)
    if t > t3:
        a = appear(t, t3); y = YB - 5.2 * PX; d.line((150, y, 1900, y), fill=NAM + (int(220 * a),), width=4); y2 = YB - 4.8 * PX; d.line((150, y2, 1900, y2), fill=RHI + (int(160 * a),), width=3)
        fact(im, '肩の高さ 5.2m', a, 1040, 470, 48, WHITE, NAM)
    if t > t4: fact(im, '体重 22トン', appear(t, t4), 1040, 590, 56, WHITE, NAM)
    if t > t5: fact(im, '巨大サイ（17トン）より 重い！', appear(t, t5), 1040, 720, 52, GOLD, NAM)
    return finish(im, gt, caption=cap('para_art', 'ele0', 'nam_art'), src='Larramendi（2016）Acta Palaeontologica Polonica。いずれも推定')
def s_doubt(t, Tt, gt, pre):
    t1 = at('doubt', 'たった一本', pre); t2 = at('doubt', 'しかも', pre); t3 = at('doubt', '研究した人', pre); t4 = at('doubt', 'しっかりした', pre); t5 = at('doubt', '決勝は', pre)
    im = base('nam_tusk.jpg', t, Tt, 0.3, blur=4, z0=1.05, z1=1.25)
    alpha_text(im, (W / 2, 110), 'ただし…', Mi(90), GOLD, appear(t, 0.05))
    items = [(t1, '足の骨（太ももの骨）の かけら 1本からの計算', PALE), (t2, 'その骨は いま 見つかっていない', PALE), (t3, '研究した人も「話半分に」', GOLD)]
    for i, (ts, s, col) in enumerate(items):
        if t > ts and t < t4 + 0.3: fact(im, s, appear(t, ts), 0, 300 + i * 150, 54, col, NAM, center=True)
    if t > t4:
        a = appear(t, t4); d = ImageDraw.Draw(im, 'RGBA'); x0 = 560; L = 1100; mx = 24.0
        rows = [('巨大サイ（最大の個体）', 17.1, RHI, '約17トン'), ('ナマディクス（骨のかけらから）', 22, NAM, '22トン？'), ('ナマディクス（しっかりした骨）', 13, NAM, '13トン・4.35m')]
        for i, (lab, v, col, txt) in enumerate(rows):
            u = ease((t - t4 - 0.4 * i) / 0.8)
            if u <= 0: continue
            y = 300 + i * 130; alpha_text(im, (x0 - 20, y), lab, Fb(32), col, fade(u * 3), anchor='rm', sw=2)
            d.rounded_rectangle((x0, y - 28, x0 + L * v / mx * u, y + 28), 12, fill=col + ((110,) if i == 1 else (240,)), outline=col + (255,), width=3)
            alpha_text(im, (x0 + L * v / mx * u + 20, y), txt, Mi(46), WHITE, fade(u * 2 - 0.5), anchor='lm')
    winner(im, t, t5, 'ele', y=820)
    if t > t5 + 2.5: alpha_text(im, (W / 2, 960), 'かもしれない（いまの答え）', Mi(56), PALE, appear(t, t5 + 2.5))
    return finish(im, gt, caption=cap('nam_tusk'), src='Larramendi（2016）・Wikipedia「Palaeoloxodon namadicus」。数字は推定')
def s_japan(t, Tt, gt, pre):
    t1 = at('japan', 'ナウマンゾウです', pre); t2 = at('japan', '一九七六年', pre); t3 = at('japan', '都営新宿線', pre); t4 = at('japan', '地下', pre); t5 = at('japan', 'ナウマンゾウ、三頭', pre)
    t6 = at('japan', 'およそ十二万', pre); t7 = at('japan', 'あなたの町', pre)
    if t < t2:
        im = base('nau_skel.jpg', t, t2, 0.5, z0=1.0, z1=1.12)
        alpha_text(im, (W / 2, 120), 'パレオロクソドンの仲間は 日本にも', Mi(76), PALE, appear(t, 0.1))
        if t > t1: put(im, 'nau_art', 1460, 1000, 380, appear(t, t1), flip=True); fact(im, 'ナウマンゾウ', appear(t, t1), 1160, 300, 64, WHITE, NAM)
        return finish(im, gt, caption=cap('nau_skel', 'nau_art'))
    im = base('ham_plat.jpg', t, Tt, 0.3, blur=3, z0=1.05, z1=1.15)
    alpha_text(im, (W / 2, 110), '1976年 東京・日本橋浜町', Mi(84), GOLD, appear(t, t2))
    if t > t3: fact(im, '都営新宿線の 工事の最中に', appear(t, t3), 0, 230, 52, WHITE, ELE, center=True)
    # 地下の断面図
    a = appear(t, t4); d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        GY = 380; PXM = 26; x0, x1 = 260, 1660
        d.rectangle((x0, GY, x1, GY + 24 * PXM), fill=(60, 45, 30, int(200 * a)))
        for k in range(1, 6): d.line((x0, GY + k * 4.6 * PXM, x1, GY + k * 4.6 * PXM), fill=(110, 85, 60, int(160 * a)), width=2)
        d.line((x0, GY, x1, GY), fill=(120, 220, 120, int(255 * a)), width=6); alpha_text(im, (x0 + 10, GY - 30), '地面', Fb(32), PALE, a, anchor='lm', sw=2)
        dep = 22 * ease((t - t4) / 2.0); ax = 960
        d.line((ax, GY, ax, GY + dep * PXM), fill=(255, 255, 255, int(255 * a)), width=6)
        d.polygon([(ax - 18, GY + dep * PXM - 20), (ax + 18, GY + dep * PXM - 20), (ax, GY + dep * PXM + 6)], fill=(255, 255, 255, int(255 * a)))
        alpha_text(im, (ax + 30, GY + dep * PXM * 0.5), f'地下 約{int(round(dep))}m', Mi(54), WHITE, a, anchor='lm')
        human(d, x0 + 120, GY, 1.7 * PXM, a, (230, 235, 245))
        if t > t5:
            b = appear(t, t5)
            for i in range(3):
                bb = appear(t, t5 + 0.3 * i); bx = ax - 260 + i * 260; by = GY + 22 * PXM - 10
                d.ellipse((bx - 70, by - 26, bx + 70, by + 26), fill=(235, 225, 200, int(230 * bb)))
            alpha_text(im, (ax + 300, GY + 22 * PXM - 10), 'ナウマンゾウ 3頭分の化石', Mi(46), GOLD, b, anchor='lm')
        if t > t6: fact(im, '約12万〜15万年前の 地層', appear(t, t6), 1100, GY + 15 * PXM, 46, WHITE, GOLD)
    if t > t7:
        b = appear(t, t7); ImageDraw.Draw(im, 'RGBA').rectangle((0, 0, W, H), fill=(0, 0, 0, int(210 * b)))
        alpha_text(im, (W / 2, 470), 'あなたの町の 足の下にも', Mi(90), PALE, b); alpha_text(im, (W / 2, 640), '巨大な動物の仲間が ねむっているかも', Mi(76), GOLD, appear(t, t7 + 1.2))
    return finish(im, gt, caption=cap('ham_plat'), src='見つかった場所・深さ・地層：tabi-mag「東京にもナウマンゾウがいた!」ほか。断面図は目安')
def s_why(t, Tt, gt, pre):
    t1 = at('why', '体が二倍', pre); t2 = at('why', '重さは', pre); t3 = at('why', 'でも', pre); t4 = at('why', 'だから', pre); t5 = at('why', '水に体', pre)
    im = base('sav2.jpg', t, Tt, 0.25, blur=5, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), 'なぜ どちらも 20トンくらいで 止まる？', Mi(74), PALE, appear(t, 0.05))
    def cube(cx, by, s, col, a):
        if a <= 0: return
        o = s * 0.35; c = col + (int(230 * a),); c2 = tuple(int(v * 0.7) for v in col) + (int(230 * a),); c3 = tuple(int(v * 0.5) for v in col) + (int(230 * a),)
        x0 = cx - s / 2; d.rectangle((x0, by - s, x0 + s, by), fill=c, outline=(255, 255, 255, int(200 * a)), width=3)
        d.polygon([(x0, by - s), (x0 + o, by - s - o), (x0 + s + o, by - s - o), (x0 + s, by - s)], fill=c2)
        d.polygon([(x0 + s, by - s), (x0 + s + o, by - s - o), (x0 + s + o, by - o), (x0 + s, by)], fill=c3)
    if t > t1:
        a = appear(t, t1); cube(400, 760, 120, ELE, a); alpha_text(im, (400, 820), '1倍', Mi(50), WHITE, a)
        b = appear(t, t1 + 1.2); cube(800, 760, 240, RHI, b); alpha_text(im, (800, 820), '大きさ 2倍', Mi(50), WHITE, b)
    if t > t2: fact(im, '重さ → 2×2×2 ＝ 8倍', appear(t, t2), 1080, 380, 56, WHITE, RHI)
    if t > t3: fact(im, '足の骨の 切り口の広さ → 2×2 ＝ 4倍', appear(t, t3), 1080, 520, 46, WHITE, ELE)
    if t > t4 and t < t5: fact(im, '陸の哺乳類は 約20トンが限界？（という説）', appear(t, t4), 0, 950, 56, GOLD, GOLD, center=True)
    if t > t5: fact(im, '水に支えられる 海のクジラだけが 100トン超え', appear(t, t5), 0, 950, 54, ICE, ICE, center=True)
    return finish(im, gt, caption=cap('sav2'), src='約20トンの限界の説：Wikipedia「Paraceratherium」とその出典。大きさと重さの関係は単純化した目安')
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 'para_model.jpg', 'nam_art.jpg', 0.45, blur=2, rkw=dict(z0=1.2, z1=1.05))
    alpha_text(im, (W / 2, 150), '肩の高さも 体重も 巨大サイの勝ち', Mi(78), RHI, appear(t, at('outro', '肩の高さ', pre)))
    alpha_text(im, (W / 2, 300), 'でも 史上最大は ゾウの仲間かも', Mi(76), NAM, appear(t, at('outro', 'でも', pre)))
    alpha_text(im, (W / 2, 600), 'あなたは どっちが', Mi(90), PALE, appear(t, at('outro', 'あなたは', pre)))
    alpha_text(im, (W / 2, 750), '史上最大だと思う？', Mi(120), GOLD, appear(t, at('outro', 'どっち', pre)))
    alpha_text(im, (W / 2, 910), 'コメントで教えて！', Mi(70), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, caption=cap('para_model', 'nam_art'))
def s_end(t, Tt, gt, pre):
    im = base('para_skel2.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.7), ('r1', s_r1, 0.4, 1.2), ('r2', s_r2, 0.4, 1.2), ('rh', s_rh, 0.3, 0.6),
         ('final', s_final, 0.4, 0.8), ('doubt', s_doubt, 0.3, 1.2), ('japan', s_japan, 0.4, 1.0), ('why', s_why, 0.4, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
