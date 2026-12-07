"""未解決の謎20選：本編の場面（python3 mscn.py main [still [keys]] / main 0|1 / main chap）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, GREY, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/mys'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 84, 64); CY = (120, 220, 255); WHITE = (245, 246, 250); VIO = (170, 150, 255)
NOTE = '※実データをもとにした紹介です（順位は「謎の大きさ」をもとにした、このチャンネルの目安）'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/ph/meta.json'))
CONCEPT = {'oum1.jpg', 'frb1.jpg', 'de1.jpg', 'pul.jpg'}
WHERE = {'wow2.jpg': 'いて座の方向の星空', 'wow1.jpg': '記録を描き直した図', 'sar1.jpg': 'サルガッソー海', 'eel1.jpg': 'ヨーロッパウナギ', 'eel2.jpg': 'ヨーロッパウナギ（ベルギー）',
         'str1.jpg': 'ストロマトライト（化石）', 'str2.jpg': 'ネバダ州のストロマトライト（化石）', 'dm1.jpg': 'ウェッブ望遠鏡の観測', 'dm2.jpg': '銀河の集まり Abell 1689', 'dm3.jpg': '銀河の集まり Abell 2744',
         'xdf.jpg': 'ハッブル望遠鏡がとらえた遠くの銀河', 'bb1.jpg': '遠くの銀河', 'dog1.jpg': '東京国立博物館', 'iwa1.jpg': '奈良県橿原市', 'iwa2.jpg': '奈良県橿原市', 'voy1.jpg': 'イェール大学所蔵', 'voy2.jpg': 'イェール大学所蔵'}
def credit(name):
    m = _M.get(name, {})
    if 'nasa' in m: s = f'写真：NASA（{m["nasa"]}）'
    else:
        a = re.sub(r'\s+', ' ', m.get('artist', '') or '').strip()
        if 'Unknown' in a or not a: a = '作者不明'
        s = f'写真：{a[:34]}（{m.get("lic", "")}）Wikimedia Commons'
    if name in CONCEPT: s += '　想像図'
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
    kw.setdefault('blue', 0.10); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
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
    alpha_text(im, (x0 + 9.5 * step, y + 44), f'1位まで あと{no - 1}' if no > 1 else 'いよいよ1位', Fb(26), CY, a, sw=2)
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
    alpha_text(im, (nx, 82), name, Fo(80 if len(name) < 7 else 64 if len(name) < 10 else 50), WHITE, appear(t, 0.25, 0.5), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); ta = appear(t, 0.45, 0.5); f = Fo(34); tw = f.getbbox(tag)[2]
    d.rounded_rectangle((nx, 140, nx + tw + 36, 194), 12, fill=CY + (int(230 * ta),)); ctext(d, (nx + 18 + tw / 2, 167), tag, f, (10, 20, 30) + (int(255 * ta),))
    ladder(im, no, a)
def bigtxt(im, s, y, a, size=96, col=WHITE, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Fo(size), col, a, anchor='lm', sw=4)
def fact(im, s, a, y=560, size=54, x=70):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a, col=CY); alpha_text(im, (x + 35, y), s, f, WHITE, a, anchor='lm', sw=0)
def nazo(im, s, a):
    """まだ わかっていないこと（下の赤い箱）"""
    if a <= 0.01: return
    f = Fo(50 if len(s) < 20 else 42); d = ImageDraw.Draw(im, 'RGBA'); y0 = 790
    d.rounded_rectangle((50, y0, 50 + max(f.getbbox(s)[2], 420) + 90, y0 + 160), 24, fill=(50, 12, 12, int(215 * a)), outline=ACC + (int(255 * a),), width=4)
    alpha_text(im, (95, y0 + 50), 'まだ わかっていないこと', Fo(34), ACC, a, anchor='lm', sw=0)
    alpha_text(im, (95, y0 + 112), s, f, WHITE, a, anchor='lm', sw=0)
def D_(no, name, tag, ph, sw, big, facts, nz, src, z=None): return dict(no=no, name=name, tag=tag, ph=ph, sw=sw, big=big, facts=facts, nz=nz, src=src, z=z)
SP = {
 'r20': D_(20, 'ローマの十二面体', '手のひらサイズ・遺物', ('dod1.jpg', 'dod2.jpg'), '面ごと', [('四センチ', '大きさ 4〜11cm'), ('百三十個', 'ヨーロッパで 約130個')], [('十二の面', '12の面をもつ ブロンズのかご'), ('二世紀', '2〜4世紀 ローマ帝国の時代'), ('面ごと', '面ごとに 大きさのちがう穴'), ('ろうそく', '説：ろうそく立て・測量・編み物…')], ('ところが', '何に使ったのか（記録が1つもない）'), '出典：英国 Norton Disney 考古学グループ（2023年の発見）ほか'),
 'r19': D_(19, 'インダス文字', 'ハンコ・暗号', ('ind1.jpg', 'ind2.jpg'), '文字のある品', [('四千五百年前', '約4500年前'), ('二・五センチ', 'ハンコは 一辺 約2.5cm'), ('四千点以上', '文字のある品 4000点以上')], [('パキスタン', '今のパキスタン・インド'), ('平均で', '1つの文は 平均 約5文字')], ('今も', '読み方（短すぎて 手がかり不足）'), '出典：Omniglot、World History Encyclopedia'),
 'r18': D_(18, 'ファイストスの円盤', '粘土板・暗号', ('pha1.jpg', 'pha2.jpg'), 'おもしろい', [('十六センチ', '直径 約16cm'), ('二百四十', '記号 約240個・45種類'), ('三千五百年前', '約3500年前の「印刷」')], [('一九〇八年', '1908年 クレタ島で発見'), ('ハンコで', '記号は ハンコで押されている'), ('これ一枚', '同じものは 世界に1枚だけ')], ('何が書いて', '何が書いてあるのか'), '出典：Wikipedia（Phaistos Disc）'),
 'r17': D_(17, 'ロンゴロンゴ', 'イースター島の文字', ('ron1.jpg', 'ron2.jpg'), '一行ごと', [('二十六点', '残っているのは 26点だけ')], [('モアイ', 'モアイの島 イースター島'), ('人や', '人・鳥・魚のような記号'), ('一行ごと', '1行ごとに 板をさかさまにして読む')], ('今では', '読み方（読める人がいない）'), '出典：Wikipedia（Rongorongo）'),
 'r16': D_(16, 'アンティキティラ島の機械', '2000年前の計算機', ('ant1.jpg', 'ant2.jpg'), '調べると', [('二千年前', '約2000年前'), ('三十個', '歯車 30個')], [('一九〇一年', '1901年 沈んだ船から'), ('日食', '日食・月食を予想する機械'), ('千年以上', '同じほど細かい機械は 千年以上なし')], ('だれが', 'だれが どうやって作ったのか'), '出典：UCL（2021年の研究）'),
 'r15': D_(15, '遮光器土偶', '日本・縄文時代', ('dog1.jpg', 'dog2.jpg'), '土偶は', [('三十五センチ', '高さ 約35cm'), ('一万五千点', '日本中で 1万5千〜2万点')], [('亀ヶ岡', '青森県 亀ヶ岡・約3000年前'), ('雪の光', '目が 雪めがね（遮光器）に似ている'), ('ほぼ完全', '完全な形は ごくわずか')], ('何のために', '何のために作ったのか'), '出典：Google Arts & Culture（東京国立博物館）、国立歴史民俗博物館'),
 'r14': D_(14, '益田岩船', '日本・巨石', ('iwa1.jpg', 'iwa2.jpg'), '上の面', [('十一メートル', '横11m・奥行8m・高さ4.7m'), ('一・六メートル', '四角い穴 1.6m×2つ')], [('奈良県', '奈良県橿原市の竹林'), ('作りかけ', '説：作りかけのお墓・星を見る台')], ('だれが', 'だれが 何のために作ったのか'), '出典：橿原市の案内ほか（大きさは目安）'),
 'r13': D_(13, 'コスタリカの石の球', '巨石・まんまる', ('sph1.jpg', 'sph2.jpg'), '今から', [('数百個以上', '見つかったのは 数百個以上'), ('二・六メートル', '最大 直径2.6m・16トン以上')], [('今から', '約500〜1500年前に作られた'), ('どうやって', 'どうやって まんまるに？')], ('何のために', '何のために並べたのか'), '出典：UNESCO 世界遺産（2014年）、ギネス世界記録'),
 'r12': D_(12, 'ヴォイニッチ手稿', 'だれも読めない本', ('voy1.jpg', 'voy2.jpg'), '見たこと', [('六百年前', '紙は 約600年前'), ('三万八千語', '約3万8000語')], [('ページは', '約240ページ'), ('見たこと', '見たことのない植物の絵')], ('一語も', '1語も読めない'), '出典：Wikipedia（Voynich manuscript）／くわしくは 12/5 の回'),
 'r11': D_(11, 'ヨーロッパウナギの産卵', '海・生き物', ('eel1.jpg', 'sar1.jpg'), 'その距離', [('一万キロ', '旅は 長いもので 約1万km'), ('百年以上', '100年以上 探しても…')], [('大西洋', '大西洋の サルガッソー海へ'), ('二〇二二年', '2022年 発信器のウナギが到着'), ('二〇〇九年', '日本のウナギの卵は 2009年に発見')], ('ヨーロッパウナギが、卵', '卵を産むところ（だれも見ていない）'), '出典：英国環境・食料・農村地域省（2022年）、Tsukamoto ほか（2011年）'),
 'r10': D_(10, 'オウムアムア', '太陽系の外から', ('oum1.jpg', 'oum1.jpg'), '不思議なのは', [('四百メートル', '長さ 最大 約400m')], [('二〇一七年', '2017年 ハワイの望遠鏡が発見'), ('不思議なのは', '太陽からはなれる時 少し加速'), ('ガスをふき', 'ガスは 見つからなかった'), ('二〇二五年', '2025年 3つ目の星間天体')], ('正体は', 'なぜ 速くなったのか'), '出典：NASA（Oumuamua、3I/ATLAS）', z='oum'),
 'r9': D_(9, '高速電波バースト', '宇宙からの電波', ('frb1.jpg', 'pul.jpg'), 'はじめて', [('千分の数秒', '長さ 1000分の数秒'), ('三日間', '一瞬で 太陽の約3日分')], [('二〇〇七年', '2007年 はじめて発見'), ('数千回', '空全体で 1日 数千回以上とも'), ('二〇二〇年', '2020年 銀河の中のマグネターから')], ('でも、ほとんど', 'ほとんどは どこで何が？'), '出典：Wikipedia（Fast radio burst）、NASA'),
 'r8': D_(8, 'ギョベクリ・テペ', '巨石・最古の遺跡', ('gob1.jpg', 'gob2.jpg'), '高さ五', [('一万一千五百年前', '約1万1500年前'), ('五・五メートル', '石の柱 高さ5.5m・10トン級')], [('トルコ', 'トルコの丘'), ('キツネ', 'キツネ・イノシシの彫刻'), ('畑も', '畑も 土器もない時代')], ('狩りを', 'だれが 何のために？'), '出典：TheCollector ほか（年代は目安）', z='gob'),
 'r7': D_(7, 'ストーンヘンジ', '巨石の輪', ('sto1.jpg', 'sto2.jpg'), '二〇二四年', [('五千年前', '約5000年前から'), ('七百五十キロ', '祭壇石は 約750km先から')], [('三十メートル', '石の輪の直径 約30m'), ('二〇二四年', '2024年 祭壇石（約6トン）は スコットランド産')], ('どうやって', 'どうやって運び 何のために作った？'), '出典：Nature（2024年8月）、English Heritage', z='sto'),
 'r6': D_(6, 'ナスカの地上絵', '砂漠の巨大な絵', ('naz1.jpg', 'naz2.jpg'), '二〇二四年', [('二百八十五メートル', 'ペリカンの絵 約285m'), ('三百三個', 'AIで 半年に303個 発見')], [('ペルー', 'ペルーの砂漠'), ('山形大学', '2024年 山形大学のチーム'), ('ほぼ二倍', '見つかった絵は ほぼ2倍に')], ('だれに見せる', 'だれに見せるために描いた？'), '出典：PNAS（2024年 山形大学ほか）、ブリタニカ', z='naz'),
 'r5': D_(5, 'ワオ！シグナル', '宇宙からの信号', ('wow1.jpg', 'wow2.jpg'), 'でも、そのあと', [('七十二秒', '続いたのは 72秒'), ('二度と', 'その後 二度と届かない')], [('一九七七年', '1977年8月 アメリカの電波望遠鏡'), ('いて座', 'いて座の方向から'), ('記録の紙', '記録の紙に「Wow!」'), ('水素の雲', '2024年 水素の雲の説（未確定）')], ('まだ、決まって', 'だれが 何が 出したのか'), '出典：National Geographic、Méndez ほか（2024年）'),
 'r4': D_(4, '生命のはじまり', '地球・あなた', ('str2.jpg', 'str1.jpg'), '小さな生き物', [('三十五億年前', '約35億年前の岩')], [('オーストラリア', 'オーストラリアに残る 古い証拠'), ('小さな生き物', 'しまもようの岩 ストロマトライト'), ('ゼロから', 'ゼロから命を作れた人は いない')], ('命のない物', '命のない物から どうやって？'), '出典：NASA Astrobiology'),
 'r3': D_(3, '消えた反物質', '宇宙・物質のなぞ', ('bb1.jpg', 'xdf.jpg'), '星も', [('十億個', '10億個に1個だけ 物質が多かった')], [('宇宙が生まれた', '物質と反物質が 同じだけ できたはず'), ('出会うと', '出会うと 光になって消える'), ('星も', '星も地球も あなたも「残り」')], ('なぜ', 'なぜ 物質が少し多かった？'), '出典：CERN', z='anti'),
 'r2': D_(2, '暗黒物質', '宇宙・見えない重さ', ('dm2.jpg', 'dm1.jpg'), '見えない、何か', [('五倍', '見える物質の 約5倍')], [('銀河は', '銀河は ものすごい速さで回る'), ('見えている', '見える星とガスだけでは 飛び散る'), ('光を出さず', '光を出さず さわれない')], ('正体は', '正体'), '出典：NASA（Planck の観測をもとに）'),
}
# ---------- 特別な図 ----------
def oum_bar(im, t, a):
    """オウムアムア 最大400m vs 東京タワー 333m"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = 1130, 700; g = ease((t) / 1.4) if t > 0 else 0
    box(im, x0 - 40, y0 - 70, 760, 330, a, col=(200, 205, 215))
    for i, (nm, v, col) in enumerate((('東京タワー', 333, (200, 205, 215)), ('オウムアムア', 400, ACC))):
        y = y0 + 20 + i * 130; L = 1.1 * v * g
        alpha_text(im, (x0, y - 46), nm, Fo(40), WHITE, a, anchor='lm', sw=0)
        d.rounded_rectangle((x0, y - 12, x0 + L, y + 30), 10, fill=col + (int(255 * a),))
        alpha_text(im, (x0 + L + 16, y + 10), f'{int(v * g)}m' + ('（最大）' if i else ''), Fo(40), col, a, anchor='lm', sw=0)
