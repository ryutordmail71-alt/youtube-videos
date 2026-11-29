"""震度1〜7：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import room as RM
import pcont as C
G = '/home/claude/shd'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（部屋の揺れ方・物の動きはイメージ）'
SRC = '出典：気象庁「気象庁震度階級関連解説表」'
LV = ['1', '2', '3', '4', '5弱', '5強', '6弱', '6強', '7']
MUL = ['基準', '約3倍', '約10倍', '約30倍', '約100倍', '約180倍', '約320倍', '約560倍', '約1000倍']
MULV = [1, 3.16, 10, 31.6, 100, 178, 316, 562, 1000]
LCOL = [(120, 190, 255), (110, 210, 240), (110, 220, 190), (240, 220, 90), (255, 170, 60), (255, 130, 50), (245, 85, 70), (225, 55, 75), (200, 70, 210)]
CAP = {'lr2.jpg': '写真：Shixart1985（CC BY 2.0）', 'lr.jpg': '写真：Shixart1985（CC BY 2.0）', 'tt.jpg': '写真：東京の夜景 David Kernan（CC BY 4.0）',
       'sg.jpg': '写真：地震計の記録 Z22（CC BY-SA 3.0）', 'hs.jpg': '写真：地震計 Ilyacadiz（CC BY-SA 4.0）', 'bt.jpg': '写真：東京の集合住宅 Syced（CC0）',
       'ab2.jpg': '写真：東京の高層マンション Another Believer（CC BY-SA 4.0）', 'sj.jpg': '写真：西新宿の高層ビル panayota（CC0）', 'ab.jpg': '写真：東京の集合住宅 Joe Pettersson（CC BY 3.0）'}
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, fogk=0.0, caption=None, src=None, img_tag=False):
    if fogk: fog(im, gt, fogk, col=(60, 70, 90))
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.2); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=GOLD, fa=215):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(fa * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
_DK = {}
def dark(col=(16, 18, 26)):
    if col not in _DK: _DK[col] = R.darkbg(W, H, col)
    return _DK[col].copy()
def ptext(im, xy, t, f, fill, a=1.0, anchor='mm'):
    if a > 0.01: ImageDraw.Draw(im, 'RGBA').text(xy, t, font=f, fill=tuple(fill[:3]) + (int(255 * a),), anchor=anchor)
# ---------- 人のピクトグラム ----------
def person(d, x, y, s, pose, t, col=(235, 238, 245), a=1.0):
    c = col + (int(255 * a),); lw = max(4, int(s * 0.09)); wob = math.sin(t * 9) * s * 0.03
    def L(p, q): d.line((x + p[0] * s, y + p[1] * s, x + q[0] * s, y + q[1] * s), fill=c, width=lw)
    def head(hx, hy): r = s * 0.11; d.ellipse((x + hx * s - r, y + hy * s - r, x + hx * s + r, y + hy * s + r), fill=c)
    if pose == 'stand':
        head(0, -0.88); L((0, -0.74), (0, -0.35)); L((0, -0.35), (-0.12, 0)); L((0, -0.35), (0.12, 0)); L((0, -0.66), (-0.2, -0.42)); L((0, -0.66), (0.2, -0.42))
    elif pose == 'alert':
        head(0, -0.88); L((0, -0.74), (0, -0.35)); L((0, -0.35), (-0.14, 0)); L((0, -0.35), (0.14, 0)); L((0, -0.66), (-0.24, -0.86)); L((0, -0.66), (0.24, -0.86))
    elif pose == 'hold':   # 右の柱につかまる
        d.rectangle((x + 0.42 * s, y - 1.0 * s, x + 0.5 * s, y), fill=(150, 110, 70, int(255 * a)))
        head(0.04 + wob / s, -0.84); L((0.02, -0.7), (-0.04, -0.33)); L((-0.04, -0.33), (-0.22, 0)); L((-0.04, -0.33), (0.12, 0)); L((0.02, -0.62), (0.42, -0.66)); L((0.02, -0.62), (0.42, -0.52))
    elif pose == 'crouch':
        head(0.1 + wob / s, -0.5); L((0.06, -0.38), (-0.12, -0.18)); L((-0.12, -0.18), (0.12, -0.1)); L((0.12, -0.1), (0.1, 0)); L((-0.12, -0.18), (-0.2, 0)); L((0.06, -0.34), (0.2, -0.56))
    else:   # crawl はう
        head(0.42 + wob / s, -0.42); L((0.3, -0.36), (-0.3, -0.3)); L((0.24, -0.34), (0.3, 0)); L((0.24, -0.34), (0.16, 0)); L((-0.3, -0.3), (-0.2, 0)); L((-0.3, -0.3), (-0.46, 0))
# ---------- 右のパネル ----------
PX = 1290
def ladder(im, idx, a=1.0, y=70, hl=None):
    d = ImageDraw.Draw(im, 'RGBA'); cw = 62
    for i, s in enumerate(LV):
        x = PX + i * 67; on = (i == idx) if hl is None else (i in hl); col = LCOL[i]
        d.rounded_rectangle((x, y - 30, x + cw, y + 30), 10, fill=(col + (int(235 * a),)) if on else (40, 44, 56, int(220 * a)), outline=col + (int(255 * a),), width=3)
        ptext(im, (x + cw / 2, y), s, Fb(30 if len(s) == 1 else 22), (20, 20, 24) if on else col, a)
def multbar(im, idx, a, y=340, u=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); x0, x1 = PX + 10, PX + 590
    alpha_text(im, (PX + 10, y - 50), '揺れの強さ（目安）', Fb(32), GREY, a, anchor='lm', sw=2)
    d.rounded_rectangle((x0, y - 16, x1, y + 16), 12, fill=(40, 44, 56, int(230 * a)))
    v = math.log10(MULV[idx]) / 3 * u; d.rounded_rectangle((x0, y - 16, x0 + max(24, (x1 - x0) * v), y + 16), 12, fill=LCOL[idx] + (int(255 * a),))
    for k, lab in ((0, '1'), (1, '10'), (2, '100'), (3, '1000')): xx = x0 + (x1 - x0) * k / 3; d.line((xx, y + 20, xx, y + 30), fill=(160, 165, 175, int(255 * a)), width=2); alpha_text(im, (xx, y + 48), lab, Fb(22), GREY, a, sw=0, blur=2)
    alpha_text(im, (PX + 10, y + 105), '震度1の ' + MUL[idx] if idx else '震度1（ここを 基準に）', Mi(52), LCOL[idx], a, anchor='lm')
def panel(im, t, idx, pre, key, person_lines, pose, items):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((PX - 20, 20, W - 10, 1030), 26, fill=(8, 10, 16, 225))
    ladder(im, idx, appear(t, 0.0))
    alpha_text(im, (PX + 10, 205), '震度', Mi(64), PALE, appear(t, 0.1), anchor='lm')
    alpha_text(im, (PX + 160, 195), LV[idx], Mi(150 if len(LV[idx]) == 1 else 120), LCOL[idx], appear(t, 0.1), anchor='lm')
    ta = max(0.6, at(key, '揺れ', pre) - 0.6) if '揺れ' in C.NAR[key] else 0.6
    multbar(im, idx, appear(t, 0.5), u=ease((t - 0.5) / 1.2))
    y = 560; d.line((PX, y - 70, W - 40, y - 70), fill=(80, 85, 100, 200), width=2)
    pa = appear(t, at(key, person_lines[0][0], pre) - 0.2)
    person(d, PX + 70, y + 70, 120, pose, t, a=pa)
    for i, (sub, txt) in enumerate(person_lines[1:] if False else person_lines):
        alpha_text(im, (PX + 170, y - 10 + i * 54), txt, Mi(36), PALE, appear(t, at(key, sub, pre) - 0.1), anchor='lm', sw=0)
    y2 = 760; last = None
    for i, (sub, txt, kind) in enumerate(items):
        ti = at(key, sub, pre) - 0.1; a = appear(t, ti, 0.4)
        if a <= 0.01: continue
        last = (txt, kind, ti); col = {'部屋': GOLD, '外': ICE, '交通': CYAN}[kind]
        d.rounded_rectangle((PX, y2 + i * 66 - 26, PX + 72, y2 + i * 66 + 26), 8, fill=col + (int(230 * a),))
        ptext(im, (PX + 36, y2 + i * 66), kind, Fb(26), (20, 20, 24), a)
        alpha_text(im, (PX + 88, y2 + i * 66), txt, Fb(30), PALE, a, anchor='lm', sw=2)
    return last
# ---------- 震度の場面 ----------
LVS = {
 's1': dict(idx=0, amp=1.5, lamp=0.0, rattle=0, pose='stand', person=[('静かに', '静かな人の一部が'), ('静かに', 'わずかに 感じる')], items=[('部屋の中', '目で見てわかる変化は なし', '部屋')]),
 's2': dict(idx=1, amp=3, lamp=3, rattle=0, pose='stand', person=[('静かに', '静かな人の 大半が 感じる'), ('眠って', '寝ている人が 起きることも')], items=[('天井', '電灯が わずかに揺れる', '部屋')]),
 's3': dict(idx=2, amp=5, lamp=6, rattle=1.5, pose='stand', person=[('部屋にいる', 'ほとんどの人が 感じる'), ('眠って', '寝ている人の大半が 起きる')],
            items=[('食器だな', '食器が 音を立てることがある', '部屋'), ('外では', '電線が 少し揺れる', '外')]),
 's4': dict(idx=3, amp=9, lamp=15, rattle=3, pose='alert', person=[('ほとんど', 'ほとんどの人が 驚く')],
            items=[('電灯は', '電灯が 大きく揺れる', '部屋'), ('すわり', 'すわりの悪い置物が 倒れることも', '部屋'), ('電車', '電車・高速道路で 見合わせ・規制', '交通')],
            ev=dict(fig_fall=('すわり', 1.0), fig_floor=('すわり', 1.4))),
 's5a': dict(idx=4, amp=14, lamp=22, rattle=4, pose='hold', person=[('大半の', '大半の人が こわいと感じ'), ('物に', '物に つかまりたい')],
             items=[('食器や', '食器や本が 落ちることがある', '部屋'), ('置物は', '置物の 大半が倒れる', '部屋'), ('固定して', '固定していない家具が 動くことも', '部屋')],
             ev=dict(dish=('食器や', 0.6), book=('食器や', 0.9), vase_fall=('置物は', 0.5), fig_fall=('置物は', 0.3), fig_floor=('置物は', 0.7), tansu_slide=('固定して', 0.8), tansu_rock=('固定して', 0.8), cup_slide=('固定して', 1.0)), dish_fall=4, book_fall=6),
 's5b': dict(idx=5, amp=19, lamp=28, rattle=5, pose='hold', person=[('物に', 'つかまらないと'), ('歩く', '歩くのが 難しい')],
             items=[('落ちる', '落ちる食器・本が 多くなる', '部屋'), ('テレビ', 'テレビが 台から落ちることも', '部屋'), ('固定して', '固定していない家具が 倒れることも', '部屋'), ('外では', '補強のないブロック塀 崩れることも', '外')],
             ev=dict(fig_fall=(None, 1.2), fig_floor=(None, 1.5), vase_fall=(None, 1.8), dish=('落ちる', 0.3), book=('落ちる', 0.5), tv_fall=('テレビ', 0.8), tansu_fall=('固定して', 1.2), cup_slide=('固定して', 0.5)), dish_fall=9, book_fall=14),
 's6a': dict(idx=6, amp=25, lamp=32, rattle=6, pose='crouch', person=[('立って', '立っているのが 難しい')],
             items=[('固定して', '固定していない家具の 大半が動く', '部屋'), ('倒れるもの', '倒れるものもある', '部屋'), ('ドア', 'ドアが 開かなくなることも', '部屋')],
             ev=dict(fig_fall=(None, 0.9), fig_floor=(None, 1.2), vase_fall=(None, 1.2), dish=(None, 1.0), book=(None, 1.2), tv_fall=(None, 2.6), tansu_slide=('固定して', 0.3), cup_slide=('固定して', 0.5), shelf_slide=('固定して', 0.6), tansu_fall=('倒れるもの', 0.2)), dish_fall=12, book_fall=20, bslide=-14, slide=40, cslide=30),
 's6b': dict(idx=7, amp=32, lamp=36, rattle=7, pose='crawl', person=[('立って', '立っていられない'), ('はわない', 'はわないと 動けない'), ('ふりまわ', '飛ばされることも')],
             items=[('固定して', '固定していない家具の ほとんどが動く', '部屋'), ('倒れるもの', '倒れるものが 多くなる', '部屋')],
             ev=dict(fig_fall=(None, 0.7), fig_floor=(None, 1.0), vase_fall=(None, 0.9), dish=(None, 0.8), book=(None, 1.0), tv_fall=(None, 1.8), tansu_slide=(None, 0.8), cup_slide=('固定して', 0.2), shelf_slide=('固定して', 0.4), tansu_fall=('固定して', 0.6), cup_tilt=('倒れるもの', 0.2)),
             dish_fall=15, book_fall=30, bslide=-26, slide=50, cslide=40, ctilt=9, fall_dur=0.6),
 's7': dict(idx=8, amp=42, lamp=40, rattle=8, pose='crawl', person=[('そして', '6強と同じく'), ('そして', 'はわないと 動けない')],
            items=[('固定して', '固定していない家具の ほとんどが', '部屋'), ('動いたり', '動いたり 倒れたりし', '部屋'), ('飛ぶこと', '飛ぶことも ある', '部屋')],
            ev=dict(fig_fall=(None, 0.6), fig_floor=(None, 0.9), vase_fall=(None, 0.8), dish=(None, 0.7), book=(None, 0.8), tv_fall=(None, 1.4), cup_slide=(None, 0.5), shelf_slide=(None, 0.5), cup_tilt=('固定して', 0.5), tansu_fly=('飛ぶこと', -0.6), tansu_fall=('飛ぶこと', 0.3)),
            dish_fall=15, book_fall=30, bslide=-30, slide=0, cslide=40, ctilt=10, fall_dur=0.55),
}
def lvcfg(key, pre):
    c = dict(LVS[key]); ev = {}
    for k, (sub, off) in c.get('ev', {}).items(): ev[k] = (at(key, sub, pre) if sub else pre) + off
    c['ev'] = ev; c['start'] = 0.5; return c
_CF = {}
def roomframe(t, key, pre, cfg=None, dimk=0.0):
    if cfg is None:
        if (key, pre) not in _CF: _CF[(key, pre)] = lvcfg(key, pre)
        cfg = _CF[(key, pre)]
    rm, dx = RM.draw(t, cfg); rm = rm.convert('RGB')
    if dimk: rm = Image.blend(rm, Image.new('RGB', rm.size, (0, 0, 0)), dimk)
    im = dark((14, 16, 24)); dy = dx * 0.2 * math.sin(t * 13) if cfg.get('amp', 0) > 20 else 0
    im.paste(rm, (int(40 + dx), int(150 + dy)))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 140), fill=(14, 16, 24, 255)); d.rectangle((0, 1010, W, H), fill=(14, 16, 24, 255))
    return im
def s_level(t, Tt, gt, pre, key):
    c = LVS[key]; idx = c['idx']; im = roomframe(t, key, pre)
    alpha_text(im, (60, 75), f'震度{LV[idx]}', Mi(84), LCOL[idx], appear(t, 0.0), anchor='lm')
    alpha_text(im, (330 if len(LV[idx]) == 1 else 390, 80), 'あなたの部屋では…', Mi(44), GREY, appear(t, 0.3), anchor='lm', sw=0)
    last = panel(im, t, idx, pre, key, c['person'], c['pose'], c['items'])
    if key == 's7':
        tf = at('s7', '飛ぶこと', pre) - 0.3
        if t > tf:
            a = appear(t, tf, 0.3); s = 1 + 0.3 * (1 - a); d = ImageDraw.Draw(im, 'RGBA')
            d.rounded_rectangle((300 - 260 * s, 560 - 90 * s, 300 + 520 * s, 560 + 90 * s), 30, fill=(120, 20, 40, int(220 * a)), outline=(255, 255, 255, int(255 * a)), width=6)
            alpha_text(im, (430, 560), '家具が 飛ぶことも', Mi(int(92 * s)), (255, 255, 255), a)
        tq = at('s7', '最初に', pre)
        if t > tq: fact(im, '最初に言った「飛ぶ物」＝ 家具', appear(t, tq), 300, 300, 56)
    return finish(im, gt, 0, caption=None, src=SRC + '（震度ごとの説明）。部屋の絵の動きは、その文をもとにしたイメージ')
# ---------- そのほかの場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = roomframe(3.2, 's7', 0.0); alpha_text(im, (640, 560), '震度7', Mi(260), (255, 90, 110), 1.0, sw=6); return finish(im, gt, 0)
    tk = at('hook', '震度七の', pre); tl = at('hook', '最後に', pre)
    amp = 3 + 30 * ease((t - 0.3) / max(1, tk)); sx = amp * math.sin(2 * math.pi * 2.2 * t) if t < tk + 1 else 0
    im = base('lr2.jpg', t, Tt, 0.8 if t < tk else 0.45, blue=0.05, z0=1.05, z1=1.18, blur=0 if t < tk else 2)
    if sx: im = im.transform(im.size, Image.AFFINE, (1, 0, -sx, 0, 1, 0), resample=Image.BILINEAR)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 260), fill=(0, 0, 0, 140))
    alpha_text(im, (W / 2, 85), '震度1 → 震度7', Mi(96), PALE, 1.0)
    alpha_text(im, (W / 2, 195), 'あなたの部屋で 起きること', Mi(86), GOLD, appear(t, 0.5))
    if t < tk:
        # 震度の数字が1→7へ上がる
        k = min(8, int((t - 0.3) / max(0.3, (tk - 0.3)) * 9)); alpha_text(im, (W / 2, 640), f'震度{LV[k]}', Mi(200), LCOL[k], 1.0, sw=4)
    else:
        a = appear(t, tk); alpha_text(im, (W / 2, 420), '揺れの強さ', Mi(70), PALE, a)
        alpha_text(im, (W / 2, 560), '震度7 ＝ 震度1の', Mi(96), PALE, a)
        s = 1 + 0.4 * (1 - appear(t, tk + 0.6, 0.3)); alpha_text(im, (W / 2, 730), '約1000倍', Mi(int(190 * s)), (255, 90, 110), appear(t, tk + 0.6, 0.3), sw=5)
        if t > tl: fact(im, '最後に 部屋の「ある物」が 飛ぶ', appear(t, tl), W / 2 - 520, 930, 62)
    return finish(im, gt, 0, caption=CAP['lr2.jpg'] + '／イメージ', src='揺れの強さ：気象庁「計測震度の算出方法」の式から計算した目安')
LABELS = [('天井の電灯', '電灯', 460, 420), ('食器だな', '食器だな', 1030, 560), ('本だな', '本だな', 1185, 640), ('テレビ', 'テレビ', 800, 700), ('置物', '置物', 1048, 470), ('タンス', 'タンス（固定していない）', 330, 470)]
SPOT = [(380, 150, 540, 420), (945, 540, 1115, 910), (1130, 620, 1240, 910), (680, 660, 920, 910), (990, 470, 1060, 560), (80, 510, 250, 910)]
def s_title(t, Tt, gt, pre):
    im = roomframe(t, 's1', 0, cfg=dict(amp=0, lamp=0, rattle=0))
    tq0 = at('title', 'あなたは', pre); cur = None
    for i, (sub, lab, x, y) in enumerate(LABELS):
        if at('title', sub, pre) - 0.1 < t < tq0: cur = i
    if cur is not None:
        x0, y0, x1, y1 = SPOT[cur]; m = Image.new('L', (W, H), 150); ImageDraw.Draw(m).rounded_rectangle((x0 - 20, y0 - 20, x1 + 20, y1 + 20), 20, fill=0)
        im.paste((0, 0, 0), (0, 0, W, H), m.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (60, 75), '気象庁「震度階級関連解説表」で 揺らす', Mi(64), GOLD, appear(t, 0.0), anchor='lm')
    for sub, lab, x, y in LABELS:
        a = appear(t, at('title', sub, pre) - 0.1, 0.35)
        if a <= 0.01: continue
        f = Fb(36); w = f.getbbox(lab)[2] + 36; d.rounded_rectangle((x - w / 2, y - 30, x + w / 2, y + 30), 14, fill=(10, 12, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=3)
        ptext(im, (x, y), lab, f, PALE, a)
    d.rounded_rectangle((PX - 20, 20, W - 10, 1030), 26, fill=(8, 10, 16, 225))
    alpha_text(im, (PX + 10, 120), '解説表とは', Mi(56), GOLD, appear(t, 0.3), anchor='lm')
    tk = at('title', '震度ごと', pre)
    for i, s in enumerate(('震度ごとに', '実際に 起きやすいことを', 'まとめた 気象庁の表')): alpha_text(im, (PX + 10, 220 + i * 64), s, Mi(44), PALE, appear(t, tk + i * 0.4), anchor='lm', sw=0)
    tq = at('title', 'あなたは', pre)
    if t < tq:
        alpha_text(im, (PX + 10, 470), '震度0〜7・10段階', Mi(46), GOLD, appear(t, 1.2), anchor='lm', sw=0)
        for i in range(10):
            x = PX + 10 + (i % 5) * 116; y = 540 + (i // 5) * 110; aa = appear(t, 1.6 + i * 0.45, 0.3); lab = (['0'] + LV)[i]; col = ([(150, 150, 160)] + LCOL)[i]
            ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x, y, x + 100, y + 86), 14, fill=col + (int(220 * aa),)); ptext(im, (x + 50, y + 43), lab, Fb(38 if len(lab) == 1 else 30), (20, 20, 24), aa)
        for i, s_ in enumerate(('人の体感', '部屋の中', '外のようす')):
            box(im, PX + 10 + i * 196, 790, 180, 90, appear(t, 6.5 + i * 0.6), GOLD, 200); alpha_text(im, (PX + 100 + i * 196, 835), s_, Mi(34), PALE, appear(t, 6.5 + i * 0.6), sw=0)
    if t > tq:
        a = appear(t, tq); alpha_text(im, (PX + 10, 520), 'タンスが倒れるのは', Mi(50), PALE, a, anchor='lm'); alpha_text(im, (PX + 10, 600), '震度いくつ？', Mi(70), GOLD, a, anchor='lm')
        for i in range(9):
            x = PX + 10 + (i % 5) * 116; y = 720 + (i // 5) * 110; aa = appear(t, tq + 0.5 + i * 0.12, 0.3)
            ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x, y, x + 100, y + 86), 14, fill=LCOL[i] + (int(220 * aa),)); ptext(im, (x + 50, y + 43), LV[i], Fb(38 if len(LV[i]) == 1 else 30), (20, 20, 24), aa)
    return finish(im, gt, 0, src=SRC)
def s_rule(t, Tt, gt, pre):
    ts = at('rule', '揺れの強さ', pre); tz = at('rule', '震度は、ゼロ', pre); t56 = at('rule', '五と六', pre)
    im = base('sg.jpg' if t < tz else 'hs.jpg', t if t < tz else t - tz, tz if t < tz else Tt - tz, 0.55, z0=1.0, z1=1.15, blur=0 if t < ts else 3)
    d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (90, 120), '震度は 震度計が 自動で測る', Mi(80), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 210), '全国の震度観測点で', Mi(46), ICE, appear(t, at('rule', '全国', pre)), anchor='lm')
    if ts < t < tz:
        alpha_text(im, (W / 2, 370), '震度の数字が 1つ上がると 揺れは 約3倍', Mi(70), GOLD, appear(t, ts + 0.8))
        for i, (lv, m) in enumerate(zip(('1', '2', '3', '4', '5弱', '6弱', '7'), ('1', '3', '10', '30', '100', '300', '1000'))):
            a = appear(t, ts + 1.4 + i * 0.35, 0.3); x = 170 + i * 250
            box(im, x - 100, 470, 200, 220, a, LCOL[LV.index(lv)]); alpha_text(im, (x, 530), '震度' + lv, Mi(46), LCOL[LV.index(lv)], a, sw=0); alpha_text(im, (x, 625), '×' + m, BE(90), PALE, a, sw=0)
            if i: alpha_text(im, (x - 125, 580), '›', Mi(70), GREY, a, sw=0)
        alpha_text(im, (W / 2, 780), '（5弱→6弱 のように 数字が1つ上がるごと。4→5弱、6弱→7 も同じ）', Fb(34), GREY, appear(t, ts + 3.5), sw=2)
    if t > tz:
        alpha_text(im, (W / 2, 380), '震度は 0〜7 の 10段階', Mi(84), GOLD, appear(t, tz))
        lab = ['0'] + LV; cols = [(150, 150, 160)] + LCOL
        for i, s in enumerate(lab):
            x = 150 + i * 165; a = appear(t, tz + 0.3 + i * 0.12, 0.3); hl = t > t56 and s[-1] in '弱強'
            y = 560 - (20 if hl else 0); d.rounded_rectangle((x - 70, y - 70, x + 70, y + 70), 18, fill=cols[i] + (int(240 * a),), outline=(255, 255, 255, int(255 * a * hl)), width=5)
            ptext(im, (x, y), s, Fb(60 if len(s) == 1 else 44), (20, 20, 24), a)
        if t > t56: alpha_text(im, (W / 2, 760), '5と6は「弱」と「強」に 分かれる', Mi(64), PALE, appear(t, t56))
    d.text((90, 960), '計測震度 I ＝ 2 log a ＋ 0.94（a：震度計で計算した揺れの加速度）　出典：気象庁「計測震度の算出方法」', font=Fb(28), fill=(210, 214, 222), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    return finish(im, gt, 0.0, caption=CAP['sg.jpg' if t < tz else 'hs.jpg'])
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'でも', pre)
    cfg = dict(amp=3, lamp=8, rattle=1, ev={}, start=0.0)
    im = roomframe(t, 's4', 0, cfg=cfg, dimk=0.45 if t < tb else 0.3)
    alpha_text(im, (640, 330), 'ここまでは まだ', Mi(80), PALE, appear(t, 0.05)); alpha_text(im, (640, 450), '大きな物は 動かない', Mi(90), PALE, appear(t, 0.4))
    if t > tb:
        a = appear(t, tb); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, 1280, 860), fill=(0, 0, 0, int(150 * a)))
        alpha_text(im, (640, 680), 'でも 震度5弱から', Mi(90), LCOL[4], a); alpha_text(im, (640, 800), '部屋は 一気に変わる', Mi(90), LCOL[5], appear(t, at('rh', '部屋は', pre)))
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((PX - 20, 20, W - 10, 1030), 26, fill=(8, 10, 16, 225))
    ladder(im, 3, 1.0, hl=[0, 1, 2, 3]); alpha_text(im, (PX + 10, 200), '震度1〜4', Mi(84), LCOL[3], 1.0, anchor='lm')
    for i, s in enumerate(('電灯が 揺れる', '食器が 音を立てる', '置物が 倒れることも')): alpha_text(im, (PX + 10, 320 + i * 70), '・' + s, Mi(44), PALE, appear(t, 0.3 + i * 0.3), anchor='lm', sw=0)
    if t > tb:
        ladder(im, 4, 1.0, y=520, hl=[4, 5, 6, 7, 8]); alpha_text(im, (PX + 10, 650), '震度5弱〜7', Mi(84), LCOL[5], appear(t, tb), anchor='lm')
        alpha_text(im, (PX + 10, 770), '家具が 動きはじめる', Mi(50), PALE, appear(t, tb + 0.6), anchor='lm')
    return finish(im, gt, 0, src=SRC)
def icon(im, kind, x, y, s, a):
    d = ImageDraw.Draw(im, 'RGBA'); c = (240, 240, 245, int(255 * a)); r = s / 2
    d.ellipse((x - r, y - r, x + r, y + r), fill=(20, 24, 34, int(230 * a)), outline=GOLD + (int(255 * a),), width=5)
    if kind == 'gas':
        d.polygon([(x, y - r * 0.6), (x + r * 0.35, y + r * 0.1), (x, y + r * 0.5), (x - r * 0.35, y + r * 0.1)], fill=(110, 170, 255, int(255 * a)))
    elif kind == 'elev':
        d.rectangle((x - r * 0.4, y - r * 0.55, x + r * 0.4, y + r * 0.55), outline=c, width=5); d.polygon([(x, y - r * 0.4), (x - r * 0.2, y - r * 0.1), (x + r * 0.2, y - r * 0.1)], fill=c); d.polygon([(x, y + r * 0.4), (x - r * 0.2, y + r * 0.1), (x + r * 0.2, y + r * 0.1)], fill=c)
    elif kind == 'water':
        d.polygon([(x, y - r * 0.6), (x + r * 0.32, y + r * 0.05), (x - r * 0.32, y + r * 0.05)], fill=(110, 190, 255, int(255 * a))); d.ellipse((x - r * 0.33, y - r * 0.2, x + r * 0.33, y + r * 0.5), fill=(110, 190, 255, int(255 * a)))
    else:
        d.polygon([(x + r * 0.1, y - r * 0.6), (x - r * 0.3, y + r * 0.08), (x, y + r * 0.08), (x - r * 0.1, y + r * 0.6), (x + r * 0.3, y - r * 0.08), (x, y - r * 0.08)], fill=GOLD + (int(255 * a),))
    d.line((x - r * 0.62, y + r * 0.62, x + r * 0.62, y - r * 0.62), fill=(240, 80, 80, int(255 * a)), width=7)
def s_s5i(t, Tt, gt, pre):
    im = base('bt.jpg', t, Tt, 0.5, z0=1.0, z1=1.15, cx0=0.6, cx1=0.65)
    alpha_text(im, (90, 120), '震度5弱から', Mi(70), LCOL[4], appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 220), '家の外とつながる物も 止まりはじめる', Mi(70), PALE, appear(t, 0.5), anchor='lm')
    rows = [('ガスメーター', 'gas', 'ガス', '揺れを感じて 自動で止まる（安全装置つきのメーター）'), ('エレベーター', 'elev', 'エレベーター', '自動で止まる（地震を感じる装置つき）'),
            ('断水', 'water', '水道', '断水が 起きることがある'), ('停電', 'power', '電気', '停電が 起きることがある')]
    for i, (sub, k, nm, txt) in enumerate(rows):
        a = appear(t, at('s5i', sub, pre) - 0.1, 0.4); y = 380 + i * 150
        if a <= 0.01: continue
        box(im, 90, y - 62, 1500, 124, a, GOLD, 200); icon(im, k, 160, y, 96, a)
        alpha_text(im, (240, y), nm, Mi(56), GOLD, a, anchor='lm', sw=0); alpha_text(im, (560, y), txt, Mi(44), PALE, a, anchor='lm', sw=0)
    return finish(im, gt, 0, caption=CAP['bt.jpg'], src='出典：気象庁「気象庁震度階級関連解説表」（ライフライン・インフラ等への影響。震度5弱程度以上）')
ROWS = [('5弱', '固定していない家具が 移動することがあり、不安定なものは 倒れることがある'), ('5強', '固定していない家具が 倒れることがある'),
        ('6弱', '固定していない家具の大半が 移動し、倒れるものもある'), ('6強', '固定していない家具のほとんどが 移動し、倒れるものが多くなる'),
        ('7', '固定していない家具のほとんどが 移動したり倒れたりし、飛ぶこともある')]
def s_key(t, Tt, gt, pre):
    im = dark((18, 20, 30)); d = ImageDraw.Draw(im, 'RGBA'); tk = at('key', 'それが', pre); tv = at('key', '動く', pre)
    alpha_text(im, (90, 110), '解説表の「屋内の状況」を もう一度', Mi(64), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 200), '震度5弱から7まで 5つの段階 すべてに 同じ言葉', Mi(50), GOLD, appear(t, at('key', '震度五弱', pre)), anchor='lm')
    f = Mi(44); fk = '固定していない'
    for i, (lv, txt) in enumerate(ROWS):
        a = appear(t, at('key', '震度五弱', pre) + i * 0.45, 0.4); y = 330 + i * 130; col = LCOL[LV.index(lv)]
        if a <= 0.01: continue
        d.rounded_rectangle((90, y - 52, 1830, y + 52), 16, fill=(30, 34, 46, int(230 * a)))
        d.rounded_rectangle((90, y - 52, 250, y + 52), 16, fill=col + (int(240 * a),)); ptext(im, (170, y), '震度' + lv, Fb(40), (20, 20, 24), a)
        x = 290
        if t > tk:
            k = appear(t, tk + i * 0.15, 0.3); w = f.getbbox(fk)[2]
            d.rounded_rectangle((x - 10, y - 38, x + w + 10, y + 38), 10, fill=(255, 210, 80, int(220 * k * a)))
            ptext(im, (x, y), fk, f, (20, 20, 24) if k > 0.5 else PALE, a, anchor='lm')
        else: alpha_text(im, (x, y), fk, f, PALE, a, anchor='lm', sw=0)
        rest = txt[len(fk):]; x2 = x + f.getbbox(fk)[2]
        alpha_text(im, (x2, y), rest, f, PALE, a, anchor='lm', sw=0)
    if t > tv:
        a = appear(t, tv); d.rectangle((0, 970, W, 1050), fill=(0, 0, 0, int(160 * a)))
        alpha_text(im, (W / 2, 1000), '動く・倒れる・飛ぶ ＝ どれも「固定していない」家具', Mi(56), GOLD, a)
    return finish(im, gt, 0, src=None)
def s_high(t, Tt, gt, pre):
    ts = at('high', '同じ建物', pre)
    im = base('ab2.jpg' if t < ts else 'sj.jpg', t if t < ts else t - ts, ts if t < ts else Tt - ts, 0.6, z0=1.0, z1=1.15)
    d = ImageDraw.Draw(im, 'RGBA'); alpha_text(im, (90, 120), 'もう一つ：高い階', Mi(80), GOLD, appear(t, 0.05), anchor='lm')
    a = appear(t, at('high', '気象庁', pre)); bx, by, bw, fh = 1300, 960, 260, 64
    d.rounded_rectangle((bx - 30, 160, W - 40, 1010), 24, fill=(8, 10, 16, int(200 * a)))
    for k in range(12):
        sway = (k / 11) ** 1.3 * 60 * math.sin(gt * 2 * math.pi * 0.8) * a; y = by - (k + 1) * fh
        d.rectangle((bx + 40 + sway, y, bx + 40 + bw + sway, y + fh - 6), fill=(120, 130, 150, int(240 * a)))
        for j in range(4): d.rectangle((bx + 60 + j * 60 + sway, y + 14, bx + 90 + j * 60 + sway, y + 40), fill=(230, 210, 140, int(200 * a)))
        if k in (0, 5, 11):
            L = 30 + (k / 11) ** 1.3 * 110; ya = y + fh / 2
            d.line((bx + 360, ya, bx + 360 + L, ya), fill=GOLD + (int(255 * a),), width=6); d.line((bx + 360, ya, bx + 360 - 0, ya), fill=GOLD + (255,), width=6)
            d.polygon([(bx + 360 + L + 18, ya), (bx + 360 + L, ya - 12), (bx + 360 + L, ya + 12)], fill=GOLD + (int(255 * a),))
    d.rectangle((bx, by, bx + bw + 80, by + 14), fill=(90, 80, 70, int(255 * a)))
    alpha_text(im, (bx + 170, 210), '揺れの大きさ（イメージ）', Fb(30), GREY, a, sw=2)
    fact(im, '上のほうの階は ふつう 地面より 揺れが強くなる', appear(t, at('high', 'マンション', pre)), 90, 880, 50)
    if t > ts: fact(im, '同じ建物でも 階によって 揺れ方がちがう', appear(t, ts), 90, 720, 50, PALE, ICE)
    return finish(im, gt, 0, caption=CAP['ab2.jpg' if t < ts else 'sj.jpg'], src='出典：気象庁「気象庁震度階級関連解説表」使用にあたっての留意事項')
def s_matome(t, Tt, gt, pre):
    im = dark((16, 20, 30)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (90, 100), 'まとめ', Mi(70), PALE, appear(t, 0.05), anchor='lm')
    t1 = at('matome', '震度の数字', pre); t2 = at('matome', '部屋の中', pre); t3 = at('matome', '揺れを感じ', pre)
    for i in range(9):
        u = ease((t - t1 - i * 0.18) / 0.5); x = 110 + i * 92; h = 40 + math.log10(MULV[i]) / 3 * 420
        d.rounded_rectangle((x, 700 - h * u, x + 70, 700), 10, fill=LCOL[i] + (int(240 * fade(u * 2)),))
        ptext(im, (x + 35, 740), LV[i], Fb(32 if len(LV[i]) == 1 else 26), LCOL[i], fade(u * 2))
        if i in (0, 4, 8): alpha_text(im, (x + 35, 700 - h * u - 36), ('×1', '×100', '×1000')[(0, 4, 8).index(i)], BE(52), PALE, fade(u * 2 - 1), sw=0)
    alpha_text(im, (110, 830), '① 数字が1つ上がるごとに 揺れは 約3倍', Mi(46), GOLD, appear(t, t1 + 0.8), anchor='lm', sw=0)
    if t > t2:
        a = appear(t, t2); box(im, 1000, 200, 840, 230, a); alpha_text(im, (1040, 270), '② 差がつくのは', Mi(50), PALE, a, anchor='lm', sw=0); alpha_text(im, (1040, 360), '家具を 固定しているか', Mi(66), GOLD, a, anchor='lm', sw=0)
    if t > t3:
        alpha_text(im, (1420, 510), '揺れを感じたら', Mi(52), PALE, appear(t, t3))
        for i, (sub, lab, pose) in enumerate((('低い姿勢', 'まず 低く', 'crouch'), ('頭を守り', '頭を 守り', 'crouch'), ('おさまる', '動かない', 'crouch'))):
            a = appear(t, at('matome', sub, pre) - 0.1); x = 1100 + i * 270
            box(im, x - 115, 580, 230, 330, a, LCOL[3], 200); person(d, x - 10, 800, 150, pose, 0, a=a)
            if i == 1: d.rounded_rectangle((x - 40, 700, x + 70, 718), 8, fill=GOLD + (int(255 * a),))
            alpha_text(im, (x, 860), lab, Mi(42), PALE, a, sw=0)
        d.text((1840, 960), '身の守り方：シェイクアウト訓練の「まず低く・頭を守り・動かない」（神奈川県など）', font=Fb(24), fill=(200, 205, 215), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0))
    return finish(im, gt, 0, src=SRC + '・「計測震度の算出方法」')
def s_outro(t, Tt, gt, pre):
    im = base('lr.jpg', t, Tt, 0.45, blue=0.1, z0=1.0, z1=1.12, blur=2)
    alpha_text(im, (W / 2, 330), 'あなたの部屋で', Mi(90), PALE, appear(t, at('outro', 'あなたの', pre)))
    alpha_text(im, (W / 2, 480), 'いちばん先に 倒れそうな物は？', Mi(104), GOLD, appear(t, at('outro', 'いちばん', pre)))
    alpha_text(im, (W / 2, 720), 'コメントで 教えてね！', Mi(72), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, 0.04, caption=CAP['lr.jpg'])
def s_end(t, Tt, gt, pre):
    im = base('tt.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
def mk(key): return lambda t, Tt, gt, pre: s_level(t, Tt, gt, pre, key)
ORDER = [('hook', s_hook, 0.15, 0.45), ('title', s_title, 0.25, 0.5), ('rule', s_rule, 0.25, 0.5)] + \
        [(k, mk(k), 0.25, 0.55) for k in ('s1', 's2', 's3', 's4')] + [('rh', s_rh, 0.2, 0.4)] + [(k, mk(k), 0.25, 0.55) for k in ('s5a',)] + [('s5i', s_s5i, 0.25, 0.45)] + \
        [(k, mk(k), 0.25, 0.6) for k in ('s5b', 's6a', 's6b', 's7')] + [('key', s_key, 0.3, 0.6), ('high', s_high, 0.25, 0.45), ('matome', s_matome, 0.25, 0.6), ('outro', s_outro, 0.25, 0.8)]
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
