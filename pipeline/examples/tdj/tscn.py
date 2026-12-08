"""日本の都市伝説20選：本編の場面（python3 mscn.py main [still [keys]] / main 0|1 / main chap）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, GREY, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/tdj'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 84, 64); CY = (120, 220, 255); WHITE = (245, 246, 250); VIO = (170, 150, 255)
NOTE = '※言い伝え・うわさをもとにした紹介です。実在の場所の立ち入り禁止区域には入らないでください'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/ph/meta.json'))
def credit(name):
    m = _M.get(name, {})
    a = re.sub(r'\s+', ' ', m.get('artist', '') or '').strip()
    if 'Unknown' in a or not a or a.lower().startswith('anonymous'): a = '作者不明'
    s = ('写真（イメージ）：' if m.get('img') else '写真：') + f'{a[:30]}（{m.get("lic", "")}）' + m.get('src', 'Wikimedia Commons')
    if m.get('where'): s += '　' + m['where']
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
def nazo(im, lab, s, a, col=CY):
    """下の箱：うわさの正体・いま、その場所は"""
    if a <= 0.01: return
    f = Fo(48 if len(s) < 20 else 40); d = ImageDraw.Draw(im, 'RGBA'); y0 = 790
    d.rounded_rectangle((50, y0, 50 + max(f.getbbox(s)[2], 420) + 90, y0 + 160), 24, fill=(8, 22, 34, int(215 * a)), outline=col + (int(255 * a),), width=4)
    alpha_text(im, (95, y0 + 50), lab, Fo(34), col, a, anchor='lm', sw=0)
    alpha_text(im, (95, y0 + 112), s, f, WHITE, a, anchor='lm', sw=0)
def D_(no, name, tag, ph, sw, big, facts, nz, src, z=None): return dict(no=no, name=name, tag=tag, ph=ph, sw=sw, big=big, facts=facts, nz=nz, src=src, z=z)
SP = {
 'r20': D_(20, 'ケサランパサラン', '白い毛玉', ('kes1.jpg', 'kes2.jpg'), '正体は', [('増える', 'おしろいで 増える？'), ('効き目', '1年に2回見ると 効き目なし')], [('白くて', '白くて ふわふわの 小さな毛玉'), ('一九七〇年代', '1970年代に 全国でブーム')], ('正体は', 'わかっていること', '植物の綿毛・動物の毛 という説'), '出典：民俗の言い伝え・各地の伝承（ブームの年代は目安）'),
 'r19': D_(19, '座敷わらし', '岩手・家の神さま', ('zas1.jpg', 'zas2.jpg'), '一九一〇年', [('栄え', '住む家は 栄える'), ('かたむく', '出ていくと 家がかたむく')], [('岩手県', '岩手県などに 伝わる'), ('一九一〇年', '1910年の本『遠野物語』にも')], ('怖い話というより', 'めずらしいのは', '「会ってみたい」と言われる'), '出典：『遠野物語』（1910年）ほか'),
 'r18': D_(18, '小さいおじさん', '部屋のすみに', ('oji1.jpg', 'oji2.jpg'), '二〇〇〇年代', [('十センチ', '身長 10〜20cm'), ('すっと', '気づかれると すっと消える')], [('部屋のすみ', '部屋のすみ・公園で 見かける'), ('二〇〇〇年代', '2000年代の終わりに 一気に有名に')], None, '出典：テレビ・雑誌などで広まったうわさ（年代は目安）', z='oji'),
 'r17': D_(17, '人面犬', '夜の道・高速道路', ('jin1.jpg', 'jin2.jpg'), '一九八九年', [('ほっといて', '「ほっといてくれ」')], [('高速道路', '夜の道・高速道路に あらわれる'), ('追い抜い', '走る車を 追い抜く'), ('一九八九年', '1989〜90年ごろ 大ブーム')], ('雑誌', '広まりかた', '雑誌・テレビで 全国の小学生へ'), '出典：nippon.com「口裂け女からきさらぎ駅まで」（2019年）ほか'),
 'r16': D_(16, '人面魚', '山形・本当に見られる？', ('jgy1.jpg', 'koi1.jpg'), '一九九〇年代', [('人の顔', '人の顔に見える コイ')], [('山形県', '山形県鶴岡市 善宝寺'), ('貝喰', 'お寺の裏の「貝喰の池」'), ('一九九〇年代', '1990年代 テレビで全国に')], ('今も', 'いま、その場所は', '今も 数匹いると言われる'), '出典：ANA「善寳寺（人面魚）」'),
 'r15': D_(15, 'ターボババア', '夜の峠道', ('tbb1.jpg', 'tbb2.jpg'), '兵庫県', [('時速百キロ', '時速100kmの車を 追い抜く')], [('峠道', '夜の峠道・トンネル'), ('兵庫県', '兵庫県の六甲山 などで')], ('人面犬と同じ', 'おもしろいのは', '「追い抜く」話は 日本中に'), '出典：各地のうわさ（場所は語られている例）'),
 'r14': D_(14, 'トイレの花子さん', '学校の怪談', ('hnk1.jpg', 'hnk2.jpg'), '一九九〇年代', [('三番目', '3階・3番目の個室')], [('おかっぱ', 'おかっぱ頭・赤いスカート'), ('一九五〇年代', '1950年代ごろから 各地の学校で'), ('一九九〇年代', '1990年代 本や映画に')], ('日本でいちばん', '広まりかた', '日本でいちばん有名な 学校の怪談'), '出典：学校の怪談として語られてきたうわさ（年代は目安）'),
 'r13': D_(13, 'メリーさんの電話', '電話・人形', ('tel1.jpg', 'tel2.jpg'), 'そして、最後', [('今、ゴミ置き場', '「今、ゴミ置き場にいるの」'), ('あなたの、後ろ', '「今、あなたの後ろにいるの」')], [('捨てた', '引っこしで 捨てた人形'), ('駅、家', 'ゴミ置き場 → 駅 → 家の前 →')], None, '出典：電話にまつわるうわさ・怪談', z='mry'),
 'r12': D_(12, '口裂け女', '全国に広まったうわさ', ('gif1.jpg', 'gif2.jpg'), '先生や', [('わたし、きれい', '「わたし、きれい？」')], [('マスク', 'マスクをした 女の人'), ('一九七八年', '1978年の終わり 岐阜県から'), ('半年', 'わずか半年ほどで 全国へ')], ('先生や', '本当に起きたこと', '見回り・集団で帰らせた地域も'), '出典：nippon.com「口裂け女からきさらぎ駅まで」（2019年）'),
 'r11': D_(11, 'おいてけ堀', '江戸・本所七不思議', ('oit1.jpg', 'oit2.jpg'), '気にせず', [('おいてけ、おいてけ', '「おいてけ… おいてけ…」')], [('本所', '今の 東京・墨田区あたり'), ('気にせず', '帰ると 魚が1匹残らず消える')], ('錦糸町', 'いま、その場所は', '錦糸町の近くの公園に 案内'), '出典：本所七不思議の言い伝え（墨田区）'),
 'r10': D_(10, '夜行さん', '徳島の妖怪', ('yak1.jpg', 'yak2.jpg'), 'この夜は', [('首のない馬', '首のない馬に乗った 一つ目の鬼')], [('徳島県', '徳島県に 伝わる'), ('大みそか', '大みそか・節分などの夜'), ('この夜は', 'この夜は 外に出てはいけない')], ('もし出会って', '言い伝えでは', 'ぞうりを頭にのせ ふせれば助かる'), '出典：徳島県に伝わる妖怪の言い伝え'),
 'r9': D_(9, '八幡の藪知らず', '千葉・入ってはいけない森', ('yag1.jpg', 'yag2.jpg'), '今も', [('二度と', '入ると 二度と出られない')], [('市川市', '千葉県市川市・市役所の向かい'), ('江戸時代', '江戸時代から「禁足地」')], ('今も', 'いま、その場所は', '入れるのは 入り口の神社の一画だけ'), '出典：乗りものニュース（2026年1月）、鉄道チャンネル（2022年）'),
 'r8': D_(8, '件（くだん）', '人の顔に牛の体', ('kdn1.jpg', 'cow1.jpg'), 'この絵を', [('必ず当たる', '予言は 必ず当たる')], [('人の顔', '人の顔に 牛の体'), ('一八三六年', '1836年（天保7年）のかわら版'), ('豊作', '「豊作になる」という予言')], ('この絵を', '言い伝えでは', '絵をはると 災いをさける'), '出典：天保7年のかわら版（画面の絵）ほか'),
 'r7': D_(7, '隙間女', '家具のすき間', ('skm1.jpg', 'skm2.jpg'), '人が入れる', [('数センチ', 'すき間は わずか数cm')], [('たんす', 'たんすと 壁の間'), ('じっと', 'じっと こちらを見ている')], ('この話', 'この話のこわさ', '家具のすき間が 気になってしまう'), '出典：怪談として語られてきたうわさ', z='skm'),
 'r6': D_(6, '時空のおっさん', 'ネット発', ('jik1.jpg', 'jik2.jpg'), 'そこへ', [('消えている', '人も 車も 消えた街')], [('作業着', '作業着の おじさん'), ('なんでここに', '「なんでここにいるんだ」'), ('元の世界', '気づくと 元の世界')], ('二〇〇〇年代', '広まりかた', '2000年代から ネットに体験談'), '出典：ネットの掲示板で語られたうわさ／くわしくは 12/4 の回'),
 'r5': D_(5, 'ヤマノケ', 'ネット発・山の怪', ('ymn1.jpg', 'ymn2.jpg'), 'すると', [('片足', '片足で ぴょん ぴょん'), ('テン', '「テン… ソウ… メツ…」')], [('夜の', '夜の山道で 車が止まる'), ('白い', '白い のっぺりしたもの')], ('見た人', '言い伝えでは', '見た人に とりつく'), '出典：ネットの掲示板で語られた怪談'),
 'r4': D_(4, '八尺様', 'ネット発・背の高い女', ('hss1.jpg', 'hss2.jpg'), 'ぽぽぽ', [('生け垣より', '生け垣より 背が高い'), ('およそ', '身長 約2m40cm')], [('ぽぽぽ', '「ぽぽぽ」と笑う'), ('村は', '村は お地蔵さまで封じられている')], None, '出典：ネットの掲示板で語られた怪談（1尺＝約30.3cm、ドアは約2mで計算）', z='hss'),
 'r3': D_(3, 'くねくね', 'ネット発・夏の田んぼ', ('knk1.jpg', 'knk2.jpg'), 'かかしでも', [('くねくねと', '白いものが くねくね')], [('夏の', '夏の田んぼの はるか向こう'), ('風もない', '風もないのに 動き続ける')], ('近くで', '言い伝えでは', '正体を知ると おかしくなる'), '出典：ネットの掲示板で語られた怪談／くわしくは 11/30 の回'),
 'r2': D_(2, '牛の首', '中身のない怪談', ('ush1.jpg', 'ush2.jpg'), 'その結果', [('いちばん怖い', '日本でいちばん怖い話'), ('だれも、いない', '話の中身を 知る人はいない')], [('ふるえ', '聞くと ふるえが止まらない'), ('だから', 'だから だれも話さない')], ('話の中身が', 'つまり', '中身が 存在しない怪談'), '出典：語りつがれてきた怪談（1960年代に小説で広く知られた）'),
}
# ---------- 特別な図 ----------
def hss_bar(im, t, a):
    """身長の比べ：大人の男性 約171cm／家のドア 約200cm／八尺様 約242cm"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); g = ease(t / 1.6); fl = 900; sc = 2.5; x0 = 1130
    box(im, x0 - 50, 220, 780, 760, a, col=(200, 205, 215))
    for i, (nm, v, col) in enumerate((('大人の男性', 171, (200, 205, 215)), ('家のドア', 200, CY), ('八尺様', 242, ACC))):
        x = x0 + 40 + i * 240; hh = v * sc * (g if i == 2 else 1)
        if i == 1:
            d.rectangle((x - 60, fl - hh, x + 60, fl), outline=col + (int(255 * a),), width=6); d.ellipse((x + 36, fl - hh / 2 - 8, x + 52, fl - hh / 2 + 8), fill=col + (int(255 * a),))
        elif i == 0:
            d.ellipse((x - 28, fl - hh, x + 28, fl - hh + 56), fill=col + (int(230 * a),)); d.rounded_rectangle((x - 40, fl - hh + 62, x + 40, fl), 16, fill=col + (int(230 * a),))
        else:
            if hh > 70:
                d.ellipse((x - 26, fl - hh + 22, x + 26, fl - hh + 74), fill=(235, 236, 240, int(200 * a)))
                d.ellipse((x - 62, fl - hh + 6, x + 62, fl - hh + 34), fill=(250, 250, 252, int(240 * a)))
                d.polygon([(x - 30, fl - hh + 80), (x + 30, fl - hh + 80), (x + 60, fl), (x - 60, fl)], fill=(240, 242, 246, int(200 * a)))
        alpha_text(im, (x, fl + 34), nm, Fo(32), col, a, sw=2)
        alpha_text(im, (x, fl - hh - 34), f'約{int(v * (g if i == 2 else 1))}cm', Fo(36), col, a, sw=2)
    d.line((x0 - 20, fl, x0 + 700, fl), fill=(220, 224, 232, int(255 * a)), width=4)
