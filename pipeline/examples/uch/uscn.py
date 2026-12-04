"""宇宙の怖い話20選：本編の場面（python3 uscn.py main [still [keys]] / main 0|1）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, GREY, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/uch'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 92, 72); CY = (120, 220, 255); WHITE = (245, 246, 250)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（順位は怖さで決めた目安。数字は資料による目安）'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/cand/meta2.json'))
ILLU = {'apo1.jpg', 'rogue1.jpg', 'ns2.jpg', 'mag1.jpg', 'gam2.jpg', 'bh1.jpg', 'bh2.jpg', 'bh3.jpg'}
NOTEPH = {'rogue1.jpg': '想像図（褐色わい星の絵をイメージとして使用）', 'gam2.jpg': '想像図（ブレーザー。イメージ）', 'deep1.jpg': 'ハッブル・ディープ・フィールド',
          'pneb1.jpg': 'ほかの星が最後に残したガス（イメージ）', 'ven2.jpg': 'レーダーで作った立体図（高さと色は強調）', 'apo2.jpg': 'レーダー観測の画像',
          'gam1.jpg': 'フェルミ望遠鏡が見たガンマ線の空', 'dsn1.jpg': '電波のアンテナ（イメージ）', 'orion2.jpg': 'スペースシャトルから見たオリオン座（明るさを強調）',
          'gc1.jpg': '天の川銀河の中心（赤外線）', 'pers1.jpg': 'ペルセウス座銀河団（X線などの合成）', 'grs1.jpg': '色を強調', 'limb1.jpg': '宇宙ステーションから見た地球',
          'aur1.jpg': '宇宙ステーションから見たオーロラ', 'flare1.jpg': '太陽フレア（波長ごとの画像）', 'nep2.jpg': 'ボイジャー2号が見た黒いうず', 'earth1.jpg': '地球（合成画像）'}
def credit(name):
    m = _M[name]; cr = m['cr'] or ('NASA/GSFC' if m['nid'].startswith('GSFC') else 'NASA')
    nid = m['nid'] if not m['nid'].startswith('GSFC') else m['nid'].replace('GSFC_20171208_Archive_', '')
    s = f'画像：{cr}（{nid}）'
    if name in ILLU and name not in NOTEPH: s += '　想像図'
    if name in NOTEPH: s += '　' + NOTEPH[name]
    return s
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
    kw.setdefault('blue', 0.12); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC, fill=(8, 10, 16)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
_SL = {}
def shade_left(im, a=1.0):
    k = round(a, 2)
    if k not in _SL:
        g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
        for x in range(0, 1300, 10): gd.rectangle((x, 0, x + 10, H), fill=int(170 * k * (1 - x / 1300) ** 1.3))
        _SL[k] = g
    im.paste((0, 0, 0), (0, 0), _SL[k])
def human(d, x, yb, hp, a=1.0, col=(220, 225, 235), sx=1.0):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr * sx, yb - hp, x + hr * sx, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26 * sx; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, min(bw, hp) * 0.06), fill=c)
    lw = hp * 0.1 * sx; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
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
    alpha_text(im, (nx, 82), name, Fo(80 if len(name) < 9 else 60 if len(name) < 12 else 46), WHITE, appear(t, 0.25, 0.5), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); ta = appear(t, 0.45, 0.5); f = Fo(34); tw = f.getbbox(tag)[2]
    d.rounded_rectangle((nx, 140, nx + tw + 36, 194), 12, fill=CY + (int(230 * ta),)); ctext(d, (nx + 18 + tw / 2, 167), tag, f, (10, 20, 30) + (int(255 * ta),))
    ladder(im, no, a)
def bigtxt(im, s, y, a, size=96, col=WHITE, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Fo(size), col, a, anchor='lm', sw=4)
def fact(im, s, a, y=560, size=54, x=70):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a, col=CY); alpha_text(im, (x + 35, y), s, f, WHITE, a, anchor='lm', sw=0)
def cmpbar(im, s, a, lab='くらべると'):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); y0 = 790; d.rounded_rectangle((50, y0, 50 + Fo(58).getbbox(s)[2] + 90, y0 + 160), 24, fill=(120, 20, 15, int(200 * a)), outline=ACC + (int(255 * a),), width=4)
    alpha_text(im, (95, y0 + 52), lab, Fo(36), (255, 210, 200), a, anchor='lm', sw=0)
    alpha_text(im, (95, y0 + 112), s, Fo(58), WHITE, a, anchor='lm', sw=0)
# ---------- 特別な絵 ----------
_rng = np.random.default_rng(5)
DEB = [(_rng.uniform(0, 2 * math.pi), _rng.uniform(1.03, 1.35), _rng.uniform(-0.5, 0.5), _rng.uniform(0.6, 1.4)) for _ in range(420)]
def debris(im, t, a):
    """地球のまわりを回るゴミ（点はイメージ）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy, r = 1340, 560, 330
    for th0, rr, tilt, sp in DEB:
        th = th0 + t * 0.18 * sp / rr ** 1.5; x = cx + r * rr * math.cos(th); y = cy + r * rr * math.sin(th) * (0.35 + 0.3 * tilt) + tilt * 80 * math.cos(th)
        if math.sin(th) < 0 and (x - cx) ** 2 + ((y - cy)) ** 2 < r * r: continue
        d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=(255, 220, 200, int(220 * a)))
