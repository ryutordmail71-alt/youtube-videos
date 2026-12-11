"""絶滅した巨大生物20選：本編の場面（python3 escn.py main [still [keys]] / main 0|1 / main chap）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, GREY, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
G = '/home/claude/ext'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 84, 64); CY = (120, 220, 255); WHITE = (245, 246, 250); SIL = (200, 205, 215)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（大きさは化石からの推定。順位は推定の体重をもとにした目安）'
R.PH = f'{G}/ph'
CAP = json.load(open(f'{G}/ph/caps.json'))   # ファイル名 → 画面のクレジット
def credit(name): return CAP.get(name, '')
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, caption=None, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(205, 208, 218), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 175, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.8, **kw):
    kw.setdefault('blue', 0.04); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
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
    sz = 80 if len(name) < 8 else 64 if len(name) < 11 else 52
    alpha_text(im, (nx, 82), name, Fo(sz), WHITE, appear(t, 0.25, 0.5), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); ta = appear(t, 0.45, 0.5); f = Fo(34); tw = f.getbbox(tag)[2]
    d.rounded_rectangle((nx, 140, nx + tw + 36, 194), 12, fill=CY + (int(230 * ta),)); ctext(d, (nx + 18 + tw / 2, 167), tag, f, (10, 20, 30) + (int(255 * ta),))
    ladder(im, no, a)
def bigtxt(im, s, y, a, size=96, col=WHITE, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Fo(size), col, a, anchor='lm', sw=4)
def fact(im, s, a, y=560, size=54, x=70):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a, col=CY); alpha_text(im, (x + 35, y), s, f, WHITE, a, anchor='lm', sw=0)
def fmt(v, u):
    if u == 'kg' and v >= 1000: return f'{v:,.0f}kg'
    s = f'{v:g}'
    return s + u
def compare(im, t, t0, rows, title):
    """大きさ比べの棒（下の箱）。rows：(名前, 値, 単位, 主役か)"""
    a = appear(t, t0, 0.5)
    if a <= 0.01: return
    g = ease((t - t0 - 0.2) / 1.3); d = ImageDraw.Draw(im, 'RGBA')
    n = len(rows); y0 = 1000 - 40 - n * 72; x0 = 50; bw = 520
    d.rounded_rectangle((x0, y0 - 64, x0 + 1180, 1000), 24, fill=(8, 10, 16, int(215 * a)), outline=(200, 205, 215, int(255 * a)), width=4)
    alpha_text(im, (x0 + 30, y0 - 22), title, Fo(34), CY, a, anchor='lm', sw=0)
    mx = max(r[1] for r in rows)
    for i, (nm, v, u, hero) in enumerate(rows):
        y = y0 + 40 + i * 72; L = max(6, bw * v / mx * g); col = ACC if hero else SIL
        alpha_text(im, (x0 + 30, y), nm, Fo(36 if len(nm) < 8 else 30 if len(nm) < 11 else 25), WHITE if hero else (225, 228, 235), a, anchor='lm', sw=0)
        d.rounded_rectangle((x0 + 430, y - 22, x0 + 430 + L, y + 22), 10, fill=col + (int(255 * a),))
        alpha_text(im, (x0 + 450 + L, y), fmt(v, u), Fo(38), col, a, anchor='lm', sw=0)
def D_(no, name, tag, ph, sw, big, facts, cmp, ctitle, ccue, src): return dict(no=no, name=name, tag=tag, ph=ph, sw=sw, big=big, facts=facts, cmp=cmp, ctitle=ctitle, ccue=ccue, src=src)
SP = {
 'r20': D_(20, 'メガネウラ', '約3億年前・トンボの仲間', ('meg1.jpg', 'meg5.jpg'), '羽を広げる', [('六十五センチ', '羽 65〜71cm')], [('今いちばん', '今の最大の虫の 約3倍'), ('スマホを', 'スマホ4つ以上の長さ')],
          [('メガネウラ（羽）', 71, 'cm', 1), ('スマホ', 15, 'cm', 0)], '長さ比べ', '今いちばん', '出典：Smith ほか（2016）Annual Review of Earth and Planetary Sciences（BioNumbers）'),
 'r19': D_(19, 'アースロプレウラ', '約3億年前・ヤスデの仲間', ('art0.jpg', 'art1.jpg'), '重さは', [('二・六', '長さ 約2.6m'), ('五十キロ', '重さ 最大50kg')], [('小さな車', '小さな車と同じくらい'), ('大きな犬', '大きな犬くらいの重さ'), ('イギリスの', 'イギリスの海岸で見つかった')],
          [('アースロプレウラ', 2.6, 'm', 1), ('大人の人', 1.7, 'm', 0)], '長さ比べ', '小さな車', '出典：ロンドン自然史博物館（2021年、Davies ほかの研究）'),
 'r18': D_(18, 'アルゲンタヴィス', '約600万年前・鳥', ('arg0.jpg', 'arg1.jpg'), '体重は', [('五メートル', '翼 5〜6m'), ('七十キロ', '体重 約70kg')], [('軽自動車', '軽自動車より長い翼'), ('大人の人間', '大人の人と同じくらいの重さ'), ('大人の身長', '大人の身長の 3倍以上')],
          [('アルゲンタヴィス（翼）', 6, 'm', 1), ('軽自動車', 3.4, 'm', 0)], '長さ比べ', '軽自動車', '出典：Ksepka（2014）PNAS ほか（翼の長さ・体重は推定）'),
 'r17': D_(17, 'ケツァルコアトルス', '約6700万年前・翼竜', ('que3.jpg', 'que4.jpg'), '地面に立つ', [('十一メートル', '翼 約11m'), ('二百五十キロ', '体重 最大 約250kg')], [('キリン', '立つと 約5m＝キリンくらい'), ('サギ', '大きなサギのように 地上で狩り')],
          [('ケツァルコアトルス（翼）', 11, 'm', 1), ('立った高さ', 5, 'm', 1), ('キリン', 5, 'm', 0)], '長さ比べ', 'キリン', '出典：ロンドン自然史博物館（2021年）、ブリタニカ百科事典'),
 'r16': D_(16, 'ギガントピテクス', '中国南部・史上最大の類人猿', ('gig0.jpg', 'gig1.jpg'), 'ところが', [('三メートル', '身長 約3m'), ('二百五十キロ', '体重 約250kg')], [('歯と', '化石は 歯とあごの骨だけ'), ('首から下', '首から下は 見つかっていない'), ('まわりの森', '森の変化で 絶滅（約22〜30万年前）')],
          [('ギガントピテクス', 3, 'm', 1), ('大人の人', 1.7, 'm', 0)], '身長比べ', '身長は', '出典：Zhang ほか（2024）Nature、サザンクロス大学の発表'),
 'r15': D_(15, 'スミロドン', 'サーベルタイガー', ('smi0.jpg', 'smi1.jpg'), '南アメリカ', [('四百三十六', '体重 約436kg（推定）')], [('長いきば', '長いきばのネコの仲間'), ('ライオンより', 'ライオンより ずっと重い'), ('一万年前', '約1万年前まで 生きていた')],
          [('スミロドン', 436, 'kg', 1), ('大人の人', 60, 'kg', 0)], '重さ比べ', '四百三十六', '出典：ギネス世界記録「最大のサーベルタイガー」'),
 'r14': D_(14, 'ショートフェイスベア', '北アメリカのクマ', ('arc1.jpg', 'arc0.jpg'), '北海道の', [('八百キロ', 'オス 800〜1,000kg'), ('三メートルを', '立つと 3mをこえる')], [('北海道の', 'ヒグマの大きなオスの 約2倍以上'), ('四本足', '肩の高さ 約1.5m')],
          [('ショートフェイスベア', 1000, 'kg', 1), ('ヒグマ（大きなオス）', 400, 'kg', 0)], '重さ比べ', '北海道の', '出典：イリノイ州立博物館、札幌市「ヒグマの生態」'),
 'r13': D_(13, 'ダンクルオステウス', '約3億6000万年前・よろいの魚', ('dun3.jpg', 'dun2.jpg'), 'ところが', [('九メートル', '昔の説：長さ9m'), ('三・四', '2023年：3.4〜4m')], [('太って', 'そのかわり とても太っていた'), ('ホホジロザメ', '重さは 4.5mのサメと同じくらい'), ('エリー湖', 'アメリカ エリー湖のほとり')],
          [('昔の説', 9, 'm', 0), ('2023年の研究', 4, 'm', 1), ('ホホジロザメ', 4.5, 'm', 0)], '長さ比べ', '太って', '出典：ケース・ウェスタン・リザーブ大学（2023年、Engelman の研究）'),
 'r12': D_(12, 'ティタノボア', '約6000万年前・ヘビ', ('tit4.jpg', 'tit7.jpg'), '体重は', [('十三メートル', '長さ 約13m'), ('千百四十', '体重 約1,140kg')], [('路線バス', '路線バスより長い'), ('史上最大', '史上最大のヘビ'), ('炭鉱', '背骨の化石から 長さを推定')],
          [('ティタノボア', 13, 'm', 1), ('路線バス', 11, 'm', 0)], '長さ比べ', '路線バス', '出典：スミソニアン協会（2009年）'),
 'r11': D_(11, 'サルコスクス', '約1億年以上前・ワニの仲間', ('sar0.jpg', 'sar1.jpg'), '体重は', [('九メートル', '長さ 9〜9.5m'), ('三・四五', '体重 3.45〜4.3トン')], [('スーパークロコダイル', '別名「スーパークロコダイル」'), ('昔は', '昔は 11m以上とも言われた')],
          [('サルコスクス', 9.5, 'm', 1), ('大人の人', 1.7, 'm', 0)], '長さ比べ', 'スーパー', '出典：O\'Brien ほか（2019）ほか（Wikipedia の整理による）'),
 'r10': D_(10, 'メガテリウム', '南アメリカ・地上のナマケモノ', ('mgt0.jpg', 'mgt1.jpg'), '後ろ足', [('四トン', '体重 約4トン')], [('後ろ足', '立つと 5mをこえた'), ('今のナマケモノ', '今のナマケモノの 約1,000倍'), ('立ち上がる', '家の2階の窓に とどく高さ')],
          [('メガテリウム', 4000, 'kg', 1), ('今のナマケモノ', 4, 'kg', 0)], '重さ比べ', '今のナマケモノ', '出典：BBC Wildlife「Prehistoric giant ground sloths」'),
 'r9': D_(9, 'カムイサウルス', '日本・北海道むかわ町', ('kam0.jpg', 'kam1.jpg'), '長さは', [('七千二百', '約7200万年前の地層'), ('八メートル', '長さ 約8m'), ('四トンから', '体重 4〜5.3トン')], [('ほぼ全身', 'ほぼ全身の骨が見つかった'), ('むかわ竜', '愛称「むかわ竜」')],
          [('カムイサウルス', 8, 'm', 1), ('大人の人', 1.7, 'm', 0)], '長さ比べ', '四トンから', '出典：Kobayashi ほか（2019）Scientific Reports'),
 'r8': D_(8, 'ケナガマンモス', '長い毛のゾウの仲間', ('mam0.jpg', 'mam1.jpg'), 'しかも', [('三千七百', '約3,700年前まで 生きていた')], [('じつは', 'アフリカゾウと 同じくらい'), ('ウランゲル島', '北極海の ウランゲル島'), ('ピラミッド', 'ピラミッドより あとまで'), ('大陸の', '大陸では 約1万年前に消えた')],
          [('マンモスがいた', 3700, '年前まで', 1), ('ピラミッドができた', 4500, '年前', 0)], '時代比べ', 'エジプト', '出典：BBC Wildlife「Woolly mammoth vs elephant」'),
 'r7': D_(7, 'スピノサウルス', '背中に帆のある恐竜', ('spi0.jpg', 'spi1.jpg'), '体重は', [('十四メートル', '長さ 約14m'), ('七・四', '体重 約7.4トン')], [('水辺', '水辺で 魚を食べていた'), ('長さだけ', 'ティラノサウルスより 長い')],
          [('スピノサウルス', 14, 'm', 1), ('路線バス', 11, 'm', 0)], '長さ比べ', '水辺', '出典：Wikipedia「Largest extinct animals」の整理（推定）'),
 'r6': D_(6, 'ティラノサウルス', '肉食の恐竜', ('trex.jpg', 'trex.jpg'), '体重は', [('十三メートル', '長さ 約13m'), ('八・八', '体重 約8.8トン')], [('スコッティ', '最大級の標本「スコッティ」'), ('アフリカゾウ', '大きなアフリカゾウより重い'), ('二〇二四', '最大の個体は 15トンの可能性も')],
          [('ティラノサウルス', 8.8, 't', 1), ('アフリカゾウ', 6, 't', 0)], '重さ比べ', 'アフリカゾウ', '出典：Wikipedia「Largest extinct animals」、ロンドン大学クイーン・メアリー（2024年）'),
 'r5': D_(5, 'パラケラテリウム', '史上最大級の陸のほ乳類', ('par0.jpg', 'par1.jpg'), '肩の高さ', [('十八・五', '体重 約18.5トン'), ('四・八', '肩の高さ 約4.8m')], [('サイの仲間', 'サイの仲間'), ('前の動画', '前の動画で ゾウと比べたサイ'), ('ニューヨーク', '肩5.4mの骨格は 何頭分もの骨')],
          [('パラケラテリウム', 18.5, 't', 1), ('アフリカゾウ', 6, 't', 0)], '重さ比べ', '前の動画', '出典：ギネス世界記録「最大の陸のほ乳類（先史時代）」'),
 'r4': D_(4, 'モササウルス', '恐竜時代の海のトカゲ', ('mos0.jpg', 'mos1.jpg'), '長さは', [('十七・六', '長さ 少なくとも17.6m')], [('山手線', '電車1両に 近い長さ'), ('シャチの', 'シャチの 約2倍の長さ')],
          [('モササウルス', 17.6, 'm', 1), ('山手線の電車1両', 20, 'm', 0)], '長さ比べ', '山手線', '出典：Wikipedia「Largest extinct animals」の整理（推定）'),
 'r3': D_(3, 'ドレッドノータス', 'アルゼンチン・首の長い恐竜', ('dre0.jpg', 'dre1.jpg'), 'しかも', [('二十六メートル', '長さ 約26m'), ('五十九トン', '体重 約59トン')], [('若い個体', 'まだ大人になりきっていない'), ('アフリカゾウ、およそ十頭', 'アフリカゾウ 約10頭分')],
          [('ドレッドノータス', 26, 'm', 1), ('学校のプール', 25, 'm', 0)], '長さ比べ', '学校の', '出典：Wikipedia「Largest extinct animals」の整理（Lacovara ほか 2014）'),
 'r2': D_(2, 'メガロドン', '史上最大級のサメ', ('jaw_t.jpg', 'teeth.jpg'), '今のホホジロザメ', [('十六メートル', '長さ 約16m'), ('六十一トン', '体重 61トン以上')], [('二〇二二年', '2022年の研究'), ('大きく口', 'シャチほどの獲物も 丸のみ')],
          [('メガロドン', 16, 'm', 1), ('ホホジロザメ', 6, 'm', 0)], '長さ比べ', '今のホホジロザメ', '出典：Cooper ほか（2022）Science Advances（チューリッヒ大学の発表）'),
}
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]; same = sp['ph'][0] == sp['ph'][1]
        z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
        if same and t >= tsw: z = dict(z0=1.3, z1=1.45, cx0=0.58, cx1=0.6, cy0=0.45, cy1=0.47)
        im = base(p, t if t < tsw else t - tsw, tsw if t < tsw else Tt - tsw, 0.88, **z)
        shade_left(im, 0.9)
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs: t0, txt = bs[-1]; bigtxt(im, txt, 360, appear(t, t0, 0.4), 92 if len(txt) < 11 else 74 if len(txt) < 15 else 58, ACC)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs: t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=540, size=52 if len(txt) < 16 else 42)
        compare(im, t, at(key, sp['ccue'], pre), sp['cmp'], sp['ctitle'])
        rankhead(im, sp['no'], sp['name'], sp['tag'], t)
        return finish(im, caption=credit(p), src=sp['src'])
    return fn
# ---------- その他の場面 ----------
GRID = [('meg1.jpg', 20), ('art0.jpg', 19), ('arg0.jpg', 18), ('que3.jpg', 17), ('gig0.jpg', 16), ('smi0.jpg', 15), ('arc1.jpg', 14), ('dun3.jpg', 13), ('tit4.jpg', 12), ('sar0.jpg', 11),
        ('mgt0.jpg', 10), ('kam0.jpg', 9), ('mam0.jpg', 8), ('spi0.jpg', 7), ('trex.jpg', 6), ('par0.jpg', 5), ('mos0.jpg', 4), ('dre0.jpg', 3), ('jaw_t.jpg', 2), ('ant0.jpg', 1)]
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH: _TH[k] = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.0, over=1.0).copy()
    return _TH[k]
def s_hook(t, Tt, gt, pre):
    ts = at('hook', 'しかも', pre); ta = at('hook', '答えは', pre); tk = at('hook', '今日は', pre)
    if t < 0.3:
        im = base('ant0.jpg', 2, 3, 0.95, z0=1.2, z1=1.2); ctext(ImageDraw.Draw(im), (W / 2, 200), '1位は？', Fo(150), ACC, sw=6); return finish(im)
    if t < tk:
        im = base('w_back.jpg', t, tk, 0.85, z0=1.0, z1=1.15, cx0=0.6, cx1=0.55); shade_left(im, 0.95)
        alpha_text(im, (90, 250), '史上いちばん', Fo(100), WHITE, appear(t, 0.3, 0.3), anchor='lm', sw=4)
        alpha_text(im, (90, 410), '重い動物は？', Fo(120), WHITE, appear(t, 0.7, 0.3), anchor='lm', sw=5)
        if t > at('hook', '恐竜では', pre): bigtxt(im, '恐竜 ではない', 590, appear(t, at('hook', '恐竜では', pre), 0.3), 130, ACC, x=90)
        if t > ts: alpha_text(im, (90, 770), 'しかも 今も生きている', Fo(76), CY, appear(t, ts), anchor='lm', sw=3)
        if t > ta: alpha_text(im, (90, 900), '答えは 最後で', Fo(60), WHITE, appear(t, ta), anchor='lm', sw=3)
        return finish(im, '写真：' + credit('w_back.jpg').replace('写真：', '') + '（答えは最後に）')
    im = R.darkbg(W, H, (14, 22, 30)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tk + i * 0.05, 0.3)
        if a <= 0: continue
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.5), (x, y), Image.new('L', (tw, tht), int(255 * a)))
    alpha_text(im, (W / 2, 420), '絶滅した巨大生物', Fo(160), WHITE, appear(t, tk + 0.3), sw=6)
    alpha_text(im, (W / 2, 640), '20選', Fo(190), ACC, appear(t, at('hook', '二十種類', pre)), sw=6)
    if t > at('hook', '今の動物', pre): alpha_text(im, (W / 2, 840), '今の動物と 大きさ比べ', Fo(80), CY, appear(t, at('hook', '今の動物', pre)), sw=4)
    return finish(im, '写真：Wikimedia Commons ほか（各順位の場面と説明欄）')
HOOK_LAST = None
def s_sting(t, Tt, gt, pre): return ST.sting(min(t, ST.DUR - 1e-3), None, W, H)
def s_title(t, Tt, gt, pre):
    tj = at('title', '体の重さ', pre); tm = at('title', '化石から', pre)
    im = R.darkbg(W, H, (14, 22, 30)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.3), (x, y))
    alpha_text(im, (W / 2, 250), '順位の決め方', Fo(110), WHITE, appear(t, 0.1), sw=5)
    a = appear(t, tj, 0.4)
    if a > 0: box(im, 460, 390, 1000, 190, a, col=CY); alpha_text(im, (W / 2, 485), '研究で推定された 体の重さ', Fo(66), WHITE, a, sw=0)
    if t > tm: alpha_text(im, (W / 2, 720), '化石からの推定＝研究によって差がある', Fo(60), GREY, appear(t, tm), sw=3)
    return finish(im)
def s_rh(key):
    cfg = {'rh1': ('arc1.jpg', 'でも', 'ここまでは 人やクマくらい', 'ここから先は トン単位'), 'rh2': ('spi0.jpg', 'いよいよ', 'TOP 10', '恐竜と 海の巨大生物'),
           'rh3': ('dre0.jpg', 'ここからは', 'TOP 3', '50トンをこえる 本物の怪物')}[key]
    def fn(t, Tt, gt, pre):
        im = base(cfg[0], t, Tt, 0.45, z0=1.1, z1=1.25, blur=3)
        if key == 'rh1':
            alpha_text(im, (W / 2, 400), cfg[2], Fo(88), WHITE, appear(t, 0.1), sw=4)
            alpha_text(im, (W / 2, 620), cfg[3], Fo(110), ACC, appear(t, at(key, cfg[1], pre)), sw=4)
        else:
            alpha_text(im, (W / 2, 420), cfg[2], BE(300), ACC, appear(t, 0.1, 0.4), sw=0)
            alpha_text(im, (W / 2, 700), cfg[3], Fo(84), WHITE, appear(t, at(key, cfg[1], pre)), sw=4)
        return finish(im, credit(cfg[0]))
    return fn
def s_quiz(t, Tt, gt, pre):
    th = at('quiz', '陸を', pre); tq = at('quiz', '予想', pre)
    im = base('ant0.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    a = appear(t, th)
    if a > 0:
        box(im, 310, 400, 1300, 300, a, col=CY); alpha_text(im, (W / 2, 550), '陸を歩いた 史上最大級の動物', Fo(76), WHITE, a, sw=0)
    if t > tq: alpha_text(im, (W / 2, 860), '予想してみて', Fo(72), WHITE, appear(t, tq), sw=3)
    return finish(im, credit('ant0.jpg'))
def s_r1(t, Tt, gt, pre):
    tl = at('r1', '長さは', pre); tw = at('r1', '体重は', pre); te = at('r1', 'アフリカゾウ', pre)
    p = 'ant0.jpg' if t < tw else 'ant1.jpg'
    im = base(p, t if t < tw else t - tw, tw if t < tw else Tt - tw, 0.85, z0=1.03, z1=1.15); shade_left(im, 0.95)
    rankhead(im, 1, 'アルゼンチノサウルス', '約9000万年前・アルゼンチン', t)
    if t > tl: bigtxt(im, '長さ 約35m', 360, appear(t, tl, 0.4), 100, ACC, x=70)
    if t > tw: fact(im, '体重 約70トン', appear(t, tw), y=540, size=60)
    compare(im, t, te, [('アルゼンチノサウルス', 70, 't', 1), ('アフリカゾウ', 6, 't', 0)], '重さ比べ（ゾウ 約12頭分）')
    return finish(im, credit(p), src='出典：ロンドン自然史博物館「Argentinosaurus」（長さ・体重は推定）')
def s_r1b(t, Tt, gt, pre):
    tw = at('r1b', 'シロナガス', pre); tr = at('r1b', '記録に', pre); tx = at('r1b', 'アルゼンチノサウルスの', pre); tz = at('r1b', '史上いちばん重い動物は、絶滅', pre)
    if t < tw:
        im = base('ant1.jpg', t, tw, 0.4, z0=1.2, z1=1.3, blur=6)
        alpha_text(im, (W / 2, 330), '最初の問い', Fo(90), CY, appear(t, 0.1), sw=4)
        alpha_text(im, (W / 2, 520), '史上いちばん重い動物は？', Fo(110), WHITE, appear(t, 0.6), sw=5)
        if t > at('r1b', '恐竜では', pre): alpha_text(im, (W / 2, 720), '恐竜ではない', Fo(110), ACC, appear(t, at('r1b', '恐竜では', pre)), sw=5)
        return finish(im)
    p = 'w_pico.jpg' if t < tz else 'w_fluke.jpg'
    im = base(p, t - tw, Tt - tw, 0.85, z0=1.03, z1=1.18); shade_left(im, 0.95)
    bigtxt(im, 'シロナガスクジラ', 200, appear(t, tw, 0.4), 120, ACC)
    if t > tr: fact(im, '記録 190トン', appear(t, tr), y=400, size=70)
    compare(im, t, tx, [('シロナガスクジラ', 190, 't', 1), ('アルゼンチノサウルス', 70, 't', 0)], '重さ比べ（約2.7倍）')
    if t > tz: alpha_text(im, (70, 580), '今も 海で生きている', Fo(80), CY, appear(t, tz), anchor='lm', sw=4)
    ImageDraw.Draw(im).text((70, 690), '※2023年に化石が見つかったクジラ（ペルケトゥス）の推定85〜340トンもあるが、幅が大きく未確定', font=Fb(22), fill=(205, 208, 218), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    return finish(im, credit(p), src='出典：ギネス世界記録「Heaviest animal ever」（1947年の190トン）、ロンドン自然史博物館')
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (14, 22, 30)).copy()
    alpha_text(im, (W / 2, 100), 'トップ5を ふりかえると', Fo(76), WHITE, appear(t, 0.1), sw=3)
    items = [('5位 パラケラテリウム', 'par0.jpg', '約18.5トン', '五位'), ('4位 モササウルス', 'mos0.jpg', '17.6m以上', '四位'), ('3位 ドレッドノータス', 'dre0.jpg', '約59トン', '三位'),
             ('2位 メガロドン', 'jaw_t.jpg', '61トン以上', '二位'), ('1位 アルゼンチノサウルス', 'ant0.jpg', '約70トン', '一位'), ('番外 シロナガスクジラ', 'w_back.jpg', '記録190トン', '番外')]
    for i, (nm, ph, val, cue) in enumerate(items):
        a = appear(t, at('cmp', cue, pre), 0.5)
        if a <= 0: continue
        x = 40 + i * 310; y = 230; tw, th = 290, 330
        im.paste(Image.blend(Image.new('RGB', (tw, th)), thumb(ph, tw, th), a), (x, y + int((1 - a) * 30)))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=(CY if i == 5 else ACC if i == 4 else SIL) + (int(255 * a),), width=4)
        n1, n2 = nm.split(' ', 1)
        alpha_text(im, (x + tw / 2, y + th + 50), n1, Fo(44), CY if i == 5 else ACC, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 115), n2, Fo(34 if len(n2) < 9 else 26), WHITE, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 190), val, Fo(44), CY if i == 5 else ACC, a, sw=2)
    return finish(im, src='写真：各順位の場面と同じ（クレジットは説明欄）')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre)
    if t < tq:
        im = base('dre1.jpg', t, tq, 0.7, z0=1.05, z1=1.2); shade_left(im, 0.95)
        alpha_text(im, (90, 320), '化石の数字は', Fo(90), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 470), '新しい骨で 変わる', Fo(100), ACC, appear(t, at('outro', '新しい骨', pre)), anchor='lm', sw=5)
        if t > at('outro', 'いつか', pre): alpha_text(im, (90, 640), 'もっと大きな生き物が 見つかるかも', Fo(66), CY, appear(t, at('outro', 'いつか', pre)), anchor='lm', sw=3)
        return finish(im, credit('dre1.jpg'))
    im = R.darkbg(W, H, (14, 22, 30)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 185 + (i // 5) * 192; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), 'いちばん会ってみたいのは 何位？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 990), '番号で コメントしてね', Fo(52), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('w_fluke.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('sting', s_sting, 0.0, 0.0), ('title', s_title, 0.3, 0.5)]
UMA_POST = {'r16': 1.3, 'r10': 1.3, 'r8': 1.3, 'r3': 1.3, 'r1b': 1.3}   # 馬のツッコミを入れる間
for k in ['r20', 'r19', 'r18', 'r17', 'r16', 'r15', 'r14', 'rh1', 'r13', 'r12', 'r11', 'r10', 'rh2', 'r9', 'r8', 'r7', 'r6', 'r5', 'r4', 'rh3', 'r3', 'r2', 'quiz', 'r1', 'r1b']:
    fn = s_rh(k) if k.startswith('rh') else s_quiz if k == 'quiz' else s_r1 if k == 'r1' else s_r1b if k == 'r1b' else s_rank(k)
    post = 1.4 if k == 'quiz' else 0.5
    ORDER.append((k, fn, 0.35, post + UMA_POST.get(k, 0)))
ORDER += [('cmp', s_cmp, 0.4, 0.6), ('outro', s_outro, 0.3, 1.0)]
D['sting'] = ST.DUR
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
        for k, fn, pre, off, Tt in P: print(f'{int(off // 60)}:{int(off % 60):02d}', k, round(off, 2), round(Tt, 2))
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
