"""アリから宇宙まで、大きさ比べ：本編（python3 zscn.py main [still [keys]] | main 0|1）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, ctext, ease, alpha_text, vignette
import zw as Z
from zw import W, H, KM, LY, AU, ACC, CY, WHITE, GREY
import pcont as C
G = '/home/claude/szc'; D = json.load(open(f'{G}/dur.json'))
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（大きさは資料をもとにした目安。並べ方は比べるための配置）'
_M = json.load(open(f'{G}/cand/meta.json'))
def cr(f):
    m = _M[f]; a = re.sub(r'\s+', ' ', m['artist']).strip().replace(' from ', '／')[:34]; lic = m['lic'].replace('Public domain', 'パブリックドメイン')
    return f'{a}（{lic}）'
def at(key, sub, pre=0.0):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def ap(t, t0, d=0.45): return ease((t - t0) / d)
def sstep(u): u = max(0.0, min(1.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
# ---------- 段の表 ----------
def fC(c, w, h, kx=0.12, ky=0.0):
    V = max(w / 0.42, h / 0.55 * 16 / 9); return ('C', c[0] - kx * V, c[1] - ky * V * 9 / 16, V)
STG = {
 's1': dict(no=1, name='クロオオアリ', size='約1cm', ratio=None, fr=Z.frameA('s1'), facts=[('日本で', '日本で見られる 大きなアリ'), ('一円玉', '1円玉（直径2cm）の 半分'), ('ここから、一段', 'ここから どんどん大きく')], cred=['ant2.jpg'], src='出典：日本産アリ類画像データベースほか（働きアリ 約7〜12mm）'),
 's2': dict(no=2, name='ネコ', size='約50cm', ratio='約50倍', fr=Z.frameA('s2'), facts=[('しっぽを', 'しっぽをのぞいた 体の長さ'), ('アリから', 'アリから見ると 高さ約80mのビル')], cred=['cat.jpg', 'ant2.jpg'], src='出典：一般的なイエネコの大きさ（目安）'),
 's3': dict(no=3, name='人間', size='約1.7m', ratio='約3.4倍', fr=Z.frameA('s3'), facts=[('日本の', '日本の大人の男性の 平均 約171cm'), ('両手', '両手を広げた長さ ≒ 身長')], cred=['cat.jpg'], src='出典：厚生労働省「国民健康・栄養調査」（20歳以上男性の平均身長）'),
 's4': dict(no=4, name='キリン', size='約5m', ratio='約3倍', fr=Z.frameA('s4'), facts=[('地上で', '地上でいちばん 背が高い動物'), ('人間の、約三倍', '人間の 約3倍の高さ'), ('首の骨', '首の骨は 人間と同じ 7個'), ('首の上まで', '首の上まで 血を送る'), ('血圧は', '血圧は 人間の 約2倍')], cred=['giraffe4.jpg'], src='出典：スミソニアン国立動物園「Giraffe」ほか'),
 's5': dict(no=5, name='シロナガスクジラ', size='約30m', ratio='約6倍', fr=Z.frameA('s5'), facts=[('地球の歴史', '地球の歴史で いちばん大きい動物'), ('路線バス', '路線バス 3台分ちかく'), ('重さは', '重さ 100トン以上'), ('心臓だけ', '心臓だけで 約180kg')], cred=['whale.jpg'], src='出典：NOAA Fisheries「Blue Whale」'),
 's6': dict(no=6, name='東京タワー', size='333m', ratio='約11倍', fr=Z.frameA('s6'), facts=[('クジラを', 'クジラ 11頭ぶん'), ('完成した', '1958年完成 当時は世界一の自立式鉄塔')], cred=['tt2.jpg'], src='出典：東京タワー公式サイト'),
 's7': dict(no=7, name='東京スカイツリー', size='634m', ratio='約1.9倍', fr=Z.frameA('s7'), facts=[('自分の力', '自立式電波塔で 世界一（ギネス）'), ('六百三十四は', '634＝むさし（武蔵の国）')], cred=['sky.jpg'], src='出典：東京スカイツリー公式サイト'),
 's8': dict(no=8, name='富士山', size='3,776m', ratio='約6倍', fr=Z.frameA('s8'), facts=[('スカイツリーを', 'スカイツリー 約6本ぶん'), ('横はばは', 'すそ野の横はば 約40km')], card='fuji.jpg', cardcap='本物の富士山', cred=['fuji.jpg'], src='出典：国土地理院（標高）。山の形は単純化した絵'),
 's9': dict(no=9, name='エベレスト', size='8,849m', ratio='約2.3倍', fr=Z.frameA('s9'), facts=[('世界で', '世界でいちばん高い山'), ('頂上の', '頂上の空気は 地上の約1/3'), ('しかも', 'いまも 少しずつ高くなっている')], card='ev.jpg', cardcap='本物のエベレスト（北側）', cred=['ev.jpg'], src='出典：2020年 中国・ネパールの共同測量（8,848.86m）'),
 's10': dict(no=10, name='日本列島', size='約3,000km', ratio='約340倍', fr=fC(Z.JAPAN, Z.JW, Z.JH, 0.10), facts=[('北海道から', '北海道〜九州 約2,000km'), ('沖縄まで', '沖縄まで入れると 約3,000km'), ('東京から', '東京〜新大阪 約550km（新幹線）'), ('島の数', '島の数 14,125')], cred=['japan.jpg'], src='出典：国土地理院（島の数 2023年）、JR東海'),
 'm11': dict(no=11, name='月', size='約3,470km', ratio='約1.2倍', fr=('C', Z.MOONCOPY[0] - 0.12 * 1.5e7, Z.MOONCOPY[1] - 0.10 * 1.5e7 * 9 / 16, 1.5e7), facts=[('沖縄まで', '日本列島より 少しだけ大きい'), ('地球の', '地球の 約1/4'), ('本当の月', '比べるため となりに置いています')], cred=['moon.jpg', 'japan.jpg'], src='出典：NASA「Moon Facts」'),
 's11': dict(no=12, name='地球', size='約12,700km', ratio='約3.7倍', fr=fC((0.0, 0.0), 2 * Z.R_E, 2 * Z.R_E), facts=[('最初の問題', '地球は 12段目'), ('赤道', '赤道1周 約4万km'), ('ここまでで', 'アリの 約13億倍'), ('でも', '旅は まだ半分すぎ')], cred=['earth2.png'], src='出典：NASA（地球の直径 12,742km）'),
 's12': dict(no=13, name='木星', size='約14万km', ratio='約11倍', fr=fC(Z.JUP, 2 * Z.R_J, 2 * Z.R_J), facts=[('太陽系で', '太陽系で いちばん大きな惑星'), ('中には', '地球が 約1,300個入る'), ('大赤斑', '赤いうず（大赤斑）だけで 地球が入る')], cred=['jup2.jpg', 'earth2.png'], src='出典：NASA「Jupiter Facts」'),
 'em': dict(no=14, name='地球から月まで', size='約38万km', ratio='約2.7倍', fr=('C', -200000 * KM, 0.16 * 6.9e8 * 9 / 16, 6.9e8), facts=[('月がいちばん', '月がいちばん遠いとき 約40万km'), ('七つの', '7つの直径の合計 約38万km'), ('ちゃんと', 'すき間に おさまる')], cred=['moon.jpg', 'jup2.jpg', 'earth2.png'], src='出典：NASA（各惑星の直径、月の距離）。土星は輪をのぞく。惑星の色は絵'),
 's13': dict(no=15, name='太陽', size='約139万km', ratio='約3.6倍', fr=fC(Z.SUN, 2 * Z.R_S, 2 * Z.R_S), facts=[('地球の、約百九', '地球の 約109倍'), ('中には', '地球が 約130万個入る'), ('太陽系のすべて', '太陽系の重さの 99%以上'), ('太陽の光が', '光が地球まで 約8分20秒')], cred=['sun.jpg'], src='出典：NASA「Sun Facts」（写真は色を加工）'),
 's14': dict(no=16, name='ベテルギウス', size='約10億km', ratio='約760倍', fr=fC(Z.BET_SIDE, 2 * Z.R_B, 2 * Z.R_B), fr2=('C', Z.SUN[0] - 0.10 * 5.6e12, 0.0, 5.6e12), cue2='もし、この星', facts=[('冬の', 'オリオン座の 赤い星'), ('直径は', '太陽の 約760倍（目安）'), ('もし、この星', '太陽の場所に 置いてみると'), ('小惑星', '火星の軌道も 小惑星帯もこえる'), ('地球は', '地球は 星の中'), ('超新星', 'いつか 超新星爆発（時期は不明）')], cred=[], src='出典：Joyce ほか 2020（半径 太陽の約764倍。研究によって差がある）。星の絵はイメージ'),
 's15': dict(no=17, name='太陽系', size='約90億km', ratio='約8.5倍', fr=fC(Z.SUN, 60.2 * AU, 60.2 * AU), facts=[('いちばん外側', '海王星の軌道まで'), ('光の速さ', '光でも 端から端まで 約8時間'), ('ボイジャー', 'ボイジャー2号は 12年かけて 海王星へ')], cred=[], src='出典：NASA（海王星の平均距離 30.07au）'),
 's16': dict(no=18, name='いちばん近い星まで', size='約4.2光年', ratio='約4,500倍', fr=('C', (Z.SUN[0] + Z.PROX[0]) / 2 + 0.04 * 7e16, Z.PROX[1] / 2 + 0.12 * 7e16 * 9 / 16, 7e16), facts=[('プロキシマ', 'プロキシマ・ケンタウリ'), ('光の速さで', '光で 4年と少し（約40兆km）'), ('ボイジャー', '探査機ボイジャー1号で 約7万5千年')], cred=[], src='出典：NASA（4.246光年）、ボイジャー1号は秒速約17kmで計算'),
 's17': dict(no=19, name='天の川銀河', size='約10万光年', ratio='約2.4万倍', fr=fC(Z.MW_C, Z.MW_D, Z.MW_D, 0.10), facts=[('私たちの太陽', '太陽は その中の 1つの星'), ('星の数', '星の数 数千億個'), ('太陽系は', '中心から 約2万6千光年'), ('光の速さ', '光でも 横切るのに 10万年')], cred=['mw.jpg'], src='出典：国立天文台。銀河の絵は NASA/JPL-Caltech/R. Hurt（想像図）'),
 's18': dict(no=20, name='アンドロメダ銀河まで', size='約250万光年', ratio='約25倍', fr=('C', (Z.MW_C[0] + Z.M31[0]) / 2 - 0.02 * 2.9e22, (Z.MW_C[1] + Z.M31[1]) / 2 + 0.06 * 2.9e22 * 9 / 16, 2.9e22), facts=[('天の川銀河の', 'となりの 大きな銀河'), ('秋の', '目で見える いちばん遠いもの の1つ'), ('星の数', '星の数 約1兆個'), ('いま見えて', 'いま見える光は 250万年前の光')], cred=['m31.jpg', 'mw.jpg'], src='出典：国立天文台、NASA'),
 's19': dict(no=21, name='観測できる宇宙', size='約930億光年', ratio='約3.7万倍', fr=fC(Z.MW_C, 2 * Z.R_U, 2 * Z.R_U), facts=[('私たちが', '光で見える 宇宙の全体'), ('地球の、およそ', '地球の 約7,000京倍'), ('京は', '京＝1兆の1万倍'), ('宇宙が', '宇宙は 138億年前に できた'), ('そのあいだに', '宇宙そのものが ふくらんだから')], cred=['hudf.jpg'], src='出典：NASA（直径 約930億光年は目安）。宇宙の絵はハッブル・ウルトラ・ディープ・フィールドの写真'),
}
KEYS = ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8', 's9', 's10', 'm11', 's11', 's12', 'em', 's13', 's14', 's15', 's16', 's17', 's18', 's19']
NAMES = {k: STG[k]['name'] for k in KEYS}
# ---------- 場面の並び ----------
ORDER = [('hook', 0.15, 0.4), ('title', 0.3, 0.6)]
for k in KEYS[:9]: ORDER.append((k, 1.7, 1.4))
ORDER.append(('rh1', 0.8, 0.8))
for k in KEYS[9:15]: ORDER.append((k, 1.7, 1.4))
ORDER.append(('rh2', 0.6, 0.7))
for k in KEYS[15:20]: ORDER.append((k, 1.7, 1.4))
ORDER += [('quiz', 0.4, 1.4), ('s19', 1.9, 0.8), ('cmp', 0.4, 0.8), ('outro', 0.3, 1.0)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k, pre, post in ORDER:
        Tt = pre + D[k] + post; out.append((k, pre, off, Tt)); off += Tt
    out.append(('end', 0.5, off, ENDT)); off += ENDT
    return out, off
P, TOTAL = plan(); SC = {k: (pre, off, Tt) for k, pre, off, Tt in P}
def g(key, sub): pre, off, _ = SC[key]; return off + at(key, sub, pre)
# ---------- カメラ ----------
TR = 2.4
KF = []
def kf(t, fr, mode='e'): KF.append((t, fr, mode))
def scale(fr, k): return (fr[0], fr[1] + (fr[1] - fr[1]) * 0, fr[2], fr[3] * k)
def zoomfr(fr, k):
    w, cx, cy, V = fr; return (w, cx, cy, V * k)
kf(SC['title'][1], zoomfr(STG['s1']['fr'], 0.7)); kf(SC['s1'][1], zoomfr(STG['s1']['fr'], 0.85), 'l')
for k in KEYS:
    pre, off, Tt = SC[k]; fr = STG[k]['fr']
    if k == 's10': kf(off, zoomfr(fr, 0.93), 'l'); kf(off + Tt, zoomfr(fr, 1.05), 'l'); continue
    if k == 's19': kf(off, zoomfr(STG['s18']['fr'], 1.5), 'e')
    kf(off + TR, zoomfr(fr, 0.96), 'l')
    if 'fr2' in STG[k]:
        t2 = g(k, STG[k]['cue2']); kf(t2, zoomfr(fr, 1.0), 'e'); kf(t2 + 3.0, STG[k]['fr2'], 'l'); kf(off + Tt, zoomfr(STG[k]['fr2'], 1.05), 'l')
    else: kf(off + Tt, zoomfr(fr, 1.10), 'l')
    if k == 's9':
        pre_, off_, Tt_ = SC['rh1']; kf(off_ + 0.4, zoomfr(fr, 1.08), 'x'); kf(off_ + Tt_, zoomfr(STG['s10']['fr'], 0.93), 'l')
    if k == 's13':
        pre_, off_, Tt_ = SC['rh2']; kf(off_ + Tt_, zoomfr(fr, 2.2), 'l')
    if k == 's18':
        pre_, off_, Tt_ = SC['quiz']; kf(off_ + Tt_, zoomfr(fr, 1.6), 'l')
KF.sort(key=lambda x: x[0])
VX = 2.5e5
def lerpcam(a, b, u):
    la, lb = math.log10(a[3]), math.log10(b[3]); V = 10 ** (la + (lb - la) * u)
    f = u if abs(b[3] - a[3]) < 1e-9 * a[3] else (V - a[3]) / (b[3] - a[3])
    return (a[0], a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, V)
def camera(gt):
    """[(world, cx, cy, V, weight)]"""
    if gt <= KF[0][0]: f = KF[0][1]; return [(f[0], f[1], f[2], f[3], 1.0)]
    for (ta, a, _), (tb, b, mode) in zip(KF, KF[1:]):
        if ta <= gt <= tb:
            u = (gt - ta) / max(1e-6, tb - ta); u = sstep(u) if mode == 'e' else (u if mode == 'l' else sstep(u))
            if a[0] == b[0]: c = lerpcam(a, b, u); return [c + (1.0,)]
            la, lb = math.log10(a[3]), math.log10(b[3]); V = 10 ** (la + (lb - la) * u)
            out = []; lw = (math.log10(V) - math.log10(VX / 1.8)) / (2 * math.log10(1.8)); w = sstep(lw)
            if w < 1: out.append(('A', a[1], a[2], V, 1 - w))
            if w > 0:
                fx = (V - VX) / (b[3] - VX) if V > VX else 0.0
                out.append(('C', Z.FUJI_C[0] + (b[1] - Z.FUJI_C[0]) * fx, Z.FUJI_C[1] + (b[2] - Z.FUJI_C[1]) * fx, V, w))
            return out
    f = KF[-1][1]; return [(f[0], f[1], f[2], f[3], 1.0)]
# ---------- 動く物の状態 ----------
def state(gt, V):
    st = {}
    st['japan'] = max(0.0, min(1.0, (6e7 - V) / 3e7))
    em0 = SC['em'][1]; s14o = SC['s14'][1]; s15o = SC['s15'][1]
    st['moon_a'] = ap(gt, SC['m11'][1] + 0.3, 1.2)
    st['moon'] = ap(gt, em0 + 0.2, 2.2)
    st['moon_apo'] = ap(gt, g('em', '月がいちばん'), 1.5)
    n = 0.0
    for i, nm in enumerate(['水星', '金星', '火星', '木星、', '土星', '天王星', '海王星']): n += ap(gt, g('em', nm) - 0.1, 0.35)
    st['planets'] = n
    st['pl_a'] = 1 - ap(gt, SC['s13'][1] + 0.5, 1.5)
    st['jup_a'] = max(1 - ap(gt, g('em', '水星') - 0.3, 0.6), ap(gt, SC['s13'][1] + 0.5, 1.5))
    st['japan_ring'] = ap(gt, SC['s11'][1] + 2.6, 0.5) * (1 - ap(gt, SC['s12'][1], 1.0))
    st['bet_move'] = ap(gt, g('s14', 'もし、この星') + 0.5, 3.0)
    st['bet_a'] = 1 - ap(gt, s15o + 0.5, 1.5)
    st['bet_ghost'] = 0.7 * ap(gt, s15o + 0.5, 1.5)
    st['orbits'] = ap(gt, g('s14', 'もし、この星') + 2.0, 1.0)
    st['belt'] = ap(gt, g('s14', '小惑星'), 0.8)
    st['orbit_labels'] = ('地球', '火星', '木星') if gt < s15o + 1 else ('木星', '土星', '天王星', '海王星')
    st['prox'] = ap(gt, SC['s16'][1] + 1.0, 2.5)
    st['proxa'] = ap(gt, SC['s16'][1], 1.0)
    return st
def world(gt, cur=None, labels=True):
    cs = camera(gt); out = None
    for w, cx, cy, V, wt in cs:
        cam = Z.Cam(cx, cy, V)
        im = Z.renderA(cam, cur, labels) if w == 'A' else Z.renderC(cam, state(gt, V), cur, labels)
        out = im if out is None else Image.blend(out, im, wt)
    return out, cs[-1][3]
# ---------- 画面の文字 ----------
def fmtw(V):
    if V < 0.1: return f'約{V * 1000:.0f}mm' if V < 0.01 else f'約{V * 100:.1f}cm'
    if V < 1: return f'約{V * 100:.0f}cm'
    if V < 1000: return f'約{V:.1f}m' if V < 10 else f'約{V:,.0f}m'
    k = V / 1000
    if k < 1e4: return f'約{k:,.0f}km' if k >= 10 else f'約{k:.1f}km'
    if k < 1e8: return f'約{k / 1e4:,.0f}万km'
    if k < 1e12: return f'約{k / 1e8:,.0f}億km'
    if V < 0.3 * LY: return f'約{k / 1e12:,.0f}兆km'
    ly = V / LY
    if ly < 1e4: return f'約{ly:,.1f}光年' if ly < 100 else f'約{ly:,.0f}光年'
    if ly < 1e8: return f'約{ly / 1e4:,.0f}万光年'
    return f'約{ly / 1e8:,.0f}億光年'
def shade(im, a=1.0, w=1250, h=None):
    g_ = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g_)
    for x in range(0, w, 10): gd.rectangle((x, 0, x + 10, H), fill=int(150 * a * (1 - x / w) ** 1.4))
    im.paste((0, 0, 0), (0, 0), g_)
def progress(im, no, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); x0, y = 1170, 70; step = 30
    for i in range(1, 22):
        x = x0 + (i - 1) * step; r = 12 if i == no else 6
        col = ACC if i == no else ((110, 115, 128) if i < no else (235, 238, 245))
        if i == 12 and i != no: d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=CY + (int(220 * a),), width=2)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(240 * a),))
    alpha_text(im, (x0 + 20 * step + 30, y), f'{no}/21' if no else '21段', Fb(28), WHITE, a, anchor='lm', sw=2)
def widthbar(im, V, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); y = H - 96
    d.line((40, y, 40, y - 14), fill=(230, 232, 240, int(220 * a)), width=3); d.line((40, y - 7, 260, y - 7), fill=(230, 232, 240, int(220 * a)), width=3); d.line((260, y, 260, y - 14), fill=(230, 232, 240, int(220 * a)), width=3)
    alpha_text(im, (280, y - 8), f'画面の横はば {fmtw(V)}', Fb(32), WHITE, a, anchor='lm', sw=2)
def header(im, k, t, a=1.0):
    sp = STG[k]; aa = a * ap(t, 0.15, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    f = Fo(40); tx = f'第{sp["no"]}段'; tw = f.getbbox(tx)[2]
    d.rounded_rectangle((60, 40, 60 + tw + 40, 104), 14, fill=CY + (int(235 * aa),)); ctext(d, (80 + tw / 2, 72), tx, f, (10, 20, 30, int(255 * aa)))
    n = sp['name']; alpha_text(im, (60, 168), n, Fo(88 if len(n) <= 7 else 72 if len(n) <= 9 else 62), WHITE, a * ap(t, 0.3, 0.5), anchor='lm', sw=4)
    alpha_text(im, (60, 285), sp['size'], Fo(104), ACC, a * ap(t, 0.55, 0.5), anchor='lm', sw=5)
    if sp['ratio']:
        ra = a * ap(t, 0.9, 0.5); f2 = Fb(36); s2 = f'前の {sp["ratio"]}'; w2 = f2.getbbox(s2)[2]
        d.rounded_rectangle((60, 362, 60 + w2 + 36, 418), 12, fill=(30, 34, 46, int(210 * ra)), outline=(235, 238, 245, int(200 * ra)), width=2)
        alpha_text(im, (78, 390), s2, f2, WHITE, ra, anchor='lm', sw=0)
def fact(im, s, a, y=560):
    if a <= 0.01: return
    size = 52 if len(s) < 15 else 44 if len(s) < 19 else 38
    f = Fo(size); w = f.getbbox(s)[2] + 64; d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((60, y - size * 0.95, 60 + w, y + size * 0.95), 20, fill=(8, 10, 16, int(200 * a)), outline=CY + (int(255 * a),), width=3)
    alpha_text(im, (92 + (1 - a) * 20, y), s, f, WHITE, a, anchor='lm', sw=0)
def card(im, f, cap, a):
    if a <= 0.01: return
    ph = Image.open(f'{G}/ph/{f}').convert('RGB'); ph.thumbnail((420, 280)); x, y = W - 40 - ph.width, 130
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x - 6, y - 6, x + ph.width + 6, y + ph.height + 6), fill=(240, 242, 248, int(255 * a)))
    im.paste(ph, (x, y), Image.new('L', ph.size, int(255 * a))); alpha_text(im, (x + ph.width / 2, y + ph.height + 34), cap, Fb(28), WHITE, a, sw=2)
def finish(im, cred=None, src=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if cred: d.text((40, H - 44), cred, font=Fb(22), fill=(215, 218, 228), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((40, H - 140), src, font=Fb(22), fill=(200, 204, 214), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def credline(fs): return ('写真：' + '／'.join(cr(f) for f in fs)) if fs else None
# ---------- 場面 ----------
def s_stage(k, t, Tt, gt, pre):
    im, V = world(gt, k); shade(im, 0.95); sp = STG[k]
    header(im, k, t - pre + 0.6)
    fs = [(g(k, c) - SC[k][1], s) for c, s in sp['facts'] if gt >= g(k, c)]
    if fs: t0, s = max(fs, key=lambda x: x[0]); fact(im, s, ap(t, t0, 0.4))
    if 'card' in sp: card(im, sp['card'], sp['cardcap'], ap(t, pre + 1.5, 0.6) * (1 - ap(t, Tt - 0.8, 0.5)))
    progress(im, sp['no']); widthbar(im, V)
    return finish(im, credline(sp['cred']), sp['src'])
def s_hook(t, Tt, gt, pre):
    t1 = at('hook', 'ここから', pre); t2 = at('hook', 'では問題', pre)
    if t < 0.3:
        im = Z.renderC(Z.Cam(*STG['s19']['fr'][1:]), state(9e9, STG['s19']['fr'][3]), 's19'); alpha_text(im, (W / 2, 200), '最後は？', Fo(140), ACC, 1.0, sw=6); return finish(im)
    if t < t2:
        if t < t1: fr = zoomfr(STG['s1']['fr'], 0.8 + 0.2 * (t / t1)); cam = Z.Cam(*fr[1:]); im = Z.renderA(cam, 's1', False); V = fr[3]
        else:
            u = (t - t1) / (t2 - t1); idx = u * 20.0; i = min(19, int(idx)); a_, b_ = STG[KEYS[i]]['fr'], STG[KEYS[i + 1]]['fr']
            uu = sstep(idx - i)
            if a_[0] == b_[0]: c = lerpcam(a_, b_, uu); im = (Z.renderA if c[0] == 'A' else lambda cm, cur, lb: Z.renderC(cm, state(0, c[3]), cur, lb))(Z.Cam(*c[1:]), None, False); V = c[3]
            else:
                c = lerpcam(('C', Z.FUJI_C[0], Z.FUJI_C[1], 3e5), b_, uu); im = Z.renderC(Z.Cam(*c[1:]), state(0, c[3]), None, False); V = c[3]
        shade(im, 0.7, 1300)
        alpha_text(im, (90, 300), '1cmのアリから', Fo(96), WHITE, ap(t, 0.3, 0.3), anchor='lm', sw=4)
        alpha_text(im, (90, 450), '宇宙の果てまで', Fo(120), ACC, ap(t, t1, 0.4), anchor='lm', sw=5)
        widthbar(im, V); return finish(im)
    c = STG['s11']['fr']; im = Z.renderC(Z.Cam(c[1] - 0.1 * c[3], c[2], c[3] * (1.1 + 0.08 * (t - t2) / (Tt - t2))), state(0, 1e8), 's11', False); shade(im, 0.95, 1400)
    alpha_text(im, (90, 260), '最後に出てくるのは', Fo(80), WHITE, ap(t, t2), anchor='lm', sw=4)
    alpha_text(im, (90, 430), '地球の 何倍？', Fo(150), ACC, ap(t, t2 + 0.5), anchor='lm', sw=6)
    alpha_text(im, (90, 600), '予想しながら 見てね', Fo(60), CY, ap(t, at('hook', '予想', pre)), anchor='lm', sw=3)
    return finish(im, credline(['earth2.png']))
def s_title(t, Tt, gt, pre):
    im, V = world(gt, 's1', False); shade(im, 0.95, 1500); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (90, 170), 'アリから宇宙まで', Fo(110), WHITE, ap(t, 0.1), anchor='lm', sw=5)
    alpha_text(im, (90, 320), '大きさ比べ', Fo(140), ACC, ap(t, 0.5), anchor='lm', sw=6)
    alpha_text(im, (90, 470), '本物の大きさで 並べる', Fo(60), CY, ap(t, at('title', '比べる', pre)), anchor='lm', sw=3)
    tr = at('title', '右上', pre); tl = at('title', '左下', pre); te = at('title', '全部で', pre); tq = at('title', '地球は', pre)
    progress(im, 0, ap(t, tr)); widthbar(im, V, ap(t, tl))
    if t > tr and t < tl + 3: a = ap(t, tr) * (1 - ap(t, tl + 2.5)); d.rounded_rectangle((1150, 40, 1850, 100), 14, outline=ACC + (int(255 * a),), width=4); alpha_text(im, (1500, 150), 'いま何段目か', Fb(36), ACC, a, sw=2)
    if t > tl: a = ap(t, tl) * (1 - ap(t, te + 1.5)); d.rounded_rectangle((25, H - 130, 760, H - 66), 14, outline=ACC + (int(255 * a),), width=4); alpha_text(im, (400, H - 175), 'いまの 画面の横はば', Fb(36), ACC, a, sw=2)
    tc = at('title', '比べる', pre)
    for i, k in enumerate(KEYS):
        a = ap(t, tc + 0.6 + i * 0.55, 0.3)
        if a <= 0: continue
        x = 1090 + (i % 7) * 112; y = 600 + (i // 7) * 130; th = thumbimg(k, 92)
        d.rounded_rectangle((x - 52, y - 52, x + 52, y + 62), 10, fill=(8, 10, 16, int(240 * a)))
        im.paste(th, (int(x - th.width / 2), int(y - th.height / 2 - 4)), th.getchannel('A').point(lambda v, a=a: int(v * a)))
        alpha_text(im, (x, y + 48), str(i + 1), Fb(24), ACC if k == 's11' and t > tq else WHITE, a, sw=2)
    alpha_text(im, (90, 640), '全21段', Fo(110), WHITE, ap(t, te), anchor='lm', sw=5)
    alpha_text(im, (90, 790), '地球は 何段目？', Fo(84), ACC, ap(t, tq), anchor='lm', sw=4)
    return finish(im, credline(['ant2.jpg']))
def s_rh(key):
    def fn(t, Tt, gt, pre):
        im, V = world(gt, None, key == 'quiz'); shade(im, 0.8, 1500)
        if key == 'rh1':
            alpha_text(im, (90, 260), 'ここまでは 地上', Fo(90), WHITE, ap(t, 0.2), anchor='lm', sw=4)
            alpha_text(im, (90, 420), 'カメラは 空の上へ', Fo(110), CY, ap(t, at(key, 'カメラ', pre)), anchor='lm', sw=5)
            alpha_text(im, (90, 580), '数字が 一気に大きくなる', Fo(84), ACC, ap(t, at(key, '数字', pre)), anchor='lm', sw=4)
            cred = credline(['japan.jpg']) if V > 2e5 else None
        elif key == 'rh2':
            alpha_text(im, (90, 300), 'ここからは', Fo(90), WHITE, ap(t, 0.2), anchor='lm', sw=4)
            alpha_text(im, (90, 460), '星と 銀河の世界', Fo(130), ACC, ap(t, 0.6), anchor='lm', sw=6)
            alpha_text(im, (90, 620), 'kmでは 数えきれない', Fo(76), CY, ap(t, at(key, 'キロメートル', pre)), anchor='lm', sw=4)
            cred = credline(['sun.jpg'])
        else:
            alpha_text(im, (90, 260), '最後の 21段目', Fo(96), WHITE, ap(t, 0.2), anchor='lm', sw=4)
            alpha_text(im, (90, 440), '地球の 何倍？', Fo(150), ACC, ap(t, at(key, '最後に', pre)), anchor='lm', sw=6)
            alpha_text(im, (90, 610), '予想してから 次へ', Fo(64), CY, ap(t, at(key, '最後に', pre) + 1.0), anchor='lm', sw=3)
            cred = credline(['m31.jpg', 'mw.jpg'])
        widthbar(im, V); progress(im, {'rh1': 9, 'rh2': 15, 'quiz': 20}[key], 0.8); return finish(im, cred)
    return fn
# 21段のまとめ（対数のものさし）
TH = {}
def thumbimg(k, s=110):
    if k in TH: return TH[k]
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    src = {'s1': 'ant.png', 's2': 'cat.png', 's4': 'giraffe.png', 's5': 'whale.png', 's6': 'tt.png', 's7': 'sky.png', 's10': 'japan_f.png', 'm11': 'moon.png', 's11': 'earth.png', 's12': 'jup.png',
           's13': 'sun.png', 's14': 'betel.png', 's17': 'mw.png', 's18': 'm31.png', 's19': 'hudf_c.png', 's8': 'fuji.jpg', 's9': 'ev.jpg'}.get(k)
    if k == 's14': Z.betel_spr()
    if src:
        p = Image.open(f'{G}/ph/{src}').convert('RGBA'); p.thumbnail((s, s)); im.alpha_composite(p, ((s - p.width) // 2, (s - p.height) // 2))
    elif k == 's3': Z.human(d, s / 2, s - 4, s - 8)
    elif k == 'em': d.ellipse((6, s / 2 - 14, 34, s / 2 + 14), fill=(90, 150, 230)); d.line((34, s / 2, s - 20, s / 2), fill=(230, 230, 240), width=3); d.ellipse((s - 22, s / 2 - 8, s - 6, s / 2 + 8), fill=(200, 200, 200))
    elif k == 's15':
        for r in (12, 24, 38, 52): d.ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), outline=(120, 170, 230), width=2)
        d.ellipse((s / 2 - 5, s / 2 - 5, s / 2 + 5, s / 2 + 5), fill=(255, 200, 90))
    elif k == 's16': d.ellipse((10, s / 2 - 6, 22, s / 2 + 6), fill=(255, 200, 90)); d.line((22, s / 2, s - 22, s / 2), fill=(255, 200, 150), width=3); d.ellipse((s - 22, s / 2 - 6, s - 10, s / 2 + 6), fill=(255, 120, 90))
    TH[k] = im; return im
SIZEM = {'s1': 0.01, 's2': 0.5, 's3': 1.71, 's4': 5, 's5': 30, 's6': 333, 's7': 634, 's8': 3776, 's9': 8849, 's10': 3e6, 'm11': 3.474e6, 's11': 1.2742e7, 's12': 1.3982e8, 'em': 3.844e8, 's13': 1.3927e9,
         's14': 1.064e12, 's15': 9.0e12, 's16': 4.017e16, 's17': 9.46e20, 's18': 2.365e22, 's19': 8.8e26}
def s_cmp(t, Tt, gt, pre):
    im = Z.starfield(1e10 * (1 + t * 0.05)); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), '21段を ならべると', Fo(76), WHITE, ap(t, 0.1), sw=3)
    x0, x1, y = 110, 1810, 560; lo, hi = -2.2, 27.2
    d.line((x0, y, x1, y), fill=(200, 205, 215, 230), width=4)
    for e in range(-2, 28, 2):
        x = x0 + (e - lo) / (hi - lo) * (x1 - x0); d.line((x, y - 10, x, y + 10), fill=(200, 205, 215, 200), width=2)
    alpha_text(im, (x0, y + 50), '1cm', Fb(30), GREY, 1, sw=2); alpha_text(im, (x1, y + 50), '930億光年', Fb(30), GREY, 1, anchor='rm', sw=2)
    tz = at('cmp', '一センチ', pre); te = at('cmp', '地球は', pre); th_ = at('cmp', '私たち', pre); tzz = at('cmp', 'そのちがい', pre)
    for i, k in enumerate(KEYS):
        a = ap(t, tz + i * 0.18, 0.3)
        if a <= 0: continue
        x = x0 + (math.log10(SIZEM[k]) - lo) / (hi - lo) * (x1 - x0); up = i % 2 == 0; yy = y - 120 if up else y + 120
        hl = (k == 's11' and t > te) or (k == 's3' and t > th_)
        d.line((x, y, x, yy + (55 if up else -55)), fill=((ACC if hl else (180, 185, 195)) + (int(220 * a),)), width=3 if hl else 2)
        th = thumbimg(k, 120 if hl else 96); im.paste(th, (int(x - th.width / 2), int(yy - th.height / 2)), th.getchannel('A').point(lambda v: int(v * a)))
        alpha_text(im, (x, yy + (-78 if up else 78)), str(i + 1), BE(44), ACC if hl else WHITE, a, sw=2)
    if t > tzz: alpha_text(im, (W / 2, 860), '1のあとに 0が 約29個', Fo(84), ACC, ap(t, tzz), sw=4)
    if t > te: alpha_text(im, (W / 2, 990), '地球は 12段目／人間は 3段目', Fo(56), CY, ap(t, te), sw=3)
    return finish(im, None, '目盛りは10倍ずつではなく、1目盛り100倍（対数）')
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では、最後', pre)
    fr = STG['s19']['fr']; im = Z.renderC(Z.Cam(fr[1], fr[2], fr[3] * (1.3 + 0.2 * t / Tt)), state(9e9, fr[3]), 's19', False)
    if t < tq:
        shade(im, 0.95, 1500)
        alpha_text(im, (90, 280), '観測できる宇宙は', Fo(84), WHITE, ap(t, 0.1), anchor='lm', sw=4)
        alpha_text(im, (90, 450), '地球の 約7,000京倍', Fo(110), ACC, ap(t, 0.8), anchor='lm', sw=5)
        alpha_text(im, (90, 640), 'だれかに 教えたくなった？', Fo(60), CY, ap(t, at('outro', 'だれかに', pre)), anchor='lm', sw=3)
        return finish(im, credline(['hudf.jpg']))
    im = Image.blend(im, Image.new('RGB', (W, H), (6, 8, 14)), 0.75)
    alpha_text(im, (W / 2, 100), 'いちばん びっくりしたのは 何段目？', Fo(72), WHITE, ap(t, tq), sw=3)
    for i, k in enumerate(KEYS):
        a = ap(t, tq + 0.3 + i * 0.06, 0.3); col, row = i // 7, i % 7; x = 160 + col * 580; y = 230 + row * 105
        alpha_text(im, (x, y), f'{i + 1}', BE(64), ACC, a, anchor='rm', sw=0); alpha_text(im, (x + 24, y), NAMES[k], Fo(46), WHITE, a, anchor='lm', sw=2)
    alpha_text(im, (W / 2, 1000), '番号で コメントしてね', Fo(60), ACC, ap(t, at('outro', '番号', pre)), sw=3)
    return finish(im)
def s_end(t, Tt, gt, pre):
    fr = STG['s19']['fr']; im = Z.renderC(Z.Cam(fr[1], fr[2], fr[3] * (1.6 + 0.1 * t / Tt)), state(9e9, fr[3]), 's19', False)
    im = im.filter(ImageFilter.GaussianBlur(6)); im = Image.blend(im, Image.new('RGB', (W, H)), 0.45); vignette(im, 0.6)
    import ddraw as S; S.endscreen(im, gt, ap(t, 0.0, 0.6)); return im
FN = {'hook': s_hook, 'title': s_title, 'rh1': s_rh('rh1'), 'rh2': s_rh('rh2'), 'quiz': s_rh('quiz'), 'cmp': s_cmp, 'outro': s_outro, 'end': s_end}
def frame(gt):
    for k, pre, off, Tt in P:
        if off <= gt < off + Tt: return (FN.get(k) or (lambda t, T, g_, p, k=k: s_stage(k, t, T, g_, p)))(gt - off, Tt, gt, pre)
    k, pre, off, Tt = P[-1]; return s_end(gt - off, Tt, gt, pre)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
        for k, pre, off, Tt in P:
            if only and k not in only: continue
            for j, u in enumerate((0.08, 0.35, 0.65, 0.92)):
                frame(off + Tt * u).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', TOTAL); sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == 'at':
        for x in sys.argv[3].split(','): frame(float(x)).convert('RGB').save(f'{G}/still/at_{x}.jpg', quality=88)
        sys.exit()
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    json.dump({'scenes': [(k, off, Tt, pre) for k, pre, off, Tt in P], 'total': TOTAL}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(TOTAL * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H)
    for i in rng_: p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', TOTAL)