def earthdisk(im, a=1.0):
    e = R.photo('earth1.jpg', 700, 700, bright=0.95, blue=0.0, over=1.0).resize((700, 700))
    m = Image.new('L', (700, 700), 0); ImageDraw.Draw(m).ellipse((20, 20, 680, 680), fill=int(255 * a)); im.paste(e, (1340 - 350, 560 - 350), m.filter(ImageFilter.GaussianBlur(2)))
_VD = [(_rng.uniform(0, 1), _rng.uniform(0, 1)) for _ in range(60)]
def voidring(im, t, a):
    if a <= 0.01: return
    cx, cy, r = 1330, 600, 330
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=int(235 * a)); im.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im, 'RGBA')
    for i, (u, v) in enumerate(_VD):
        rr = r * 0.92 * math.sqrt(u); th = 2 * math.pi * v; x = cx + rr * math.cos(th); y = cy + rr * math.sin(th)
        if i < 60 * min(1, (t % 100) / 3 + 0.0): d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(230, 220, 200, int(230 * a)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=CY + (int(200 * a),), width=3)
    alpha_text(im, (cx, cy + r + 50), '直径 約3億3000万光年（イメージ）', Fb(34), CY, a, sw=2)
def orion(t):
    src = Image.open(f'{G}/ph/orion2.jpg').convert('RGB')
    z = 1.0 + 0.05 * min(1, t / 12); s = 1920 * z / src.width
    if not hasattr(orion, 'c'): orion.c = {}
    k = round(z, 3)
    if k not in orion.c: orion.c = {k: src.resize((int(src.width * s), int(src.height * s)), Image.BILINEAR)}
    big = orion.c[k]; ox = (big.width - 1920) * 0.6; oy = 120 * z
    im = big.crop((int(ox), int(oy), int(ox) + W, int(oy) + H)); bx = 0.694 * big.width - ox; by = 0.231 * big.height - oy
    return im, bx, by
def betelsize(im, t, a):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); g = ease(t / 2.5); cx, cy = 1300, 600
    rr = 2 + 640 * g
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(150, 40, 20, int(110 * a)), outline=(255, 120, 70, int(230 * a)), width=8)
    d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(255, 245, 200, int(255 * a)))
    d.line((cx + 6, cy - 6, cx + 60, cy - 60), fill=(255, 255, 255, int(220 * a)), width=3)
    alpha_text(im, (cx + 70, cy - 75), '太陽（この点）', Fb(34), WHITE, a, anchor='lm', sw=2)