def mry_steps(im, t, a, k):
    """電話のたびに近づく：ゴミ置き場 → 駅 → 家の前 → 後ろ"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0 = 1110; y0 = 340
    box(im, x0 - 40, y0 - 60, 770, 470, a, col=(200, 205, 215))
    for i, nm in enumerate(('ゴミ置き場', '駅', '家の前', 'あなたの後ろ')):
        ai = a * (1.0 if i < k else 0.25); y = y0 + i * 100
        col = ACC if i == 3 else WHITE
        d.ellipse((x0, y, x0 + 50, y + 50), fill=col + (int(255 * ai),)); ctext(d, (x0 + 25, y + 25), str(i + 1), BE(40), (20, 20, 20, int(255 * ai)))
        alpha_text(im, (x0 + 80, y + 25), nm, Fo(52), col, ai, anchor='lm', sw=0)
        if i < 3: d.line((x0 + 25, y + 56, x0 + 25, y + 94), fill=(200, 205, 215, int(200 * ai)), width=4)
def oji_bar(im, t, a):
    """身長の比べ：小さいおじさん 10〜20cm と 500mLペットボトル 約20cm"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); g = ease(t / 1.2); fl = 980; sc = 17; x0 = 1180
    box(im, x0 - 60, 560, 680, 500, a, col=(200, 205, 215))
    x = x0 + 130; hh = 20 * sc
    d.rounded_rectangle((x - 40, fl - hh + 40, x + 40, fl), 18, fill=(150, 200, 230, int(150 * a))); d.rectangle((x - 18, fl - hh, x + 18, fl - hh + 44), fill=(150, 200, 230, int(150 * a)))
    alpha_text(im, (x, fl + 30), 'ペットボトル 約20cm', Fo(30), CY, a, sw=2)
    x = x0 + 420; hh = 15 * sc * g
    if hh > 70:
        d.ellipse((x - 26, fl - hh, x + 26, fl - hh + 52), fill=(235, 210, 190, int(240 * a))); d.rounded_rectangle((x - 40, fl - hh + 56, x + 40, fl), 14, fill=(90, 100, 130, int(240 * a)))
    alpha_text(im, (x, fl + 30), 'おじさん 10〜20cm', Fo(30), ACC, a, sw=2)
    d.line((x0 - 30, fl, x0 + 590, fl), fill=(220, 224, 232, int(255 * a)), width=4)
