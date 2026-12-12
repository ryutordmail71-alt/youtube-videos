"""ワシ vs タカ：本編の場面（python3 wscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/grp/ph'
R.GOLD = (226, 232, 242)   # 黄・金は使わない（見出しは白銀）
from prnd import Fo, Fb, Mi, BE, PALE, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
GOLD = R.GOLD
import ddraw as S

sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
import pcont as C
G = '/home/claude/grp'; D = json.load(open(f'{G}/dur.json')); D['sting'] = ST.DUR; W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（握力は資料による目安・ゴリラは仮定の計算）'
WAS = (255, 160, 95); TAK = (125, 195, 255); ACC = (255, 75, 65)
CAP = json.load(open(f'{G}/cap.json'))
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, fogk=0.0, caption=None, src=None):
    if fogk: fog(im, gt, fogk, col=(90, 110, 140))
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, H - 46), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 80), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def cap(*names): return '／'.join(CAP[n] if i == 0 else CAP[n].replace('写真：', '') for i, n in enumerate(names))
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.12); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def half(name, u, w, h, dark=0.8, **kw):
    kw.setdefault('blue', 0.1); return kb(name, w, h, u, bright=dark, **kw)
def box(im, x, y, w, h, a, col=GOLD):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def human(d, x, yb, hp, a=1.0, col=(200, 210, 225), arms=False):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
    if arms: ya = yb - hp + 2.6 * hr; d.rounded_rectangle((x - hp / 2, ya, x + hp / 2, ya + lw), 4, fill=c)   # 両手を広げた幅＝身長くらい
def split(t, Tt, left, right, dark=0.75, gap=8, lkw=None, rkw=None, **kw):
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1)
    im.paste(half(left, u, W // 2 - gap, H, dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(half(right, u, W // 2 - gap, H, dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), f'第{no}回戦', Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def labels(im, a):
    alpha_text(im, (W * 0.25, 290), 'オオワシ（ワシ）', Mi(64), WAS, a); alpha_text(im, (W * 0.75, 290), 'オオタカ（タカ）', Mi(64), TAK, a)
def winner(im, t, t0, who):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = {'taka': W * 0.75, 'washi': W * 0.25}[who]; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'taka': 'WIN！ オオタカ', 'washi': 'WIN！ オオワシ'}[who]
    d.rounded_rectangle((x - 330 * s, 430 - 85 * s, x + 330 * s, 430 + 85 * s), 30, fill=(140, 20, 20, int(220 * a)), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, 430), txt, Mi(int(84 * s)), (255, 255, 255), a)
def circ(im, name, cx, cy, r, a=1.0, col=PALE, cxp=0.5, cyp=0.5, z=1.0):
    if a <= 0.01: return
    p = kb(name, 2 * r, 2 * r, 0, z0=z, z1=z, cx0=cxp, cx1=cxp, cy0=cyp, cy1=cyp, bright=0.95, blue=0.0)
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=int(255 * a))
    im.paste(p, (int(cx - r), int(cy - r)), m); d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), outline=col + (int(255 * a),), width=6)

# ---------- 握力の部品 ----------
HUM = (125, 195, 255); GOR = (255, 160, 95); REC = (235, 240, 250); OK_ = (90, 220, 140)
def apple(im, cx, cy, r, crack=0.0, a=1.0):
    """リンゴの絵（自作）。crack=0→1 でつぶれて割れる"""
    if a <= 0.01: return
    S2 = int(r * 5); L = Image.new('RGBA', (S2, S2), (0, 0, 0, 0)); d = ImageDraw.Draw(L); o = r * 2.5
    k = ease(crack); sx = 1 + 0.12 * k; sy = 1 - 0.22 * k
    d.ellipse((o - r * sx, o - r * 0.92 * sy, o + r * sx, o + r * 0.95 * sy), fill=(200, 30, 40, 255))
    d.ellipse((o - r * 0.7 * sx, o - r * 0.6 * sy, o - r * 0.3 * sx, o - r * 0.15 * sy), fill=(250, 120, 120, 150))
    top = o - r * 0.85 * sy
    d.line((o, top, o + r * 0.12, top - r * 0.45), fill=(90, 60, 30, 255), width=max(3, int(r * 0.1)))
    d.ellipse((o + r * 0.12, top - r * 0.5, o + r * 0.62, top - r * 0.2), fill=(70, 160, 70, 255))
    if k > 0.01:
        rng = np.random.default_rng(5); xs = np.linspace(-0.85, 0.85, 9); w = r * 0.16 * k
        up = [(o + x * r * sx + rng.uniform(-0.05, 0.05) * r, o + (rng.uniform(-0.25, 0.25)) * r * sy) for x in xs]
        poly = [(x, y - w * (1 - abs(xx) * 0.8)) for (x, y), xx in zip(up, xs)] + [(x, y + w * (1 - abs(xx) * 0.8)) for (x, y), xx in list(zip(up, xs))[::-1]]
        d.polygon(poly, fill=(255, 240, 195, 255))
        for q in range(10):
            ang = q / 10 * 2 * math.pi; rr = r * (1.05 + 0.5 * k)
            x = o + math.cos(ang) * rr * sx; y = o + math.sin(ang) * rr * 0.7
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 235, 190, int(230 * (1 - 0.5 * k))))
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (int(cx - o), int(cy - o)), L)
def gauge(im, cx, cy, r, val, a=1.0, maxv=200, col=PALE, ref=None):
    """握力計の目盛り（自作の絵）。70〜80kg の帯＝リンゴがつぶれる目安"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A0, A1 = 210, -30
    def ang(v): return math.radians(A0 + (A1 - A0) * v / maxv)
    d.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), fill=(14, 18, 28, int(235 * a)), outline=(200, 205, 215, int(255 * a)), width=6)
    pts = [(cx + math.cos(ang(v)) * r * 0.86, cy - math.sin(ang(v)) * r * 0.86) for v in np.linspace(70, 80, 8)]
    pts2 = [(cx + math.cos(ang(v)) * r * 0.66, cy - math.sin(ang(v)) * r * 0.66) for v in np.linspace(80, 70, 8)]
    d.polygon(pts + pts2, fill=(220, 60, 60, int(220 * a)))
    for v in range(0, maxv + 1, 10):
        th = ang(v); L0 = 0.9 if v % 50 else 0.8
        d.line((cx + math.cos(th) * r * L0, cy - math.sin(th) * r * L0, cx + math.cos(th) * r, cy - math.sin(th) * r), fill=(220, 225, 235, int(255 * a)), width=4 if v % 50 else 7)
        if v % 50 == 0: alpha_text(im, (cx + math.cos(th) * r * 0.62, cy - math.sin(th) * r * 0.62), str(v), BE(int(r * 0.2)), PALE, a, sw=0, blur=4)
    if ref:
        rv, rl = ref; th = ang(rv); d.line((cx + math.cos(th) * r * 0.7, cy - math.sin(th) * r * 0.7, cx + math.cos(th) * r * 1.12, cy - math.sin(th) * r * 1.12), fill=(170, 175, 190, int(255 * a)), width=6)
        alpha_text(im, (cx + math.cos(th) * r * 1.22, cy - math.sin(th) * r * 1.22), rl, Fb(int(r * 0.12)), PALE, a, sw=2, blur=4)
    th = ang(min(val, maxv)); d.line((cx, cy, cx + math.cos(th) * r * 0.9, cy - math.sin(th) * r * 0.9), fill=col + (int(255 * a),), width=10)
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=col + (int(255 * a),))
    alpha_text(im, (cx, cy + r * 0.5), f'{val:.0f}kg', Fo(int(r * 0.26)), col, a, sw=2)
    alpha_text(im, (cx, cy - r - 52), 'リンゴがつぶれる目安 70〜80kg', Fb(int(r * 0.11)), (255, 150, 150), a, sw=2)