# ---------- 各順位 ----------
def D_(no, name, tag, ph, sw, big, facts, hum, src, z=None): return dict(no=no, name=name, tag=tag, ph=ph, sw=sw, big=big, facts=facts, hum=hum, src=src, z=z)
SP = {
 'r20': D_(20, '宇宙の温度差', '宇宙ステーション', ('iss1.jpg', 'limb1.jpg'), '空気がない', [('およそ百二十', '日なた 約120℃'), ('日かげ', '日かげ 約−150℃以下')], [('空気がない', '空気がなく 熱をやわらげない'), ('およそ九十分', '約90分で 地球を1周'), ('四十五分', '45分ごとに 昼と夜')], None, '出典：NASA（宇宙ステーションの外の温度の目安）'),
 'r19': D_(19, '見えない放射線', '宇宙ステーション', ('aur1.jpg', 'iss2.jpg'), '目をとじる', [('およそ〇', '1日 約0.5〜1ミリシーベルト')], [('これは', '地上の 約半年分'), ('目をとじる', '目をとじると 光が見える？'), ('放射線が、目', '放射線が目を通るときの光')], ('これは', '1日で 地上の約半年分'), '出典：JAXA「宇宙放射線」'),
 'r18': D_(18, '宇宙ゴミ', '地球のまわり', ('earth1.jpg', 'iss3.jpg'), '小さなかけら', [('およそ四万', '追跡 約4万個'), ('一センチ', '1cm以上 約120万個（推定）'), ('その速さ', '秒速 約7〜8km')], [('小さなかけら', 'かけらでも 宇宙船に穴'), ('だから', 'ゴミをよけて 動く')], ('ライフル', 'ライフルの弾の 約8倍'), '出典：ESA「Space Environment Report 2025」'),
 'r17': D_(17, '小惑星アポフィス', '小惑星', ('apo1.jpg', 'apo1.jpg'), '二〇二九', [('およそ三百四十', '直径 約340m'), ('二〇二九', '2029年4月13日'), ('およそ三万二千', '地表から 約3万2000km')], [('天気の', '静止衛星（約3万6000km）より内側'), ('ただし', 'ぶつかる心配はない（NASA）')], ('東京タワー', '東京タワー（333m）と ほぼ同じ'), '出典：NASA「Apophis」'),
 'r16': D_(16, '金星', '惑星', ('ven3.jpg', 'ven2.jpg'), '空には', [('およそ四百六十五', '地面 約465℃'), ('およそ九十二', '気圧 約92倍')], [('空には', '空には 硫酸の雲'), ('一九八二', '1982年 ベネラ13号'), ('およそ百二十七', '着陸から 約127分で 通信がとだえた')], ('海の', '深さ約900mの水圧と同じ'), '出典：NASA「Venus」、Venera 13 の記録'),
 'r15': D_(15, '木星の大赤斑', '惑星', ('jup1.jpg', 'grs1.jpg'), 'その大きさ', [('じつは', '正体は 巨大な嵐'), ('風の速さ', '風 時速 約430〜680km')], [('少なくとも', '150年以上 ふき続ける')], ('その大きさ', '地球が すっぽり入る'), '出典：NASA「Jupiter’s Great Red Spot」'),
 'r14': D_(14, '海王星の風', '惑星', ('nep1.jpg', 'nep2.jpg'), '一九八九', [('その速さ', '風 時速 約2,000km')], [('太陽から', '太陽系でいちばん速い風'), ('一九八九', '1989年 ボイジャー2号')], ('音の速さ', '音の速さの 約1.6倍'), '出典：NASA「Neptune」'),
 'r13': D_(13, '太陽の大きな嵐', '太陽', ('sun1.jpg', 'limb1.jpg'), '二〇二四', [('一八五九', '1859年 巨大な磁気嵐')], [('世界の', '電信機から 火花'), ('オーロラは', 'カリブ海でも オーロラ'), ('二〇二四', '2024年5月 北海道などで オーロラ'), ('もし', '今なら 停電・衛星の故障の心配')], None, '出典：NOAA・NASA（キャリントン・イベント）、国立極地研究所'),
 'r12': D_(12, 'さまよう惑星', '星を持たない惑星', ('rogue1.jpg', 'rogue1.jpg'), '二〇二三', [('どの星にも', '星のまわりを 回らない'), ('およそ二十', '星1つにつき 約20個？')], [('二〇二三', '2023年 大阪大学などの推定'), ('光の当たらない', '星の数より 多いかもしれない')], None, '出典：Sumi ほか 2023（Astronomical Journal）。推定値で幅が大きい'),
 'r11': D_(11, '宇宙の巨大な空洞', '銀河のない場所', ('deep1.jpg', 'deep1.jpg'), 'ふつうなら', [('およそ三億', '直径 約3億3000万光年')], [('ふつうなら', 'ふつうなら 銀河 約2,000個'), ('それなのに', '見つかったのは 約60個'), ('小さな空洞', '空洞がつながった という説')], None, '出典：Kirshner ほか 1981、Wikipedia（英語）「Boötes Void」'),
 'r10': D_(10, '中性子星', '星の最後', ('ns2.jpg', 'ns2.jpg'), 'スプーン', [('およそ二十', '直径 約20km'), ('スプーン', 'スプーン1杯 約10億トン')], [('その小さな', '太陽より重いものが ぎゅっと'), ('地球の上', '地面に しずんでいく重さ')], ('ハーフ', 'ハーフマラソン（約21km）くらい'), '出典：NASA「Neutron Stars」（重さは目安）'),
 'r9': D_(9, 'マグネター', '星の最後', ('mag1.jpg', 'ns2.jpg'), '二〇〇四', [('その磁力', '磁力 地球の1000兆倍以上'), ('たった', 'たった 約0.2秒の光')], [('二〇〇四', '2004年12月 約5万光年先で爆発'), ('地球の上空', '地球の上空の大気が ゆれた')], None, '出典：NASA（SGR 1806-20 の巨大フレア、距離は推定）'),
 'r8': D_(8, '正体不明の電波', '電波', ('dsn1.jpg', 'mag1.jpg'), '二〇二〇', [('千分の一', '1000分の1秒の 強い電波'), ('空全体', '1日に 数百〜数千回？')], [('高速電波', '名前は 高速電波バースト'), ('二〇二〇', '2020年 1つは マグネターから'), ('ただし', 'ほかの多くは 正体不明')], None, '出典：NASA、CHIME/FRB（2020）'),
 'r7': D_(7, 'ガンマ線バースト', '爆発', ('gam2.jpg', 'gam1.jpg'), '爆発が起きた', [('二〇二二', '2022年10月 観測史上最も明るい'), ('およそ二十四', '約24億光年 先')], [('それでも', '地球の上空の大気に 影響'), ('このくらい', '1万年に1度ほど')], None, '出典：NASA（GRB 221009A）'),
 'r6': D_(6, 'ベテルギウス', '星の最後', ('orion2.jpg', 'orion2.jpg'), '一生の最後', [('直径は', '直径 太陽の約700倍以上')], [('一生の最後', 'いつか 爆発する'), ('ただし', '10万年以内（天文学の時間）'), ('もし爆発', '昼でも見えるほど 明るい'), ('それでも', '約550光年以上 はなれていて安全')], None, '出典：Joyce ほか 2020（ApJ）など（数字は目安）'),
 'r5': D_(5, '太陽の最後', '太陽', ('sun1.jpg', 'pneb1.jpg'), '最後は', [('およそ十億', '約10億年後 海が干上がる'), ('およそ五十億', '約50億年後 赤色巨星')], [('太陽は、少し', '太陽は 少しずつ明るくなる'), ('最後は', '最後に 白色わい星が残る')], None, '出典：NASA「Sun」、Schröder & Smith 2008 など（目安）'),
 'r4': D_(4, 'アンドロメダ銀河', '銀河', ('and1.jpg', 'and1.jpg'), 'ところが', [('およそ二百五十', '約250万光年'), ('ところが', '100億年以内に ぶつかる確率 約50%')], [('秒速', '秒速 約110kmで 近づく'), ('これまでは', 'これまで「約45億年後に衝突」'), ('ぶつかるかどうか', 'ぶつかるかは 半々')], None, '出典：Sawala ほか 2025（Nature Astronomy）、NASA'),
 'r3': D_(3, '銀河の中心', 'ブラックホール', ('gc1.jpg', 'bh3.jpg'), '名前は', [('およそ四百万', '太陽の 約400万倍')], [('名前は', 'いて座A*（エー・スター）'), ('地球からの', '約2万7000光年 先'), ('二〇二二', '2022年 はじめて画像に')], None, '出典：イベント・ホライズン・テレスコープ（2022）、NASA'),
 'r2': D_(2, 'ブラックホールの音', 'ブラックホール', ('pers1.jpg', 'pers1.jpg'), 'その高さ', [('その高さ', '真ん中のドより 57オクターブ低い')], [('宇宙には', '空気がないから 音はない？'), ('ところが', 'ガスの中に 音の波'), ('ナサは', 'NASAが 聞こえる高さにして公開')], None, '出典：NASA・チャンドラX線観測所（2022）'),
}
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre)
        p = sp['ph'][0] if t < tsw else sp['ph'][1]; same = sp['ph'][0] == sp['ph'][1]
        if key == 'r6':
            if t < tsw:
                im, bx, by = orion(t); d = ImageDraw.Draw(im, 'RGBA'); rr = 46 + 6 * math.sin(t * 3)
                d.ellipse((bx - rr, by - rr, bx + rr, by + rr), outline=ACC + (230,), width=5)
                alpha_text(im, (bx + 70, by), 'ベテルギウス', Fo(52), ACC, appear(t, 1.0), anchor='lm', sw=3)
            else:
                im = R.darkbg(W, H, (40, 16, 10)).copy(); betelsize(im, t - tsw, 1.0)
                alpha_text(im, (1250, 980), '赤い線＝ベテルギウスの大きさ（目安）', Fb(32), WHITE, 1.0, sw=2)
            p = 'orion2.jpg'
        elif key == 'r18' and t < tsw:
            im = R.darkbg(W, H, (10, 16, 34)).copy(); earthdisk(im); debris(im, t, appear(t, at(key, 'およそ四万', pre), 1.0))
            if t > at(key, 'およそ四万', pre): alpha_text(im, (1340, 990), '点はイメージ（実際のゴミは小さくて見えない）', Fb(30), GREY, 1.0, sw=2)
        else:
            u = t / max(tsw, 1) if t < tsw else (t - tsw) / max(Tt - tsw, 1)
            z = dict(z0=1.02, z1=1.14, cx0=0.55, cx1=0.5) if t < tsw else dict(z0=1.14, z1=1.03, cx0=0.48, cx1=0.55)
            if same and t >= tsw: z = dict(z0=1.35, z1=1.5, cx0=0.6, cx1=0.62, cy0=0.45, cy1=0.47)
            im = base(p, t if t < tsw else t - tsw, tsw if t < tsw else Tt - tsw, 0.85, **z)
            if key == 'r11' and t >= tsw: voidring(im, t - tsw, appear(t, tsw, 1.0))
        shade_left(im, 0.9)
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs: t0, txt = bs[-1]; bigtxt(im, txt, 360, appear(t, t0, 0.4), 92 if len(txt) < 11 else 74 if len(txt) < 15 else 58, ACC)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs: t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=560, size=54 if len(txt) < 16 else 44)
        if sp['hum']: th = at(key, sp['hum'][0], pre); cmpbar(im, sp['hum'][1], appear(t, th, 0.5))
        rankhead(im, sp['no'], sp['name'], sp['tag'], t)
        return finish(im, caption=credit(p) if not (key == 'r6' and t >= tsw) else None, src=sp['src'])
    return fn
