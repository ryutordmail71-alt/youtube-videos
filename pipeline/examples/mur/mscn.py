"""月の都市伝説：本編の場面（python3 mscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/moon/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import ddraw as S
import pcont as C
G = '/home/claude/moon'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE1 = '※言い伝え・うわさをもとにした紹介です（数字はNASAなどの公開情報・目安）'
NOTE2 = '実在の場所の立ち入り禁止区域には入らないでください'
WHITE = (255, 255, 255); TEAL = (110, 220, 200); RED2 = (255, 80, 70); BLUE = (120, 180, 255); SUN = (255, 236, 200); SILVER = (205, 212, 225)
CAPS = {'far': 'NASA/GSFC/Arizona State Univ.（LRO）', 'near': 'NASA/GSFC/Arizona State Univ.（LRO）', 'dscovr': 'NASA/NOAA（DSCOVR EPIC, 2015）',
        'seis': 'NASA（S69-59547, 1969）', 'spa': 'NASA（Artemis II, art002e009283）', 'vavilov': 'NASA（Artemis II, art002e009282）',
        'border': 'NASA（Artemis II, art002e012216）', 'earthset': 'NASA（Artemis II, art002e021283）', 'crescent': 'NASA（Artemis II, art002e009287）',
        'limb': 'NASA（Artemis II, art002e012702）', 'clem_near': 'NASA/JPL（Clementine）', 'clem_far': 'NASA/JPL（Clementine）'}
def cap(n): return '写真：' + CAPS[n]
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 66), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 38), NOTE1, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE2, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.12); kw.setdefault('sat', 0.8); return kb(name + '.jpg', W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def dark(col=(10, 14, 26)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=SILVER, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=SILVER, center=False, cx=None):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
# ---- 星空と月の円盤 ----
_ST = {}
def stars(w=W, h=H, seed=4):
    if (w, h) not in _ST:
        im = R.darkbg(w, h, (8, 12, 26)).copy().convert('RGB'); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
        for _ in range(int(w * h / 4000)):
            x, y = rng.random() * w, rng.random() * h; r = rng.random() ** 3 * 2.0 + 0.4; v = int(110 + rng.random() * 130)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, min(255, v + 25)))
        _ST[(w, h)] = im
    return _ST[(w, h)].copy()
_DC = {}
def disc(name, size):
    k = (name, int(size))
    if k not in _DC:
        im = Image.open(f'{G}/ph/{name}.jpg').convert('RGB'); a = np.asarray(im).mean(2); ys, xs = np.where(a > 18)
        c = im.crop((xs.min(), ys.min(), xs.max(), ys.max())).resize((int(size), int(size)), Image.LANCZOS)
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).ellipse((1, 1, c.width - 2, c.height - 2), fill=255); c = c.convert('RGBA'); c.putalpha(m)
        _DC[k] = c
    return _DC[k]
def put_disc(im, name, cx, cy, size, a=1.0):
    if a <= 0.01: return
    c = disc(name, size)
    if a < 0.99: c = c.copy(); c.putalpha(c.getchannel('A').point(lambda v: int(v * a)))
    R.glow(im, cx, cy, size * 0.55, (90, 130, 220), 50 * a); im.paste(c, (int(cx - size / 2), int(cy - size / 2)), c)
def earth(im, cx, cy, r, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); R.glow(im, cx, cy, r * 1.4, (80, 150, 255), 90 * a)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 110, 210, int(255 * a)))
    for (ox, oy, rr) in ((-0.3, -0.2, 0.35), (0.25, 0.25, 0.3), (0.1, -0.45, 0.2)):
        d.ellipse((cx + ox * r - rr * r, cy + oy * r - rr * r * 0.7, cx + ox * r + rr * r, cy + oy * r + rr * r * 0.7), fill=(70, 150, 90, int(220 * a)))
    alpha_text(im, (cx, cy + r + 40), '地球', Fb(38), WHITE, a, sw=2)
def mini_moon(im, cx, cy, r, sun_dir, a=1.0, face=None):
    """sun_dir：太陽の方向（ラジアン）。face：地球に向けている向き（表側の中心）"""
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 42, 50, int(255 * a)))
    L = Image.new('L', im.size, 0); ld = ImageDraw.Draw(L); deg = math.degrees(sun_dir)
    ld.pieslice((cx - r, cy - r, cx + r, cy + r), -deg - 90, -deg + 90, fill=int(255 * a))
    im.paste((225, 228, 235), (0, 0), L)
    if face is not None:   # 裏側の中心に赤い印
        fx, fy = cx - r * 0.78 * math.cos(face), cy + r * 0.78 * math.sin(face); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse((fx - r * 0.2, fy - r * 0.2, fx + r * 0.2, fy + r * 0.2), fill=RED2 + (int(255 * a),))
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('spa', 10, 10, 0.6); alpha_text(im, (W / 2, H / 2), '直径2500km の穴', Mi(140), RED2, 1.0, sw=5); return finish(im, cap('spa'))
    t1 = at('hook', 'そして', pre); t2 = at('hook', 'ネットでは', pre); t3 = at('hook', '人類は', pre); t4 = at('hook', 'なのに', pre)
    t5 = at('hook', '月の裏側には', pre); t6 = at('hook', 'うわさと', pre)
    if t < t3:
        im = stars(); u = t / t3; put_disc(im, 'far', 1300, 560, 760 + 60 * u)
        im = fog(im, gt, 0.12, (60, 80, 130))
        alpha_text(im, (560, 260), '月の裏側は', Mi(96), WHITE, appear(t, 0.3), sw=5)
        alpha_text(im, (560, 420), 'いつも 真っ暗？', Mi(110), RED2, appear(t, 0.6), sw=6)
        if t > t1: alpha_text(im, (560, 640), '宇宙人の基地が ある？', Mi(84), BLUE, appear(t, t1), sw=5)
        if t > t2: fact(im, 'ネットで語られる うわさ', appear(t, t2), 0, 840, 50, WHITE, GREY, center=True, cx=560)
        return finish(im, cap('far'))
    if t < t5:
        im = stars(); u = (t - t3) / (t5 - t3); put_disc(im, 'near', 960, 560 - 30 * u, 640 + 50 * u, appear(t, t3, 0.4))
        alpha_text(im, (W / 2, 150), '人類は 何万年も 表側だけを 見上げてきた', Mi(66), WHITE, appear(t, t3 + 0.2), sw=4)
        if t > t4:
            fact(im, '裏側を 初めて見たのは：67年前（1959年）', appear(t, t4), 0, 960, 60, WHITE, RED2, center=True)
        return finish(im, cap('near'))
    im = base('limb', t - t5, Tt - t5, 0.7, z0=1.0, z1=1.2, cx0=0.6, cx1=0.55)
    alpha_text(im, (W / 2, 260), '月の裏側には 何がある？', Mi(100), WHITE, appear(t, t5), sw=6)
    if t > t6: fact(im, 'うわさ ＋ 探査機が撮った 本物の写真', appear(t, t6), 0, 820, 56, WHITE, TEAL, center=True)
    return finish(im, cap('limb'))
def s_where(t, Tt, gt, pre):
    t1 = at('where', '月は、地球', pre); t2 = at('where', 'そして、自分', pre); t3 = at('where', 'だから', pre); t4 = at('where', '少し', pre); t5 = at('where', '残りの', pre)
    im = stars(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 90), '月の裏側って どこ？', Mi(76), WHITE, appear(t, 0.05), sw=4)
    if t < t4:
        ex, ey, orb = 700, 570, 330; a = appear(t, 0.2)
        d.ellipse((ex - orb, ey - orb, ex + orb, ey + orb), outline=GREY + (int(140 * a),), width=3)
        earth(im, ex, ey, 70, a)
        ang = max(0, t - t1) * 0.32 + 0.4; mx, my = ex + orb * math.cos(ang), ey - orb * math.sin(ang)
        # 月の表は地球を向く：裏の印は地球と反対側
        mini_moon(im, mx, my, 52, sun_dir=math.pi, a=a, face=ang + math.pi)
        d = ImageDraw.Draw(im, 'RGBA'); d.line((ex, ey, mx, my), fill=TEAL + (int(110 * a),), width=2)
        alpha_text(im, (mx, my - 92), '赤い印＝裏側', Fb(32), RED2, appear(t, 1.0), sw=2)
        if t > t1: fact(im, '地球のまわりを 約27日で1周', appear(t, t1), 1140, 330, 52, WHITE, TEAL)
        if t > t2: fact(im, '自分も 約27日で1回まわる', appear(t, t2), 1140, 500, 52, WHITE, TEAL)
        if t > t3: alpha_text(im, (1440, 700), 'いつも 同じ顔を 地球に向ける', Mi(56), BLUE, appear(t, t3), sw=3)
        return finish(im, src='月の公転・自転：約27.3日（目安）')
    # 59% と 41%
    u = appear(t, t4); bx, by, bw, bh = 260, 520, 1400, 120
    d.rounded_rectangle((bx, by, bx + bw * u, by + bh), 18, fill=(60, 70, 100, 255))
    d.rounded_rectangle((bx, by, bx + bw * 0.59 * u, by + bh), 18, fill=TEAL + (255,))
    alpha_text(im, (bx + bw * 0.295, by + bh / 2), '見える 59%', Mi(60), (10, 20, 25), u, sw=0)
    if t > t5:
        b = appear(t, t5); d.rounded_rectangle((bx + bw * 0.59, by, bx + bw, by + bh), 18, fill=RED2 + (int(255 * b),))
        alpha_text(im, (bx + bw * 0.795, by + bh / 2), '見えない 41%', Mi(60), WHITE, b, sw=0)
        alpha_text(im, (W / 2, 820), 'あなたの部屋の窓からも どこからも 決して見えない', Mi(56), WHITE, appear(t, t5 + 0.8), sw=3)
    alpha_text(im, (W / 2, 330), '少し ゆれるので 地球から見えるのは…', Mi(60), PALE, appear(t, t4), sw=3)
    return finish(im, src='見える割合：59%（月のゆれ＝秤動をふくむ）')
def s_leg1(t, Tt, gt, pre):
    t1 = at('leg1', '英語では', pre); t2 = at('leg1', 'でも、ここ', pre); t3 = at('leg1', 'じつは', pre); t4 = at('leg1', '新月の夜', pre)
    t5 = at('leg1', '二〇一五年', pre); t6 = at('leg1', '写っていた', pre)
    if t < t3:
        im = base('far', t, t3, 0.32, blur=2, z0=1.3, z1=1.5); im = fog(im, gt, 0.18, (60, 80, 130))
        alpha_text(im, (W / 2, 180), 'うわさ①', Mi(70), GREY, appear(t, 0.05), sw=3)
        alpha_text(im, (W / 2, 330), '月の裏側は いつも真っ暗', Mi(110), RED2, appear(t, 0.3), sw=6)
        if t > t1: fact(im, 'Dark Side of the Moon ＝ 暗い側？', appear(t, t1), 0, 590, 60, WHITE, GREY, center=True)
        if t > t2: fact(im, 'ここでの「ダーク」＝ 見えない という意味', appear(t, t2), 0, 790, 56, WHITE, TEAL, center=True)
        return finish(im, cap('far'))
    if t < t5:
        im = stars(); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t3)
        sx, sy = 120, 560; R.glow(im, sx, sy, 260, (255, 220, 150), 160 * a); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse((sx - 120, sy - 120, sx + 120, sy + 120), fill=SUN + (int(255 * a),)); alpha_text(im, (sx + 10, sy + 170), '太陽', Fb(40), WHITE, a, sw=2)
        for k in range(5):
            y = 380 + k * 90; d.line((300, y, 820, y), fill=(255, 230, 180, int(90 * a)), width=3)
        earth(im, 1600, 560, 90, a)
        mx, my = 1000, 560; mini_moon(im, mx, my, 110, sun_dir=math.pi, a=a)
        alpha_text(im, (W / 2, 110), '裏側にも 表と同じくらい 日が当たる', Mi(64), WHITE, a, sw=3)
        if t > t4:
            b = appear(t, t4); d = ImageDraw.Draw(im, 'RGBA')
            alpha_text(im, (mx - 60, my - 190), '裏側＝真昼', Mi(64), SUN, b, sw=4); alpha_text(im, (mx + 190, my + 200), '表側＝夜（新月）', Mi(52), BLUE, b, sw=3)
            d.line((mx + 140, my, 1480, my), fill=BLUE + (int(160 * b),), width=4)
            fact(im, '新月の夜、月の裏側は まるごと真昼', appear(t, t4 + 1.5), 0, 900, 62, WHITE, RED2, center=True)
        return finish(im, src='図はイメージ（大きさ・距離は実際とちがう）')
    im = base('dscovr', t - t5, Tt - t5, 0.95, z0=1.05, z1=1.3, cx0=0.5, cy0=0.5, cx1=0.42, cy1=0.6, blue=0.0, sat=1.0)
    fact(im, '2015年 NASAのカメラ（地球から約150万km）', appear(t, t5), 0, 110, 52, WHITE, TEAL, center=True)
    if t > t6:
        b = appear(t, t6); d = ImageDraw.Draw(im, 'RGBA'); u = ease((t - t5) / max(1, Tt - t5)) * 0.5 + (t - t5) / max(1, Tt - t5) * 0.5
        alpha_text(im, (W / 2, 960), '太陽に照らされた 明るい裏側', Mi(70), WHITE, b, sw=4)
    return finish(im, cap('dscovr'), src='地球の前を横切る月（2015年7月16日）')
def s_leg2(t, Tt, gt, pre):
    t1 = at('leg2', '地球から見えない', pre); t2 = at('leg2', '千九百五十九年', pre); t3 = at('leg2', '千九百六十八年', pre); t4 = at('leg2', 'そして、NASA', pre)
    t5 = at('leg2', '写っていたのは', pre); t6 = at('leg2', '表とは', pre); t7 = at('leg2', '表には', pre); t8 = at('leg2', 'なぜ', pre)
    if t < t2:
        im = base('earthset', t, t2, 0.4, blur=1, z0=1.1, z1=1.3, cx0=0.5, cy0=0.6); im = fog(im, gt, 0.2, (60, 80, 130))
        alpha_text(im, (W / 2, 180), 'うわさ②', Mi(70), GREY, appear(t, 0.05), sw=3)
        alpha_text(im, (W / 2, 330), '裏側には 宇宙人の基地がある', Mi(104), RED2, appear(t, 0.3), sw=6)
        if t > t1: fact(im, '地球から見えない ＝ かくれるのに ぴったり？', appear(t, t1), 0, 600, 56, WHITE, GREY, center=True)
        return finish(im, cap('earthset'))
    if t < t4:
        im = stars(); d = ImageDraw.Draw(im, 'RGBA')
        put_disc(im, 'far', 1480, 560, 560, appear(t, t2, 0.6) * 0.85)
        fact(im, '1959年　ソ連の探査機「ルナ3号」が 初めて撮影', appear(t, t2), 120, 330, 52, WHITE, TEAL)
        alpha_text(im, (180, 450), '（見えない側の 約3分の1）', Fb(40), GREY, appear(t, t2 + 1.0), anchor='lm', sw=2)
        if t > t3:
            fact(im, '1968年　アポロ8号で 人が初めて 自分の目で見た', appear(t, t3), 120, 650, 52, WHITE, BLUE)
        return finish(im, src='Wikipedia「Far side of the Moon」')
    if t < t7:
        im = stars(); u = (t - t4) / max(1, t7 - t4); put_disc(im, 'far', 1260, 560, 900 + 120 * u, appear(t, t4, 0.5))
        alpha_text(im, (420, 220), 'NASAの探査機 LRO', Mi(64), WHITE, appear(t, t4), sw=4); alpha_text(im, (420, 320), 'の写真をつないだ 裏側の全体', Mi(54), WHITE, appear(t, t4 + 0.3), sw=3)
        if t > t5: alpha_text(im, (420, 560), '基地では なく', Mi(80), TEAL, appear(t, t5), sw=4); alpha_text(im, (420, 680), 'クレーターだらけ', Mi(84), WHITE, appear(t, t5 + 0.8), sw=4)
        if t > t6: fact(im, '表とは まるで別の顔', appear(t, t6), 0, 880, 56, WHITE, RED2, center=True, cx=420)
        return finish(im, cap('far'))
    im = stars(); a = appear(t, t7); g = 560 + 60 * fade((t - t7) / max(1, Tt - t7))
    put_disc(im, 'clem_near', 560, 480, g, a); put_disc(im, 'clem_far', 1360, 480, g, appear(t, t7 + 0.8))
    alpha_text(im, (560, 140), '表側', Mi(64), WHITE, a, sw=3); alpha_text(im, (1360, 140), '裏側', Mi(64), WHITE, appear(t, t7 + 0.8), sw=3)
    fact(im, '黒い「海」 31%', a, 0, 810, 60, WHITE, BLUE, center=True, cx=560); fact(im, '黒い「海」 1%', appear(t, t7 + 1.6), 0, 810, 60, WHITE, RED2, center=True, cx=1360)
    if t > t8 + 1.8:
        c = appear(t, t8 + 1.8); dd = ImageDraw.Draw(im, 'RGBA')
        dd.rounded_rectangle((W / 2 - 430, 300, W / 2 + 430, 640), 26, fill=(6, 10, 20, int(225 * c)), outline=TEAL + (int(255 * c),), width=4)
        alpha_text(im, (W / 2, 380), 'ヒント', Mi(50), TEAL, c, sw=0); alpha_text(im, (W / 2, 480), '裏側のほうが', Mi(56), WHITE, c, sw=0)
        alpha_text(im, (W / 2, 570), '地面（地殻）が 厚い', Mi(62), WHITE, appear(t, t8 + 2.6), sw=0)
    if t > t8: alpha_text(im, (W / 2, 935), 'なぜ違う？ まだ すべては わかっていない', Mi(46), PALE, appear(t, t8), sw=3)
    return finish(im, cap('clem_near'), src='海の割合：Wikipedia「Far side of the Moon」')
def s_leg3(t, Tt, gt, pre):
    t1 = at('leg3', 'きっかけ', pre); t2 = at('leg3', 'アポロ十二号', pre); t3 = at('leg3', '月に置いて', pre); t4 = at('leg3', 'すると', pre)
    t5 = at('leg3', '月が、鐘', pre); t6 = at('leg3', 'ここから', pre); t7 = at('leg3', 'いまは', pre); t8 = at('leg3', 'そして月の中心', pre)
    if t < t2:
        im = base('crescent', t, t2, 0.5, blur=1, z0=1.0, z1=1.2, cx0=0.6); im = fog(im, gt, 0.2, (60, 80, 130))
        alpha_text(im, (W / 2, 180), 'うわさ③', Mi(70), GREY, appear(t, 0.05), sw=3)
        alpha_text(im, (W / 2, 330), '月の中は からっぽ', Mi(110), RED2, appear(t, 0.3), sw=6)
        if t > t1: fact(im, 'きっかけは 1969年の ある実験', appear(t, t1), 0, 640, 60, WHITE, GREY, center=True)
        return finish(im, cap('crescent'))
    if t < t3:
        im = stars(); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t2)
        put_disc(im, 'near', 960, 1500, 1500, a)
        u = fade((t - t2 - 1.2) / max(1, t3 - t2 - 1.5)); ox, oy = 600 + 520 * u, 200 + 560 * u * u
        d.polygon([(ox - 40, oy - 30), (ox + 40, oy - 30), (ox + 55, oy + 25), (ox - 55, oy + 25)], fill=(200, 200, 210, int(255 * a)))
        for k in range(1, 5): d.line((ox - 30 * k, oy - 20 * k * u, ox - 30 * k - 20, oy - 20 * k * u - 14), fill=(255, 255, 255, int(70 * a)), width=3)
        if u >= 1: R.glow(im, ox, oy + 20, 120, (255, 240, 220), 140)
        fact(im, 'アポロ12号：使い終わった着陸船の一部を わざと月に落とした', a, 0, 120, 48, WHITE, TEAL, center=True)
        return finish(im, cap('near'), src='落ちていく絵はイメージ')
    if t < t7:
        im = base('seis', t - t3, t7 - t3, 0.9, z0=1.0, z1=1.25, cx0=0.35, cx1=0.6, blue=0.0, sat=0.3)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 210), fill=(0, 0, 0, 170))
        alpha_text(im, (W / 2, 105), '本物の 地震計の記録（1969年11月20日）', Mi(60), WHITE, appear(t, t3), sw=3)
        if t > t4:
            b = appear(t, t4); cx, cy, r = 1600, 640, 190; mins = min(60, max(0, (t - t4) / 4.0 * 60))
            d.ellipse((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), fill=(0, 0, 0, int(200 * b)))
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * mins / 60, fill=RED2 + (int(255 * b),), width=26)
            alpha_text(im, (cx, cy - 20), f'{int(mins)}分', BE(120) if False else Mi(96), WHITE, b, sw=3); alpha_text(im, (cx, cy + 80), '揺れが続いた', Fb(34), PALE, b, sw=2)
            d.rectangle((0, 860, 1300, 1000), fill=(0, 0, 0, int(170 * b)))
            alpha_text(im, (650, 930), '揺れは 約1時間 続いた', Mi(76), RED2, b, sw=4)
        if t > t5:
            c = appear(t, t5) * (1 - appear(t, t6, 0.3)); alpha_text(im, (650, 330), '月が 鐘のように 鳴った？', Mi(70), WHITE, c, sw=4)
        if t > t6: alpha_text(im, (650, 330), '→ 月の中は 空洞だ といううわさに', Mi(60), BLUE, appear(t, t6), sw=4)
        return finish(im, cap('seis'), src='NASA「Apollo 12: The Pinpoint Mission」')
    im = stars(); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t7)
    cx, cy, r = 1350, 560, 360
    put_disc(im, 'near', cx, cy, 2 * r, a)
    if t > t8:
        b = appear(t, t8); d = ImageDraw.Draw(im, 'RGBA')
        d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, 0, fill=(130, 90, 70, int(255 * b)))
        d.pieslice((cx - r * 0.93, cy - r * 0.93, cx + r * 0.93, cy + r * 0.93), -90, 0, fill=(170, 110, 70, int(255 * b)))
        d.pieslice((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), -90, 0, fill=(240, 190, 120, int(255 * b)))
        alpha_text(im, (cx + 260, cy - 330), '中心に 金属の核', Mi(54), SUN, b, sw=3); d.line((cx + 40, cy - 30, cx + 170, cy - 290), fill=SUN + (int(255 * b),), width=4)
    fact(im, 'いまの考え：月の岩は かわいている', a, 120, 330, 50, WHITE, TEAL); fact(im, '→ 揺れが 弱まりにくい', appear(t, t7 + 2.0), 120, 490, 50, WHITE, TEAL)
    if t > t8: fact(im, '中は からっぽ ではない', appear(t, t8 + 1.0), 120, 760, 56, WHITE, RED2)
    return finish(im, cap('near'), src='断面の図はイメージ（中心の核は研究で考えられているもの）')
def s_rh(t, Tt, gt, pre):
    im = base('spa', t, Tt, 0.3 + 0.3 * appear(t, 1.0, 2.0), z0=1.0, z1=1.15, blue=0.05); im = fog(im, gt, 0.15, (60, 80, 130))
    alpha_text(im, (W / 2, 380), '本当にすごいのは うわさではなく', Mi(72), PALE, appear(t, 0.05), sw=4)
    alpha_text(im, (W / 2, 600), '本物の 巨大な穴', Mi(150), RED2, appear(t, at('rh', '本物', 0.3)), sw=6)
    return finish(im, cap('spa'))
# ---- 日本地図 ----
_JP = None
def jp_polys():
    global _JP
    if _JP is None:
        d = json.load(open('/home/claude/dl/japan.geojson')); _JP = []
        for f in d['features']:
            g = f['geometry']; P = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            for p in P:
                ring = np.array(p[0])
                if len(ring) < 8: continue
                x = (ring[:, 0] - 137.0) * 111.0 * math.cos(math.radians(36)); y = (36.0 - ring[:, 1]) * 111.0
                _JP.append(np.stack([x, y], 1)[::4])
    return _JP
def KM(lo, la): return (lo - 137.0) * 111.0 * math.cos(math.radians(36)), (36.0 - la) * 111.0
_JM = {}
def japan(im, cx, cy, ppk, a):
    k = (cx, cy, round(ppk, 4))
    if k not in _JM:
        L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for p in jp_polys():
            q = p * ppk + [cx, cy]
            if len(q) >= 3: d.polygon([tuple(v) for v in q], fill=(90, 160, 110, 235), outline=(180, 230, 190, 255))
        _JM[k] = L
    L = _JM[k]
    if a < 0.99: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (0, 0), L)
def s_crater(t, Tt, gt, pre):
    t1 = at('crater', '月の裏側の南', pre); t2 = at('crater', '直径は', pre); t3 = at('crater', '北海道', pre); t4 = at('crater', '月の直径の', pre)
    t5 = at('crater', '深さは', pre); t6 = at('crater', 'エベレスト', pre); t7 = at('crater', '四十億', pre)
    if t < t2:
        im = stars(); put_disc(im, 'far', 1200, 540, 900); d = ImageDraw.Draw(im, 'RGBA')
        a = appear(t, 0.8); cx, cy, rr = 1200, 540 + 900 * 0.30, 900 * 0.29
        d.ellipse((cx - rr, cy - rr * 0.62, cx + rr, cy + rr * 0.62), outline=RED2 + (int(255 * a),), width=10)
        alpha_text(im, (380, 330), '南極エイトケン盆地', Mi(76), RED2, appear(t, 0.1), sw=4)
        if t > t1: fact(im, '太陽系でも 最大級のくぼみ', appear(t, t1), 0, 560, 52, WHITE, RED2, center=True, cx=400)
        return finish(im, cap('far'))
    if t < t4:
        im = base('spa', t - t2, t4 - t2, 0.35, blur=3, z0=1.1, z1=1.2); d = ImageDraw.Draw(im, 'RGBA')
        ppk = 0.30; cx, cy = 980, 560
        japan(im, cx, cy, ppk, appear(t, t2, 0.6))
        wx, wy = KM(141.67, 45.42); nx, ny = KM(127.68, 26.21)
        p1 = (cx + wx * ppk, cy + wy * ppk); p2 = (cx + nx * ppk, cy + ny * ppk); mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        a = appear(t, t2 + 0.3); r = 1250 * ppk
        d.ellipse((mx - r, my - r, mx + r, my + r), outline=RED2 + (int(255 * a),), width=8)
        alpha_text(im, (mx, my - r - 50), '直径 2500km 以上', Mi(64), RED2, a, sw=4)
        if t > t3:
            b = appear(t, t3); d.line((p1, p2), fill=WHITE + (int(255 * b),), width=5)
            for p, s in ((p1, '稚内'), (p2, '那覇')):
                d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=WHITE + (int(255 * b),)); alpha_text(im, (p[0] + 70, p[1]), s, Fb(40), WHITE, b, sw=3)
            alpha_text(im, (360, 840), '稚内→那覇 約2470km が', Mi(50), WHITE, b, sw=3); alpha_text(im, (360, 925), 'すっぽり入る', Mi(64), RED2, appear(t, t3 + 1.2), sw=3)
        return finish(im, cap('spa'), src='大きさ：NASA「What is the South Pole-Aitken Basin?」。地図はイメージ（月の丸みは考えない）')
    if t < t5:
        im = stars(); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t4); cx, cy, R0 = 960, 560, 330
        put_disc(im, 'far', cx, cy, 2 * R0, a); d = ImageDraw.Draw(im, 'RGBA')
        w = 2 * R0 * 2500 / 3474; d.line((cx - R0, cy + R0 + 50, cx + R0, cy + R0 + 50), fill=PALE + (int(255 * a),), width=6)
        d.line((cx - w / 2, cy + R0 + 80, cx + w / 2, cy + R0 + 80), fill=RED2 + (int(255 * a),), width=12)
        alpha_text(im, (cx - R0 - 40, cy + R0 + 50), '月 3474km', Fb(40), PALE, a, anchor='rm', sw=2); alpha_text(im, (cx + w / 2 + 40, cy + R0 + 85), '穴 2500km', Fb(40), RED2, a, anchor='lm', sw=2)
        alpha_text(im, (W / 2, 110), '月の直径の 約7割', Mi(90), WHITE, a, sw=4)
        return finish(im, cap('far'))
    im = dark((10, 12, 22)); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, t5)
    y0 = 360; sc = 52   # 1km = 52px
    pts = [(0, y0), (400, y0), (520, y0 + 10 * sc), (1400, y0 + 10 * sc), (1520, y0), (W, y0)]
    d.polygon(pts + [(W, H), (0, H)], fill=(80, 84, 96, int(255 * a)))
    d.line((470, y0, 470, y0 + 10 * sc), fill=RED2 + (int(255 * a),), width=6); alpha_text(im, (440, y0 + 5 * sc), '約10km', Mi(64), RED2, a, anchor='rm', sw=3)
    alpha_text(im, (W / 2, 120), '深さは 平均で 約10km', Mi(84), WHITE, a, sw=4)
    if t > t6:
        b = appear(t, t6); ex = 960; eh = 8.849 * sc; by = y0 + 10 * sc
        d.polygon([(ex - 260, by), (ex - 40, by - eh), (ex + 10, by - eh + 30), (ex + 280, by)], fill=(235, 240, 250, int(240 * b)))
        alpha_text(im, (ex + 300, by - eh + 40), 'エベレスト 8849m', Fb(44), WHITE, b, anchor='lm', sw=2)
        alpha_text(im, (ex + 300, by - eh + 110), '頂上まで 沈む', Mi(56), BLUE, appear(t, t6 + 1.2), anchor='lm', sw=3)
    if t > t7: fact(im, '40億年以上前 巨大な天体が ぶつかって できた（考えられている）', appear(t, t7), 0, 1000 - 40, 44, WHITE, GREY, center=True)
    return finish(im, src='断面の図は目安（実際の形はでこぼこ）')
def s_now(t, Tt, gt, pre):
    t1 = at('now', '二〇一九年', pre); t2 = at('now', '降りた', pre); t3 = at('now', '二〇二四年', pre); t4 = at('now', 'そして二〇二六年', pre)
    t5 = at('now', 'さらに', pre)
    if t < t4:
        im = stars(); put_disc(im, 'far', 1300, 560, 860); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (440, 150), 'いま 月の裏側は？', Mi(84), WHITE, appear(t, 0.05), sw=4)
        cx, cy, rr = 1300, 560 + 860 * 0.30, 860 * 0.29
        if t > t1:
            fact(im, '2019年 中国の探査機が 初めて着陸', appear(t, t1), 60, 400, 48, WHITE, TEAL)
            b = appear(t, t1 + 0.6); px, py = 1270, 560 + 860 * 0.27 + 20 * (1 - b); d = ImageDraw.Draw(im, 'RGBA')
            d.polygon([(px, py), (px - 22, py - 50), (px + 22, py - 50)], fill=TEAL + (int(255 * b),)); d.ellipse((px - 26, py - 96, px + 26, py - 44), fill=TEAL + (int(255 * b),))
        if t > t2:
            d.ellipse((cx - rr, cy - rr * 0.62, cx + rr, cy + rr * 0.62), outline=RED2 + (int(255 * appear(t, t2)),), width=8)
            alpha_text(im, (440, 540), '降りた場所＝ 巨大な穴の中', Mi(54), RED2, appear(t, t2), sw=3)
        if t > t3: fact(im, '2024年 裏側の石を 初めて地球へ', appear(t, t3), 60, 740, 48, WHITE, BLUE)
        return finish(im, cap('far'), src='Wikipedia「Far side of the Moon」（中国の探査機 嫦娥4号・6号）。印の位置は目安')
    if t < t5:
        u = (t - t4) / max(1, t5 - t4); seq = ['vavilov', 'spa', 'earthset']; i = min(2, int(u * 3)); uu = u * 3 - i
        im = base(seq[i], uu, 1, 0.92, z0=1.0, z1=1.12, blue=0.0, sat=0.9)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 230), fill=(0, 0, 0, 150))
        alpha_text(im, (W / 2, 80), '2026年4月 アルテミス2（人を乗せた宇宙船）', Mi(58), WHITE, appear(t, t4), sw=3)
        alpha_text(im, (W / 2, 170), '半世紀ぶりに 裏側をまわって 撮った写真', Mi(54), TEAL, appear(t, t4 + 0.6), sw=3)
        return finish(im, cap(seq[i]))
    im = base('earthset', t - t5, Tt - t5, 0.55, z0=1.15, z1=1.3, cy0=0.6); d = ImageDraw.Draw(im, 'RGBA')
    for k in range(4):   # 地球からの電波が月でさえぎられる
        r = 200 + k * 120 + (t * 60) % 120; d.arc((1440 - r, 300 - r, 1440 + r, 300 + r), 130, 230, fill=BLUE + (int(120 - k * 25),), width=4)
    fact(im, '裏側は 地球の電波が 届かない 静かな場所', appear(t, t5), 0, 700, 56, WHITE, TEAL, center=True)
    fact(im, '→ 電波望遠鏡を置く 候補地', appear(t, t5 + 2.5), 0, 880, 56, WHITE, BLUE, center=True)
    return finish(im, cap('earthset'))
def s_outro(t, Tt, gt, pre):
    im = base('limb', t, Tt, 0.35, blur=2, z0=1.2, z1=1.3); im = fog(im, gt, 0.14, (60, 80, 130))
    alpha_text(im, (W / 2, 110), '真っ暗でもなく 基地も 写っていなかった', Mi(62), PALE, appear(t, 0.1), sw=4)
    alpha_text(im, (W / 2, 220), 'でも 北海道から沖縄までが入る 巨大な穴', Mi(62), RED2, appear(t, at('outro', 'でも', pre)), sw=4)
    alpha_text(im, (W / 2, 340), '今夜 月を見上げたら その向こう側を', Mi(56), WHITE, appear(t, at('outro', '今夜', pre)), sw=3)
    alpha_text(im, (W / 2, 470), 'あなたは 月の裏側に 行ってみたい？', Mi(72), BLUE, appear(t, at('outro', 'あなたは', pre)), sw=4)
    S.card(im, 460, 560, 1000, 130, 1, '行きたい', appear(t, at('outro', '行きたいなら', pre), 0.4), col=TEAL)
    S.card(im, 460, 720, 1000, 130, 2, 'こわい', appear(t, at('outro', 'こわいなら', pre), 0.4), col=RED2)
    alpha_text(im, (W / 2, 950), '番号で コメントしてね', Mi(52), ICE, appear(t, at('outro', 'コメント', pre)), sw=3)
    return finish(im, cap('limb'))
def s_end(t, Tt, gt, pre):
    im = base('far', t, Tt, 0.3, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.6), ('where', s_where, 0.3, 0.8), ('leg1', s_leg1, 0.4, 1.0), ('leg2', s_leg2, 0.4, 1.0), ('leg3', s_leg3, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.6), ('crater', s_crater, 0.3, 1.0), ('now', s_now, 0.3, 1.0), ('outro', s_outro, 0.3, 1.0)]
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
            us = (0.03, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9) if k != 'end' else (0.5,)
            for j, u in enumerate(us):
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
