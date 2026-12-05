"""日本の危険生物20選：本編の場面（python3 kscn.py main [still [keys]] / main 0|1 / main chap）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, GREY, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/kgs'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 84, 64); CY = (120, 220, 255); WHITE = (245, 246, 250)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（順位は被害の数・毒・出会いやすさから決めた目安）'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/ph/meta_inat.json'))
EXTRA = {'hf.jpg': 'Niko Ioannidis（CC BY）', 'hfly.jpg': 'WATANABE Hitoshi（CC BY）', 'hnest.jpg': 'Timur Kalininsky（CC BY）',
         'sh2.jpg': 'Sharkcrew（CC BY-SA 4.0）', 'hb1.jpg': 'Nathan Ruser（CC BY）', 'hb2.jpg': 'WATANABE Hitoshi（CC BY）'}
WHERE = {'hia1.jpg': '写真はアメリカ', 'hia4.jpg': '写真はオーストラリア', 'kat3.jpg': '写真はスペイン領の海', 'kat2.jpg': '写真はニュージーランド',
         'hyx0.jpg': '写真は海外の同じ仲間', 'hyx3.jpg': '写真は海外の同じ仲間', 'sh2.jpg': '写真はメキシコ', 'cha4.jpg': '写真は成虫（ガ）', 'cha3.jpg': '写真は成虫（ガ）',
         'hb1.jpg': '北海道のヒグマ', 'hb2.jpg': '北海道のヒグマ', 'tki5.jpg': '宮城県のツキノワグマ', 'dnx3.jpg': 'マダニの仲間', 'fug5.jpg': 'トラフグ属のフグ', 'fug1.jpg': 'トラフグ属のフグ',
         'hkr0.jpg': '沖縄の海', 'oni3.jpg': '鹿児島の海', 'oni1.jpg': '鹿児島の海'}
def credit(name):
    if name in EXTRA: s = '写真：' + EXTRA[name]
    else:
        a = _M[name]['attr'].replace('&amp;', '&'); m = re.match(r'\(c\) (.*?), some rights reserved \((.*?)\)', a)
        s = '写真：' + (f'{m.group(1)}（{m.group(2)}）' if m else '作者不明（CC0）') + ' iNaturalist'
    if name in WHERE: s += '　' + WHERE[name]
    return s
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(205, 208, 218), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.8, **kw):
    kw.setdefault('blue', 0.06); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC, fill=(8, 10, 16)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
_SL = {}
def shade_left(im, a=1.0):
    k = round(a, 2)
    if k not in _SL:
        g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
        for x in range(0, 1300, 10): gd.rectangle((x, 0, x + 10, H), fill=int(175 * k * (1 - x / 1300) ** 1.3))
        _SL[k] = g
    im.paste((0, 0, 0), (0, 0), _SL[k])
def ladder(im, no, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); x0, y = 1180, 112; step = 34
    for i, n in enumerate(range(20, 0, -1)):
        x = x0 + i * step; r = 13 if n == no else 7
        col = ACC if n == no else ((235, 238, 245) if n > no else (110, 115, 128))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(240 * a),))
    alpha_text(im, (x0 - 30, y), '20位', Fb(26), GREY, a, anchor='rm', sw=2); alpha_text(im, (x0 + 19 * step + 30, y), '1位', Fb(26), GREY, a, anchor='lm', sw=2)
    alpha_text(im, (x0 + 9.5 * step, y + 44), f'あと{no - 1}つ' if no > 1 else 'いよいよ1位', Fb(26), CY, a, sw=2)
_RH = None
def rankhead(im, no, name, tag, t):
    global _RH
    a = appear(t, 0.0, 0.5)
    if _RH is None:
        g = Image.new('L', (W, 280), 0); gd = ImageDraw.Draw(g)
        for i in range(280): gd.line((0, i, W, i), fill=int(200 * (1 - i / 280) ** 1.2))
        _RH = g
    im.paste((0, 0, 0), (0, 0, W, 280), _RH if a > 0.99 else _RH.point(lambda v: int(v * a)))
    alpha_text(im, (60, 100), f'{no}位', Fo(120), ACC, a, anchor='lm', sw=3)
    nx = 60 + Fo(120).getbbox(f'{no}位')[2] + 40
    alpha_text(im, (nx, 82), name, Fo(80 if len(name) < 7 else 64 if len(name) < 9 else 52), WHITE, appear(t, 0.25, 0.5), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); ta = appear(t, 0.45, 0.5); f = Fo(34); tw = f.getbbox(tag)[2]
    d.rounded_rectangle((nx, 140, nx + tw + 36, 194), 12, fill=CY + (int(230 * ta),)); ctext(d, (nx + 18 + tw / 2, 167), tag, f, (10, 20, 30) + (int(255 * ta),))
    ladder(im, no, a)
def bigtxt(im, s, y, a, size=96, col=WHITE, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Fo(size), col, a, anchor='lm', sw=4)
def fact(im, s, a, y=560, size=54, x=70):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a, col=CY); alpha_text(im, (x + 35, y), s, f, WHITE, a, anchor='lm', sw=0)
def guard(im, s, a):
    """身の守り方（下の緑の箱）"""
    if a <= 0.01: return
    GR = (90, 220, 140); f = Fo(50 if len(s) < 20 else 42); d = ImageDraw.Draw(im, 'RGBA'); y0 = 790
    d.rounded_rectangle((50, y0, 50 + f.getbbox(s)[2] + 90, y0 + 160), 24, fill=(10, 50, 30, int(215 * a)), outline=GR + (int(255 * a),), width=4)
    alpha_text(im, (95, y0 + 50), '身の守り方', Fo(36), GR, a, anchor='lm', sw=0)
    alpha_text(im, (95, y0 + 112), s, f, WHITE, a, anchor='lm', sw=0)
def D_(no, name, tag, ph, sw, big, facts, hum, src, z=None): return dict(no=no, name=name, tag=tag, ph=ph, sw=sw, big=big, facts=facts, hum=hum, src=src, z=z)
SP = {
 'r20': D_(20, 'チャドクガ', '毛虫', ('cha4.jpg', 'cha3.jpg'), '幼虫が出る', [('およそ五十万本', '毒の毛 約50万本')], [('ツバキや', 'ツバキ・サザンカの葉にいる'), ('さわらなくても', '飛んだ毛でも かゆくなる'), ('幼虫が出る', '幼虫は 5〜6月・9〜10月')], ('葉の裏', '葉の裏に群れていたら 近づかない'), '出典：神奈川県衛生研究所（幼虫1匹の毒針毛）'),
 'r19': D_(19, 'トビズムカデ', 'ムカデ', ('muk2.jpg', 'muk0.jpg'), '夜に', [('十五センチ', '長さ 約15cmにも')], [('頭の近く', '毒のあごで かみつく'), ('夜に', '夜に動き 家にも入る'), ('かまれると', 'はげしく痛み はれる')], ('くつや', 'くつ・ふとんは ふってから使う'), '出典：名古屋市'),
 'r18': D_(18, 'ガンガゼ', '海・ウニ', ('gan1.jpg', 'gan0.jpg'), '先に毒', [('最大で', 'トゲ 最大 約20cm')], [('岩場', '岩場の海の ウニの仲間'), ('先に毒', '先に毒・刺さると折れやすい'), ('長く続き', '痛みが長く続く')], ('海に入る', 'マリンシューズ・岩のすき間に手を入れない'), '出典：環境省 せとうちネット'),
 'r17': D_(17, 'アカエイ', '海・魚', ('ake2.jpg', 'ake1.jpg'), 'もぐっていると', [('しっぽに', 'しっぽに 毒のトゲ')], [('浅い海や', '浅い海・河口の砂にもぐる'), ('もぐっていると', 'ほとんど見えない'), ('ふんで', '気づかずに ふんでしまう')], ('すり足', '浅い海は すり足で歩く'), '出典：鳥取県'),
 'r16': D_(16, 'セアカゴケグモ', '外来のクモ', ('sea0.jpg', 'sea1.jpg'), '今では', [('一九九五', '1995年 大阪府で発見'), ('四十六', '46都道府県で確認')], [('もともと', 'もとは 外国のクモ'), ('メスの体', 'メス約1cm 背中に赤いもよう'), ('側溝', '側溝・植木ばちの裏にいる')], ('素手', '素手で さわらない'), '出典：大阪府、長野県（2026年9月更新）。確認がないのは青森県'),
 'r15': D_(15, 'ヒアリ', '外来のアリ', ('hia1.jpg', 'hia4.jpg'), '二〇一七', [('二〇一七', '2017年から 171事例')], [('南アメリカ', '南アメリカ生まれの 赤いアリ'), ('毒針', 'やけどのような 痛み'), ('二十の', '20都道府県で 見つかった')], ('見なれない', '赤いアリの群れは さわらず役所へ'), '出典：環境省「ヒアリの確認事例」（2025年度）'),
 'r14': D_(14, 'カツオノエボシ', '海・クラゲの仲間', ('kat3.jpg', 'kat2.jpg'), '刺されると', [('数十メートル', '触手 数十mになることも')], [('青く', '青い風船のような体'), ('ふだんは', 'ふだんは沖 風で海岸へ'), ('電気クラゲ', '別名「電気クラゲ」')], ('浜で', '浜で乾いていても さわらない'), '出典：沖縄県衛生環境研究所'),
 'r13': D_(13, 'ハブクラゲ', '海・クラゲ', ('hkr0.jpg', 'hkr0.jpg'), '二〇二五', [('百九十九', '沖縄の海の被害 199件（2025年）'), ('およそ四割', 'その 約4割がハブクラゲ')], [('とても見えにくく', 'すきとおって 見えにくい'), ('七月と八月', '7〜8月に集中')], ('お酢', 'こすらず お酢をかけて 海から上がる'), '出典：沖縄県「海洋危険生物刺咬症 被害状況（1998〜2025）」'),
 'r12': D_(12, 'オニダルマオコゼ', '海・魚', ('oni3.jpg', 'oni1.jpg'), '背びれ', [('十三本', '毒のトゲ 13本')], [('この写真', 'どこにいるか わかる？'), ('岩にそっくり', '岩にそっくり'), ('突きぬける', 'サンダルも 突きぬける')], ('底の厚い', '浅い海は 底の厚いくつで'), '出典：沖縄県衛生環境研究所', z='oni'),
 'r11': D_(11, 'ヒョウモンダコ', '海・タコ', ('hyx0.jpg', 'hyx3.jpg'), 'かまれると', [('十センチ', '大きさ 10cmもない'), ('テトロドトキシン', 'フグと同じ毒')], [('おこると', 'おこると 青い輪がうかぶ'), ('九州など', '九州などの海で 見つかる')], ('絶対に', 'きれいでも 手でつかまない'), '出典：福岡市'),
 'r10': D_(10, 'ツキヨタケ', '毒キノコ', ('tsu3.jpg', 'tsu2.jpg'), '厚生労働省', [('およそ半分', 'キノコ食中毒の 約半分')], [('秋に', '秋 ブナなどの木に生える'), ('シイタケ', 'シイタケ・ムキタケに似る'), ('暗いところ', '暗いところで 青白く光る')], ('自分で判断', '山のキノコは 自分で判断して食べない'), '出典：仙台市衛生研究所（厚生労働省の統計 2012〜2021年）'),
 'r9': D_(9, 'フグ', '毒をもつ魚', ('fug5.jpg', 'fug1.jpg'), 'そのほとんど', [('テトロドトキシン', '肝臓・卵巣に 強い毒'), ('そのほとんど', 'ほとんどが 家での素人料理')], [('フグの食中毒', '食中毒は 毎年のように起きる'), ('亡くなる人', '亡くなる人が出た年も')], ('釣ったフグ', '釣ったフグは 自分で料理しない'), '出典：厚生労働省「安全なフグを提供しましょう」、鹿児島県'),
 'r8': D_(8, 'ヤマカガシ', '毒ヘビ', ('yam3.jpg', 'yam2.jpg'), '毒の牙', [('一九七三', '1973年 毒があると報告'), ('口の奥', '毒の牙は 口の奥')], [('田んぼ', '田んぼ・川の近くに多い'), ('おとなしく', '昔は 毒がないと思われていた'), ('血が止まり', '血が止まりにくくなる毒')], ('つかまえない', '見つけても つかまえない'), '出典：看護roo!（医療者向け資料）'),
 'r7': D_(7, 'ホホジロザメ', '海・サメ', ('sh2.jpg', 'sh2.jpg'), 'じつは', [('六メートル', '大きさ 約6mにも')], [('じつは', '日本の近くの海にも 記録'), ('北海道から', '北海道〜九州・沖縄・瀬戸内海'), ('ただし', '日本で おそわれるのは まれ')], ('泳がない', 'サメの知らせがあった海は 泳がない'), '出典：鹿児島大学総合研究博物館（2024年の論文）'),
 'r6': D_(6, 'イノシシ', '山・町の近く', ('ino1.jpg', 'ino0.jpg'), 'オスには', [('五十件前後', '人の被害 毎年 約50件前後'), ('六十四件', '2022年度は 64件')], [('山だけで', '町の近くにも 出てくる'), ('オスには', 'するどい きば・人より速い')], ('出会ったら', 'さわがず 走らず ゆっくりはなれる'), '出典：環境省（鳥獣関係の資料 令和6年度）'),
 'r5': D_(5, 'ハブ', '毒ヘビ', ('hab0.jpg', 'hab0.jpg'), '沖縄県で', [('五十五人', '沖縄県 2019年 55人'), ('二十六件', '2025年 26件'), ('二〇〇〇年以降', '2000年以降 亡くなった人なし')], [('一メートル', '1mをこえることも'), ('夜に', '夜 草むら・石垣にひそむ'), ('治療', '治療が進んだ')], ('夜の草むら', '夜の草むらに 入らない'), '出典：沖縄県（ヘビ咬症の資料、ハブ対策）'),
 'r4': D_(4, 'マムシ', '毒ヘビ', ('mam1.jpg', 'mam0.jpg'), '田んぼの', [('三千人', 'かまれる人 年に約3,000人'), ('数人', '亡くなる人 毎年 数人')], [('北海道から', '北海道〜九州 日本中に'), ('田んぼの', 'あぜ道・草むら・石の下'), ('落ち葉', '落ち葉に まぎれる')], ('長ぐつ', '草むらは 長ぐつ・足もとを見る'), '出典：松山赤十字病院 救急カンファレンス資料（人数は推計）'),
 'r3': D_(3, 'マダニ', 'ダニ・病気をうつす', ('dan0.jpg', 'dnx3.jpg'), 'かかった人', [('百九十二人', 'SFTS 2025年 192人（過去最多）'), ('十人に一人', '10人に1人〜3人に1人が 亡くなる')], [('たった数ミリ', '体は たった数ミリ'), ('エスエフ', 'うつす病気「SFTS」')], ('長そで', '長そで・長ズボン 帰ったらダニを確認'), '出典：熊本日日新聞、京都府感染症情報センター'),
 'r2': D_(2, 'クマ', 'ツキノワグマ・ヒグマ', ('tki5.jpg', 'hb1.jpg'), 'ヒグマのオス', [('百五十キロ', 'ヒグマのオス 150〜400kg'), ('二百三十八人', '2025年度 おそわれた人 238人'), ('十三人', '亡くなった人 13人')], [('本州など', '本州など＝ツキノワグマ'), ('北海道に', '北海道＝ヒグマ'), ('どちらも', 'どちらも 過去最多')], ('鈴や', '鈴やラジオで 音を出して歩く'), '出典：環境省（2025年度の速報値、秋田魁新報の報道）、札幌市「ヒグマの生態」'),
}
def oni_circle(im, t, a):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy, r = 990, 560, 400 + 10 * math.sin(t * 3)
    d.ellipse((cx - r, cy - r * 0.85, cx + r, cy + r * 0.85), outline=ACC + (int(255 * a),), width=8)
    alpha_text(im, (cx + r * 0.9, cy - r * 0.85), 'ここ！', Fo(56), ACC, a, sw=3)
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]; same = sp['ph'][0] == sp['ph'][1]
        u0 = t / max(tsw, 1) if t < tsw else (t - tsw) / max(Tt - tsw, 1)
        z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
        if same and t >= tsw: z = dict(z0=1.35, z1=1.5, cx0=0.58, cx1=0.6, cy0=0.45, cy1=0.47)
        if sp['z'] == 'oni' and t < tsw: z = dict(z0=1.0, z1=1.06, cx0=0.5, cx1=0.5, cy0=0.48, cy1=0.48)
        im = base(p, t if t < tsw else t - tsw, tsw if t < tsw else Tt - tsw, 0.88, **z)
        shade_left(im, 0.9)
        if sp['z'] == 'oni' and t < tsw: oni_circle(im, t, appear(t, at(key, '岩にそっくり', pre), 0.4))
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs: t0, txt = bs[-1]; bigtxt(im, txt, 360, appear(t, t0, 0.4), 92 if len(txt) < 11 else 74 if len(txt) < 15 else 58, ACC)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs: t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=560, size=54 if len(txt) < 16 else 44)
        if sp['hum']: th = at(key, sp['hum'][0], pre); guard(im, sp['hum'][1], appear(t, th, 0.5))
        rankhead(im, sp['no'], sp['name'], sp['tag'], t)
        return finish(im, caption=credit(p), src=sp['src'])
    return fn
# ---------- その他の場面 ----------
GRID = [('cha4.jpg', 20), ('muk2.jpg', 19), ('gan1.jpg', 18), ('ake2.jpg', 17), ('sea0.jpg', 16), ('hia1.jpg', 15), ('kat3.jpg', 14), ('hkr0.jpg', 13), ('oni3.jpg', 12), ('hyx0.jpg', 11),
        ('tsu3.jpg', 10), ('fug5.jpg', 9), ('yam3.jpg', 8), ('sh2.jpg', 7), ('ino1.jpg', 6), ('hab0.jpg', 5), ('mam1.jpg', 4), ('dan0.jpg', 3), ('hb1.jpg', 2), ('hf.jpg', 1)]
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH: _TH[k] = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.0, over=1.0).copy()
    return _TH[k]
def s_hook(t, Tt, gt, pre):
    tn = at('hook', 'それは', pre); ta = at('hook', '答えは', pre); tk = at('hook', '今日は', pre)
    if t < 0.3:
        im = base('hf.jpg', 2, 3, 0.95, z0=1.3, z1=1.3, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6); ctext(ImageDraw.Draw(im), (W / 2, 200), '1位は？', Fo(150), ACC, sw=6); return finish(im)
    if t < tk:
        im = base('hb1.jpg', t, tk, 0.88, z0=1.0, z1=1.15, cx0=0.6, cx1=0.58); shade_left(im, 0.95)
        alpha_text(im, (90, 250), '日本で いちばん', Fo(90), WHITE, appear(t, 0.3, 0.3), anchor='lm', sw=4)
        alpha_text(im, (90, 400), '人の命をうばう', Fo(110), WHITE, appear(t, 0.8, 0.3), anchor='lm', sw=5)
        alpha_text(im, (90, 550), '野生の生き物は？', Fo(110), WHITE, appear(t, at('hook', '野生', pre), 0.3), anchor='lm', sw=5)
        if t > tn:
            a = appear(t, tn, 0.3); bigtxt(im, 'クマ ではない', 740, a, 130, ACC, x=90)
        if t > ta: alpha_text(im, (90, 900), '答えは 1位で', Fo(64), CY, appear(t, ta), anchor='lm', sw=3)
        return finish(im, credit('hb1.jpg'))
    im = R.darkbg(W, H, (30, 14, 12)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tk + i * 0.05, 0.3)
        if a <= 0: continue
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.5), (x, y), Image.new('L', (tw, tht), int(255 * a)))
    alpha_text(im, (W / 2, 420), '日本の危険生物', Fo(170), WHITE, appear(t, tk + 0.3), sw=6)
    alpha_text(im, (W / 2, 640), '20選', Fo(190), ACC, appear(t, at('hook', '二十種類', pre)), sw=6)
    return finish(im, '写真：iNaturalist ほか（各順位の場面と説明欄）')
def s_title(t, Tt, gt, pre):
    tj = at('title', '被害の数', pre); tm = at('title', '身の守り方', pre)
    im = R.darkbg(W, H, (30, 14, 12)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.3), (x, y))
    alpha_text(im, (W / 2, 250), '順位の決め方', Fo(110), WHITE, appear(t, 0.1), sw=5)
    items = [('被害の数', '国・県の統計'), ('毒の強さ', ''), ('出会いやすさ', '')]
    for i, (a_, b_) in enumerate(items):
        a = appear(t, tj + i * 0.9, 0.4)
        if a > 0:
            box(im, 260 + i * 480, 400, 440, 170, a, col=CY); alpha_text(im, (480 + i * 480, 485), a_, Fo(60), WHITE, a, sw=0)
    if t > at('title', 'このチャンネル', pre): alpha_text(im, (W / 2, 650), '＝ このチャンネルの目安', Fo(60), GREY, appear(t, at('title', 'このチャンネル', pre)), sw=3)
    if t > tm:
        a = appear(t, tm); GR = (90, 220, 140); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((460, 760, 1460, 920), 24, fill=(10, 50, 30, int(215 * a)), outline=GR + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 840), '身の守り方 も紹介', Fo(76), GR, a, sw=0)
    return finish(im)
def s_rh(key):
    cfg = {'rh1': ('kat3.jpg', 'でも', 'ここまでは さわらなければ大丈夫', 'ここから先は 海の見えない毒'), 'rh2': ('fug5.jpg', 'かまれ', 'TOP 10', 'かまれる・食べると 命にかかわる'),
           'rh3': ('hb2.jpg', 'ここからは', 'TOP 3', '毎年 何人もの命をうばう')}[key]
    def fn(t, Tt, gt, pre):
        im = base(cfg[0], t, Tt, 0.45, z0=1.1, z1=1.25, blur=3)
        if key == 'rh1':
            alpha_text(im, (W / 2, 400), cfg[2], Fo(88), WHITE, appear(t, 0.1), sw=4)
            alpha_text(im, (W / 2, 620), cfg[3], Fo(96), ACC, appear(t, at(key, cfg[1], pre)), sw=4)
        else:
            alpha_text(im, (W / 2, 420), cfg[2], BE(300), ACC, appear(t, 0.1, 0.4), sw=0)
            alpha_text(im, (W / 2, 700), cfg[3], Fo(84), WHITE, appear(t, at(key, cfg[1], pre)), sw=4)
        return finish(im, credit(cfg[0]))
    return fn
def s_quiz(t, Tt, gt, pre):
    th = at('quiz', 'クマよりも', pre); tq = at('quiz', '予想', pre)
    im = base('hb2.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    a = appear(t, th)
    if a > 0:
        box(im, 310, 400, 1300, 340, a, col=CY); alpha_text(im, (W / 2, 495), 'クマよりも多く 毎年', Fo(66), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 630), '人の命をうばう 生き物', Fo(90), ACC, appear(t, th + 1.0), sw=0)
    if t > tq: alpha_text(im, (W / 2, 880), '予想してみて', Fo(72), WHITE, appear(t, tq), sw=3)
    return finish(im, credit('hb2.jpg'))
def bars(im, t, a, t0):
    """1年に亡くなった人：クマ（いちばん多かった年）13人 vs ハチ（2024年）18人"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = 1050, 380; sc = 26; g = ease((t - t0) / 1.6)
    rows = [('クマ', '2025年度（過去最多）', 13, (200, 205, 215)), ('ハチ', '2024年', 18, ACC)]
    box(im, x0 - 40, y0 - 60, 840, 420, a, col=(200, 205, 215))
    for i, (nm, sub, v, col) in enumerate(rows):
        y = y0 + 40 + i * 170; L = sc * v * g
        alpha_text(im, (x0, y), nm, Fo(56), WHITE, a, anchor='lm', sw=0); alpha_text(im, (x0, y + 50), sub, Fb(26), GREY, a, anchor='lm', sw=0)
        d.rounded_rectangle((x0 + 150, y - 30, x0 + 150 + L, y + 30), 10, fill=col + (int(255 * a),))
        alpha_text(im, (x0 + 170 + L, y), f'{int(round(v * g))}人', Fo(56), col, a, anchor='lm', sw=0)