# ---------- その他の場面 ----------
def spag(im, cx, cy, s, a=1.0, col=(230, 235, 245)):
    """s：たての引きのばし（1=ふつう）。横は細くなる"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); hp = 220 * s; human(d, cx, cy + hp / 2, hp, a, col, sx=1 / s ** 1.6)
def s_hook(t, Tt, gt, pre):
    ta = at('hook', '答えは', pre); tk = at('hook', '今日は', pre)
    if t < 0.3:
        im = base('bh1.jpg', 2, 3, 0.9, z0=1.3, z1=1.3); ctext(ImageDraw.Draw(im), (W / 2, 200), '落ちたら？', Fo(140), ACC, sw=6); return finish(im)
    if t < tk:
        im = base('bh1.jpg', t, tk, 0.85, z0=1.0, z1=1.18, cx0=0.62, cx1=0.6); shade_left(im, 0.95)
        alpha_text(im, (90, 260), 'ブラックホールに', Fo(96), WHITE, appear(t, 0.3, 0.3), anchor='lm', sw=4)
        alpha_text(im, (90, 430), '落ちたら', Fo(120), WHITE, appear(t, 0.6, 0.3), anchor='lm', sw=5)
        alpha_text(im, (90, 610), '体はどうなる？', Fo(130), ACC, appear(t, at('hook', '体は', pre), 0.3), anchor='lm', sw=6)
        s = 1 + 1.2 * ease((t - 1.0) / 4); spag(im, 1250, 560, s, appear(t, 0.8))
        if t > ta: alpha_text(im, (90, 790), '答えは 1位で', Fo(70), CY, appear(t, ta), anchor='lm', sw=3)
        return finish(im, credit('bh1.jpg'))
    im = base('deep1.jpg', t - tk, Tt - tk, 0.6, z0=1.15, z1=1.3); shade_left(im, 0.9)
    alpha_text(im, (90, 380), '本当にある', Fo(110), WHITE, appear(t, tk), anchor='lm', sw=5)
    alpha_text(im, (90, 560), '宇宙の ぞっとする話', Fo(110), ACC, appear(t, tk + 0.6), anchor='lm', sw=5)
    alpha_text(im, (90, 730), '20個', Fo(110), WHITE, appear(t, at('hook', '二十個', pre)), anchor='lm', sw=5)
    return finish(im, credit('deep1.jpg'))
GRID = [('iss1.jpg', 20), ('aur1.jpg', 19), ('iss3.jpg', 18), ('apo1.jpg', 17), ('ven3.jpg', 16), ('grs1.jpg', 15), ('nep1.jpg', 14), ('sun1.jpg', 13), ('rogue1.jpg', 12), ('deep1.jpg', 11),
        ('ns2.jpg', 10), ('mag1.jpg', 9), ('dsn1.jpg', 8), ('gam2.jpg', 7), ('orion2.jpg', 6), ('pneb1.jpg', 5), ('and1.jpg', 4), ('gc1.jpg', 3), ('pers1.jpg', 2), ('bh1.jpg', 1)]
_TH = {}
def thumb(name, w, h, bright=0.9):
    k = (name, w, h, bright)
    if k not in _TH: _TH[k] = kb(name, w, h, 0, z0=1.0, z1=1.0, bright=bright, blue=0.05, over=1.0).copy()
    return _TH[k]
def s_title(t, Tt, gt, pre):
    tj = at('title', '順位は', pre); ts = at('title', '数字は', pre)
    im = R.darkbg(W, H, (14, 18, 36)).copy(); tw, tht = 330, 186
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, 0.1 + i * 0.06, 0.3)
        if a <= 0: continue
        x = 45 + (i % 5) * 370 + 20; y = 70 + (i // 5) * 240; im.paste(thumb(nm, tw, tht, 0.45), (x, y), Image.new('L', (tw, tht), int(255 * a)))
    alpha_text(im, (W / 2, 360), '宇宙の怖い話', Fo(160), WHITE, appear(t, 0.6), sw=6)
    alpha_text(im, (W / 2, 560), '20選', Fo(170), ACC, appear(t, 1.0), sw=6)
    alpha_text(im, (W / 2, 740), '本当にある ぞっとする天体と現象', Fo(68), CY, appear(t, 1.5), sw=3)
    if t > tj: alpha_text(im, (W / 2, 870), '順位は 怖さで決めた目安', Fo(52), WHITE, appear(t, tj), sw=3)
    if t > ts: alpha_text(im, (W / 2, 960), '数字は NASA・研究の資料から（出典は画面の左下と説明欄）', Fo(38), GREY, appear(t, ts), sw=2)
    return finish(im, '画像：NASA ほか（各順位の場面を参照）')
def s_rh(key):
    cfg = {'rh1': ('rogue1.jpg', 'この先', 'ここまでは 太陽系の中', 'この先は 太陽系の外へ'), 'rh2': ('gc1.jpg', 'わたしたち', 'TOP 5', '天の川銀河そのものの話'),
           'rh3': ('bh2.jpg', 'すべて', 'TOP 3', 'すべて ブラックホール')}[key]
    def fn(t, Tt, gt, pre):
        im = base(cfg[0], t, Tt, 0.45, z0=1.1, z1=1.25, blur=3)
        if key == 'rh1':
            alpha_text(im, (W / 2, 380), cfg[2], Fo(100), WHITE, appear(t, 0.1), sw=4)
            alpha_text(im, (W / 2, 600), cfg[3], Fo(96), ACC, appear(t, at(key, cfg[1], pre)), sw=4)
            if t > at(key, '光の速さ', pre): alpha_text(im, (W / 2, 780), '光でも 何万年・何億年', Fo(64), CY, appear(t, at(key, '光の速さ', pre)), sw=3)
        else:
            alpha_text(im, (W / 2, 420), cfg[2], BE(300), ACC, appear(t, 0.1, 0.4), sw=0)
            alpha_text(im, (W / 2, 700), cfg[3], Fo(84), WHITE, appear(t, at(key, cfg[1], pre)), sw=4)
        return finish(im, credit(cfg[0]))
    return fn
def s_quiz(t, Tt, gt, pre):
    th = at('quiz', 'ブラック', pre); tq = at('quiz', '予想', pre)
    im = base('bh3.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=6)
    alpha_text(im, (W / 2, 200), '第1位は？', Fo(150), ACC, appear(t, 0.1), sw=6)
    a = appear(t, th)
    if a > 0:
        box(im, 360, 420, 1200, 330, a, col=CY); alpha_text(im, (W / 2, 510), 'ブラックホールに 落ちたら', Fo(66), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 640), '体は どうなる？', Fo(96), ACC, appear(t, th + 1.0), sw=0)
    if t > tq: alpha_text(im, (W / 2, 880), '予想してみて', Fo(72), WHITE, appear(t, tq), sw=3)
    return finish(im, credit('bh3.jpg'))
def bhscene(name, t, Tt):
    im = base(name, t, Tt, 0.75, z0=1.05, z1=1.18, cx0=0.55, cx1=0.5); return im
def s_r1(t, Tt, gt, pre):
    tf = at('r1', '足から', pre); td = at('r1', 'その差', pre); ts = at('r1', '科学者', pre)
    im = bhscene('bh3.jpg', t, Tt); shade_left(im, 0.95)
    rankhead(im, 1, 'ブラックホールに落ちたら', 'ブラックホール', t)
    alpha_text(im, (90, 330), '太陽の10倍ほどの ブラックホール', Fo(58), WHITE, appear(t, at('r1', '太陽の', pre)), anchor='lm', sw=3)
    s = 1.0 if t < td else 1 + 1.3 * ease((t - td) / 4)
    spag(im, 1480, 540, s, appear(t, tf), (235, 240, 250))
    d = ImageDraw.Draw(im, 'RGBA')
    if t > tf:
        a = appear(t, tf); hp = 220 * s; yb = 540 + hp / 2; L = 90 + 50 * (s - 1)
        d.line((1600, yb - 10, 1600, yb + L), fill=ACC + (int(255 * a),), width=10); d.polygon([(1580, yb + L), (1620, yb + L), (1600, yb + L + 34)], fill=ACC + (int(255 * a),))
        d.line((1360, yb - hp, 1360, yb - hp + 50), fill=CY + (int(255 * a),), width=6)
        alpha_text(im, (1575, yb + L + 10), '足（ブラックホール側）：強く引かれる', Fb(32), ACC, a, anchor='rm', sw=2); alpha_text(im, (1330, yb - hp + 20), '頭：弱い', Fb(32), CY, a, anchor='rm', sw=2)
    if t > td: fact(im, '体は たてに細長く 横はつぶれる', appear(t, td), y=560, size=50)
    if t > ts: alpha_text(im, (90, 800), '「スパゲッティ化」', Fo(120), ACC, appear(t, ts), anchor='lm', sw=5)
    return finish(im, credit('bh3.jpg') + '　人の絵はイメージ', src='出典：NASA「Black Holes」（太陽の10倍ほどの場合の目安）')
def s_r1b(t, Tt, gt, pre):
    t1 = at('r1b', '境目を', pre); t2 = at('r1b', 'でも', pre); t3 = at('r1b', '気づかない', pre)
    im = bhscene('bh1.jpg', t, Tt); shade_left(im, 0.95)
    rankhead(im, 1, 'ブラックホールに落ちたら', 'ブラックホール', 5.0)
    alpha_text(im, (90, 340), 'とても大きな ブラックホールなら', Fo(64), WHITE, appear(t, 0.1), anchor='lm', sw=3)
    if t > t1 and t < t2: fact(im, '境目をこえても 何も感じない？', appear(t, t1), y=540, size=54)
    if t > t2:
        fact(im, '事象の地平線をこえたら', appear(t, t2), y=540, size=54)
        alpha_text(im, (90, 700), '光さえ 二度と出られない', Fo(80), ACC, appear(t, at('r1b', '光でさえ', pre)), anchor='lm', sw=4)
    if t > t3:
        a = appear(t, t3); ImageDraw.Draw(im, 'RGBA').rectangle((0, 300, W, 1000), fill=(6, 6, 12, int(225 * a))); box(im, 260, 380, 1400, 500, a, col=ACC)
        alpha_text(im, (W / 2, 520), '気づかないうちに', Fo(86), WHITE, a, sw=0)
        alpha_text(im, (W / 2, 690), '帰れなくなる', Fo(120), ACC, appear(t, t3 + 1.0), sw=0)
    return finish(im, credit('bh1.jpg'), src='出典：NASA「Black Holes」')
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (14, 18, 36)).copy()
    alpha_text(im, (W / 2, 110), 'トップ5を ふりかえると', Fo(80), WHITE, appear(t, 0.1), sw=3)
    items = [('5位 太陽の最後', 'pneb1.jpg', '10億年後', '海が干上がる', '五位'), ('4位 アンドロメダ', 'and1.jpg', 'ぶつかる確率', '約50%', '四位'), ('3位 銀河の中心', 'gc1.jpg', '太陽の', '400万倍', '三位'),
             ('2位 BHの音', 'pers1.jpg', 'ドより', '57オクターブ低い', '二位'), ('1位 落ちたら', 'bh3.jpg', '体は', 'スパゲッティ化', 'そして')]
    for i, (nm, ph, lab, val, cue) in enumerate(items):
        a = appear(t, at('cmp', cue, pre), 0.5)
        if a <= 0: continue
        x = 50 + i * 368; y = 220; tw, th = 340, 340
        im.paste(Image.blend(Image.new('RGB', (tw, th)), thumb(ph, tw, th), a), (x, y + int((1 - a) * 30)))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=(ACC if i == 4 else (200, 205, 215)) + (int(255 * a),), width=4)
        alpha_text(im, (x + tw / 2, y + th + 55), nm, Fo(42), WHITE, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 130), lab, Fo(38), GREY, a, sw=2)
        alpha_text(im, (x + tw / 2, y + th + 200), val, Fo(44 if len(val) < 8 else 34), ACC, a, sw=2)
    return finish(im, src='画像：各順位の場面と同じ（クレジットは説明欄）')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre)
    if t < tq:
        im = base('limb1.jpg', t, tq, 0.7, z0=1.1, z1=1.3); shade_left(im, 0.95)
        alpha_text(im, (90, 300), '遠くて 静かで', Fo(96), WHITE, appear(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 470), 'だからこそ 怖い', Fo(110), ACC, appear(t, 1.2), anchor='lm', sw=5)
        if t > at('outro', 'でも', pre): alpha_text(im, (90, 650), '地球がすぐ危ない話は ほとんどない', Fo(60), CY, appear(t, at('outro', 'でも', pre)), anchor='lm', sw=3)
        return finish(im, credit('limb1.jpg'))
    im = R.darkbg(W, H, (14, 16, 30)).copy(); tw, th = 300, 169
    for i, (nm, no) in enumerate(GRID):
        a = appear(t, tq + 0.2 + i * 0.05, 0.3)
        if a <= 0: continue
        x = 105 + (i % 5) * 350; y = 210 + (i // 5) * 205; im.paste(thumb(nm, tw, th), (x, y), Image.new('L', (tw, th), int(255 * a)))
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 20, y - 20, x + 44, y + 44), fill=(ACC if no == 1 else (230, 232, 240)) + (int(255 * a),)); ctext(d, (x + 12, y + 12), str(no), BE(44), (20, 20, 20))
    alpha_text(im, (W / 2, 110), 'あなたが いちばん ぞっとしたのは？', Fo(76), WHITE, appear(t, at('outro', '二十の中', pre)), sw=3)
    alpha_text(im, (W / 2, 1020), '番号で コメントしてね', Fo(56), ACC, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = base('deep1.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.3, 0.5)]
for k in ['r20', 'r19', 'r18', 'r17', 'r16', 'r15', 'r14', 'r13', 'rh1', 'r12', 'r11', 'r10', 'r9', 'r8', 'r7', 'r6', 'r5', 'rh2', 'r4', 'rh3', 'r3', 'r2', 'quiz', 'r1', 'r1b']:
    fn = s_rh(k) if k.startswith('rh') else s_quiz if k == 'quiz' else s_r1 if k == 'r1' else s_r1b if k == 'r1b' else s_rank(k)
    ORDER.append((k, fn, 0.35 if k != 'r1b' else 0.2, 1.4 if k == 'quiz' else 0.5 if k != 'r1' else 0.2))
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
