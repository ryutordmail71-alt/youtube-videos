"""深海の超巨大生物ランキング：本編の場面（python3 dscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/dsg'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（大きさ・深さは記録や資料による目安）'
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
CAP = {'iso1.jpg': '写真：ダイオウグソクムシ（深さ約800m）NOAA', 'iso2.jpg': '写真：ダイオウグソクムシ NOAA', 'tube1.jpg': '写真：熱水が出る海底 C. Van Dover／NOAA',
       'tube2.jpg': '写真：ジャイアントチューブワーム Ifremer（CC BY 4.0）', 'crab3.jpg': '写真：タカアシガニ Dallas Krentzel（CC BY 2.0）', 'crab2.jpg': '写真：タカアシガニ Macrophyseter（CC BY-SA 4.0）',
       'crab1.jpg': '写真：海遊館のタカアシガニ Teddy Yoshida', 'shark2.jpg': '写真：ニシオンデンザメ Hemming1952（CC BY-SA 4.0）', 'shark1.jpg': '写真：ニシオンデンザメ NOAA Okeanos Explorer',
       'oar1.jpg': '写真：リュウグウノツカイ John Barkla（CC BY 4.0）', 'oar3.jpg': '写真：リュウグウノツカイの標本 Sandstein（CC BY 3.0）', 'oar2.jpg': '写真：リュウグウノツカイ Gary Dickson（CC BY 4.0）',
       'sq2.jpg': '写真：ダイオウイカの標本 Tim Evanson（CC BY-SA 2.0）', 'sq4.jpg': '写真：ダイオウイカの腕（標本）B. Healley, Museums Victoria（CC BY 4.0）',
       'pr1.jpg': '写真：プラヤ・ドゥビア C. Munro ほか（CC BY 4.0）', 'pr3.jpg': '写真：深海のクダクラゲの仲間 NOAA', 'bg1.jpg': '写真：深海のエビ NOAA', 'bg2.jpg': '写真：深海の海底 NOAA Okeanos Explorer'}
# ---------- 部品 ----------
_SN = np.random.default_rng(5).random((140, 4))
def snow(im, gt, a=1.0):
    """マリンスノー（ゆっくり落ちる白い粒）"""
    d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size
    for x0, y0, s, sp in _SN:
        x = (x0 * w + math.sin(gt * 0.4 + y0 * 9) * 12) % w; y = (y0 * h + gt * (10 + 25 * sp)) % h; r = 1 + s * 2.2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 230, 255, int((60 + 90 * s) * a)))
def finish(im, gt, fogk=0.1, caption=None, src=None, sn=True):
    if fogk: fog(im, gt, fogk, col=(60, 100, 150))
    if sn: snow(im, gt)
    vignette(im, 0.75); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src and src.startswith('BL:'): d.text((24, H - 44), src[3:], font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    elif src: d.text((W - 24, 80), src, font=Fb(24), fill=(200, 205, 215), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.7, **kw):
    kw.setdefault('blue', 0.45); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=GOLD):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def human(d, x, yb, hp, a=1.0, col=(200, 210, 225)):
    """人のピクトグラム（身長 hp px、足もとが yb）"""
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
def sizebar(im, L, label, u, a=1.0, y=1000):
    """下の帯：人（1.7m）とくらべた長さの棒。u=0→1 で伸びる"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y - 190, W, y + 30), fill=(0, 0, 0, int(150 * a)))
    ppm = min(150 / 1.7, 1500 / max(L, 1.7)); x0 = 300
    human(d, 150, y, 1.7 * ppm, a); alpha_text(im, (150, y - 1.7 * ppm - 26), '人 1.7m', Fb(28), GREY, a, sw=2)
    k = ease(u); bl = max(4, L * ppm * k)
    d.rounded_rectangle((x0, y - 46, x0 + bl, y - 4), 10, fill=GOLD + (int(240 * a),))
    for m in range(1, int(L) + 1):
        if m * ppm * 1.0 > bl or (L > 15 and m % 5): continue
        xx = x0 + m * ppm; d.line((xx, y - 46, xx, y - 4), fill=(80, 60, 10, int(200 * a)), width=2)
    if k > 0.6: alpha_text(im, (min(x0 + bl + 20, W - 380), y - 110), label, Mi(54), GOLD, a * fade((k - 0.6) / 0.3), anchor='lm')