def s_r1(t, Tt, gt, pre):
    t18 = at('r1', '十八人', pre); tav = at('r1', 'この五年', pre); tb = at('r1', 'クマが', pre)
    im = base('hf.jpg', t, Tt, 0.85, z0=1.05, z1=1.2, cx0=0.55, cx1=0.5, cy0=0.6, cy1=0.6); shade_left(im, 0.95)
    if t > tb: ImageDraw.Draw(im, 'RGBA').rectangle((0, 0, W, H), fill=(0, 0, 0, int(110 * appear(t, tb))))
    rankhead(im, 1, 'スズメバチ', 'ハチ', t)
    alpha_text(im, (90, 330), 'ハチに刺されて 亡くなった人', Fo(58), WHITE, appear(t, at('r1', '国の統計', pre)), anchor='lm', sw=3)
    if t > t18: bigtxt(im, '2024年 18人', 480, appear(t, t18, 0.4), 110, ACC, x=90)
    if t > tav: fact(im, '5年の平均 約17人', appear(t, tav), y=650, size=54, x=90)
    bars(im, t, appear(t, tb, 0.5), tb)
    return finish(im, credit('hf.jpg'), src='出典：厚生労働省「人口動態統計」（2020〜24年）、環境省（クマ 2025年度の速報値）')
