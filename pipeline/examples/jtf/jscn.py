"""人体の不思議20選：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/jtf'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 92, 72); CY = (120, 220, 255); WHITE = (245, 246, 250)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（順位はおどろきの大きさで決めた目安。数字は資料による目安）'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/cand/meta.json'))
def credit(name):
    m = _M[name]; a = re.sub(r'\s+', ' ', m['artist']).strip().replace(' from ', '／')[:28]; lic = m['lic'].replace('Public domain', 'パブリックドメイン')
    return f'写真：{a}（{lic}）' if a else f'写真：Wikimedia Commons（{lic}）'
NOTEPH0 = {'mite3.jpg': '写真は別の種類のダニ（イメージ）', 'orib1.jpg': '写真はササラダニの仲間（別の種）', 'orib2.jpg': '写真はササラダニの仲間（別の種）',
          'tiger1.jpg': '写真は日本のハンミョウ', 'tiger2.jpg': '写真は日本のハンミョウ', 'beetle1.jpg': '写真は日本のカブトムシ', 'beetle2.jpg': '写真は日本のカブトムシ',
          'frog1.jpg': '写真はアワフキムシの仲間', 'frog2.jpg': '写真はアワフキムシの仲間', 'hummer1.jpg': '写真はハチドリの仲間', 'hummer2.jpg': '写真はハチドリの仲間',
          'tardi1.jpg': '電子顕微鏡写真', 'pistol2.jpg': '左がテッポウエビ（右はハゼ）'}
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
# ---------- 部品 ----------
def finish(im, caption=None, src=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(205, 208, 218), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.78, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC, fill=(8, 10, 16)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
def shade_left(im, a=1.0):
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    for x in range(0, 1300, 10): gd.rectangle((x, 0, x + 10, H), fill=int(170 * a * (1 - x / 1300) ** 1.3))
    im.paste((0, 0, 0), (0, 0), g)
def human(d, x, yb, hp, a=1.0, col=(220, 225, 235)):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
def ladder(im, no, a=1.0):
    """右上：20→1 の進み具合（いまの順位を赤く）"""
    d = ImageDraw.Draw(im, 'RGBA'); x0, y = 1180, 112; step = 34
    for i, n in enumerate(range(20, 0, -1)):
        x = x0 + i * step; r = 13 if n == no else 7
        col = ACC if n == no else ((235, 238, 245) if n > no else (110, 115, 128))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(240 * a),))
    alpha_text(im, (x0 - 30, y), '20位', Fb(26), GREY, a, anchor='rm', sw=2); alpha_text(im, (x0 + 19 * step + 30, y), '1位', Fb(26), GREY, a, anchor='lm', sw=2)
def rankhead(im, no, name, tag, t):
    a = appear(t, 0.0, 0.5)
    g = Image.new('L', (W, 280), 0); gd = ImageDraw.Draw(g)
    for i in range(280): gd.line((0, i, W, i), fill=int(200 * (1 - i / 280) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 280), g.point(lambda v: int(v * a)))
    alpha_text(im, (60, 100), f'{no}位', Fo(120), ACC, a, anchor='lm', sw=3)
    nx = 60 + Fo(120).getbbox(f'{no}位')[2] + 40
    alpha_text(im, (nx, 82), name, Fo(80 if len(name) < 9 else 56 if len(name) < 14 else 44), WHITE, appear(t, 0.25, 0.5), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); ta = appear(t, 0.45, 0.5); f = Fo(34); tw = f.getbbox(tag)[2]
    d.rounded_rectangle((nx, 140, nx + tw + 36, 194), 12, fill=CY + (int(230 * ta),)); ctext(d, (nx + 18 + tw / 2, 167), tag, f, (10, 20, 30) + (int(255 * ta),))
    ladder(im, no, a)
def bigtxt(im, s, y, a, size=96, col=WHITE, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Fo(size), col, a, anchor='lm', sw=4)
def fact(im, s, a, y=560, size=54, x=70):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a, col=CY); alpha_text(im, (x + 35, y), s, f, WHITE, a, anchor='lm', sw=0)
def humanbar(im, s, a):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); y0 = 790; d.rounded_rectangle((50, y0, 50 + 140 + Fo(58).getbbox(s)[2] + 60, y0 + 160), 24, fill=(120, 20, 15, int(200 * a)), outline=ACC + (int(255 * a),), width=4)
    human(d, 120, y0 + 140, 120, a); alpha_text(im, (200, y0 + 52), 'くらべると', Fo(36), (255, 210, 200), a, anchor='lm', sw=0)
    alpha_text(im, (200, y0 + 112), s, Fo(58), WHITE, a, anchor='lm', sw=0)
NOTEPH = {'rbc1.jpg': '電子顕微鏡写真（色つき）', 'rbc3.jpg': '電子顕微鏡写真', 'ecoli1.jpg': '大腸菌の電子顕微鏡写真（色つき）', 'ecoli2.jpg': '大腸菌の電子顕微鏡写真（色つき）',
          'bone1.jpg': '骨の中の電子顕微鏡写真（ウシ）', 'xray1.jpg': '手のX線写真（1900年ごろ）', 'villi1.jpg': '小腸の内側の顕微鏡写真', 'purk1.jpg': '脳（小脳）の神経細胞の顕微鏡写真',
          'purk2.jpg': '小脳の神経細胞（顕微鏡写真）', 'neuron1.jpg': '神経細胞（蛍光顕微鏡写真）', 'myelin1.jpg': '神経のせんいの断面（電子顕微鏡）', 'dna1.jpg': 'DNAの模型（イメージ）',
          'stom1.jpg': '胃の内側（内視鏡写真）', 'skin2.jpg': '指先の皮膚', 'brain1.jpg': '脳の模型', 'brain2.jpg': '脳の模型', 'earth1.jpg': 'アポロ17号から見た地球', 'rand1.jpg': 'ランドセル（イメージ）',
          'bath1.jpg': '家のお風呂（イメージ）', 'pet1.jpg': 'ペットボトル（イメージ）', 'tatami1.jpg': '畳の部屋（イメージ）', 'tennis1.jpg': 'テニスコート（イメージ）', 'bike1.jpg': '自転車（イメージ）',
          'smell1.jpg': 'ラベンダー畑（イメージ）', 'smell2.jpg': 'コーヒー豆（イメージ）'}
CARD = {'heart1.jpg', 'heart2.jpg', 'lung1.jpg', 'liver3.jpg', 'liver2.jpg', 'gut1.jpg', 'stom2.jpg', 'circ1.jpg', 'saliva1.jpg', 'skin1.jpg'}
_CI = {}
def cardimg(name, maxw, maxh):
    k = (name, maxw, maxh)
    if k not in _CI:
        im = Image.open(f'{G}/ph/{name}').convert('RGB'); s = min(maxw / im.width, maxh / im.height); _CI[k] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return _CI[k]
def cardscene(name, u, bgcol=(26, 30, 46)):
    """白地の図：暗い背景の右側に、白い枠の板として置き、ゆっくり寄る"""
    im = R.darkbg(W, H, bgcol).copy(); R.glow(im, 1380, 560, 420, (90, 140, 230), 70)
    z = 1.0 + 0.08 * ease(u); ci = cardimg(name, 820, 760); w, h = int(ci.width * z), int(ci.height * z); ci = ci.resize((w, h), Image.BILINEAR)
    cx, cy = 1390, 590; d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((cx - w / 2 - 14, cy - h / 2 - 14, cx + w / 2 + 14, cy + h / 2 + 14), 20, fill=(245, 246, 250, 255))
    im.paste(ci, (int(cx - w / 2), int(cy - h / 2))); return im
# ---------- 各順位 ----------
def D_(no, name, tag, ph, sw, big, facts, hum, src): return dict(no=no, name=name, tag=tag, ph=ph, sw=sw, big=big, facts=facts, hum=hum, src=src)
SP = {
 'r20': D_(20, '骨の数', '骨', ('xray1.jpg', 'xray1.jpg'), 'たとえば', [('およそ二百六', '大人 約206個'), ('ところが', '赤ちゃん 約300個')], [('体が育つ', '育つと くっついて1つに'), ('たとえば', '頭の骨も 何枚かに分かれている')], None, '出典：Wikipedia（英語）「Human skeleton」、MSDマニュアル'),
 'r19': D_(19, '胃の中の酸', '胃', ('stom1.jpg', 'stom2.jpg'), 'それなのに', [('ペーハー', '胃液の酸 pH1〜2'), ('数日ごと', '表面の細胞は 数日で入れかわる')], [('金属も', '金属も とかすほどの強い酸'), ('ねばねば', 'ねばねばの粘液で 守る')], None, '出典：MSDマニュアル、Wikipedia（英語）「Gastric acid」'),
 'r18': D_(18, 'くしゃみの速さ', '体の動き', ('bike1.jpg', 'bike1.jpg'), '時速に', [('時速百六十', '「時速160km」？'), ('いちばん速くて', '実測 最大 秒速4.5m')], [('二〇一三', '2013年 高速カメラで測定'), ('細かいしぶき', 'しぶきは 遠くまでただよう'), ('だから', 'ハンカチや そででおさえよう')], ('時速に', '時速 約16km（自転車くらい）'), '出典：Tang ほか 2013（PLoS ONE）'),
 'r17': D_(17, 'においをかぎ分ける力', '鼻', ('smell1.jpg', 'smell2.jpg'), 'ただし', [('およそ四百', 'センサー 約400種類'), ('一兆', '1兆種類以上？')], [('二〇一四', '2014年の研究の計算'), ('ただし', '計算方法には 異論もある')], None, '出典：Bushdid ほか 2014（Science）、Gerkin & Castro 2015（eLife）の反論'),
 'r16': D_(16, '骨の入れかわり', '骨', ('bone1.jpg', 'xray1.jpg'), '大人の骨', [('およそ十年', '約10年で ほぼ全部 新しく')], [('古い骨', 'こわす細胞 と つくる細胞'), ('十年前', '10年前の骨とは ほぼ別物')], None, '出典：米国公衆衛生局長官「Bone Health and Osteoporosis」（2004）'),
 'r15': D_(15, '皮膚の広さ', '皮膚', ('skin2.jpg', 'tatami1.jpg'), '畳、', [('およそ一・六', '広さ 約1.6㎡'), ('重さは', '重さ 約3〜4kg')], [('いちばん大きな', '体でいちばん大きな臓器'), ('体のいちばん', '熱や ばい菌から守る')], ('畳、', '畳 約1枚分'), '出典：Wikipedia（英語）「Human skin」、MSDマニュアル（大人の目安）'),
 'r14': D_(14, '腸の内側の広さ', '腸', ('villi1.jpg', 'tennis1.jpg'), '昔は', [('昔は', '「テニスコート1面」？'), ('三十二', '実測 約32㎡')], [('ひだと', 'ひだと 細かい突起がびっしり'), ('二〇一四', '2014年 スウェーデンの研究')], ('テニスコートの、', 'テニスコートの約1/8（ワンルームくらい）'), '出典：Helander & Fändriks 2014（Scand. J. Gastroenterol.）'),
 'r13': D_(13, '肺の広さ', '肺', ('lung1.jpg', 'tatami1.jpg'), 'その表面', [('およそ七十', '広さ 約70㎡')], [('肺胞が', '小さなふくろ 肺胞が 何億個'), ('この広い', '空気から 酸素を取りこむ')], ('畳、', '畳 約40枚分'), '出典：MSDマニュアル家庭版「酸素と二酸化炭素の交換」、Wikipedia（英語）「Lung」'),
 'r12': D_(12, 'つばの量', '口', ('saliva1.jpg', 'pet1.jpg'), '五百', [('およそ一リットル', '1日 約1〜1.5L')], [('つばは', '飲みこみやすく ばい菌から守る'), ('そのほとんど', 'ほとんど 自分で飲みこんでいる')], ('五百', '500mLのペットボトル 2〜3本'), '出典：MSDマニュアル、Wikipedia（英語）「Saliva」（目安）'),
 'r11': D_(11, '神経の信号の速さ', '神経', ('neuron1.jpg', 'myelin1.jpg'), 'その信号', [('秒速', '最速 秒速約120m'), ('時速に', '時速 約430km')], [('熱いもの', '熱い！ 思わず手を引く'), ('だから', '熱いと感じる前に 手が動く')], ('新幹線', '新幹線より速い'), '出典：Wikipedia（英語）「Nerve conduction velocity」'),
 'r10': D_(10, '心臓', '血液', ('heart1.jpg', 'bath1.jpg'), '家のお風呂', [('およそ十万回', '1日 約10万回'), ('一日に直す', '1日 約7,000L')], [('一回に', '1回 約70mL')], ('家のお風呂', 'お風呂（200L）約35杯分'), '出典：Wikipedia（英語）「Cardiac output」（安静時の目安で計算）'),
 'r9': D_(9, '血液がひと回りする時間', '血液', ('circ1.jpg', 'heart2.jpg'), 'その時間', [('およそ一分', '休んでいるとき 約1分'), ('全身の', '全身の血液 約5L')], [('心臓から', '心臓 → 全身 → 心臓')], None, '出典：Wikipedia（英語）「Circulatory system」（安静時の目安）'),
 'r8': D_(8, '赤血球がつくられる速さ', '血液', ('bone1.jpg', 'rbc1.jpg'), '一秒間', [('一秒間', '1秒に 約240万個'), ('一日に直す', '1日 約2,000億個')], [('骨髄', '骨の中の「骨髄」でつくる'), ('古くなった', '約120日で 入れかわる')], None, '出典：Wikipedia（英語）「Red blood cell」'),
 'r7': D_(7, '脳の食いしん坊ぶり', '脳', ('brain1.jpg', 'brain2.jpg'), 'それなのに', [('二パーセント', '重さは 体重の約2%'), ('二十パーセント', 'エネルギーの 約20%')], [('大人で', '大人で 約1.3kg'), ('考えごと', '休んでいても ずっと働く')], None, '出典：Raichle & Gusnard 2002（PNAS）ほか'),
 'r6': D_(6, '脳の神経細胞の数', '脳', ('purk1.jpg', 'purk2.jpg'), 'しかも', [('八百六十', '約860億個')], [('地球の人口', '地球の人口（約82億人）の 約10倍'), ('しかも', '1つが 数千個とつながる')], None, '出典：Azevedo ほか 2009（J. Comp. Neurol.）'),
 'r5': D_(5, '細胞の中のDNA', '細胞', ('dna1.jpg', 'rand1.jpg'), 'くらべると', [('百分の一', '細胞 約0.01mm'), ('まっすぐ', 'のばすと 約2m')], [('設計図', '体の設計図が たたまれて入る')], ('くらべると', 'ランドセルに 60kmの糸'), '出典：Wikipedia（英語）「Human genome」（約2mは目安。たとえは長さの比で計算）'),
 'r4': D_(4, '肝臓の元に戻る力', '肝臓', ('liver3.jpg', 'liver2.jpg'), 'この肝臓', [('およそ一・二', '重さ 約1.2〜1.5kg'), ('七割', '約7割 切り取っても')], [('数か月', '数か月で ほぼ元の大きさ'), ('人の臓器', 'とても めずらしい力')], None, '出典：Michalopoulos 2007（J. Cell. Physiol.）、MSDマニュアル'),
 'r3': D_(3, '体の細胞の数', '細胞', ('rbc3.jpg', 'rbc1.jpg'), 'ところが', [('およそ三十兆', '約30兆個'), ('八十四', 'うち 約84%が赤血球')], [('二〇一六', '2016年の研究（体重70kg）'), ('六個', '6個のうち 5個が赤血球')], None, '出典：Sender, Fuchs & Milo 2016（PLoS Biology）'),
 'r2': D_(2, '体の中の細菌の数', '細菌', ('ecoli1.jpg', 'ecoli2.jpg'), '昔は', [('およそ三十八', '約38兆個'), ('全部の重さ', '全部で 約200g')], [('さっきの', '体の細胞（約30兆個）と ほぼ同じ'), ('昔は', '「10倍」は まちがい → 約1対1')], None, '出典：Sender, Fuchs & Milo 2016（PLoS Biology）'),
}
SP['r2']['facts'].append(('数で数える', '数なら 体の半分くらいは細菌'))
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]; same = sp['ph'][0] == sp['ph'][1]
        u = t / max(tsw, 1) if t < tsw else (t - tsw) / max(Tt - tsw, 1)
        if p in CARD: im = cardscene(p, u)
        else:
            z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
            if same and t >= tsw: z = dict(z0=1.4, z1=1.55, cx0=0.6, cx1=0.62, cy0=0.4, cy1=0.42)
            im = base(p, t if t < tsw else t - tsw, tsw if t < tsw else Tt - tsw, 0.85, **z)
        shade_left(im, 0.9)
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs: t0, txt = bs[-1]; bigtxt(im, txt, 360, appear(t, t0, 0.4), 92 if len(txt) < 11 else 74 if len(txt) < 15 else 60, ACC)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs: t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=560, size=54 if len(txt) < 16 else 44)
        if sp['hum']: th = at(key, sp['hum'][0], pre); humanbar(im, sp['hum'][1], appear(t, th, 0.5))
        rankhead(im, sp['no'], sp['name'], sp['tag'], t)
        cap = credit(p) + ('　' + NOTEPH[p] if p in NOTEPH else '')
        return finish(im, caption=cap, src=sp['src'])
    return fn
# ---------- その他の場面 ----------
def kmline(im, x0, y, wmax, frac, a, col=ACC, lab=''):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x0, y - 22, x0 + wmax, y + 22), 22, fill=(255, 255, 255, int(40 * a)))
    if frac > 0.002: d.rounded_rectangle((x0, y - 22, x0 + max(44, wmax * frac), y + 22), 22, fill=col + (int(240 * a),))
    if lab: alpha_text(im, (x0 + max(44, wmax * frac) + 20, y), lab, Fo(46), WHITE, a, anchor='lm', sw=3)
def s_hook(t, Tt, gt, pre):
    tn = at('hook', 'よく聞く', pre); tc = at('hook', 'じつは', pre); ta = at('hook', '答えは', pre)
    if t < 0.3:
        im = base('earth1.jpg', 2, 3, 0.9, z0=1.3, z1=1.3); ctext(ImageDraw.Draw(im), (W / 2, 200), '本当？', Fo(140), ACC, sw=6); return finish(im)
    if t < tn:
        im = base('earth1.jpg', t, tn, 0.85, z0=1.0, z1=1.15, cx0=0.62, cx1=0.6); shade_left(im, 0.95)
        alpha_text(im, (90, 260), '体の血管を 全部つなぐと', Fo(84), WHITE, appear(t, 0.3, 0.3), anchor='lm', sw=4)
        alpha_text(im, (90, 450), '地球 2周半？', Fo(170), ACC, appear(t, at('hook', '地球', pre), 0.3), anchor='lm', sw=6)
        return finish(im, credit('earth1.jpg') + '　' + NOTEPH['earth1.jpg'])
    if t < ta:
        im = base('heart2.jpg', t - tn, ta - tn, 0.75, z0=1.0, z1=1.12) if False else cardscene('heart2.jpg', (t - tn) / 6, (30, 18, 20)); shade_left(im, 0.95)
        alpha_text(im, (90, 300), 'よく聞く この数字', Fo(84), WHITE, appear(t, tn), anchor='lm', sw=4)
        alpha_text(im, (90, 470), 'じつは 100年前の', Fo(96), ACC, appear(t, tc), anchor='lm', sw=4)
        alpha_text(im, (90, 620), 'ある計算から', Fo(96), ACC, appear(t, tc + 0.8), anchor='lm', sw=4)
        return finish(im, credit('heart2.jpg') + '　心臓のイラスト')
    im = base('earth1.jpg', t - ta, Tt - ta, 0.55, z0=1.15, z1=1.25, blur=2); shade_left(im, 0.9)
    alpha_text(im, (90, 380), '本当の長さは？', Fo(130), WHITE, appear(t, ta - 1.5), anchor='lm', sw=5)
    alpha_text(im, (90, 560), '答えは 最後の1位で', Fo(72), CY, appear(t, ta), anchor='lm', sw=3)
    return finish(im, credit('earth1.jpg'))
GRID = [('xray1.jpg', 20), ('stom1.jpg', 19), ('bike1.jpg', 18), ('smell1.jpg', 17), ('bone1.jpg', 16), ('skin2.jpg', 15), ('villi1.jpg', 14), ('tatami1.jpg', 13), ('pet1.jpg', 12), ('neuron1.jpg', 11),
        ('heart2.jpg', 10), ('bath1.jpg', 9), ('rbc1.jpg', 8), ('brain1.jpg', 7), ('purk1.jpg', 6), ('dna1.jpg', 5), ('tennis1.jpg', 4), ('rbc3.jpg', 3), ('ecoli1.jpg', 2), ('earth1.jpg', 1)]
GRID[16] = ('myelin1.jpg', 4)
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH: _TH[k] = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.05, over=1.0).copy()
    return _TH[k]
def s_title(t, Tt, gt, pre):
    tj = at('title', '順位は', pre); ts = at('title', '数字は', pre)
    im = R.darkbg(W, H, (30, 16, 22)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, 0.1 + i * 0.06, 0.3)
        if a <= 0: continue
        x = 45 + (i % 5) * 370 + 20; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.45), (x, y), Image.new('L', (tw, tht), int(255 * a)))
    alpha_text(im, (W / 2, 360), '人体の不思議', Fo(160), WHITE, appear(t, 0.6), sw=6)
    alpha_text(im, (W / 2, 560), '20選', Fo(170), ACC, appear(t, 1.0), sw=6)
    alpha_text(im, (W / 2, 740), '体の中の ありえない数字', Fo(72), CY, appear(t, at('title', '体の中', pre)), sw=3)
    if t > tj: alpha_text(im, (W / 2, 870), '順位は おどろきの大きさで決めた目安', Fo(52), WHITE, appear(t, tj), sw=3)
    if t > ts: alpha_text(im, (W / 2, 960), '数字は 研究・公的な資料から（出典は画面の左下と説明欄）', Fo(38), GREY, appear(t, ts), sw=2)
    return finish(im)
def s_rh(key):
    cfg = {'rh1': ('rbc3.jpg', 'この先', 'まだ ウォーミングアップ', '地球の人口の 10倍の数字が…'), 'rh2': ('neuron1.jpg', '体の中', 'TOP 10', '血液と脳の とんでもない数字'),
           'rh3': ('ecoli2.jpg', 'ここから先', 'TOP 5', '目に見えない 小さな世界へ')}[key]
    def fn(t, Tt, gt, pre):
        im = base(cfg[0], t, Tt, 0.45, z0=1.1, z1=1.25, blur=3)
        if key == 'rh1':
            alpha_text(im, (W / 2, 380), cfg[2], Fo(100), WHITE, appear(t, 0.1), sw=4)
            alpha_text(im, (W / 2, 600), cfg[3], Fo(84), ACC, appear(t, at(key, cfg[1], pre)), sw=4)
        else:
            alpha_text(im, (W / 2, 420), cfg[2], BE(300), ACC, appear(t, 0.1, 0.4), sw=0)
            alpha_text(im, (W / 2, 700), cfg[3], Fo(84), WHITE, appear(t, at(key, cfg[1], pre)), sw=4)
        return finish(im, credit(cfg[0]))
    return fn
def s_quiz(t, Tt, gt, pre):
    th = at('quiz', '体の血管', pre); tq = at('quiz', '本当に', pre)
    im = base('earth1.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    alpha_text(im, (W / 2, 400), 'だれもが聞いたことがある あの数字', Fo(64), WHITE, appear(t, at('quiz', 'だれもが', pre)), sw=3)
    a = appear(t, th)
    if a > 0:
        box(im, 360, 520, 1200, 330, a, col=CY); alpha_text(im, (W / 2, 610), '体の血管を 全部つなぐと', Fo(60), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 740), '本当に 地球2周半？', Fo(96), ACC, appear(t, tq), sw=0)
    return finish(im, credit('earth1.jpg'))
def s_r1(t, Tt, gt, pre):
    t2 = at('r1', '本や', pre); t3 = at('r1', 'ところが', pre); t4 = at('r1', 'およそ百年', pre)
    im = base('earth1.jpg', t, Tt, 0.8, z0=1.0, z1=1.12, cx0=0.62, cx1=0.6); shade_left(im, 0.95)
    rankhead(im, 1, '血管の長さ', '血管', t)
    alpha_text(im, (90, 360), '約10万km ＝ 地球2周半', Fo(88), ACC, appear(t, at('r1', 'およそ十万', pre)), anchor='lm', sw=4)
    if t > t2 and t < t3: fact(im, '本やテレビで よく聞く数字', appear(t, t2), y=560)
    if t > t3: fact(im, 'もとをたどると…', appear(t, t3), y=560)
    if t > t4: alpha_text(im, (90, 760), '約100年前の ある学者の計算', Fo(76), WHITE, appear(t, t4), anchor='lm', sw=4)
    return finish(im, credit('earth1.jpg') + '　' + NOTEPH['earth1.jpg'], src='出典：Poole ほか 2020（Comp. Biochem. Physiol. A）、Krogh の計算（1920年代）')
def s_r1b(t, Tt, gt, pre):
    t1 = at('r1b', 'しかも', pre); t2 = at('r1b', '最近の', pre); t3 = at('r1b', '数字を', pre); t4 = at('r1b', 'いちばん有名', pre)
    im = R.darkbg(W, H, (30, 18, 22)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    rankhead(im, 1, '血管の長さ', '血管', 5.0)
    alpha_text(im, (W / 2 - 400, 300), '100年前の計算の もと', Fo(56), GREY, appear(t, 0.1), sw=2)
    alpha_text(im, (W / 2 + 420, 300), '最近の研究者は', Fo(56), GREY, appear(t, t2), sw=2)
    rows = [(0.1, '体重', '約143kg', 'ふつうの大人より ずっと大きい', None), (0.8, '筋肉', '50kg', '約23kgが ふつう', None), (t1, '細い血管の数', '2,000本/mm²', '約300本/mm²', None)]
    for i, (tt, lab, v0, v1, _) in enumerate(rows):
        a = appear(t, tt if i < 2 else t1); y = 430 + i * 150
        if a <= 0: continue
        alpha_text(im, (150, y), lab, Fo(48), WHITE, a, anchor='lm', sw=2); alpha_text(im, (560, y), v0, Fo(64), ACC, a, anchor='lm', sw=3)
        b = appear(t, t2 + i * 0.6)
        if b > 0: alpha_text(im, (1120, y), '→ ' + v1, Fo(50 if len(v1) < 12 else 42), CY, b, anchor='lm', sw=2)
    a3 = appear(t, t3)
    if a3 > 0:
        u = ease((t - t3 - 0.8) / 2.5); kmline(im, 150, 930, 1350, 1.0 - 0.8 * u, a3, ACC, '10万km' if u < 0.3 else 'ずっと短いはず')
        alpha_text(im, (150, 860), '今の考え方に直すと', Fo(44), WHITE, a3, anchor='lm', sw=2)
    if t > t4:
        a = appear(t, t4); ImageDraw.Draw(im, 'RGBA').rectangle((0, 300, W, 1000), fill=(14, 10, 14, int(235 * a))); box(im, 260, 360, 1400, 560, a, col=ACC)
        alpha_text(im, (W / 2, 500), 'いちばん有名な 人体の数字は', Fo(70), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 680), '100年前の おおざっぱな計算', Fo(92), ACC, appear(t, t4 + 1.0), sw=0)
    return finish(im, src='出典：Poole ほか 2020「August Krogh: Muscle capillary function and oxygen delivery」（バーはイメージ）')
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (30, 16, 22)).copy()
    alpha_text(im, (W / 2, 110), 'トップ5を ふりかえると', Fo(80), WHITE, appear(t, 0.1), sw=3)
    items = [('5位 DNA', 'dna1.jpg', '細胞1つに', '2m', '細胞一つ'), ('4位 肝臓', 'liver3.jpg', '7割切っても', '元に戻る', '七割'), ('3位 細胞', 'rbc3.jpg', '6個に5個が', '赤血球', '三十兆'),
             ('2位 細菌', 'ecoli1.jpg', '体の細胞と', 'ほぼ同じ 38兆', 'それと'), ('1位 血管', 'earth1.jpg', '地球2周半は', '100年前の計算', 'そして')]
    for i, (nm, ph, lab, val, cue) in enumerate(items):
        a = appear(t, at('cmp', cue, pre), 0.5)
        if a <= 0: continue
        x = 50 + i * 368; y = 220; tw, th = 340, 340
        src = cardimg(ph, tw, th) if ph in CARD else thumb(ph, tw, th)
        tile = Image.new('RGB', (tw, th), (245, 246, 250)); tile.paste(src, ((tw - src.width) // 2, (th - src.height) // 2))
        im.paste(Image.blend(Image.new('RGB', (tw, th)), tile, a), (x, y + int((1 - a) * 30)))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=(ACC if i == 4 else (200, 205, 215)) + (int(255 * a),), width=4)
        alpha_text(im, (x + tw / 2, y + th + 55), nm, Fo(46), WHITE, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 130), lab, Fo(38), GREY, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 200), val, Fo(44 if len(val) < 8 else 36), ACC, a, sw=2)
    return finish(im, src='写真：各順位の場面と同じ（クレジットは説明欄）')
def s_why(t, Tt, gt, pre):
    im = base('rbc1.jpg', t, Tt, 0.45, z0=1.1, z1=1.3, blur=2); shade_left(im, 0.8)
    t1 = at('why', '一秒に', pre); t2 = at('why', '一分で', pre); t3 = at('why', '何もして', pre)
    alpha_text(im, (90, 200), 'いま この瞬間も', Fo(84), WHITE, appear(t, 0.1), anchor='lm', sw=4)
    if t > t1:
        a = appear(t, t1); n = int(2_400_000 * max(0, t - t1)); box(im, 70, 300, 1000, 200, a, col=ACC)
        alpha_text(im, (110, 360), 'この場面のあいだに 体でつくられた赤血球（目安）', Fo(36), GREY, a, anchor='lm', sw=0)
        alpha_text(im, (110, 440), f'{n:,} 個', Fo(80), ACC, a, anchor='lm', sw=0)
    if t > t2: fact(im, '1分で 血液が全身をひと回り', appear(t, t2), y=620, size=54)
    if t > t3: alpha_text(im, (90, 820), '体は 休まず 働きつづけている', Fo(72), WHITE, appear(t, t3), anchor='lm', sw=4)
    return finish(im, credit('rbc1.jpg') + '　' + NOTEPH['rbc1.jpg'], src='1秒に約240万個として計算（目安）')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre)
    if t < tq:
        im = base('earth1.jpg', t, tq, 0.7, z0=1.1, z1=1.3); shade_left(im, 0.95)
        alpha_text(im, (90, 300), '体の血管 地球2周半は', Fo(80), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 470), '100年前の', Fo(110), ACC, appear(t, 0.9), anchor='lm', sw=5)
        alpha_text(im, (90, 620), 'おおざっぱな計算', Fo(110), ACC, appear(t, 1.5), anchor='lm', sw=5)
        if t > at('outro', 'だれかに', pre): alpha_text(im, (90, 780), 'だれかに 教えたくなった？', Fo(56), CY, appear(t, at('outro', 'だれかに', pre)), anchor='lm', sw=3)
        return finish(im, credit('earth1.jpg'))
    im = R.darkbg(W, H, (24, 16, 20)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 210 + (i // 5) * 205; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), 'あなたが いちばん おどろいたのは？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 1020), '番号で コメントしてね', Fo(56), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('rbc1.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.3, 0.5)]
for k in ['r20', 'r19', 'r18', 'r17', 'r16', 'rh1', 'r15', 'r14', 'r13', 'r12', 'r11', 'rh2', 'r10', 'r9', 'r8', 'r7', 'r6', 'rh3', 'r5', 'r4', 'r3', 'r2', 'quiz', 'r1', 'r1b']:
    fn = s_rh(k) if k.startswith('rh') else s_quiz if k == 'quiz' else s_r1 if k == 'r1' else s_r1b if k == 'r1b' else s_rank(k)
    ORDER.append((k, fn, 0.35 if k != 'r1b' else 0.2, 1.2 if k == 'quiz' else 0.5 if k != 'r1' else 0.2))
ORDER += [('cmp', s_cmp, 0.4, 0.6), ('why', s_why, 0.3, 0.6), ('outro', s_outro, 0.3, 1.0)]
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
        only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
        for k, fn, pre, off, Tt in P:
            if only and k not in only: continue
            for j, u in enumerate((0.15, 0.4, 0.65, 0.92)):
                fn(Tt * u, Tt, off + Tt * u, pre).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', total); sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == 'scene':
        k0 = sys.argv[3]; e = [x for x in P if x[0] == k0][0]; f0 = int(round(e[3] * 30)); f1 = int(round((e[3] + e[4]) * 30))
        p = R.writer(f'{G}/scene_{k0}.mp4', W, H)
        for i in range(f0, f1): p.stdin.write(e[1](i / 30 - e[3], e[4], i / 30, e[2]).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); print('scene', k0, f0, f1); sys.exit()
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