def skm_gap(im, t, a):
    """たんすと壁の間の、数cmのすき間（細い黒い線）と、のぞく目"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = 1180, 300; g = ease(t / 1.5)
    box(im, x0 - 40, y0 - 40, 640, 640, a, col=(200, 205, 215))
    d.rectangle((x0, y0, x0 + 330, y0 + 560), fill=(92, 66, 46, int(255 * a)))
    for k in range(4): d.rectangle((x0 + 20, y0 + 30 + k * 130, x0 + 310, y0 + 140 + k * 130), outline=(60, 42, 30, int(255 * a)), width=4)
    d.rectangle((x0 + 344, y0, x0 + 560, y0 + 560), fill=(150, 148, 140, int(255 * a)))
    d.rectangle((x0 + 330, y0, x0 + 344, y0 + 560), fill=(4, 4, 6, int(255 * a)))
    if g > 0.5:
        ae = a * fade((g - 0.5) * 2); cy = y0 + 210
        d.ellipse((x0 + 332, cy - 5, x0 + 342, cy + 5), fill=(235, 235, 235, int(255 * ae))); d.ellipse((x0 + 335, cy - 2, x0 + 339, cy + 2), fill=(0, 0, 0, int(255 * ae)))
    alpha_text(im, (x0 + 337, y0 + 600), '↑ 数cm', Fo(36), ACC, a, sw=2)
FOCUS = {'kdn1.jpg': 0.45}
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]
        z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
        if p in FOCUS: z['cy0'] = z['cy1'] = FOCUS[p]
        im = base(p, t if t < tsw else t - tsw, tsw if t < tsw else Tt - tsw, 0.85, **z)
        R.fog(im, gt, 0.16)
        shade_left(im, 0.9)
        zz = sp['z']
        if zz == 'hss': tz = at(key, '一尺', pre); hss_bar(im, t - tz, appear(t, tz, 0.4) * (1 - appear(t, at(key, 'ぽぽぽ', pre) + 0.5, 0.4)))
        if zz == 'oji': tz = at(key, '身長', pre); oji_bar(im, t - tz, appear(t, tz, 0.4) * (1 - appear(t, at(key, '二〇〇〇年代', pre), 0.4)))
        if zz == 'skm': tz = at(key, 'わずか', pre); skm_gap(im, t - tz, appear(t, tz, 0.4) * (1 - appear(t, at(key, 'この話', pre), 0.4)))
        if zz == 'mry':
            cues = ['ゴミ置き場', '駅、', '家の前', 'あなたの、後ろ']; k = sum(1 for c in cues if t >= at(key, c, pre))
            mry_steps(im, t, appear(t, at(key, 'ゴミ置き場', pre), 0.4) * (1 - appear(t, at(key, '電話という', pre) + 0.5, 0.4)), k)
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs: t0, txt = bs[-1]; bigtxt(im, txt, 360, appear(t, t0, 0.4), 92 if len(txt) < 11 else 74 if len(txt) < 15 else 58, ACC)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs: t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=560, size=54 if len(txt) < 16 else 44)
        if sp['nz']: th = at(key, sp['nz'][0], pre); nazo(im, sp['nz'][1], sp['nz'][2], appear(t, th, 0.5))
        rankhead(im, sp['no'], sp['name'], sp['tag'], t)
        return finish(im, caption=credit(p), src=sp['src'])
    return fn
# ---------- その他の場面 ----------
GRID = [('kes1.jpg', 20), ('zas1.jpg', 19), ('oji1.jpg', 18), ('jin1.jpg', 17), ('jgy1.jpg', 16), ('tbb1.jpg', 15), ('hnk1.jpg', 14), ('tel1.jpg', 13), ('gif1.jpg', 12), ('oit1.jpg', 11),
        ('yak1.jpg', 10), ('yag1.jpg', 9), ('kdn1.jpg', 8), ('skm1.jpg', 7), ('jik1.jpg', 6), ('ymn1.jpg', 5), ('hss1.jpg', 4), ('knk1.jpg', 3), ('ush1.jpg', 2), ('ksr1.jpg', 1)]
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH: _TH[k] = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.0, over=1.0).copy()
    return _TH[k]
def sign(im, cx, cy, s, a, name='きさらぎ', kana='kisaragi'):
    """駅名標（架空）：白い板に駅名、左右は「？」"""
    if a <= 0.01: return
    L = Image.new('RGBA', (int(s * 2.2), int(s * 0.9)), (0, 0, 0, 0)); d = ImageDraw.Draw(L); w, h = L.size
    d.rectangle((0, 0, w, h), fill=(240, 242, 238, 255), outline=(60, 60, 60, 255), width=4)
    d.rectangle((0, h * 0.62, w, h * 0.74), fill=(40, 90, 70, 255))
    ctext(d, (w / 2, h * 0.32), name, Fo(s * 0.34), (20, 20, 24)); 
    ctext(d, (w * 0.1, h * 0.86), '← ？', Fo(s * 0.1), (20, 20, 24)); ctext(d, (w * 0.9, h * 0.86), '？ →', Fo(s * 0.1), (20, 20, 24))
    gl = Image.new('L', L.size, 0); ImageDraw.Draw(gl).rectangle((0, 0, w, h), fill=int(255 * a))
    im.paste(L.convert('RGB'), (int(cx - w / 2), int(cy - h / 2)), Image.fromarray(np.minimum(np.asarray(L.getchannel('A')), np.asarray(gl))))
def s_hook(t, Tt, gt, pre):
    tw = at('hook', 'ネットで', pre); t1 = at('hook', 'そして', pre); tk = at('hook', '今日は', pre)
    if t < t1:
        im = base('hss1.jpg', t, t1, 0.75, z0=1.0, z1=1.18, cx0=0.5, cx1=0.6); R.fog(im, gt, 0.2); shade_left(im, 0.95)
        alpha_text(im, (90, 230), '身長', Fo(90), WHITE, 1.0, anchor='lm', sw=4)
        alpha_text(im, (90, 400), '約2m40cm', Fo(170), ACC, 1.0 if t > 0.2 else 0.0, anchor='lm', sw=6)
        hss_bar(im, t, 1.0)
        if t > tw: alpha_text(im, (90, 600), 'ネットで生まれた話は', Fo(64), WHITE, appear(t, tw), anchor='lm', sw=3); alpha_text(im, (90, 700), 'なぜ 日本中に？', Fo(64), CY, appear(t, tw + 1.0), anchor='lm', sw=3)
        return finish(im, credit('hss1.jpg'))
    if t < tk:
        im = base('ksr1.jpg', t - t1, tk - t1, 0.7, z0=1.05, z1=1.2); R.fog(im, gt, 0.2)
        sign(im, W / 2, 470, 400, appear(t, t1 + 0.6))
        alpha_text(im, (W / 2, 160), '1位は 地図のどこにもない 駅', Fo(80), WHITE, appear(t, t1), sw=4)
        return finish(im, credit('ksr1.jpg'))
    im = R.darkbg(W, H, (14, 16, 34)).copy(); tw_, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tk + i * 0.05, 0.3)
        if a <= 0: continue
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw_, tht, 0.5), (x, y), Image.new('L', (tw_, tht), int(255 * a)))
    alpha_text(im, (W / 2, 420), '日本の 都市伝説', Fo(160), WHITE, appear(t, tk + 0.3), sw=6)
    alpha_text(im, (W / 2, 640), '20選', Fo(190), ACC, appear(t, at('hook', '二十個', pre)), sw=6)
    alpha_text(im, (W / 2, 800), 'ネット・学校・昔の言い伝え', Fo(56), CY, appear(t, at('hook', 'ネットや', pre)), sw=3)
    return finish(im, '写真：Wikimedia Commons ほか（各順位の場面と説明欄）')
def s_title(t, Tt, gt, pre):
    tj = at('title', '順位は', pre); tm = at('title', 'うわさの中身', pre)
    im = R.darkbg(W, H, (14, 16, 34)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        x = 65 + (i % 5) * 360; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.3), (x, y))
    alpha_text(im, (W / 2, 250), 'すべて 言い伝え・うわさ', Fo(100), WHITE, appear(t, 0.1), sw=5)
    a = appear(t, tj, 0.4)
    if a > 0: box(im, 330, 390, 1260, 180, a, col=CY); alpha_text(im, (W / 2, 480), '順位 ＝ 怖さ ＋ どれだけ広まったか', Fo(60), WHITE, a, sw=0)
    if t > at('title', 'このチャンネル', pre): alpha_text(im, (W / 2, 650), '＝ このチャンネルの目安', Fo(60), GREY, appear(t, at('title', 'このチャンネル', pre)), sw=3)
    if t > tm:
        a = appear(t, tm); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((300, 760, 940, 920), 24, fill=(50, 12, 12, int(215 * a)), outline=ACC + (int(255 * a),), width=4)
        alpha_text(im, (620, 840), 'うわさの中身', Fo(60), ACC, a, sw=0)
        a2 = appear(t, at('title', '今わかっている', pre))
        d.rounded_rectangle((980, 760, 1620, 920), 24, fill=(10, 40, 50, int(215 * a2)), outline=CY + (int(255 * a2),), width=4)
        alpha_text(im, (1300, 840), '今わかっていること', Fo(56), CY, a2, sw=0)
    return finish(im)
def s_rh(key):
    cfg = {'rh1': ('tun1.jpg', 'ここから先', 'ここまでは どこか ゆかい', 'ここから だんだん 怖くなる'), 'rh2': ('yak2.jpg', '昔から', 'TOP 10', '昔から伝わる ぞっとする話'),
           'rh3': ('ymn2.jpg', 'ネットの時代', 'TOP 5', 'ネットの時代に 生まれた話')}[key]
    def fn(t, Tt, gt, pre):
        im = base(cfg[0], t, Tt, 0.45, z0=1.1, z1=1.25, blur=3); R.fog(im, gt, 0.2)
        if key == 'rh1':
            alpha_text(im, (W / 2, 400), cfg[2], Fo(88), WHITE, appear(t, 0.1), sw=4)
            alpha_text(im, (W / 2, 620), cfg[3], Fo(96), ACC, appear(t, at(key, cfg[1], pre)), sw=4)
        else:
            alpha_text(im, (W / 2, 420), cfg[2], BE(300), ACC, appear(t, 0.1, 0.4), sw=0)
            alpha_text(im, (W / 2, 700), cfg[3], Fo(84), WHITE, appear(t, at(key, cfg[1], pre)), sw=4)
        return finish(im, credit(cfg[0]))
    return fn
def s_quiz(t, Tt, gt, pre):
    th = at('quiz', '中身のない', pre); tq = at('quiz', '予想', pre)
    im = base('ksr2.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6); R.fog(im, gt, 0.25)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    a = appear(t, th)
    if a > 0:
        box(im, 310, 400, 1300, 340, a, col=CY); alpha_text(im, (W / 2, 495), '中身のない怪談より さらに有名な', Fo(64), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 630), 'ネットの怪談', Fo(100), ACC, appear(t, th + 1.0), sw=0)
    if t > tq: alpha_text(im, (W / 2, 880), '予想してみて', Fo(72), WHITE, appear(t, tq), sw=3)
    return finish(im, credit('ksr2.jpg'))
def s_r1(t, Tt, gt, pre):
    t04 = at('r1', '二〇〇四年', pre); ts = at('r1', '静岡県', pre); tn = at('r1', 'なかなか', pre); tk = at('r1', 'やっと', pre); td = at('r1', 'まわりには', pre)
    im = base('ksr1.jpg', t, Tt, 0.72, z0=1.05, z1=1.2, cx0=0.55, cx1=0.5); R.fog(im, gt, 0.2); shade_left(im, 0.95)
    rankhead(im, 1, 'きさらぎ駅', 'ネット発・存在しない駅', t)
    if t > t04: fact(im, '2004年 ネットの掲示板に書きこみ', appear(t, t04), y=330, size=48, x=90)
    if t > ts: alpha_text(im, (90, 470), '静岡県の 新浜松駅から 乗った電車が', Fo(50), WHITE, appear(t, ts), anchor='lm', sw=3)
    if t > tn: bigtxt(im, 'なかなか 止まらない', 580, appear(t, tn, 0.4), 72, ACC, x=90)
    if t > tk: sign(im, 1430, 640, 360, appear(t, tk + 0.6, 0.6))
    if t > td: alpha_text(im, (90, 760), 'まわりには だれもいない', Fo(64), CY, appear(t, td), anchor='lm', sw=3)
    return finish(im, credit('ksr1.jpg'), src='出典：nippon.com「口裂け女からきさらぎ駅まで」（2019年）ほか')
def s_r1b(t, Tt, gt, pre):
    tj = at('r1b', '読んでいた', pre); tm = at('r1b', 'でも、', pre); tp = at('r1b', 'そして', pre); te = at('r1b', 'この話', pre)
    im = base('ksr2.jpg', t, Tt, 0.62, z0=1.03, z1=1.15); R.fog(im, gt, 0.22); shade_left(im, 0.95)
    rankhead(im, 1, 'きさらぎ駅', 'ネット発・存在しない駅', 5.0)
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = 1150, 300
    box(im, x0 - 30, y0 - 30, 700, 560, 1.0, col=(200, 205, 215))
    posts = ['電車が 止まらない…', 'きさらぎ駅 という駅に', 'だれもいない', '（だいじょうぶ？）', '（線路を歩いてみて）', '……']
    n = 1 + int(max(0, t) / 1.1)
    for i, s in enumerate(posts[:min(n, len(posts))]):
        if t > tp and i == len(posts) - 1: continue
        col = CY if s.startswith('（') else WHITE
        alpha_text(im, (x0 + 10, y0 + 30 + i * 82), s, Fo(40), col, 1.0, anchor='lm', sw=0)
    if t > tp: alpha_text(im, (x0 + 320, y0 + 470), '書きこみは ここで止まった', Fo(38), ACC, appear(t, tp), sw=2)
    if t > tj: alpha_text(im, (90, 340), '読んでいた人が 返事をした', Fo(54), WHITE, appear(t, tj), anchor='lm', sw=3)
    if t > tm: bigtxt(im, '地図の どこにもない', 480, appear(t, tm, 0.4), 80, ACC, x=90)
    if t > te: fact(im, '2020年代には 映画にも', appear(t, te), y=660, size=54, x=90)
    return finish(im, credit('ksr2.jpg'), src='※書きこみの文は 再現したイメージです')
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (14, 16, 34)).copy()
    alpha_text(im, (W / 2, 110), 'トップ5を ふりかえると', Fo(80), WHITE, appear(t, 0.1), sw=3)
    items = [('5位 ヤマノケ', 'ymn1.jpg', '片足で', 'はねてくる', '五位'), ('4位 八尺様', 'hss1.jpg', '身長', '約2m40cm', '四位'), ('3位 くねくね', 'knk1.jpg', '正体を', '知ってはいけない', '三位'),
             ('2位 牛の首', 'ush1.jpg', '中身を', '知る人がいない', '二位'), ('1位 きさらぎ駅', 'ksr1.jpg', '地図の', 'どこにもない駅', 'そして')]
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
    tq = at('outro', 'では、最後', pre); td = at('outro', 'ただ', pre)
    if t < tq:
        im = base('yag1.jpg', t, tq, 0.75, z0=1.05, z1=1.25); R.fog(im, gt, 0.2); shade_left(im, 0.95)
        alpha_text(im, (90, 300), '都市伝説は', Fo(90), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 460), '形を変えて 生き続ける', Fo(96), ACC, appear(t, at('outro', '形を', pre)), anchor='lm', sw=5)
        if t > td:
            a = appear(t, td); d = ImageDraw.Draw(im, 'RGBA')
            d.rounded_rectangle((70, 600, 1350, 780), 24, fill=(10, 40, 50, int(215 * a)), outline=CY + (int(255 * a),), width=4)
            alpha_text(im, (710, 690), '立ち入り禁止の場所には 入らない', Fo(60), CY, a, sw=0)
        return finish(im, credit('yag1.jpg'))
    im = R.darkbg(W, H, (14, 16, 34)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 185 + (i // 5) * 192; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), 'いちばん怖かったのは 何位？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 990), '番号で コメントしてね', Fo(52), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('ksr2.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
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