def s_r1b(t, Tt, gt, pre):
    ta = at('r1b', 'アナフィラキシー', pre); ts = at('r1b', '巣が大きく', pre); tg = at('r1b', '巣には近づかず', pre); te = at('r1b', '刺されて', pre)
    nm = 'hnest.jpg' if t < tg else 'hfly.jpg'
    im = base(nm, t if t < tg else t - tg, tg if t < tg else Tt - tg, 0.85, z0=1.03, z1=1.15); shade_left(im, 0.95)
    rankhead(im, 1, 'スズメバチ', 'ハチ', 5.0)
    alpha_text(im, (90, 330), '毒の量は ほんの少し', Fo(64), WHITE, appear(t, 0.1), anchor='lm', sw=3)
    if t > ta: bigtxt(im, 'こわいのは アナフィラキシー', 470, appear(t, ta, 0.4), 76, ACC, x=90)
    if t > ts and t < tg: fact(im, '巣が大きくなる 夏から秋は注意', appear(t, ts), y=640, size=50, x=90)
    if t > tg:
        GR = (90, 220, 140); a = appear(t, tg); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((60, 580, 1180, 960), 24, fill=(10, 50, 30, int(215 * a)), outline=GR + (int(255 * a),), width=4)
        alpha_text(im, (100, 630), '身の守り方', Fo(40), GR, a, anchor='lm', sw=0)
        for i, (cue, s) in enumerate((('巣には', '巣に近づかない'), ('手では', '手ではらわない'), ('ゆっくり', 'ゆっくりはなれる'), ('刺されて', '気分が悪くなったら 救急車'))):
            tt = at('r1b', cue, pre)
            if t > tt: alpha_text(im, (110, 710 + i * 66), '・' + s, Fo(50), WHITE, appear(t, tt, 0.3), anchor='lm', sw=0)
    return finish(im, credit(nm), src='出典：nippon.com（厚生労働省の統計をもとに）、PRESIDENT Online（2024年6月）')
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (30, 14, 12)).copy()
    alpha_text(im, (W / 2, 110), 'トップ5を ふりかえると', Fo(80), WHITE, appear(t, 0.1), sw=3)
    items = [('5位 ハブ', 'hab0.jpg', '2000年以降', '亡くなった人なし', '五位'), ('4位 マムシ', 'mam1.jpg', 'かまれる人', '年 約3,000人', '四位'), ('3位 マダニ', 'dan0.jpg', 'SFTS', '2025年 192人', '三位'),
             ('2位 クマ', 'hb1.jpg', '2025年度', '238人・13人死亡', '二位'), ('1位 スズメバチ', 'hf.jpg', '亡くなる人', '年 約17人', 'そして')]
    for i, (nm, ph, lab, val, cue) in enumerate(items):
        a = appear(t, at('cmp', cue, pre), 0.5)
        if a <= 0: continue
        x = 50 + i * 368; y = 220; tw, th = 340, 340
        im.paste(Image.blend(Image.new('RGB', (tw, th)), thumb(ph, tw, th), a), (x, y + int((1 - a) * 30)))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=(ACC if i == 4 else (200, 205, 215)) + (int(255 * a),), width=4)
        alpha_text(im, (x + tw / 2, y + th + 55), nm, Fo(40), WHITE, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 130), lab, Fo(38), GREY, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 200), val, Fo(42 if len(val) < 8 else 32), ACC, a, sw=2)
    return finish(im, src='写真：各順位の場面と同じ（クレジットは説明欄）')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre); td = at('outro', 'でも', pre)
    if t < tq:
        im = base('hfly.jpg', t, tq, 0.8, z0=1.05, z1=1.25); shade_left(im, 0.95)
        alpha_text(im, (90, 300), '大きなクマではなく', Fo(90), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 460), '小さなハチ', Fo(130), ACC, appear(t, at('outro', '小さな', pre)), anchor='lm', sw=5)
        if t > td:
            a = appear(t, td); GR = (90, 220, 140); d = ImageDraw.Draw(im, 'RGBA')
            d.rounded_rectangle((70, 600, 1150, 780), 24, fill=(10, 50, 30, int(215 * a)), outline=GR + (int(255 * a),), width=4)
            alpha_text(im, (610, 690), '近づかない・さわらない', Fo(68), GR, a, sw=0)
        return finish(im, credit('hfly.jpg'))
    im = R.darkbg(W, H, (30, 14, 12)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 185 + (i // 5) * 192; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), '実際に見たことがあるのは 何位？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 990), '番号で コメントしてね', Fo(52), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('hb2.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.3, 0.5)]
for k in ['r20', 'r19', 'r18', 'r17', 'r16', 'r15', 'rh1', 'r14', 'r13', 'r12', 'r11', 'rh2', 'r10', 'r9', 'r8', 'r7', 'r6', 'r5', 'r4', 'rh3', 'r3', 'r2', 'quiz', 'r1', 'r1b']:
    fn = s_rh(k) if k.startswith('rh') else s_quiz if k == 'quiz' else s_r1 if k == 'r1' else s_r1b if k == 'r1b' else s_rank(k)
    ORDER.append((k, fn, 0.35 if k != 'r1b' else 0.2, 1.4 if k == 'quiz' else 0.5 if k != 'r1' else 0.3))
ORDER += [('cmp', s_cmp, 0.4, 0.6), ('outro', s_outro, 0.3, 1.0)]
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
    if len(sys.argv) > 2 and sys.argv[2] == 'chap':
        for k, fn, pre, off, Tt in P: print(f'{int(off // 60)}:{int(off % 60):02d}', k)
        print(total); sys.exit()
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