def gob_line(im, t, a):
    """年表：ギョベクリ・テペ 1万1500年前 / ストーンヘンジ 5000年前 / ピラミッド 4500年前 / 今"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, x1, y = 1060, 1800, 820; g = ease(t / 1.5)
    box(im, x0 - 50, y - 160, x1 - x0 + 100, 330, a, col=(200, 205, 215))
    alpha_text(im, (x0 - 20, y - 110), '何年前？', Fo(36), GREY, a, anchor='lm', sw=0)
    d.line((x0, y, x0 + (x1 - x0) * g, y), fill=(220, 224, 232, int(255 * a)), width=6)
    for yr, nm, col in ((11500, 'ギョベクリ・テペ', ACC), (4500, 'ピラミッド', WHITE), (0, '今', CY)):
        x = x1 - (x1 - x0) * yr / 11500
        if (x - x0) / (x1 - x0) > g + 0.01: continue
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col + (int(255 * a),))
        alpha_text(im, (x, y + 55), nm, Fo(34), col, a, sw=2)
        alpha_text(im, (x, y - 50), f'{yr:,}年前' if yr else '', Fb(30), col, a, sw=2)
    if g > 0.98: alpha_text(im, ((x0 + x1) / 2, y + 125), 'ピラミッドより 約7000年 古い', Fo(36), ACC, appear(t, 1.5), sw=2)
def sto_map(im, t, a):
    """距離のくらべ：祭壇石 約750km vs 東京→広島 約680km（直線）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = 1110, 700; g = ease(t / 1.4); sc = 0.7
    box(im, x0 - 40, y0 - 70, 800, 330, a, col=(200, 205, 215))
    for i, (nm, v, col) in enumerate((('東京→広島（直線）', 680, (200, 205, 215)), ('祭壇石の旅', 750, ACC))):
        y = y0 + 20 + i * 130; L = sc * v * g
        alpha_text(im, (x0, y - 46), nm, Fo(40), WHITE, a, anchor='lm', sw=0)
        d.rounded_rectangle((x0, y - 12, x0 + L, y + 30), 10, fill=col + (int(255 * a),))
        alpha_text(im, (x0 + L + 14, y + 10), f'約{int(v * g)}km', Fo(38), col, a, anchor='lm', sw=0)