def depthgauge(im, dep, txt, a, t, x=1760, y0=200, y1=800, maxd=3000):
    """右の深さメーター（0〜3000m）"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(40):
        yy0 = y0 + (y1 - y0) * i / 40; yy1 = y0 + (y1 - y0) * (i + 1) / 40; c = int(110 * (1 - i / 40))
        d.rectangle((x - 14, yy0, x + 14, yy1), fill=(20, 60 + c // 2, 90 + c, int(230 * a)))
    d.rectangle((x - 14, y0, x + 14, y1), outline=(150, 170, 200, int(200 * a)), width=2)
    for m in (0, 1000, 2000, 3000):
        yy = y0 + (y1 - y0) * m / maxd; d.line((x - 22, yy, x - 14, yy), fill=(200, 210, 225, int(255 * a)), width=3)
        d.text((x + 26, yy), f'{m:,}m', font=Fb(24), fill=(200, 210, 225, int(255 * a)), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0))
    lo, hi = (dep, dep) if not isinstance(dep, tuple) else dep; k = ease((t) / 1.2)
    ylo = y0 + (y1 - y0) * lo / maxd; yhi = y0 + (y1 - y0) * (lo + (hi - lo)) / maxd
    if hi > lo: d.rectangle((x - 20, ylo, x + 20, ylo + (yhi - ylo) * k), fill=GOLD + (int(220 * a),))
    yy = y0 + (ylo - y0) * k if hi == lo else ylo
    if hi == lo:
        yy = y0 + (ylo - y0) * k; d.ellipse((x - 20, yy - 20, x + 20, yy + 20), fill=GOLD + (int(255 * a),), outline=(30, 20, 0, int(255 * a)), width=3)
    alpha_text(im, (x - 44, (ylo + yhi) / 2 if hi > lo else yy), txt, Mi(40), GOLD, a, anchor='rm', sw=3)
def rankhead(im, no, name, en, t):
    a = appear(t, 0.0, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    g = Image.new('L', (W, 260), 0); gd = ImageDraw.Draw(g)
    for i in range(260): gd.line((0, i, W, i), fill=int(190 * (1 - i / 260) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 260), g.point(lambda v: int(v * a)))
    alpha_text(im, (70, 92), f'第{no}位', Mi(96), GOLD, a, anchor='lm', sw=2)
    alpha_text(im, (360, 82), name, Mi(84 if len(name) < 10 else 62), PALE, appear(t, 0.25, 0.5), anchor='lm', sw=2)
    alpha_text(im, (364, 158), en, BE(46), (200, 205, 215), appear(t, 0.45, 0.5), anchor='lm', sw=0)
def bigtxt(im, s, y, a, size=96, col=GOLD, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Mi(size), col, a, anchor='lm', sw=3)
def fact(im, s, a, y=560, size=58, x=70):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a); alpha_text(im, (x + 35, y), s, f, PALE, a, anchor='lm', sw=0)
# ---- ダイオウクラゲの絵（イメージ）----
def jelly(im, cx, cy, s, gt, a=1.0):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(4):   # 4本の腕（ゆれるリボン）
        x0 = cx + (k - 1.5) * s * 0.16; pts_l = []; pts_r = []
        for i in range(60):
            v = i / 59; y = cy + s * 0.15 + v * s * 3.2; wv = math.sin(gt * 0.9 + v * 5 + k * 1.3) * s * 0.12 * v + (k - 1.5) * v * s * 0.25
            hw = s * 0.07 * (1 - 0.6 * v) * (0.8 + 0.3 * math.sin(v * 9 + k + gt))
            pts_l.append((x0 + wv - hw, y)); pts_r.append((x0 + wv + hw, y))
        d.polygon(pts_l + pts_r[::-1], fill=(120, 40, 45, int(235 * a)))
        d.line(pts_l, fill=(190, 90, 90, int(150 * a)), width=3)
    pul = 1 + 0.03 * math.sin(gt * 1.5)
    d.pieslice((cx - s * 0.5 * pul, cy - s * 0.42, cx + s * 0.5 * pul, cy + s * 0.42), 180, 360, fill=(140, 50, 55, int(245 * a)))
    d.ellipse((cx - s * 0.5 * pul, cy - s * 0.06, cx + s * 0.5 * pul, cy + s * 0.08), fill=(110, 35, 40, int(245 * a)))
    for i in range(7):   # かさの模様
        xx = cx - s * 0.4 + i * s * 0.133; d.arc((xx - s * 0.1, cy - s * 0.35, xx + s * 0.1, cy + s * 0.05), 200, 340, fill=(200, 110, 110, int(120 * a)), width=3)
    gl = L.filter(ImageFilter.GaussianBlur(18)); im.paste(Image.new('RGB', im.size, (200, 80, 80)), (0, 0), gl.getchannel('A').point(lambda v: int(v * 0.35)))
    im.paste(L, (0, 0), L); return im
# ---------- 各場面 ----------
def bars_whale(im, t, t0, a, y=800):
    """クジラ30m（灰）と ？（金）の棒"""
    d = ImageDraw.Draw(im, 'RGBA'); ppm = 26; x0 = 240; u = ease((t - t0) / 1.2)
    d.rounded_rectangle((x0, y - 120, x0 + 30 * ppm * u, y - 70), 12, fill=(170, 180, 195, int(230 * a)))
    alpha_text(im, (x0 - 20, y - 95), 'クジラ 約30m', Fb(34), PALE, a * fade(u * 3), anchor='rm', sw=2)
    u2 = ease((t - t0 - 1.0) / 1.6)
    if u2 > 0:
        d.rounded_rectangle((x0, y - 40, x0 + 52 * ppm * u2, y + 10), 12, fill=GOLD + (int(240 * a),))
        alpha_text(im, (x0 - 20, y - 15), '深海の1位', Fb(34), GOLD, a * fade(u2 * 3), anchor='rm', sw=2)
        alpha_text(im, (x0 + 52 * ppm * u2 + 30, y - 15), '？', Mi(80), GOLD, fade(u2 * 2 - 1), anchor='lm')
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im = base('pr1.jpg', 2, 3, 0.9, blue=0.2, z0=1.1, z1=1.1); ctext(ImageDraw.Draw(im), (W / 2, 160), '1位は 何m？', Mi(120), GOLD, sw=5); return finish(im, gt, 0.0)
    tc = at('hook', 'シロナガス', pre); tq = at('hook', 'いったい', pre); ta = at('hook', '答えは', pre)
    im = base('pr3.jpg', t, Tt, 0.95, blue=0.15, z0=1.0, z1=1.15, cx0=0.6, cx1=0.62, cy0=0.4, cy1=0.45)
    alpha_text(im, (110, 170), '深海で いちばん長い生き物は', Mi(84), PALE, 1.0 if t < 1 else 1.0, anchor='lm')
    alpha_text(im, (110, 330), 'シロナガスクジラより 長い', Mi(110), GOLD, appear(t, tc - 0.2, 0.4), anchor='lm')
    bars_whale(im, t, tc + 0.2, appear(t, tc, 0.4))
    if t > tq: alpha_text(im, (110, 480), 'どんな生き物だと思う？', Mi(70), ICE, appear(t, tq), anchor='lm')
    if t > ta: alpha_text(im, (W - 110, 480), '答えは 最後に', Mi(60), PALE, appear(t, ta), anchor='rm')
    return finish(im, gt, 0.05, caption=CAP['pr3.jpg'])
def zones(im, t, tl, a):
    """深さの図：200mで光が届かなくなる"""
    d = ImageDraw.Draw(im, 'RGBA'); x0, x1, y0, y1 = 360, 1560, 240, 980
    for i in range(80):
        v = i / 80; c = np.array((40, 120, 190)) * (1 - v) ** 2.2 + np.array((2, 4, 12)) * (1 - (1 - v) ** 2.2)
        d.rectangle((x0, y0 + (y1 - y0) * i / 80, x1, y0 + (y1 - y0) * (i + 1) / 80), fill=tuple(int(x) for x in c) + (int(255 * a),))
    d.line((x0, y0, x1, y0), fill=(200, 230, 255, int(255 * a)), width=4); alpha_text(im, (x0 - 20, y0), '海面', Fb(36), PALE, a, anchor='rm')
    for m, lab in ((200, '200m'), (1000, '1,000m'), (3000, '3,000m')):
        yy = y0 + (y1 - y0) * math.sqrt(m / 3000); d.line((x0, yy, x1, yy), fill=(200, 210, 225, int(150 * a)), width=2); alpha_text(im, (x0 - 20, yy), lab, Fb(34), PALE, a, anchor='rm')
    k = appear(t, tl, 1.0); yy = y0 + (y1 - y0) * math.sqrt(200 / 3000)
    for i in range(6):   # 光の筋
        xx = x0 + 150 + i * 180; d.polygon([(xx, y0), (xx + 60, y0), (xx + 20, yy), (xx - 10, yy)], fill=(230, 240, 255, int(50 * a)))
    d.line((x0, yy, x1, yy), fill=GOLD + (int(255 * k),), width=6)
    alpha_text(im, (x1 - 20, yy + 60), 'ここから下が 深海（光がほとんど届かない）', Mi(50), GOLD, k, anchor='rm')
def s_title(t, Tt, gt, pre):
    tl = at('title', '光が', pre); tc = at('title', '比べる', pre)
    if t < tl:
        im = base('bg1.jpg', t, tl, 0.55, z0=1.0, z1=1.12, blur=2)
        alpha_text(im, (W / 2, 300), '深海の 超巨大生物', Mi(130), PALE, appear(t, 0.1, 0.6))
        alpha_text(im, (W / 2, 480), 'ランキング TOP8', Mi(120), GOLD, appear(t, 0.5, 0.6))
        alpha_text(im, (W / 2, 620), 'DEEP SEA GIANTS RANKING', BE(80), (220, 220, 225), appear(t, 0.9, 0.6), sw=0)
        alpha_text(im, (W / 2, 800), '実際に見つかった 記録の大きさで くらべる', Mi(60), ICE, appear(t, at('title', '実際に', pre)))
        return finish(im, gt, 0.15, caption=CAP['bg1.jpg'])
    im = R.darkbg(W, H, (10, 18, 32)).copy(); zones(im, t, at('title', '深さ', pre), appear(t, tl - 0.1, 0.6))
    alpha_text(im, (W / 2, 110), '深海＝深さ200mより深い海', Mi(72), PALE, appear(t, tl))
    if t > tc:
        a = appear(t, tc); box(im, 360, 540, 1200, 260, a)
        alpha_text(im, (W / 2, 620), '比べるのは 体の長さ', Mi(72), GOLD, a); alpha_text(im, (W / 2, 720), '脚や腕を 広げた長さも ふくむ', Mi(54), PALE, appear(t, at('title', '脚や', pre)))
    return finish(im, gt, 0.0, src='深海の定義：一般に水深200mより深い海')
SP = {
 'r8': dict(no=8, name='ダイオウグソクムシ', en='GIANT ISOPOD', L=0.5, lab='最大 約50cm', dep=800, dtxt='深さ 約800m', ph=('iso1.jpg', 'iso2.jpg'), sw='ふつうは', tl='確かな記録', td='深さ',
            big=[('ふつうは', 'ふつうは 19〜36cm'), ('確かな記録', '確かな記録で 最大 約50cm')], facts=[('公園', 'ダンゴムシ（約1.5cm）の およそ30倍')], src='大きさ：Wikipedia（英語）「Bathynomus giganteus」'),
 'r7': dict(no=7, name='ジャイアントチューブワーム', en='GIANT TUBE WORM', L=3.0, lab='最大 約3m', dep=2630, dtxt='深さ 約2,600m', ph=('tube1.jpg', 'tube2.jpg'), sw='白い筒', tl='長さは', td='深さ',
            big=[('長さは', '最大 約3m')], facts=[('太さは', '太さは たった4cm'), ('しかも', '大人には 口も胃もない'), ('体の中', '体の中の細菌が 栄養を作る')], src='Wikipedia（英語）「Riftia pachyptila」'),
 'r6': dict(no=6, name='タカアシガニ', en='JAPANESE SPIDER CRAB', L=3.7, lab='脚を広げて 約3.7m', dep=(50, 600), dtxt='深さ 50〜600m', ph=('crab3.jpg', 'crab2.jpg'), sw='脚を広げる', tl='脚を広げる', td='日本の',
            big=[('脚を広げる', '脚を広げて 最大 約3.7m')], facts=[('脚の長さでは', '脚の長さ 世界一のカニ')], src='Wikipedia（英語）「Japanese spider crab」'),
 'r5': dict(no=5, name='ニシオンデンザメ', en='GREENLAND SHARK', L=6.4, lab='約6.4m', dep=2200, dtxt='深さ 2,200mでも', ph=('shark2.jpg', 'shark1.jpg'), sw='しかも', tl='確かな記録', td='北の',
            big=[('確かな記録', '確かな記録で 6.4m'), ('推定', '推定 およそ400歳')], facts=[('重さは', '重さ およそ1トン'), ('推定', 'いちばん長生きの記録（392±120歳）'), ('大人に', '大人になるまで 約150年')], src='Wikipedia（英語）「Greenland shark」'),
 'r4': dict(no=4, name='リュウグウノツカイ', en='GIANT OARFISH', L=8.0, lab='約8m', dep=490, dtxt='確かな記録で 深さ約490m', ph=('oar1.jpg', 'oar3.jpg'), sw='確かな記録', tl='確かな記録', td='ふだんは',
            big=[('確かな記録', '確かな記録で 約8m')], facts=[('骨のある', '骨のある魚で 世界一長い'), ('ふだんは', '生きて泳ぐ姿は めったに見られない')], src='Wikipedia（英語）「Giant oarfish」（記録 7〜8m）'),
 'r3': dict(no=3, name='ダイオウクラゲ', en='GIANT PHANTOM JELLY', L=10.0, lab='腕 約10m', dep=1200, dtxt='深さ1,200mでの記録も', ph=None, sw=None, tl='その長さは', td='暗い深海',
            big=[('かさの', 'かさ 約1m'), ('その長さは', '腕は 最大 約10m')], facts=[('見つかった数', 'わからないことだらけ')], src='Wikipedia（英語）「Stygiomedusa」。絵はイメージ'),
 'r2': dict(no=2, name='ダイオウイカ', en='GIANT SQUID', L=12.0, lab='約12m', dep=(300, 1000), dtxt='深さ300〜1,000m（と考えられる）', ph=('sq2.jpg', 'sq4.jpg'), sw='長い二本', tl='合わせて', td='第二位',
            big=[('胴の', '胴 約2m'), ('長い二本', '＋ 長い2本の腕 約10m'), ('合わせて', '合わせて 約12m（目安）')], facts=[('目の大きさ', '目は 最大27cm'), ('二〇一二', '2012年 小笠原の海で 生きた姿を撮影')], src='Wikipedia（英語）「Giant squid」'),
 'r1': dict(no=1, name='プラヤ・ドゥビア', en='GIANT SIPHONOPHORE', L=50.0, lab='最大 約50m', dep=(700, 1000), dtxt='深さ700〜1,000m', ph=('pr1.jpg', 'pr3.jpg'), sw='でも、太さ', tl='その長さは', td='深さ',
            big=[('その長さは', '最大 約50m')], facts=[('正解は', '正解は ③ 50m'), ('でも、太さ', '太さは ほうきの柄くらい'), ('しかも', '1匹ではなく 小さな体が 何千もつながる')], src='Wikipedia（英語）「Praya dubia」'),
}
def s_rank(key):
    sp = SP[key]
    def fn(t, Tt, gt, pre):
        tsw = at(key, sp['sw'], pre) if sp['sw'] else 1e9
        if sp['ph']:
            if t < tsw: im = base(sp['ph'][0], t, tsw, 0.8, blue=0.3, z0=1.0, z1=1.12, cx0=0.55, cx1=0.5)
            else: im = base(sp['ph'][1], t - tsw, Tt - tsw, 0.8, blue=0.3, z0=1.0, z1=1.1, cx0=0.5, cx1=0.55)
            cap = CAP[sp['ph'][0] if t < tsw else sp['ph'][1]]
        else:
            im = R.darkbg(W, H, (14, 16, 30)).copy(); jelly(im, W * 0.58, 330 - 30 * math.sin(gt * 0.3), 430, gt); cap = '絵：ダイオウクラゲのイメージ（大きさの比はおよそ）'
        if key == 'r2' and t >= tsw and t < at(key, '目の大きさ', pre) + 0.0: pass
        # 左の大きい文字（数字）
        bs = [(at(key, s, pre), txt) for s, txt in sp['big'] if t >= at(key, s, pre)]
        if bs:
            t0, txt = bs[-1]; bigtxt(im, txt, 340, appear(t, t0, 0.4), 88 if len(txt) < 12 else 72)
        fs = [(at(key, s, pre), txt) for s, txt in sp['facts'] if t >= at(key, s, pre)]
        if fs:
            t0, txt = fs[-1]; fact(im, txt, appear(t, t0, 0.4), y=540, size=54 if len(txt) < 16 else 46)
        td = at(key, sp['td'], pre); depthgauge(im, sp['dep'], sp['dtxt'], appear(t, td, 0.5), t - td)
        tl = at(key, sp['tl'], pre); sizebar(im, sp['L'], sp['lab'], (t - tl) / 1.4, appear(t, tl, 0.4))
        rankhead(im, sp['no'], sp['name'], sp['en'], t)
        return finish(im, gt, 0.06, caption=cap, src='出典：' + sp['src'])
    return fn
def kei(d, x, yb, L, a):
    """軽自動車（横から見た簡単な形）。L=長さpx"""
    c = (200, 205, 215, int(255 * a)); h = L * 0.42
    d.rounded_rectangle((x, yb - h * 0.62, x + L, yb - h * 0.12), int(h * 0.12), fill=c)
    d.polygon([(x + L * 0.1, yb - h * 0.6), (x + L * 0.22, yb - h), (x + L * 0.82, yb - h), (x + L * 0.95, yb - h * 0.6)], fill=c)
    for wx in (0.22, 0.78): d.ellipse((x + L * wx - h * 0.17, yb - h * 0.34, x + L * wx + h * 0.17, yb), fill=(30, 30, 36, int(255 * a)))
    for wx0, wx1 in ((0.27, 0.5), (0.54, 0.78)): d.polygon([(x + L * wx0, yb - h * 0.62), (x + L * (wx0 + 0.02), yb - h * 0.92), (x + L * wx1, yb - h * 0.92), (x + L * (wx1 + 0.03), yb - h * 0.62)], fill=(40, 60, 90, int(255 * a)))
def s_rh(t, Tt, gt, pre):
    tk = at('rh', '残り', pre)
    im = base('bg2.jpg', t, Tt, 0.4, z0=1.15, z1=1.3, blur=4)
    alpha_text(im, (W / 2, 180), 'でも、ここからが本番', Mi(100), PALE, appear(t, 0.05))
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, tk - 0.2); ppm = 160
    for i in range(2):
        if a > 0: kei(d, 280 + i * 3.4 * ppm * ease((t - tk - i * 0.4) / 0.6) , 760, 3.4 * ppm, a * fade((t - tk - i * 0.4) / 0.3))
    d.line((280, 800, 280 + 6.8 * ppm * appear(t, tk + 1.0), 800), fill=GOLD + (int(255 * a),), width=6)
    alpha_text(im, (280 + 3.4 * ppm, 860), '軽自動車2台 ＝ 約6.8m', Mi(54), GOLD, appear(t, tk + 1.0))
    alpha_text(im, (W / 2, 380), '残りの4つは どれも これより長い', Mi(76), GOLD, appear(t, at('rh', 'どれも', pre)))
    return finish(im, gt, 0.2, caption=CAP['bg2.jpg'], src='軽自動車の長さ：3.4m以下（規格）')
def s_quiz(t, Tt, gt, pre):
    ts = at('quiz', '一、', pre)
    im = base('pr3.jpg', t, Tt, 0.45, blue=0.4, z0=1.1, z1=1.25, blur=4)
    alpha_text(im, (W / 2, 130), '第1位は 何m？', Mi(110), GOLD, appear(t, at('quiz', '第一位', pre)))
    S.card(im, 460, 320, 1000, 150, 1, '20m', appear(t, ts)); S.card(im, 460, 520, 1000, 150, 2, '30m', appear(t, at('quiz', '二、', pre))); S.card(im, 460, 720, 1000, 150, 3, '50m', appear(t, at('quiz', '三、', pre)))
    if t < ts: alpha_text(im, (W / 2, 560), '予想してみて', Mi(96), PALE, appear(t, 0.1) * (1 - appear(t, ts - 0.4, 0.4)))
    return finish(im, gt, 0.1, caption=CAP['pr3.jpg'])
ROWS = [('ダイオウグソクムシ', 0.5), ('チューブワーム', 3.0), ('タカアシガニ', 3.7), ('ニシオンデンザメ', 6.4), ('リュウグウノツカイ', 8.0), ('ダイオウクラゲ', 10.0), ('ダイオウイカ', 12.0), ('プラヤ・ドゥビア', 50.0)]
def s_cmp(t, Tt, gt, pre):
    im = R.darkbg(W, H, (10, 20, 40)).copy(); d = ImageDraw.Draw(im, 'RGBA'); x0 = 400; ppm = 29; y0 = 250; dy = 74
    alpha_text(im, (W / 2, 80), '8種類を ならべてみると', Mi(68), PALE, appear(t, 0.1))
    for i, (nm, L) in enumerate(ROWS):
        u = ease((t - 0.6 - i * 0.45) / 0.9)
        if u <= 0: continue
        y = y0 + i * dy; col = GOLD if i == 7 else (120, 170, 220)
        alpha_text(im, (x0 - 20, y), nm, Fb(34), PALE, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 22, x0 + max(6, L * ppm * u), y + 22), 10, fill=col + (235,))
        alpha_text(im, (x0 + max(6, L * ppm * u) + 16, y), (f'{L:g}m' if L >= 1 else '0.5m'), Fb(32), col, fade(u * 2 - 1), anchor='lm', sw=2)
    tb = at('cmp', '路線バス', pre); tp = at('cmp', '二十五', pre); tw = at('cmp', 'シロナガス', pre); yb = y0 + 8 * dy - 10
    def vline(L, lab, a, col):
        x = x0 + L * ppm; S_ = ImageDraw.Draw(im, 'RGBA')
        for yy in range(y0 - 50, yb, 26): S_.line((x, yy, x, yy + 14), fill=col + (int(255 * a),), width=4)
        alpha_text(im, (x, y0 - 70), lab, Fb(34), col, a, sw=2)
    if t > tb: vline(12, '路線バス 約12m', appear(t, tb), (230, 140, 120))
    if t > tw: vline(30, 'シロナガスクジラ 約30m', appear(t, tw), (200, 205, 215))
    if t > tp:
        a = appear(t, tp, 0.6)
        for k in range(2):
            ak = appear(t, tp + k * 0.5, 0.5); d.rectangle((x0 + k * 25 * ppm, yb + 20, x0 + (k + 1) * 25 * ppm - 6, yb + 80), fill=(60, 150, 220, int(220 * ak)), outline=(200, 230, 255, int(255 * ak)), width=3)
            alpha_text(im, (x0 + (k + 0.5) * 25 * ppm, yb + 50), '25mプール', Fb(32), PALE, ak, sw=2)
    return finish(im, gt, 0.0, sn=True, src='BL:バス：大型路線バスの長さ（約11〜12m）。クジラ：シロナガスクジラの大きいもの')
def s_why(t, Tt, gt, pre):
    tn = at('why', 'じつは', pre); t1 = at('why', '冷たい', pre); t2 = at('why', '食べ物', pre); ts = at('why', 'そんな説', pre)
    im = base('bg2.jpg' if t < t1 else 'shark1.jpg', t if t < t1 else t - t1, t1 if t < t1 else Tt - t1, 0.55, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 140), 'なぜ 深海の生き物は 大きくなる？', Mi(80), PALE, appear(t, 0.1))
    if t < t1: alpha_text(im, (W / 2, 520), 'はっきりした理由は まだわかっていない', Mi(70), GOLD, appear(t, tn))
    else:
        S.card(im, 200, 330, 1520, 170, 1, 'ゆっくり育って 長く生きる', appear(t, t1), sub='冷たい水の中では')
        S.card(im, 200, 560, 1520, 170, 2, '遠くまで動けて 長く食べずにいられる', appear(t, t2), sub='食べ物が少ないので 体が大きいほうが')
        if t > ts: alpha_text(im, (W / 2, 900), 'という説が 考えられている', Mi(64), ICE, appear(t, ts))
    return finish(im, gt, 0.1, caption=CAP['bg2.jpg' if t < t1 else 'shark1.jpg'])
GRID = [(8, 'iso1.jpg'), (7, 'tube2.jpg'), (6, 'crab3.jpg'), (5, 'shark2.jpg'), (4, 'oar1.jpg'), (3, None), (2, 'sq2.jpg'), (1, 'pr1.jpg')]
_TH = {}
def thumb(name, w, h):
    if (name, w, h) not in _TH:
        if name is None:
            im = R.darkbg(w * 2, h * 2, (14, 16, 30)).copy(); jelly(im, w, h * 0.55, h * 0.9, 1.0); _TH[(name, w, h)] = im.resize((w, h))
        else:
            ph = R.photo(name, w, h, bright=0.85, blue=0.25, over=1.0); x0 = (ph.width - w) // 2; y0 = (ph.height - h) // 2; _TH[(name, w, h)] = ph.crop((x0, y0, x0 + w, y0 + h))
    return _TH[(name, w, h)]
def s_outro(t, Tt, gt, pre):
    tq = at('outro', 'では', pre)
    if t < tq:
        im = base('bg1.jpg', t, tq, 0.55, z0=1.0, z1=1.15)
        alpha_text(im, (110, 300), '深海は まだほとんど', Mi(76), PALE, appear(t, 0.1), anchor='lm')
        alpha_text(im, (110, 420), '調べられていない', Mi(76), PALE, appear(t, 0.5), anchor='lm')
        alpha_text(im, (110, 600), 'もっと大きな生き物が いるかも…', Mi(80), GOLD, appear(t, at('outro', 'これからも', pre)), anchor='lm')
        return finish(im, gt, 0.15, caption=CAP['bg1.jpg'])
    im = R.darkbg(W, H, (10, 18, 32)).copy(); tw, th = 400, 225
    for i, (no, nm) in enumerate(GRID):
        a = appear(t, tq + 0.3 + i * 0.12, 0.4)
        if a <= 0: continue
        x = 140 + (i % 4) * 420; y = 250 + (i // 4) * 300; th_ = thumb(nm, tw, th)
        im.paste(Image.blend(Image.new('RGB', (tw, th)), th_, a), (x, y))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((x, y, x + tw, y + th), outline=GOLD + (int(255 * a),), width=3)
        d.ellipse((x - 26, y - 26, x + 46, y + 46), fill=GOLD + (int(255 * a),)); ctext(d, (x + 10, y + 10), str(no), BE(60), (20, 20, 20))
        alpha_text(im, (x + tw / 2, y + th + 30), ROWS[8 - no][0], Fb(30), PALE, a, sw=2)
    alpha_text(im, (W / 2, 120), '深海で いちばん出会いたくないのは？', Mi(76), GOLD, appear(t, at('outro', '八種類', pre)))
    alpha_text(im, (W / 2, 900), '番号で コメントしてね', Mi(60), PALE, appear(t, at('outro', '番号', pre)))
    return finish(im, gt, 0.0, src='③は絵（イメージ）')
def s_end(t, Tt, gt, pre):
    im = base('pr3.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6)] + [(k, s_rank(k), 0.4, 0.5) for k in ('r8', 'r7', 'r6', 'r5')] + [('rh', s_rh, 0.3, 0.6)] + \
        [(k, s_rank(k), 0.4, 0.5) for k in ('r4', 'r3', 'r2')] + [('quiz', s_quiz, 0.3, 1.5), ('r1', s_rank('r1'), 0.3, 0.6), ('cmp', s_cmp, 0.4, 0.8), ('why', s_why, 0.3, 0.6), ('outro', s_outro, 0.3, 1.0)]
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
