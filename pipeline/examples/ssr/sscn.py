"""最強生物ランキング20：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/ssr'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 92, 72); CY = (120, 220, 255); WHITE = (245, 246, 250)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（順位は記録をもとにした目安。「人間なら」は単純な比例計算）'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/cand/meta.json'))
def credit(name):
    m = _M[name]; a = re.sub(r'\s+', ' ', m['artist']).strip().replace(' from ', '／')[:28]; lic = m['lic'].replace('Public domain', 'パブリックドメイン')
    return f'写真：{a}（{lic}）' if a else f'写真：Wikimedia Commons（{lic}）'
NOTEPH = {'mite3.jpg': '写真は別の種類のダニ（イメージ）', 'orib1.jpg': '写真はササラダニの仲間（別の種）', 'orib2.jpg': '写真はササラダニの仲間（別の種）',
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
    human(d, 120, y0 + 140, 120, a); alpha_text(im, (200, y0 + 52), '人間なら', Fo(36), (255, 210, 200), a, anchor='lm', sw=0)
    alpha_text(im, (200, y0 + 112), s, Fo(58), WHITE, a, anchor='lm', sw=0)
# ---------- 各順位 ----------
SP = {
 'r20': dict(no=20, name='ヒグマ', tag='速さ', ph=('bear1.jpg', 'bear2.jpg'), sw='自動車', big=[('時速', '時速 約56km'), ('重いのに', '重いのに 速い')], facts=[('体重は', '体重 500kgをこえることも'), ('自動車', '町を走る車と 同じくらい')], hum=None, src='出典：ブリタニカ国際大百科事典「grizzly bear」、WWFカナダ'),
 'r19': dict(no=19, name='イリエワニ', tag='かむ力', ph=('croc1.jpg', 'croc2.jpg'), sw='これは', big=[('およそ、一万', 'かむ力 16,460N'), ('重さに', '約1.7トンで 押しつぶす力')], facts=[('これは', '測った動物で いちばん強い記録'), ('でも、体も', '体の大きさあたりでは 19位')], hum=None, src='出典：Erickson ほか 2012（PLoS ONE）、ナショナル ジオグラフィック'),
 'r18': dict(no=18, name='チーター', tag='速さ', ph=('cheetah1.jpg', 'cheetah2.jpg'), sw='ただし', big=[('時速百四', '時速 104km')], facts=[('陸の上', '陸でいちばん速い動物'), ('高速道路', '高速道路の車を 追いぬける'), ('全力で', '全力は 数百mだけ')], hum=None, src='出典：Wikipedia（英語）「Cheetah」（信頼できる最高記録 104km/h）'),
 'r17': dict(no=17, name='ラーテル', tag='守り', ph=('ratel2.jpg', 'ratel2.jpg'), sw='毒ヘビ', big=[('首のまわり', '首の皮 厚さ約6mm')], facts=[('しかも', '皮がゆるく かまれても反撃'), ('毒ヘビ', '毒ヘビの毒に ある程度強い'), ('体は小さく', 'ライオンにも 立ち向かう')], hum=None, src='出典：サンディエゴ動物園「Ratel」、IFAW「Honey badgers」'),
 'r16': dict(no=16, name='ハヤブサ', tag='速さ', ph=('falcon2.jpg', 'falcon1.jpg'), sw='ただし', big=[('時速三百', '急降下 時速389km')], facts=[('新幹線より', '新幹線より 速い'), ('ただし', 'この数字には 異論もある'), ('それでも', '世界最速の鳥')], hum=None, src='出典：ギネス世界記録「Fastest bird (diving)」（389km/h の測定に異論あり）'),
 'r15': dict(no=15, name='ハチドリ', tag='エンジン', ph=('hummer2.jpg', 'hummer1.jpg'), sw='心臓は', big=[('つばさを', '1秒に 60〜80回 はばたく'), ('心臓は', '心臓 1分に 約1,260回')], facts=[('体重は', '体重 わずか数g'), ('人間の', '人間の 15倍以上の速さ')], hum=None, src='出典：American Bird Conservancy、BBC Science Focus'),
 'r14': dict(no=14, name='キョクアジサシ', tag='持久力', ph=('tern1.jpg', 'tern2.jpg'), sw='その距離', big=[('その距離', '1年で 7万km以上'), ('一生', '一生で 月まで3往復')], facts=[('体重、', '体重 約100g'), ('北極', '北極の近く ⇔ 南極の近く'), ('地球を', '地球 ほぼ2周ぶん')], hum=None, src='出典：Egevang ほか 2010（PNAS）の報道（phys.org）'),
 'r13': dict(no=13, name='オオソリハシシギ', tag='持久力', ph=('godwit1.jpg', 'godwit2.jpg'), sw='かかった', big=[('その距離', '無着陸 13,560km'), ('かかった', '11日と1時間 飛びつづけた')], facts=[('二〇二二', '2022年 アラスカ → タスマニア'), ('そのあいだ', '一度も 降りずに')], hum=None, src='出典：ギネス世界記録（2022年の記録）'),
 'r12': dict(no=12, name='ワモンゴキブリ', tag='速さ', ph=('roach1.jpg', 'roach1.jpg'), sw='人間の', big=[('一・五メートル', '1秒に 1.5m'), ('体の長さの', '体の長さの 約50倍')], facts=[], hum=('人間の大きさ', '時速 約300km（新幹線なみ）'), src='出典：Full & Tu 1991（ナショナル ジオグラフィックほか）'),
 'r11': dict(no=11, name='カブトムシ', tag='力', ph=('beetle1.jpg', 'beetle2.jpg'), sw='体重の三十', big=[('八百五十', '「850倍」は 言いすぎ'), ('背負えたのは', '実験では 体重の100倍まで')], facts=[('しかも', 'そのときは ほとんど動けない'), ('体重の三十', '30倍なら 30分 歩けた')], hum=('それでも', '2トンを背負って 歩く'), src='出典：Kram 1996（J. Exp. Biol.）の報道（Discover誌）'),
 'r10': dict(no=10, name='ツムギアリ', tag='力', ph=('weaver1.jpg', 'weaver2.jpg'), sw='このアリ', big=[('体重の、百倍', '体重の 100倍を くわえて持ち上げ')], facts=[('木の上', '葉っぱをつなげて 巣を作る')], hum=('人間なら', '6トン（ゾウ1頭）を 口で'), src='出典：CBC News・Popular Science（2010年の写真コンテスト）'),
 'r9': dict(no=9, name='ノミ', tag='ジャンプ', ph=('flea1.jpg', 'flea2.jpg'), sw='それなのに', big=[('高さ、', '高さ 約20cm／横 30cm以上'), ('体の長さの、およそ百', '体の長さの 約100倍')], facts=[('体の長さは', '体の長さ 約3mm')], hum=('人間なら', 'ひと跳びで 約170m先まで'), src='出典：A-Z Animals「How high and far can fleas jump」（目安）'),
 'r8': dict(no=8, name='テッポウエビ', tag='衝撃', ph=('pistol1.jpg', 'pistol2.jpg'), sw='そのときの', big=[('二百十八', '音の大きさ 218デシベル'), ('数千度', '泡の中は 一瞬 数千℃')], facts=[('片方の', 'ハサミを閉じると 泡がつぶれる'), ('この音と', '音と衝撃で 魚を気絶させる')], hum=None, src='出典：Mental Floss・Today I Found Out（温度は推定で、資料により差がある）'),
 'r7': dict(no=7, name='アワフキムシ', tag='ジャンプ', ph=('frog2.jpg', 'frog1.jpg'), sw='跳ぶ瞬間', big=[('高さ、', '高さ 70cm'), ('重力の', '重力の 約400倍がかかる')], facts=[('体の長さ、', '体の長さ 約6mm'), ('体の長さの、百', '体の長さの 100倍以上'), ('昆虫の', '昆虫で いちばん高い記録')], hum=None, src='出典：ギネス世界記録「Highest jump by an insect」、Burrows 2003（Nature）'),
 'r6': dict(no=6, name='ハンミョウの仲間', tag='速さ', ph=('tiger1.jpg', 'tiger2.jpg'), sw='オーストラリア', big=[('百七十一', '1秒に 体の長さの171倍')], facts=[('道の上', '道の上を すばやく走る虫'), ('オーストラリア', 'オーストラリアの種の記録')], hum=('人間なら', '時速 約1,050km（旅客機より速い）'), src='出典：Merritt 1999（フロリダ大学「Book of Insect Records」）'),
 'r5': dict(no=5, name='シャコ', tag='パンチ', ph=('mantis1.jpg', 'mantis2.jpg'), sw='その力は', big=[('秒速', 'パンチ 秒速23m（時速約80km）'), ('その力は', '力 約1,500N')], facts=[('エビに', 'エビに似た 海の生き物'), ('自分の', '体重の 2,500倍以上'), ('貝のから', '貝のからも 一撃')], hum=None, src='出典：Patek ほか（デューク大学 Patek 研究室）、UCバークレー 2004'),
 'r4': dict(no=4, name='クマムシ', tag='たえる力', ph=('tardi1.jpg', 'tardi2.jpg'), sw='マイナス', big=[('宇宙の真空', '宇宙の真空に 10日'), ('マイナス', '−272℃ 〜 149℃（乾いた状態）'), ('人間が、命', '放射線 人間の約1,000倍')], facts=[('体の長さ、', '体の長さ 1mmもない'), ('二〇〇七', '2007年 人工衛星で宇宙へ'), ('半分が', '5,000グレイで 半分が生存')], hum=None, src='出典：ESA（欧州宇宙機関）、Wikipedia（英語）「Environmental tolerance in tardigrades」'),
 'r3': dict(no=3, name='パラタルソトムス', tag='速さ', ph=('mite3.jpg', 'mite3.jpg'), sw='走る速さ', big=[('三百二十二', '1秒に 体の長さの322倍')], facts=[('カリフォルニア', '体の長さ 0.7mmのダニ'), ('測られた中で', '体の大きさあたり 最速')], hum=('人間なら', '時速 約2,100km（音より速い）'), src='出典：Wikipedia（英語）「Paratarsotomus macropalpis」（Rubin ほか 2016）'),
 'r2': dict(no=2, name='オンソファガス・タウルス', tag='力', ph=('dung1.jpg', 'dung2.jpg'), sw='この虫を', big=[('なんと', '体重の 1,141倍を引っぱる')], facts=[('フンコロガシ', 'フンコロガシの仲間（約1cm）'), ('昆虫の中で', '昆虫で 最強の力持ち')], hum=('体重七十', '体重70kgの人が 80トン'), src='出典：Knell ほか（ロンドン大学クイーン・メアリー校の発表、ScienceDaily 2010）'),
 'r1': dict(no=1, name='アーケゴゼテス', tag='力', ph=('orib1.jpg', 'orib2.jpg'), sw='体を地面', big=[('およそ千百', '体重の 約1,180倍'), ('フンコロガシの記録', 'フンコロガシ超え')], facts=[('土の中', 'ササラダニの仲間（土の中）'), ('体の大きさあたりで', '地球最強の力持ちは ダニ')], hum=None, src='出典：Heethoff & Koerner 2007（J. Exp. Biol.）、Wikipedia（英語）「Archegozetes longisetosus」'),
}
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]
        z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
        if p == 'mite3.jpg': z = dict(z0=1.0, z1=1.2, cx0=0.5, cx1=0.48, cy0=0.5, cy1=0.45) if t < tsw else dict(z0=1.5, z1=1.7, cx0=0.48, cx1=0.48, cy0=0.45, cy1=0.45)
        if p == 'roach1.jpg' and t >= tsw: z = dict(z0=1.6, z1=1.8, cx0=0.62, cx1=0.62, cy0=0.35, cy1=0.35)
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
def s_hook(t, Tt, gt, pre):
    tz = at('hook', 'ゾウ', pre); tb = at('hook', '体の大きさ', pre); ta = at('hook', '答えは', pre)
    if t < 0.3:
        im = base('orib1.jpg', 2, 3, 0.9, z0=1.3, z1=1.3); ctext(ImageDraw.Draw(im), (W / 2, 200), '1位は？', Fo(140), ACC, sw=6); return finish(im)
    if t < tz:
        im = base('orib1.jpg', t, tz, 0.85, z0=1.05, z1=1.3, cx0=0.5, cx1=0.55); shade_left(im, 0.9)
        alpha_text(im, (90, 300), '体重の', Fo(110), WHITE, appear(t, 0.3, 0.3), anchor='lm', sw=4)
        alpha_text(im, (90, 470), '1,180倍', Fo(220), ACC, appear(t, 0.5, 0.3), anchor='lm', sw=6)
        return finish(im, credit('orib1.jpg') + '　' + NOTEPH['orib1.jpg'])
    if t < tb:
        im = base('bear2.jpg', t - tz, tb - tz, 0.8, z0=1.0, z1=1.1); shade_left(im, 0.9)
        alpha_text(im, (90, 300), '地球最強の力持ちは', Fo(80), WHITE, appear(t, tz - 0.6), anchor='lm', sw=4)
        alpha_text(im, (90, 460), 'ゾウでも クマでもない', Fo(100), ACC, appear(t, tz), anchor='lm', sw=4)
        return finish(im, credit('bear2.jpg'))
    im = base('dung1.jpg', t - tb, Tt - tb, 0.8, z0=1.0, z1=1.15); shade_left(im, 0.9)
    alpha_text(im, (90, 300), '体の大きさあたりで', Fo(84), WHITE, appear(t, tb), anchor='lm', sw=4)
    alpha_text(im, (90, 450), '本当の最強は？', Fo(120), ACC, appear(t, tb + 0.6), anchor='lm', sw=5)
    if t > ta: alpha_text(im, (90, 620), '答えは 最後に', Fo(64), CY, appear(t, ta), anchor='lm', sw=3)
    return finish(im, credit('dung1.jpg'))
GRID = [('bear1.jpg', 20), ('croc1.jpg', 19), ('cheetah1.jpg', 18), ('ratel2.jpg', 17), ('falcon2.jpg', 16), ('hummer2.jpg', 15), ('tern1.jpg', 14), ('godwit1.jpg', 13), ('roach1.jpg', 12), ('beetle1.jpg', 11),
        ('weaver1.jpg', 10), ('flea1.jpg', 9), ('pistol1.jpg', 8), ('frog2.jpg', 7), ('tiger1.jpg', 6), ('mantis1.jpg', 5), ('tardi1.jpg', 4), ('mite3.jpg', 3), ('dung1.jpg', 2), ('orib1.jpg', 1)]
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH:
        z = 1.3 if name == 'mite3.jpg' else 1.0
        _TH[k] = kb(name, w, h, 0, z0=z, z1=z, cx0=0.6 if z > 1 else 0.5, bright=bright, blue=0.05, over=1.0).copy()
    return _TH[k]
def s_title(t, Tt, gt, pre):
    tc = at('title', '比べるのは', pre); th = at('title', 'もし人間', pre); tj = at('title', '順位は', pre)
    if t < tc:
        im = R.darkbg(W, H, (30, 16, 14)).copy(); tw, tht = 330, 186
        for i, (nm, no) in enumerate(GRID):
            a = appear(t, 0.1 + i * 0.06, 0.3)
            if a <= 0: continue
            x = 45 + (i % 5) * 370 + 20; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.5), (x, y), Image.new('L', (tw, tht), int(255 * a)))
        alpha_text(im, (W / 2, 420), '最強生物ランキング', Fo(150), WHITE, appear(t, 0.6), sw=6)
        alpha_text(im, (W / 2, 610), 'TOP 20', BE(170), ACC, appear(t, 1.0), sw=0)
        alpha_text(im, (W / 2, 780), '実際に測った記録で くらべる', Fo(64), CY, appear(t, at('title', '実際に', pre)), sw=3)
        return finish(im)
    im = R.darkbg(W, H, (22, 26, 40)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 170), '比べるのは 体の大きさあたりの すごさ', Fo(76), WHITE, appear(t, tc), sw=3)
    a = appear(t, tc + 0.6, 0.6)
    if a > 0:
        # 小さな虫 → 人間の大きさに
        u = ease((t - th) / 1.8); hp = 40 + 380 * u
        human(d, 1260, 860, hp, a, (235, 120, 100)); human(d, 1560, 860, 420, a * 0.9)
        d.line((1100, 862, 1760, 862), fill=(200, 205, 215, int(200 * a)), width=3)
        alpha_text(im, (1260, 900), '虫の記録', Fb(36), (235, 140, 120), a, sw=2); alpha_text(im, (1560, 900), '人間', Fb(36), WHITE, a, sw=2)
        alpha_text(im, (110, 470), 'もし 人間と同じ', Fo(76), WHITE, appear(t, th), anchor='lm', sw=3); alpha_text(im, (110, 590), '大きさだったら？', Fo(96), ACC, appear(t, th + 0.4), anchor='lm', sw=4)
    if t > tj: alpha_text(im, (110, 760), '※順位は 記録をもとにした目安', Fo(48), GREY, appear(t, tj), anchor='lm', sw=2)
    return finish(im)
def s_rh(key):
    cfg = {'rh1': ('bg1.jpg', 'ここからは', '体が小さいほど 数字がとんでもない', 'ここまでは 大きな動物'), 'rh2': ('bg2.jpg', '人間の', 'TOP 10', '旅客機より速いもの まで'),
           'rh3': ('bg2.jpg', 'ここから先', 'TOP 5', 'ここから先は 地球の記録')}[key]
    def fn(t, Tt, gt, pre):
        im = base(cfg[0], t, Tt, 0.5, z0=1.1, z1=1.25, blur=3)
        if key == 'rh1':
            alpha_text(im, (W / 2, 300), cfg[3], Fo(84), WHITE, appear(t, 0.1), sw=4)
            alpha_text(im, (W / 2, 520), 'でも ここからは', Fo(96), WHITE, appear(t, at(key, 'でも', pre)), sw=4)
            alpha_text(im, (W / 2, 680), cfg[2], Fo(84), ACC, appear(t, at(key, cfg[1], pre)), sw=4)
        else:
            alpha_text(im, (W / 2, 420), cfg[2], BE(300), ACC, appear(t, 0.1, 0.4), sw=0)
            alpha_text(im, (W / 2, 700), cfg[3], Fo(84), WHITE, appear(t, at(key, cfg[1], pre)), sw=4)
        return finish(im, credit(cfg[0]))
    return fn
def s_quiz(t, Tt, gt, pre):
    th = at('quiz', 'ヒントは', pre)
    im = base('orib2.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    alpha_text(im, (W / 2, 400), 'フンコロガシ（1,141倍）より もっと力持ち', Fo(64), WHITE, appear(t, at('quiz', 'フンコロガシ', pre)), sw=3)
    a = appear(t, th)
    if a > 0:
        box(im, 460, 520, 1000, 330, a, col=CY); alpha_text(im, (W / 2, 590), 'ヒント', Fo(52), CY, a, sw=0)
        alpha_text(im, (W / 2, 700), '第3位と 同じ仲間', Fo(90), WHITE, a, sw=0)
    return finish(im, credit('orib2.jpg'))
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (30, 16, 14)).copy()
    alpha_text(im, (W / 2, 110), 'トップ5を ならべると', Fo(80), WHITE, appear(t, 0.1), sw=3)
    items = [('シャコ', 'mantis1.jpg', 'パンチの力', '体重の2,500倍以上', 'シャコの'), ('パラタルソトムス', 'mite3.jpg', '人間なら', '時速 約2,100km', 'パラタルソ'),
             ('フンコロガシの仲間', 'dung1.jpg', '人間なら', '80トンを引っぱる', 'フンコロガシは'), ('ササラダニの仲間', 'orib1.jpg', 'ふんばる力', '体重の約1,180倍', 'ササラダニは')]
    for i, (nm, ph, lab, val, cue) in enumerate(items):
        a = appear(t, at('cmp', cue, pre), 0.5)
        if a <= 0: continue
        x = 60 + i * 455; y = 220; tw, th = 420, 380
        im.paste(Image.blend(Image.new('RGB', (tw, th)), thumb(ph, tw, th), a), (x, y + int((1 - a) * 30)))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=(ACC if i == 3 else (200, 205, 215)) + (int(255 * a),), width=4)
        alpha_text(im, (x + tw / 2, y + th + 55), nm, Fo(44 if len(nm) < 8 else 36), WHITE, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 130), lab, Fo(40), GREY, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 200), val, Fo(50), ACC, a, sw=2)
    if t > at('cmp', 'どれも', pre): alpha_text(im, (W / 2, 985), 'どれも 人間には まねできない', Fo(64), CY, appear(t, at('cmp', 'どれも', pre)), sw=3)
    return finish(im, src='写真：各順位の場面と同じ（クレジットは説明欄）')
def s_why(t, Tt, gt, pre):
    im = R.darkbg(W, H, (18, 22, 36)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), 'なぜ 小さいほど すごい？', Fo(84), WHITE, appear(t, 0.1), sw=3)
    t1 = at('why', '体の大きさが', pre); t2 = at('why', '体重は', pre); t3 = at('why', 'ところが', pre); t4 = at('why', 'だから', pre); t5 = at('why', 'もし、ダニ', pre)
    a1 = appear(t, t1, 0.6)
    if a1 > 0:   # 立方体（大と半分）
        def cube(cx, by, s, col, a):
            o = s * 0.35
            d.polygon([(cx - s / 2, by), (cx + s / 2, by), (cx + s / 2, by - s), (cx - s / 2, by - s)], fill=col + (int(230 * a),))
            d.polygon([(cx - s / 2, by - s), (cx + s / 2, by - s), (cx + s / 2 + o, by - s - o), (cx - s / 2 + o, by - s - o)], fill=tuple(min(255, c + 40) for c in col) + (int(230 * a),))
            d.polygon([(cx + s / 2, by), (cx + s / 2 + o, by - o), (cx + s / 2 + o, by - s - o), (cx + s / 2, by - s)], fill=tuple(max(0, c - 50) for c in col) + (int(230 * a),))
        cube(420, 640, 320, (90, 150, 210), a1); cube(1000, 640, 160 * ease((t - t1 - 0.3) / 0.8) + 1, (235, 110, 90), a1)
        alpha_text(im, (420, 700), '大きさ 1', Fo(44), WHITE, a1, sw=2); alpha_text(im, (1000, 700), '大きさ 1/2', Fo(44), ACC, a1, sw=2)
    rows = [(t2, '体重（体積）', '1/8 に減る', 790), (t3, '力（筋肉の太さ）', '1/4 にしか減らない', 880)]
    for tt, lab, val, y in rows:
        a = appear(t, tt)
        if a > 0: alpha_text(im, (200, y), lab, Fo(50), GREY, a, anchor='lm', sw=2); alpha_text(im, (760, y), val, Fo(58), WHITE if y < 850 else ACC, a, anchor='lm', sw=2)
    if t > t4:
        a = appear(t, t4); box(im, 1260, 260, 600, 420, a, col=ACC)
        alpha_text(im, (1560, 360), '小さいほど', Fo(60), WHITE, a, sw=0); alpha_text(im, (1560, 470), '体重あたりの力が', Fo(48), WHITE, a, sw=0); alpha_text(im, (1560, 580), '強くなる', Fo(76), ACC, a, sw=0)
    if t > t5:
        a5 = appear(t, t5, 0.5); u5 = ease((t - t5) / 3.0)
        d.rectangle((0, 190, 1255, 1000), fill=(14, 18, 30, int(252 * a5)))
        sz = int(200 + 380 * u5); ph_ = thumb('orib1.jpg', sz, int(sz * 9 / 16))
        im.paste(ph_, (int(610 - sz / 2), int(560 - sz * 9 / 32)), Image.new('L', ph_.size, int(255 * a5)))
        alpha_text(im, (610, 270), 'もし ダニが 人間の大きさなら？', Fo(56), WHITE, a5, sw=3)
        alpha_text(im, (610, 900), '同じ力は とても出せない', Fo(64), ACC, appear(t, t5 + 1.6), sw=3)
        alpha_text(im, (1560, 770), '（大きくなるほど 体重あたりの力は弱くなる）', Fo(30), GREY, appear(t, t5 + 0.8), sw=2)
    return finish(im, src='体積は長さの3乗、筋肉の力は断面積（長さの2乗）に比例するという、単純化した考え方')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre)
    if t < tq:
        im = base('orib1.jpg', t, tq, 0.7, z0=1.1, z1=1.3); shade_left(im, 0.9)
        alpha_text(im, (90, 300), '地球最強の力持ちは', Fo(80), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 450), '体重の1,180倍を支える', Fo(84), ACC, appear(t, 0.8), anchor='lm', sw=4)
        alpha_text(im, (90, 600), '小さなダニ', Fo(130), WHITE, appear(t, 1.6), anchor='lm', sw=5)
        if t > at('outro', 'だれかに', pre): alpha_text(im, (90, 760), 'だれかに 教えたくなった？', Fo(56), CY, appear(t, at('outro', 'だれかに', pre)), anchor='lm', sw=3)
        return finish(im, credit('orib1.jpg') + '　' + NOTEPH['orib1.jpg'])
    im = R.darkbg(W, H, (24, 16, 16)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 210 + (i // 5) * 205; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), 'あなたが 本当に最強だと思うのは？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 1020), '番号で コメントしてね', Fo(56), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('bg1.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.3, 0.5)]
for k in ['r20', 'r19', 'r18', 'r17', 'rh1', 'r16', 'r15', 'r14', 'r13', 'r12', 'r11', 'rh2', 'r10', 'r9', 'r8', 'r7', 'r6', 'rh3', 'r5', 'r4', 'r3', 'r2', 'quiz', 'r1']:
    ORDER.append((k, s_rh(k) if k.startswith('rh') else s_quiz if k == 'quiz' else s_rank(k), 0.35, 1.2 if k == 'quiz' else 0.5))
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