def naz_bar(im, t, a):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = 1130, 700; g = ease(t / 1.4)
    box(im, x0 - 40, y0 - 80, 760, 320, a, col=(200, 205, 215))
    alpha_text(im, (x0, y0 - 30), '見つかっている 動物などの絵', Fo(36), GREY, a, anchor='lm', sw=0)
    L0 = 430 * 0.75; L1 = 303 * 0.75 * g
    d.rounded_rectangle((x0, y0 + 40, x0 + L0, y0 + 110), 10, fill=(200, 205, 215, int(255 * a)))
    d.rounded_rectangle((x0 + L0, y0 + 40, x0 + L0 + L1, y0 + 110), 10, fill=ACC + (int(255 * a),))
    alpha_text(im, (x0 + 20, y0 + 75), 'それまで 430', Fo(34), (20, 20, 25), a, anchor='lm', sw=0)
    if g > 0.3: alpha_text(im, (x0 + L0 + 14, y0 + 75), '+303', Fo(36), WHITE, a, anchor='lm', sw=0)
    alpha_text(im, (x0, y0 + 170), 'AIで 約半年', Fo(40), CY, a, anchor='lm', sw=0)
def anti_pairs(im, t, a):
    """物質（白）と反物質（紫）がぶつかって消え、白が1つだけ残る"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy = 1440, 520; rng = np.random.default_rng(5)
    box(im, cx - 400, cy - 260, 800, 520, a, col=(200, 205, 215))
    u = fade(t / 3.0)
    for i in range(14):
        x = cx - 340 + (i % 7) * 113; y = cy - 120 + (i // 7) * 200
        gap = 60 * (1 - u)
        if u < 0.98 or i == 6:
            d.ellipse((x - 18 - gap, y - 18, x + 18 - gap, y + 18), fill=WHITE + (int(255 * a),))
        if u < 0.98:
            d.ellipse((x - 18 + gap, y - 18, x + 18 + gap, y + 18), fill=VIO + (int(255 * a),))
        elif i != 6:
            r = 30 + 40 * fade((t - 3.0) / 1.0); d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 240, 200, int(160 * a * (1 - fade((t - 3.0) / 1.0)))), width=3)
    alpha_text(im, (cx - 220, cy + 200), '● 物質', Fo(34), WHITE, a, sw=0); alpha_text(im, (cx + 160, cy + 200), '● 反物質', Fo(34), VIO, a, sw=0)
FOCUS = {'dog1.jpg': 0.22, 'dog2.jpg': 0.35, 'voy1.jpg': 0.4, 'voy2.jpg': 0.4}
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]; same = sp['ph'][0] == sp['ph'][1]
        z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
        if same and t >= tsw: z = dict(z0=1.35, z1=1.5, cx0=0.58, cx1=0.6, cy0=0.45, cy1=0.47)
        if p in FOCUS: z['cy0'] = z['cy1'] = FOCUS[p]
        im = base(p, t if t < tsw else t - tsw, tsw if t < tsw else Tt - tsw, 0.88, **z)
        shade_left(im, 0.9)
        zz = sp['z']
        if zz == 'oum': tz = at(key, '四百メートル', pre); oum_bar(im, t - tz, appear(t, tz, 0.4) * (1 - appear(t, at(key, '不思議なのは', pre), 0.4)))
        if zz == 'gob': tz = at(key, 'ピラミッドより', pre); gob_line(im, t - tz, appear(t, tz, 0.4) * (1 - appear(t, at(key, '高さ五', pre), 0.4)))
        if zz == 'sto': tz = at(key, 'その距離', pre); sto_map(im, t - tz, appear(t, tz, 0.4) * (1 - appear(t, at(key, 'どうやって', pre) + 0.8, 0.4)))
        if zz == 'naz': tz = at(key, 'これで', pre); naz_bar(im, t - tz, appear(t, at(key, '二〇二四年', pre), 0.4) * (1 - appear(t, at(key, 'でも、だれ', pre) + 1.0, 0.4)))
        if zz == 'anti': tz = at(key, '物質と、反物質は', pre); anti_pairs(im, t - tz, appear(t, at(key, '宇宙が生まれた', pre), 0.4) * (1 - appear(t, at(key, '星も', pre), 0.4)))
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs: t0, txt = bs[-1]; bigtxt(im, txt, 360, appear(t, t0, 0.4), 92 if len(txt) < 11 else 74 if len(txt) < 15 else 58, ACC)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs: t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=560, size=54 if len(txt) < 16 else 44)
        if sp['nz']: th = at(key, sp['nz'][0], pre); nazo(im, sp['nz'][1], appear(t, th, 0.5))
        rankhead(im, sp['no'], sp['name'], sp['tag'], t)
        return finish(im, caption=credit(p), src=sp['src'])
    return fn
# ---------- その他の場面 ----------
GRID = [('dod1.jpg', 20), ('ind1.jpg', 19), ('pha1.jpg', 18), ('ron1.jpg', 17), ('ant1.jpg', 16), ('dog1.jpg', 15), ('iwa1.jpg', 14), ('sph1.jpg', 13), ('voy2.jpg', 12), ('eel1.jpg', 11),
        ('oum1.jpg', 10), ('frb1.jpg', 9), ('gob1.jpg', 8), ('sto1.jpg', 7), ('naz1.jpg', 6), ('wow1.jpg', 5), ('str2.jpg', 4), ('bb1.jpg', 3), ('dm2.jpg', 2), ('de1.jpg', 1)]
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH: _TH[k] = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.0, over=1.0).copy()
    return _TH[k]
def donut(im, cx, cy, r, parts, a, g=1.0, labels=True):
    """parts: [(割合, 色, ラベル)] を 12時から時計回りに"""
    if a <= 0.01: return
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); s = -90
    for v, col, lab in parts:
        e = s + 360 * v * g
        if e > s: d.pieslice((cx - r, cy - r, cx + r, cy + r), s, e, fill=col + (255,))
        s = e
    d.ellipse((cx - r * 0.58, cy - r * 0.58, cx + r * 0.58, cy + r * 0.58), fill=(0, 0, 0, 0))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((cx - r * 0.58, cy - r * 0.58, cx + r * 0.58, cy + r * 0.58), fill=255)
    L.putalpha(Image.fromarray(np.minimum(np.asarray(L.getchannel('A')), 255 - np.asarray(m)).astype(np.uint8)))
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (0, 0), L)
PARTS3 = [(0.049, (255, 214, 150), '5%'), (0.268, (110, 100, 200), '27%'), (0.683, (40, 44, 80), '68%')]
def s_hook(t, Tt, gt, pre):
    t95 = at('hook', '残りの', pre); tq = at('hook', 'だれにも', pre); ta = at('hook', '答えは', pre); tk = at('hook', '今日は', pre)
    if t < tk:
        im = base('xdf.jpg', t, tk, 0.8, z0=1.0, z1=1.18, cx0=0.5, cx1=0.55); shade_left(im, 0.95)
        alpha_text(im, (90, 230), '宇宙のうち', Fo(96), WHITE, 1.0 if t < 0.3 else appear(t, 0.0, 0.01), anchor='lm', sw=4)
        alpha_text(im, (90, 380), '正体がわかっているのは', Fo(84), WHITE, 1.0, anchor='lm', sw=4)
        g = ease((t - 0.5) / 2.0)
        donut(im, 1420, 560, 300, [(0.049, (255, 214, 150), ''), (0.951, (40, 44, 80), '')], 1.0, max(0.02, g))
        if t > 1.2: alpha_text(im, (90, 560), 'たった 5%', Fo(150), ACC, appear(t, 1.2, 0.4), anchor='lm', sw=6)
        if t > t95: alpha_text(im, (1420, 560), '95%', BE(150), WHITE, appear(t, t95), sw=0); alpha_text(im, (1420, 920), '残り95％は 正体不明', Fo(52), WHITE, appear(t, tq), sw=3)
        if t > ta: alpha_text(im, (90, 760), '答えは 1位で', Fo(64), CY, appear(t, ta), anchor='lm', sw=3)
        return finish(im, credit('xdf.jpg'))
    im = R.darkbg(W, H, (14, 16, 34)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tk + i * 0.05, 0.3)
        if a <= 0: continue
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.5), (x, y), Image.new('L', (tw, tht), int(255 * a)))
    alpha_text(im, (W / 2, 420), '今も解けない 謎', Fo(160), WHITE, appear(t, tk + 0.3), sw=6)
    alpha_text(im, (W / 2, 640), '20選', Fo(190), ACC, appear(t, at('hook', '二十個', pre)), sw=6)
    alpha_text(im, (W / 2, 800), '遺跡・暗号・宇宙からの信号', Fo(56), CY, appear(t, at('hook', '遺跡', pre)), sw=3)
    return finish(im, '写真：Wikimedia Commons・NASA ほか（各順位の場面と説明欄）')
def s_title(t, Tt, gt, pre):
    tj = at('title', '解けたとき', pre); tm = at('title', 'わかっていること', pre)
    im = R.darkbg(W, H, (14, 16, 34)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.3), (x, y))
    alpha_text(im, (W / 2, 250), '順位の決め方 ＝ 謎の大きさ', Fo(100), WHITE, appear(t, 0.1), sw=5)
    a = appear(t, tj, 0.4)
    if a > 0: box(im, 330, 390, 1260, 180, a, col=CY); alpha_text(im, (W / 2, 480), '解けたら 世界の見え方が どれだけ変わる？', Fo(56), WHITE, a, sw=0)
    if t > at('title', 'このチャンネル', pre): alpha_text(im, (W / 2, 650), '＝ このチャンネルの目安', Fo(60), GREY, appear(t, at('title', 'このチャンネル', pre)), sw=3)
    if t > tm:
        a = appear(t, tm); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((300, 760, 940, 920), 24, fill=(10, 40, 50, int(215 * a)), outline=CY + (int(255 * a),), width=4)
        alpha_text(im, (620, 840), 'わかっていること', Fo(60), CY, a, sw=0)
        a2 = appear(t, at('title', 'わかっていないこと', pre))
        d.rounded_rectangle((980, 760, 1620, 920), 24, fill=(50, 12, 12, int(215 * a2)), outline=ACC + (int(255 * a2),), width=4)
        alpha_text(im, (1300, 840), 'わかっていないこと', Fo(60), ACC, a2, sw=0)
    return finish(im)
def s_rh(key):
    cfg = {'rh1': ('iwa2.jpg', 'ここから先', 'ここまでは 手のひらサイズ', 'ここから先は もっと大きな謎'), 'rh2': ('oum1.jpg', '謎は', 'TOP 10', '謎は ついに 宇宙から'),
           'rh3': ('xdf.jpg', 'ここからは', 'TOP 5', 'あなたが ここにいる理由にも')}[key]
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
    th = at('quiz', '暗黒物質より', pre); tq = at('quiz', '予想', pre)
    im = base('dm3.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    a = appear(t, th)
    if a > 0:
        box(im, 310, 400, 1300, 340, a, col=CY); alpha_text(im, (W / 2, 495), '暗黒物質より さらに大きな', Fo(66), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 630), '宇宙の謎', Fo(100), ACC, appear(t, th + 1.0), sw=0)
    if t > tq: alpha_text(im, (W / 2, 880), '予想してみて', Fo(72), WHITE, appear(t, tq), sw=3)
    return finish(im, credit('dm3.jpg'))
def s_r1(t, Tt, gt, pre):
    t98 = at('r1', '一九九八年', pre); tv = at('r1', '宇宙は', pre); t68 = at('r1', '宇宙全体', pre)
    im = base('de1.jpg', t, Tt, 0.8, z0=1.05, z1=1.2, cx0=0.55, cx1=0.5); shade_left(im, 0.95)
    rankhead(im, 1, '暗黒エネルギー', '宇宙全体', t)
    if t > t98: alpha_text(im, (90, 330), '1998年 遠くの星の爆発を調べると', Fo(54), WHITE, appear(t, t98), anchor='lm', sw=3)
    if t > tv: bigtxt(im, '宇宙は 速く広がっていた', 470, appear(t, tv, 0.4), 80, ACC, x=90)
    if t > t68:
        a = appear(t, t68, 0.5); g = ease((t - t68) / 1.6)
        donut(im, 1470, 600, 290, [(0.683 * g, (255, 110, 90), ''), (1 - 0.683 * g, (60, 64, 90), '')], a)
        alpha_text(im, (1470, 600), f'{int(round(68.3 * g))}%', BE(130), WHITE, a, sw=0)
        fact(im, '宇宙全体の 約68%', a, y=650, size=58, x=90)
    return finish(im, credit('de1.jpg'), src='出典：NASA（Planck の観測をもとにした宇宙の中身）、1998年の発見（2011年ノーベル物理学賞）')
def s_r1b(t, Tt, gt, pre):
    t95 = at('r1b', 'およそ', pre); t5 = at('r1b', 'たった', pre); te = at('r1b', '宇宙のほとんど', pre)
    im = base('xdf.jpg', t, Tt, 0.7, z0=1.03, z1=1.15); shade_left(im, 0.95)
    rankhead(im, 1, '暗黒エネルギー', '宇宙全体', 5.0)
    g = ease(t / 1.5)
    donut(im, 1420, 600, 300, [(0.049, (255, 214, 150), ''), (0.268, (110, 100, 200), ''), (0.683 * g, (255, 110, 90), ''), (0.683 * (1 - g), (60, 64, 90), '')], 1.0)
    alpha_text(im, (1420, 230 + 60), '暗黒エネルギー 68%', Fo(36), (255, 140, 120), 1.0, sw=2)
    alpha_text(im, (1820, 640), '暗黒物質 27%', Fo(34), (170, 160, 255), 1.0, anchor='rm', sw=2)
    if t > t95: bigtxt(im, '合わせて 約95%が 正体不明', 360, appear(t, t95, 0.4), 72, ACC, x=90)
    if t > t5:
        a = appear(t, t5); box(im, 80, 480, 900, 260, a, col=(255, 214, 150))
        alpha_text(im, (120, 560), '星も 地球も あなたの体も', Fo(48), WHITE, a, anchor='lm', sw=0)
        alpha_text(im, (120, 670), 'たった 5%', Fo(100), (255, 214, 150), a, anchor='lm', sw=0)
        alpha_text(im, (1420, 600), '5%', BE(120), (255, 214, 150), a, sw=0)
    if t > te: alpha_text(im, (90, 860), '宇宙のほとんどは まだ わからない', Fo(56), WHITE, appear(t, te), anchor='lm', sw=3)
    return finish(im, credit('xdf.jpg'), src='出典：NASA（暗黒エネルギー 68.3%・暗黒物質 26.8%・ふつうの物質 4.9%）')
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (14, 16, 34)).copy()
    alpha_text(im, (W / 2, 110), 'トップ5を ふりかえると', Fo(80), WHITE, appear(t, 0.1), sw=3)
    items = [('5位 ワオ！シグナル', 'wow1.jpg', '72秒だけ', '二度と来ない', '五位'), ('4位 生命のはじまり', 'str2.jpg', '約35億年前', 'どう生まれた？', '四位'), ('3位 消えた反物質', 'bb1.jpg', '10億に1つ', 'なぜ物質が多い？', '三位'),
             ('2位 暗黒物質', 'dm2.jpg', '見える物質の', '約5倍', '二位'), ('1位 暗黒エネルギー', 'de1.jpg', '宇宙全体の', '約68%', 'そして')]
    for i, (nm, ph, lab, val, cue) in enumerate(items):
        a = appear(t, at('cmp', cue, pre), 0.5)
        if a <= 0: continue
        x = 50 + i * 368; y = 220; tw, th = 340, 340
        im.paste(Image.blend(Image.new('RGB', (tw, th)), thumb(ph, tw, th), a), (x, y + int((1 - a) * 30)))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=(ACC if i == 4 else (200, 205, 215)) + (int(255 * a),), width=4)
        alpha_text(im, (x + tw / 2, y + th + 55), nm, Fo(36 if len(nm) < 10 else 30), WHITE, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 130), lab, Fo(38), GREY, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 200), val, Fo(42 if len(val) < 8 else 34), ACC, a, sw=2)
    return finish(im, src='写真：各順位の場面と同じ（クレジットは説明欄）')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre); td = at('outro', 'でも', pre)
    if t < tq:
        im = base('naz1.jpg', t, tq, 0.8, z0=1.05, z1=1.25); shade_left(im, 0.95)
        alpha_text(im, (90, 300), '遺跡も 暗号も 宇宙も', Fo(90), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 460), 'まだ わからないことだらけ', Fo(96), ACC, appear(t, at('outro', 'わかっていない', pre)), anchor='lm', sw=5)
        if t > td:
            a = appear(t, td); d = ImageDraw.Draw(im, 'RGBA')
            d.rounded_rectangle((70, 600, 1250, 780), 24, fill=(10, 40, 50, int(215 * a)), outline=CY + (int(255 * a),), width=4)
            alpha_text(im, (660, 690), '新しい道具で 一気に進むことも', Fo(64), CY, a, sw=0)
        return finish(im, credit('naz1.jpg'))
    im = R.darkbg(W, H, (14, 16, 34)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 185 + (i // 5) * 192; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), 'いちばん答えを知りたいのは 何位？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 990), '番号で コメントしてね', Fo(52), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('xdf.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.3, 0.5)]
for k in ['r20', 'r19', 'r18', 'r17', 'r16', 'r15', 'rh1', 'r14', 'r13', 'r12', 'r11', 'rh2', 'r10', 'r9', 'r8', 'r7', 'r6', 'r5', 'rh3', 'r4', 'r3', 'r2', 'quiz', 'r1', 'r1b']:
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