def stamp(im, x, y, ok, a, s=1.0):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); k = 1 + 0.25 * (1 - a); w, h = 230 * s * k, 95 * s * k
    col = (150, 25, 25) if ok else (60, 64, 75)
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 30, fill=col + (int(225 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, y), '成功！' if ok else '失敗…', Mi(int(100 * s * k)), (255, 255, 255), a)
def dark(col=(16, 24, 40)): return Image.fromarray(np.asarray(R.darkbg(W, H, col))).copy()
def chead(im, t, no, name, col):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), f'第{no}の挑戦', Mi(66), PALE, a); alpha_text(im, (W / 2, 160), name, Mi(84), col, appear(t, 0.25))
def rfact(im, s_, a, col):
    fact(im, s_, a, W - 300 - (Mi(34).getbbox(s_)[2] + 70), 952, 34, PALE, col)
def gripper(im, cx, cy, s, close, a=1.0):
    """ハンドグリップ（自作の絵）。close=0→1 で握りが閉じる"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); c = (200, 205, 215, int(255 * a)); h = (60, 64, 76, int(255 * a))
    ang = math.radians(28 * (1 - close) + 3)
    top = (cx, cy - s * 0.55)
    for sg in (-1, 1):
        x1 = cx + sg * math.sin(ang) * s; y1 = cy - s * 0.55 + math.cos(ang) * s
        d.line((top[0] + sg * 18, top[1] + 30, x1, y1), fill=h, width=int(s * 0.16))
        d.line((top[0] + sg * 18, top[1] + 30, x1, y1), fill=c, width=6)
    for k in range(4): d.ellipse((cx - 40, top[1] - 40 + k * 16, cx + 40, top[1] + 8 + k * 16), outline=c, width=7)
def challenge(im, t, pre, key, v, t_up, t_res, ok, col, ref=None, gx=1380, gy=600, t_cr=None, show_apple=True):
    u = ease((t - t_up) / 1.6); val = v * u
    gauge(im, gx, gy, 300, val, appear(t, 0.2), col=col, ref=ref)
    cr = ease((t - (t_cr if t_cr is not None else t_up + 1.4)) / 0.6) if ok else 0.0
    if show_apple: apple(im, 520, 640, 150, cr, appear(t, 0.3))
    if not ok and t > t_up + 1.6: alpha_text(im, (520, 860), 'びくともしない', Mi(50), PALE, appear(t, t_up + 1.6))
    stamp(im, 520, 370, ok, appear(t, t_res, 0.35), 0.9)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    im = split(t, Tt, 'a13.jpg', 'g4.jpg', 0.95, blue=0.0, lkw=dict(cx0=0.5, cx1=0.5, cy0=0.5, cy1=0.5), rkw=dict(cx0=0.5, cx1=0.5, cy0=0.45, cy1=0.45))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 130))
    alpha_text(im, (W / 2, 120), 'リンゴを 片手で 握りつぶせるのは？', Mi(92), PALE, 1.0)
    alpha_text(im, (W * 0.25, 900), '人間', Mi(130), HUM, 1.0); alpha_text(im, (W * 0.75, 900), 'ゴリラ', Mi(130), GOR, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), PALE, 1.0, sw=4)
    tj = at('hook', '人間の', pre)
    if t > tj:
        a = appear(t, tj); d.rectangle((0, 960, W, 1040), fill=(0, 0, 0, int(150 * a)))
        alpha_text(im, (W * 0.25, 1000), '握力の世界記録', Mi(48), HUM, a); alpha_text(im, (W * 0.75, 1000), 'ゴリラ（オス）', Mi(48), GOR, appear(t, at('hook', 'ゴリラ', pre)))
    return finish(im, gt, caption=cap('a13.jpg', 'g4.jpg'))
def s_sting(t, Tt, gt, pre): return ST.sting(min(t, ST.DUR - 1e-3), None, W, H)
def s_title(t, Tt, gt, pre):
    im = base('g10.jpg', t, Tt, 0.42, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 120), '挑戦するのは 3人', Mi(84), PALE, appear(t, 0.1))
    for i, (k, s, c) in enumerate((('ふつうの', 'ふつうの大人', HUM), ('人間の世界', '人間の世界記録', REC), ('そして', 'ゴリラ', GOR))):
        tk = at('title', k, pre); a = appear(t, tk, 0.4); x = 120 + i * 580
        box(im, x, 230, 520, 140, a, c); alpha_text(im, (x + 260, 300), s, Mi(54), c, a)
    to = at('title', 'お題', pre)
    if t > to:
        apple(im, 460, 640, 120, 0, appear(t, to)); alpha_text(im, (640, 600), 'お題：リンゴ1個', Mi(80), PALE, appear(t, to), anchor='lm')
        alpha_text(im, (640, 710), '片手で つぶせたら 成功', Mi(60), (255, 150, 150), appear(t, at('title', '片手で', pre)), anchor='lm')
    tq = at('title', 'あなたは', pre)
    if t > tq: alpha_text(im, (W / 2, 900), 'だれが成功する？ あなたの予想は？', Mi(76), ICE, appear(t, tq))
    return finish(im, gt, 0.04, caption=cap('g10.jpg'))
def s_prof(t, Tt, gt, pre):
    im = base('a6.jpg', t, Tt, 0.3, z0=1.05, z1=1.15, blur=4); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), 'ふつうの大人の 握力（平均）', Mi(76), PALE, appear(t, 0.05))
    x0 = 520; ppk = 22
    for i, (nm, v, k, c, lab) in enumerate((('男性（30〜34歳）', 46.29, '男性で', HUM, '約46kg'), ('女性（40〜44歳）', 28.26, '女性は', (255, 170, 200), '約28kg'))):
        u = ease((t - at('prof', k, pre)) / 1.0)
        if u <= 0: continue
        y = 330 + i * 170; alpha_text(im, (x0 - 24, y), nm, Mi(48), c, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 50, x0 + v * ppk * u, y + 50), 16, fill=c + (235,))
        alpha_text(im, (x0 + v * ppk + 30, y), lab, Mi(64), c, fade(u * 2 - 0.5), anchor='lm')
    tp = at('prof', '握力は、ほか', pre)
    if t > tp:
        a = appear(t, tp); box(im, 260, 640, 1400, 300, a, PALE)
        alpha_text(im, (960, 720), '握力は ゆっくり育つ', Mi(64), PALE, a)
        alpha_text(im, (960, 850), 'ピークは 30〜40代', Mi(90), ICE, appear(t, at('prof', 'ピーク', pre) - 0.6))
    return finish(im, gt, caption=cap('a6.jpg'), src='出典：スポーツ庁「体力・運動能力調査」令和6年度（健康長寿ネットの表より）。いちばん高い年代の平均')
def dyno(im, cx, cy, s, a=1.0, squeeze=0.0):
    """握力計（自作の絵・イメージ）"""
    d = ImageDraw.Draw(im, 'RGBA'); c = (190, 196, 210, int(255 * a)); k = squeeze * s * 0.06
    d.rounded_rectangle((cx - s * 0.32, cy - s * 0.9, cx + s * 0.32, cy - s * 0.2), 30, fill=(40, 46, 60, int(255 * a)), outline=c, width=6)
    r = s * 0.24; d.ellipse((cx - r, cy - s * 0.55 - r, cx + r, cy - s * 0.55 + r), fill=(235, 238, 245, int(255 * a)))
    th = math.radians(210 - 240 * squeeze * 0.4); d.line((cx, cy - s * 0.55, cx + math.cos(th) * r * 0.85, cy - s * 0.55 - math.sin(th) * r * 0.85), fill=(220, 50, 50, int(255 * a)), width=6)
    d.rounded_rectangle((cx - s * 0.08, cy - s * 0.2, cx + s * 0.08, cy + s * 0.75), 14, fill=(150, 156, 170, int(255 * a)))
    d.rounded_rectangle((cx + s * 0.18 - k, cy - s * 0.1, cx + s * 0.3 - k, cy + s * 0.7), 14, fill=(120, 126, 140, int(255 * a)), outline=c, width=4)
def s_how(t, Tt, gt, pre):
    im = dark((20, 26, 40)); u = 0.5 + 0.5 * math.sin(gt * 2.2)
    dyno(im, 420, 620, 540, appear(t, 0.1), squeeze=u if t > at('how', '握ります', pre) else 0)
    d = ImageDraw.Draw(im, 'RGBA'); d.text((W - 24, 24), 'イメージ', font=Fb(28), fill=(230, 230, 235), anchor='ra')
    alpha_text(im, (W / 2, 90), '握力の 測り方', Mi(80), PALE, appear(t, 0.05))
    rows = [('人さし指', '人さし指の第2関節を ほぼ直角に'), ('右と左', '右・左 2回ずつ測る'), ('それぞれ', '左右それぞれ よいほうの記録を 平均')]
    for i, (k, s) in enumerate(rows): S.card(im, 780, 260 + i * 190, 1080, 140, i + 1, s, appear(t, at('how', k, pre)), col=HUM)
    tc = at('how', '今回は', pre)
    if t > tc: alpha_text(im, (1330, 880), 'この握力で 勝負！', Mi(80), ICE, appear(t, tc))
    return finish(im, gt, src='出典：健康長寿ネット「握力の平均値」（スポーツ庁の新体力テストの方法）')
def s_r1(t, Tt, gt, pre):
    im = base('a11.jpg', t, Tt, 0.32, z0=1.05, z1=1.15, blur=6); chead(im, t, '一', 'ふつうの大人', HUM)
    tn = at('r1', 'リンゴを', pre); t7 = at('r1', '七十', pre); tm = at('r1', '平均の', pre)
    if t > tn: im = Image.blend(im, base('a13.jpg', t, Tt, 0.3, z0=1.1, z1=1.2, blur=5), appear(t, tn, 0.6)); chead(im, 1, '一', 'ふつうの大人', HUM)
    if t > tn: rfact(im, 'リンゴを片手でつぶす：約70〜80kg（目安）', appear(t, tn), ACC)
    if t > t7:
        k = appear(t, t7); pul = 1 + 0.04 * math.sin(gt * 4)
        alpha_text(im, (520, 360), '必要 70〜80kg', Mi(int(90 * pul)), ACC, k * (1 - appear(t, at('r1', '失敗', pre) - 0.5, 0.3)))
    challenge(im, t, pre, 'r1', 46, tm, at('r1', '失敗', pre) - 0.2, False, HUM)
    tf = at('r1', '失敗', pre) + 0.6
    if t > tf: alpha_text(im, (1380, 230 + 0), '', Mi(10), PALE, 0); alpha_text(im, (520, 940), 'あと24〜34kg 足りない', Mi(54), ACC, appear(t, tf))
    return finish(im, gt, caption=cap('a13.jpg' if t > tn + 0.3 else 'a11.jpg'), src='出典：リンゴの目安は macaroni（2017）・Smartlog（2024）。平均は スポーツ庁 令和6年度')
def s_r2(t, Tt, gt, pre):
    im = dark((22, 22, 34)); chead(im, t, '二', '人間の世界記録', REC)
    tg = at('r2', '世界で', pre)
    tx0 = at('r2', '二倍以上', pre); grip_on = tg < t < tx0 - 0.3
    challenge(im, t, pre, 'r2', 192, at('r2', '百九十二', pre) - 0.4, at('r2', '楽々', pre), True, REC, ref=(166, '166kg') if t > tg else None, t_cr=tx0, show_apple=not grip_on)
    if grip_on:
        k = appear(t, tg); gripper(im, 520, 640, 300, ease((t - tg - 1.5) / 1.5), k)
        alpha_text(im, (520, 300), 'ハンドグリップ 166kg', Mi(64), REC, k); alpha_text(im, (520, 940), '世界で 数人しか 閉じられない', Mi(48), PALE, appear(t, tg + 0.8))
    tx = at('r2', '二倍以上', pre)
    if t > tx: alpha_text(im, (520, 880), 'リンゴの 2倍以上！', Mi(60), ACC, appear(t, tx))
    return finish(im, gt, src='出典：世界記録 約192kg（2019年時点とされる値・目安）Smartlog（2024）、ハンドグリップ @DIME（2017）')
def s_g1(t, Tt, gt, pre):
    tn = at('g1', 'ところが', pre)
    if t < tn:
        im = base('g10.jpg', t, tn, 0.75, z0=1.0, z1=1.12, cx0=0.45, cx1=0.4); chead(im, t, '三', 'ゴリラ', GOR)
        fact(im, 'オスの体重 約140〜200kg', appear(t, at('g1', 'オスの', pre)), 70, 380, 56, PALE, GOR)
        tw = at('g1', 'ネット', pre)
        if t > tw: fact(im, 'ネットの握力の数字：？？？kg', appear(t, tw), 70, 560, 56, PALE, GREY); alpha_text(im, (1500, 760), '？', Mi(300), GOR, appear(t, tw + 0.3))
        return finish(im, gt, caption=cap('g10.jpg'), src='出典：biologyinsights（2026）ほか。体重は野生と飼育で差がある')
    im = base('e4.jpg', t - tn, Tt - tn, 0.55, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
    a = appear(t, at('g1', 'じつは', pre)); d.rectangle((0, 330, W, 640), fill=(0, 0, 0, int(170 * a)))
    alpha_text(im, (W / 2, 420), 'ゴリラの握力を きちんと測った記録', Mi(70), PALE, a); alpha_text(im, (W / 2, 550), 'な し', Mi(120), ACC, appear(t, at('g1', 'ありません', pre)), sw=4)
    tr = at('g1', 'ゴリラに、握力計', pre)
    if t > tr: fact(im, 'ゴリラに 握力計を握ってもらうのは むずかしい', appear(t, tr), 70, 900, 50, PALE, GOR)
    return finish(im, gt, caption=cap('e4.jpg'), src='出典：biologyinsights（2026）「管理された実験で測った数字はない」')
def s_g2(t, Tt, gt, pre):
    t2 = at('g2', 'でも、一九', pre)
    im = base('c0.jpg' if t < t2 else 'c5.jpg', t, Tt, 0.5, z0=1.0, z1=1.12, cx0=0.35, cx1=0.35)
    alpha_text(im, (90, 110), '手がかりは なかまの チンパンジー', Mi(66), PALE, appear(t, 0.1), anchor='lm')
    tr = at('g2', '百年', pre)
    S.card(im, 90, 230, 1100, 150, 1, 'ロープを 約570kg で引いた？', appear(t, tr), sub='1920年代の実験の記録', col=GOR)
    th = at('g2', '人間は、両手', pre)
    if t < t2 and t > th: fact(im, '人間は 両手でも 約230kgまで', appear(t, th), 160, 480, 48, PALE, HUM)
    tf = at('g2', '五倍以上', pre)
    if t < t2 and t > tf: alpha_text(im, (640, 680), '「人間の5倍以上 強い」？', Mi(80), ACC, appear(t, tf))
    if t > t2:
        S.card(im, 90, 420, 1100, 150, 2, '大人の男性と 同じくらい', appear(t, t2), sub='1943年の実験（ロープを引く力）', col=HUM)
        t3 = at('g2', '二〇一七', pre); S.card(im, 90, 610, 1100, 150, 3, '同じ重さの筋肉で 約1.35倍', appear(t, t3), sub='2017年の研究（PNAS）', col=OK_)
        if t > at('g2', '一・三五', pre): alpha_text(im, (1500, 900), '×1.35', BE(200), OK_, appear(t, at('g2', '一・三五', pre)), sw=3)
    return finish(im, gt, caption=cap('c0.jpg' if t < t2 else 'c5.jpg'), src='出典：ZME Science（2023）、O\'Neill ほか（2017）PNAS。570kg＝1,260ポンド、230kg＝500ポンド')
def s_g3(t, Tt, gt, pre):
    tg = at('g3', 'ふつうの大人の', pre)
    im = base('g4.jpg', t, Tt, 0.35, z0=1.05, z1=1.15, blur=3)
    alpha_text(im, (W / 2, 90), 'ゴリラの握力を 計算（仮定）', Mi(76), GOR, appear(t, 0.05))
    tb = at('g3', '体重', pre); d = ImageDraw.Draw(im, 'RGBA')
    if tb < t < tg:   # 体重の比べ（シルエットは丸と四角の簡単な形）
        a = appear(t, tb); alpha_text(im, (420, 220), 'ゴリラ 170kg', Mi(54), GOR, a); alpha_text(im, (1500, 220), '人間 70kg', Mi(54), HUM, appear(t, at('g3', '七十キロの', pre)))
    rows = [('筋肉の力は', '体の大きさで直す（筋肉の太さ）', '×1.8', GOR), ('さらに', '筋肉の強さ（チンパンジーの研究）', '×1.35', OK_)]
    if t < tg:
        for i, (k, s, m, c) in enumerate(rows):
            a = appear(t, at('g3', k, pre)); box(im, 160, 330 + i * 230, 1600, 180, a, c)
            alpha_text(im, (220, 420 + i * 230), s, Mi(52), PALE, a, anchor='lm'); alpha_text(im, (1700, 420 + i * 230), m, BE(140), c, a, anchor='rm')
        return finish(im, gt, caption=cap('g4.jpg'), src='仮定：体重170kg・70kg、力は筋肉の断面積（体重の2/3乗）に比例。1.35倍は O\'Neill ほか（2017）')
    a = appear(t, tg); alpha_text(im, (W / 2, 220), '46kg × 1.8 × 1.35 ＝ 約110kg', Mi(80), PALE, a)
    challenge(im, t, pre, 'g3', 110, tg + 0.3, at('g3', 'ゴリラも', pre), True, GOR, gy=640)
    return finish(im, gt, caption=cap('g4.jpg'), src='仮定の計算（単純化）。本物のゴリラの握力は測られていない')
def s_res(t, Tt, gt, pre):
    im = dark((18, 22, 36)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), '結果', Mi(90), PALE, appear(t, 0.05))
    x0 = 560; ppk = 6.2; xa = x0 + 70 * ppk; xb = x0 + 80 * ppk
    d.rectangle((xa, 200, xb, 900), fill=(220, 60, 60, 90)); alpha_text(im, ((xa + xb) / 2, 935), 'リンゴ 70〜80kg', Fb(32), (255, 150, 150), appear(t, 0.2), sw=2)
    rows = [('ふつうの大人', 46, 'ふつうの大人', HUM, False, '46kg'), ('ゴリラ（計算）', 110, 'ゴリラ、計算', GOR, True, '約110kg'), ('世界記録', 192, '世界記録、百', REC, True, '約192kg')]
    for i, (nm, v, k, c, ok, lab) in enumerate(rows):
        u = ease((t - at('res', k, pre)) / 1.0)
        if u <= 0: continue
        y = 300 + i * 220; alpha_text(im, (x0 - 24, y), nm, Mi(54), c, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 55, x0 + v * ppk * u, y + 55), 16, fill=c + (235,))
        d.text((x0 + v * ppk * u - 20, y), lab, font=Mi(50), fill=(20, 20, 30, int(255 * fade(u * 2 - 0.5))), anchor='rm')
        alpha_text(im, (x0 + v * ppk + 40, y), '○' if ok else '×', Mi(80), OK_ if ok else GREY, fade(u * 2 - 1), anchor='lm')
    tn = at('res', 'なんと', pre)
    if t > tn:
        k = appear(t, tn); d.rectangle((0, 980, W, 1050), fill=(0, 0, 0, int(160 * k)))
        alpha_text(im, (W / 2, 1012), 'いちばん強かったのは 人間の世界記録！', Mi(56), ACC, k)
    return finish(im, gt)
def s_verdict(t, Tt, gt, pre):
    tk = at('verdict', 'そして', pre)
    im = base('e3.jpg' if t < tk else 'a13.jpg', t, Tt, 0.45, z0=1.0, z1=1.12)
    alpha_text(im, (110, 110), 'ただし', Mi(70), PALE, appear(t, 0.05), anchor='lm')
    if t < tk:
        S.card(im, 110, 220, 1300, 130, 1, 'ゴリラの110kgは 単純にした計算', appear(t, at('verdict', 'ゴリラの', pre)), col=GOR)
        S.card(im, 110, 390, 1300, 130, 2, '本物は測っていない → もっと強いかも', appear(t, at('verdict', '本物の', pre)), col=GOR)
        S.card(im, 110, 560, 1300, 130, 3, 'うわさの大きな数字は 測った数字ではない', appear(t, at('verdict', 'わかって', pre)), col=ICE)
        return finish(im, gt, caption=cap('e3.jpg'))
    d = ImageDraw.Draw(im, 'RGBA'); k = appear(t, tk); d.rectangle((0, 640, W, 960), fill=(0, 0, 0, int(190 * k)))
    alpha_text(im, (W / 2, 720), 'きたえた人間の手は', Mi(70), PALE, k); alpha_text(im, (W / 2, 850), 'ゴリラに 負けないくらい 強くなれる', Mi(80), ICE, appear(t, at('verdict', 'ゴリラに', pre)))
    return finish(im, gt, caption=cap('a13.jpg'))
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 'a13.jpg', 'g2.jpg', 0.45, blur=2)
    alpha_text(im, (W / 2, 160), '握力は 体の元気さの目安にも', Mi(64), HUM, appear(t, 0.05))
    alpha_text(im, (W / 2, 400), 'あなたの握力は', Mi(96), PALE, appear(t, at('outro', 'あなたの', pre)))
    alpha_text(im, (W / 2, 540), '何kg？', Mi(130), PALE, appear(t, at('outro', '何キロ', pre)))
    alpha_text(im, (W / 2, 710), 'コメントで教えて！', Mi(70), ICE, appear(t, at('outro', 'コメント', pre)))
    th = at('outro', 'ゴリラと', pre)
    if t > th: fact(im, '▶ 人間100人 vs ゴリラ の回も', appear(t, th), W / 2 - 400, 880, 54)
    return finish(im, gt, 0.03, caption=cap('a13.jpg', 'g2.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('g10.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
UMA_POST = {'r2': 1.0, 'g1': 1.1, 'res': 1.0}
ORDER = [('hook', s_hook, 0.15, 0.4), ('sting', s_sting, 0.0, 0.0), ('title', s_title, 0.3, 0.6), ('prof', s_prof, 0.4, 0.8), ('how', s_how, 0.4, 0.8), ('r1', s_r1, 0.4, 1.0), ('r2', s_r2, 0.4, 1.0),
         ('g1', s_g1, 0.4, 0.8), ('g2', s_g2, 0.4, 0.8), ('g3', s_g3, 0.4, 1.0), ('res', s_res, 0.3, 0.8), ('verdict', s_verdict, 0.4, 0.6), ('outro', s_outro, 0.3, 1.0)]

ORDER = [(k, fn, pre, post + UMA_POST.get(k, 0)) for k, fn, pre, post in ORDER]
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
