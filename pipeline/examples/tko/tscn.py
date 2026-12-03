"""東京から大阪まで歩いて何日？：本編（python3 tscn.py main [still [key]] / main 0|1）
地図の上を、歩く人の札が東海道線ぞいに進む。左に「○日目・時計・歩いた距離・歩数・のこり」、上に東京→大阪の進み具合。"""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/tko/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
import tmap as M
G = '/home/claude/tko'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（時速4km・1日8時間・道のりは東海道線の営業キロ556.4kmの目安）'
WHITE = (255, 255, 255); RED = (255, 80, 70); ACC = (120, 230, 255); MON = (255, 196, 120); GRN = (150, 230, 140); LAND = (255, 225, 190)
PM = json.load(open(f'{G}/ph/meta.json'))
def cap(fn):
    m = PM[fn]; t = m['title'][5:].rsplit('.', 1)[0]
    lic = m['license'].replace('Public domain', 'パブリックドメイン')
    return f"写真：{m['creator'].strip()}（{lic}）Wikimedia Commons"
PX0 = 380   # 左のメーターの幅
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.45): return ease((t - t0) / d)
# ---------- 計画 ----------
ORDER = ['hook', 'rule', 'shin', 'quiz', 'd1', 'd2', 'd3', 'd4', 'd5', 'd6', 'rh', 'd9', 'd10', 'd12', 'd14', 'd16', 'd17', 'edo', 'd18',
         'steps', 'cmp', 'manpo', 'nonstop', 'learn', 'verdict', 'outro']
PRE = 0.35; POST = {'hook': 0.5, 'quiz': 2.4, 'd18': 1.0, 'cmp': 0.9, 'manpo': 0.9, 'verdict': 1.0, 'outro': 1.2}
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k in ORDER:
        Tt = PRE + D[k] + POST.get(k, 0.75); out.append((k, off, Tt)); off += Tt
    out.append(('end', off, ENDT)); off += ENDT
    return out, off
P, TOTAL = plan()
START = {k: off for k, off, Tt in P}; LEN = {k: Tt for k, off, Tt in P}
# 歩いた距離（場面ごとに km0→km1）
KM = {'d1': (0, 32), 'd2': (32, 64), 'd3': (64, 96), 'd4': (96, 128), 'd5': (128, 160), 'd6': (160, 192), 'rh': (192, 192), 'd9': (192, 288), 'd10': (288, 320),
      'd12': (320, 384), 'd14': (384, 448), 'd16': (448, 512), 'd17': (512, 544), 'edo': (544, 544), 'd18': (544, 556.4)}
def km_at(gt):
    if gt < START['d1']: return 0.0
    if gt >= START['steps']: return 556.4
    k = max((k for k in KM if START[k] <= gt), key=lambda k: START[k]); a, b = KM[k]
    u = fade((gt - START[k] - 0.3) / max(0.5, LEN[k] - 1.0)); return a + (b - a) * u
def day_clock(km):
    h = km / 4.0
    if km <= 0: return 1, 9.0
    day = int(math.ceil(h / 8 - 1e-9)); return max(1, day), 9 + h - (day - 1) * 8
# ---------- カメラ ----------
FULL = (137.55, 35.05, 0.43)
FOLLOW = {'d1': 1.5, 'd2': 1.4, 'd3': 1.3, 'd4': 1.1, 'd5': 1.1, 'd6': 1.1, 'rh': 0.75, 'd9': 0.95, 'd10': 1.1, 'd12': 1.0, 'd14': 1.0, 'd16': 1.1, 'd17': 1.3, 'edo': 1.0, 'd18': 1.5}
def cam_spec(k, gt):
    if k in FOLLOW:
        lon, lat = M.pos(km_at(gt)); z = FOLLOW[k]
        # 歩く人が画面の (1150, 560) あたりに来るよう、中心をずらす
        return lon + (960 - 1150) / z / (M.CX * M.K), lat - (540 - 560) / z / M.K, z
    return FULL
def cam_at(gt):
    i = max(j for j, (k, off, Tt) in enumerate(P) if off <= gt) if gt >= 0 else 0
    k, off, Tt = P[i]; cur = cam_spec(k, gt)
    if i == 0: return M.Cam(*cur)
    pk = P[i - 1][0]; prev = cam_spec(pk, gt); u = ease((gt - off) / 1.2)
    lon = prev[0] + (cur[0] - prev[0]) * u; lat = prev[1] + (cur[1] - prev[1]) * u; z = math.exp(math.log(prev[2]) + (math.log(cur[2]) - math.log(prev[2])) * u)
    return M.Cam(lon, lat, z)
# ---------- 世界 ----------
def route(im, cam, km, a_full=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); pts = [cam.scr(lo, la, W, H) for _, lo, la, _ in M.ST]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):   # 点線（これから歩く道）
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 22))
        for j in range(0, n, 2):
            u0, u1 = j / n, min(1, (j + 1) / n); d.line((x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1), fill=(255, 255, 255, int(170 * a_full)), width=5)
    if km > 0:
        wp = [cam.scr(lo, la, W, H) for k_, lo, la, _ in M.ST if k_ < km] + [cam.scr(*M.pos(km), W, H)]
        d.line(wp, fill=(255, 90, 70, 255), width=9, joint='curve')
    for k_, lo, la, nm in M.ST:
        if not nm: continue
        x, y = cam.scr(lo, la, W, H)
        if not (PX0 - 40 < x < W + 40 and -40 < y < H + 40): continue
        big = nm in ('東京', '大阪'); r = 13 if big else 9; done = k_ <= km + 0.01
        d.ellipse((x - r, y - r, x + r, y + r), fill=((255, 90, 70) if done else (240, 240, 245)) + (255,), outline=(20, 20, 30, 255), width=3)
        alpha_text(im, (x, y + (34 if nm not in ('岐阜', '米原', '名古屋') else -36)), nm, Fo(40 if big else 32), WHITE, 1.0, sw=3)
def world(gt):
    cam = cam_at(gt); k = current(gt)
    hl = 'shizuoka' if k in ('d4', 'd5', 'd6') else ('aichi' if k in ('d10', 'd12') else None)
    hla = 0.0
    if hl: hla = fade((gt - START[k]) / 0.8) if k in ('d4', 'd10') else 1.0
    night = 0.0
    if k == 'd16': night = 0.6 * fade((gt - START[k] - LEN[k] * 0.5) / 1.5)
    if k == 'end': night = 0.0
    im = M.render(cam, W, H, hl, hla, night); km = km_at(gt)
    route(im, cam, km)
    if gt >= START['d1'] - 0.2 or k in ('hook', 'rule'):
        x, y = cam.scr(*M.pos(km), W, H); moving = k in KM and KM[k][0] != KM[k][1] and START[k] + 0.3 < gt < START[k] + LEN[k] - 0.6
        M.walker(ImageDraw.Draw(im, 'RGBA'), x, y, 44 * min(1.3, max(0.8, cam.z)), gt, moving)
    return im, cam, km
def current(gt):
    return max((k for k, off, Tt in P if off <= gt), key=lambda k: START[k])
# ---------- メーターと進み具合 ----------
def meter(im, km):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, PX0 - 20, H), fill=(0, 0, 0, 150))
    day, clk = day_clock(km)
    alpha_text(im, (190, 70), '何日目？', Fb(30), GREY, 1.0, sw=2)
    alpha_text(im, (190, 160), f'{day}日目', Fo(96), MON, 1.0, sw=3)
    hh = int(clk); mm = int((clk - hh) * 60)
    alpha_text(im, (190, 270), f'{hh}:{mm:02d}', BE(96), WHITE, 1.0, sw=2)
    d.line((30, 340, PX0 - 50, 340), fill=(255, 255, 255, 60), width=2)
    alpha_text(im, (28, 390), '歩いた距離', Fb(30), GREY, 1.0, anchor='lm', sw=2)
    v = f'{km:,.0f}' if km < 556 else '556'; f2 = BE(100); alpha_text(im, (28, 470), v, f2, WHITE, 1.0, anchor='lm', sw=2); alpha_text(im, (40 + f2.getlength(v), 490), 'km', Fo(40), GREY, 1.0, anchor='lm', sw=2)
    alpha_text(im, (28, 580), '歩数（歩はば70cm）', Fb(26), GREY, 1.0, anchor='lm', sw=2)
    st = km * 1000 / 0.7; s = f'{st / 1e4:,.1f}万歩' if st >= 1e4 else f'{st:,.0f}歩'
    alpha_text(im, (28, 640), s, Fo(56), ACC, 1.0, anchor='lm', sw=2)
    alpha_text(im, (28, 740), 'のこり', Fb(30), GREY, 1.0, anchor='lm', sw=2)
    r = max(0.0, 556.4 - km); alpha_text(im, (28, 810), f'{r:,.0f} km', Fo(60), RED if r > 0 else GRN, 1.0, anchor='lm', sw=2)
    alpha_text(im, (190, 930), '時速4km・1日8時間', Fb(26), PALE, 0.9, sw=2)
def progress(im, km, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); x0, x1, y = 560, 1760, 44
    d.rounded_rectangle((PX0 + 10, 12, W - 12, 78), 14, fill=(0, 0, 0, int(140 * a)))
    alpha_text(im, (x0 - 20, y), '東京', Fo(34), WHITE, a, anchor='rm', sw=2); alpha_text(im, (x1 + 20, y), '大阪', Fo(34), WHITE, a, anchor='lm', sw=2)
    d.rounded_rectangle((x0, y - 9, x1, y + 9), 9, fill=(255, 255, 255, int(70 * a)))
    u = km / 556.4; d.rounded_rectangle((x0, y - 9, x0 + max(18, (x1 - x0) * u), y + 9), 9, fill=(255, 90, 70, int(255 * a)))
    for kk in (556.4 / 3, 278.2, 556.4 * 2 / 3): xx = x0 + (x1 - x0) * kk / 556.4; d.line((xx, y - 14, xx, y + 14), fill=(255, 255, 255, int(120 * a)), width=2)
    alpha_text(im, (x0 + (x1 - x0) * u, y + 3), f'{u * 100:.0f}%', Fb(24), WHITE, a * fade(u * 20), sw=3)
# ---------- 部品 ----------
def panel(im, name, u, x, y, w, h, a):
    if a <= 0.01: return
    ph = kb(name, w, h, u, bright=0.97, blue=0.04, z0=1.0, z1=1.1)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=int(255 * a))
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 5, y - 5, x + w + 5, y + h + 5), 22, fill=(240, 240, 245, int(230 * a)))
    im.paste(ph, (int(x), int(y)), m)
def box(im, x, y, w, h, a, col=MON):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 20, fill=(10, 14, 26, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=50, col=WHITE, bcol=MON):
    if a <= 0.01: return
    f = Fo(size); w = f.getlength(s) + 64; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 32, y), s, f, col, a, anchor='lm', sw=0)
CXT = 1150
def big(im, s, a, y=170, size=96, col=WHITE, x=CXT):
    alpha_text(im, (x, y), s, Fo(size), col, a, sw=4)
def finish(im, caption=None, src=None):
    d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 22, 96), caption, font=Fb(22), fill=(235, 238, 245), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((PX0 + 10, H - 46), src, font=Fb(24), fill=(215, 220, 230), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(19), fill=(225, 228, 235), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base_frame(gt, prog=True, met=True):
    im, cam, km = world(gt)
    if prog: progress(im, km)
    if met: meter(im, km)
    return im, km
def dim(im, a=150, x0=PX0 - 20):
    ImageDraw.Draw(im, 'RGBA').rectangle((x0, 0, W, H), fill=(0, 0, 0, int(a)))
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ：大阪に着いた札
        im, cam, km = world(START['d18'] + LEN['d18'] - 0.5); meter(im, 556.4); big(im, '東京 → 大阪 ＝ ？日目', 1.0, 560, 96, RED); return finish(im)
    im, km = base_frame(gt, prog=False, met=False)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 300), fill=(0, 0, 0, 120))
    big(im, '日本中の電車が 止まった日', 1.0, 90, 70, PALE, x=W / 2)
    big(im, '東京から大阪まで 歩いて何日？', 1.0, 215, 110, MON, x=W / 2)
    t1 = at('hook', '東京から', pre)
    if t > t1:
        a = appear(t, t1); panel(im, 'tokyo.jpg', t / Tt, 1420, 560, 420, 280, a); panel(im, 'osaka.jpg', t / Tt, 90, 640, 420, 280, appear(t, t1 + 0.5))
        alpha_text(im, (1630, 885), '東京駅', Fo(40), WHITE, a, sw=3); alpha_text(im, (300, 965), '大阪駅', Fo(40), WHITE, appear(t, t1 + 0.5), sw=3)
    return finish(im, src='写真：東京駅 Alexandr3126（CC BY-SA 4.0）／大阪駅 Mr.ちゅらさん（CC0）Wikimedia Commons' if t > t1 else None)
def s_rule(t, Tt, gt, pre):
    im, km = base_frame(gt, prog=False, met=False)
    dim(im, 90, 0); big(im, 'ルール', appear(t, 0.05), 110, 80, GREY, x=W / 2)
    rows = [('歩く速さ', '時速 4km', '歩く速さ'), ('1日に歩く', '8時間（9時〜17時）', '1日に'), ('夜は', '宿で休む', '夜は'), ('道のり', '線路ぞいに 約556km', '道のり')]
    for i, (a_, b_, cue) in enumerate(rows):
        tc = at('rule', cue, pre)
        if t > tc:
            a = appear(t, tc); y = 260 + i * 175; box(im, 360, y - 70, 1200, 140, a, [ACC, MON, PALE, RED][i])
            alpha_text(im, (410, y), a_, Fb(46), GREY, a, anchor='lm', sw=0); alpha_text(im, (1520, y), b_, Fo(66), WHITE, a, anchor='rm', sw=0)
    return finish(im, src='道のり：JR東海道本線 東京〜大阪の営業キロ 556.4km（目安）。歩く速さ 時速4kmは、ふつうに歩く速さの目安')
def s_shin(t, Tt, gt, pre):
    im, km = base_frame(gt, prog=False, met=False); dim(im, 120, 0)
    panel(im, 'shin.jpg', t / Tt, 330, 150, 1260, 600, appear(t, 0.1))
    t1 = at('shin', '最速', pre)
    big(im, '新幹線のぞみ  東京 → 新大阪', appear(t, at('shin', '新幹線', pre)), 840, 64, WHITE, x=W / 2)
    if t > t1: big(im, '最速 2時間21分', appear(t, t1), 960, 100, ACC, x=W / 2)
    return finish(im, caption=cap('shin.jpg'), src=None)
def s_quiz(t, Tt, gt, pre):
    im, km = base_frame(gt, prog=False, met=False)
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.05); d.rounded_rectangle((470, 90, 1450, 990), 30, fill=(8, 12, 26, int(225 * a)), outline=RED + (int(255 * a),), width=5)
    alpha_text(im, (960, 180), '問題', Fo(86), RED, a, sw=3)
    alpha_text(im, (960, 300), '何日目に 大阪に着く？', Fo(64), WHITE, appear(t, at('quiz', '歩くと', pre)), sw=2)
    opts = [('A', '約1週間'), ('B', '約2週間半'), ('C', '約1か月')]
    cues = [at('quiz', '1週間', pre), at('quiz', '2週間半', pre), at('quiz', 'それとも', pre)]
    for i, ((L, txt), tc) in enumerate(zip(opts, cues)):
        if t > tc:
            aa = appear(t, tc); y = 400 + i * 150; box(im, 600, y, 720, 120, aa, LAND)
            alpha_text(im, (660, y + 60), L, BE(80), MON, aa, sw=0); alpha_text(im, (740, y + 60), txt, Fo(56), WHITE, aa, anchor='lm', sw=0)
    tc = pre + D['quiz']
    if t > tc - 0.3:
        k = min(1, (t - tc + 0.3) / 2.4); d.arc((900, 870, 1020, 990), -90, -90 + 360 * k, fill=RED + (255,), width=10)
        alpha_text(im, (960, 930), str(max(1, 3 - int((t - tc + 0.3) / 0.8))), BE(60), WHITE, 1.0)
    return finish(im)
# 日ごとの場面：(写真, 写真のきっかけ, [(きっかけ, 文字, 色)], 出典)
DAYS = {
 'd1': ('tokyo.jpg', '朝9時', [('朝9時', '朝9時 東京駅を出発', WHITE), ('32キロ', '8時間で 32km', MON), ('横浜', '夕方 横浜を通りすぎた', WHITE)], None, [('横浜', 'yoko.jpg')]),
 'd2': ('yoko.jpg', '2日目', [('64キロ', '64km', MON), ('歩数', 'ここまで 約9万歩', ACC)], '歩数は歩はば70cmとした目安', []),
 'd3': ('odawara.jpg', '小田原', [('96キロ', '96km', MON), ('小田原', '小田原に着いた', WHITE), ('14万歩', '約14万歩', ACC)], None, []),
 'd4': ('fuji.jpg', '静岡県', [('熱海', '熱海を通って 静岡県へ', WHITE), ('東西に', '静岡県は 東西に長い', MON), ('6日', '出るまで 約6日', RED)], '静岡県に入る 熱海（104.6km）から、出る豊橋の手前まで、約6日（この計算の場合）', []),
 'd5': ('fuji.jpg', '富士山', [('160キロ', '160km', MON), ('富士山', '富士山の 南のふもとを 歩く', WHITE)], None, []),
 'd6': ('shizuoka.jpg', '静岡駅', [('静岡駅', '静岡駅に到着（180km）', WHITE), ('富士山', '後ろには 富士山', MON)], None, []),
 'd9': ('hamana.jpg', '浜松', [('浜松', '浜松を通りすぎ（257km）', WHITE), ('半分', 'ようやく 半分（278km）', RED)], None, []),
 'd10': (None, None, [('愛知県', '愛知県に入った', WHITE), ('豊橋', '豊橋を通りすぎ（294km）', WHITE), ('320キロ', '320km', MON)], None, []),
 'd12': ('nagoya.jpg', '名古屋', [('名古屋', '名古屋に到着（366km）', WHITE), ('新幹線なら', '新幹線なら 東京から約1時間半', ACC)], '新幹線の時間は のぞみ の目安', []),
 'd14': ('biwa.jpg', '琵琶湖', [('米原', '滋賀県の米原へ（446km）', WHITE), ('琵琶湖', '日本一大きい湖 琵琶湖', ACC)], None, []),
 'd16': (None, None, [('512キロ', '512km', MON), ('京都駅まで', '京都駅まで あと2kmたらず', RED), ('でも', 'でも 今日の8時間は おしまい', WHITE)], None, []),
 'd17': ('kyoto.jpg', '京都', [('京都', '京都に到着（514km）', WHITE), ('江戸時代', '江戸時代の旅人 → 日本橋から京都まで 約2週間', MON), ('32キロ', '1日 約32〜40km・8〜10時間', RED)], '出典：国土交通省 横浜国道事務所「東海道Q&A」（日本橋〜京都 約492km、徒歩で13〜15日前後、1日 約32〜40km）', []),
}
def s_day(k):
    ph, pc, facts, src, extra = DAYS[k]
    def f(t, Tt, gt, pre):
        im, km = base_frame(gt)
        day, clk = day_clock(km_at(gt))
        big(im, f'{day}日目', appear(t, 0.05), 160, 110, MON, x=760)
        capt = None; pname = ph
        for cue, nm in extra:
            if t > at(k, cue, pre): pname = nm
        if pname:
            tp = at(k, pc, pre) if pc else 0.2; a = appear(t, min(tp, 0.6))
            panel(im, pname, t / Tt, 1360, 130, 500, 340, a); capt = cap(pname) if a > 0.05 else None
        for i, (cue, txt, col) in enumerate(facts):
            tc = at(k, cue, pre)
            if t > tc: fact(im, txt, appear(t, tc), 430, 700 + i * 120 - (len(facts) - 2) * 60, 50, col, col if col != WHITE else GREY)
        return finish(im, caption=capt, src=src)
    return f
def s_rh(t, Tt, gt, pre):
    im, km = base_frame(gt)
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.05); d.rounded_rectangle((540, 100, 1780, 150), 20, outline=RED + (int(255 * a * (0.6 + 0.4 * math.sin(t * 6))),), width=6)
    big(im, 'でも まだ 全体の', appear(t, 0.1), 300, 80, WHITE)
    big(im, '3分の1', appear(t, at('rh', '3分の1', pre)), 450, 170, RED)
    big(im, '大阪は まだまだ先', appear(t, at('rh', '大阪は', pre)), 640, 76, MON)
    return finish(im)
def s_edo(t, Tt, gt, pre):
    im, km = base_frame(gt); dim(im, 120)
    panel(im, 'edo.png', t / Tt, 420, 140, 1440, 686, appear(t, 0.1))
    t1 = at('edo', '53', pre)
    if t > t1: fact(im, '日本橋 → 京都に 53の宿場', appear(t, t1), 460, 920, 56, WHITE, MON)
    return finish(im, caption='絵：歌川広重「日本橋」（1830年代・パブリックドメイン）Wikimedia Commons')
def s_d18(t, Tt, gt, pre):
    im, km = base_frame(gt)
    day, clk = day_clock(km_at(gt))
    t1 = at('d18', 'ついに', pre); t2 = at('d18', '合計', pre); t3 = at('d18', '答えは', pre)
    big(im, f'{day}日目', appear(t, 0.05), 160, 110, MON, x=760)
    if t > t1:
        panel(im, 'osaka.jpg', (t - t1) / 6, 1360, 130, 500, 340, appear(t, t1)); big(im, '大阪駅に 到着！', appear(t, t1), 330, 110, RED, x=900)
    if t2 < t < t3: fact(im, '合計 556km ・ 歩いた時間 139時間', appear(t, t2), 430, 760, 54, WHITE, MON)
    if t > t3:
        a = appear(t, t3); box(im, 560, 690, 900, 230, a, RED)
        alpha_text(im, (1010, 750), '答え', Fo(46), GREY, a, sw=0); alpha_text(im, (1010, 850), 'B：約2週間半（18日目）', Fo(70), MON, a, sw=0)
    return finish(im, caption=cap('osaka.jpg') if t > t1 else None, src='556.4km ÷ 32km/日 ＝ 17.4日 → 18日目の昼ごろに到着')
def onigiri(d, x, y, s, A):
    d.polygon([(x, y - s * 0.55), (x + s * 0.55, y + s * 0.4), (x - s * 0.55, y + s * 0.4)], fill=(250, 250, 248, A)); d.rectangle((x - s * 0.24, y - s * 0.02, x + s * 0.24, y + s * 0.4), fill=(20, 60, 40, A))
def s_steps(t, Tt, gt, pre):
    im, km = base_frame(gt); dim(im, 150)
    t1 = at('steps', '歩いた', pre); t2 = at('steps', '体重', pre); t3 = at('steps', 'おにぎり', pre)
    big(im, '歩いた歩数', appear(t, t1), 150, 60, GREY); big(im, '約79万歩', appear(t, t1 + 0.4), 270, 140, ACC)
    if t > t2: fact(im, '体重60kgの人で 約2万6千kcal（目安）', appear(t, t2), 450, 450, 52, WHITE, MON)
    if t > t3:
        d = ImageDraw.Draw(im, 'RGBA'); n = int(150 * fade((t - t3) / 2.0))
        for i in range(n): onigiri(d, 470 + (i % 25) * 54, 545 + (i // 25) * 54, 38, 255)
        big(im, 'おにぎり 約150個ぶん', appear(t, t3), 920, 70, WHITE)
    return finish(im, src='歩数：556.4km ÷ 歩はば0.7m。エネルギー：3.0メッツ×60kg×139時間×1.05（厚生労働省の計算式）。おにぎり1個 約170kcal')
CMP = [('新幹線', 2.35 / 24, '2時間21分', ACC, '新幹線'), ('自転車（1日8時間）', 5, '5日目', GRN, '自転車'), ('江戸時代の旅人（1日40km）', 14, '14日目', LAND, '江戸時代'), ('歩く（1日8時間）', 18, '18日目', RED, '私たち'),
       ('1日1万歩だけ', 80, '80日目', MON, None)]
def bars(im, t, pre, key, rows, maxd, a0=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); X0b = 900; X1b = 1800
    for i, (name, days, lab, col, cue, tc) in enumerate(rows):
        if t < tc: continue
        a = appear(t, tc) * a0; y = 230 + i * 150
        alpha_text(im, (X0b - 24, y), name, Fo(44), WHITE, a, anchor='rm', sw=2)
        L = (X1b - X0b) * days / maxd * ease((t - tc) / 0.9); d.rounded_rectangle((X0b, y - 30, X0b + max(14, L), y + 30), 14, fill=col + (int(255 * a),))
        alpha_text(im, (min(X0b + max(14, L) + 20, 1560), y), lab, Fo(48), col, a, anchor='lm', sw=3)
def s_cmp(t, Tt, gt, pre):
    im, km = base_frame(gt, met=False); dim(im, 170, 0)
    big(im, 'ほかの方法と くらべると', appear(t, 0.05), 110, 70, WHITE, x=W / 2)
    rows = [(n, dd, l, c, cue, at('cmp', cue, pre)) for n, dd, l, c, cue in CMP[:4]]
    bars(im, t, pre, 'cmp', rows, 20)
    return finish(im, src='自転車：時速15km×8時間＝1日120km。江戸時代の旅人：1日約40kmとした場合。新幹線：のぞみ最速（東京〜新大阪）')
def s_manpo(t, Tt, gt, pre):
    im, km = base_frame(gt, met=False); dim(im, 170, 0)
    big(im, '1日1万歩だけ 歩く人は？', appear(t, 0.05), 110, 70, MON, x=W / 2)
    tz = at('manpo', 'なんと', pre); u = ease((t - tz) / 1.2) if t > tz else 0.0
    maxd = 20 + 70 * u
    rows = [(n, dd, l, c, None, -1) for n, dd, l, c, cue in CMP[:4]] + [(CMP[4][0], 80, '80日目', MON, None, tz)]
    bars(im, t, pre, 'manpo', rows, maxd)
    t1 = at('manpo', '1日7キロ', pre)
    if t > t1: fact(im, '1万歩 × 70cm ＝ 1日 7km', appear(t, t1), 440, 1000, 46, WHITE, GREY)
    if t > at('manpo', '2か月半', pre): big(im, '2か月半以上！', appear(t, at('manpo', '2か月半', pre)), 975, 84, RED, x=1420)
    return finish(im)
def s_nonstop(t, Tt, gt, pre):
    im, km = base_frame(gt); dim(im, 160)
    big(im, '寝ないで 歩き続けたら？', appear(t, 0.05), 150, 80, WHITE)
    t1 = at('nonstop', '139時間', pre); t2 = at('nonstop', 'でも', pre); t3 = at('nonstop', '休む', pre)
    if t > t1:
        a = appear(t, t1); d = ImageDraw.Draw(im, 'RGBA'); u = ease((t - t1) / 2.0)
        d.ellipse((560, 300, 900, 640), outline=(255, 255, 255, int(120 * a)), width=4); d.arc((560, 300, 900, 640), -90, -90 + 360 * 5.8 * u % 360 if u < 1 else 270, fill=ACC + (int(255 * a),), width=20)
        alpha_text(im, (730, 470), f'{int(139 * u)}時間', Fo(56), WHITE, a, sw=0)
        alpha_text(im, (1250, 420), '139時間', Fo(110), ACC, a, sw=3); alpha_text(im, (1250, 560), '＝ 約5日と19時間', Fo(60), WHITE, appear(t, t1 + 0.6), sw=3)
    if t > t2: fact(im, 'でも 何日も寝ずに歩くことは できない', appear(t, t2), 450, 780, 54, WHITE, RED)
    if t > t3: fact(im, '休むことも 大切', appear(t, t3), 450, 920, 54, GRN, GRN)
    return finish(im, src='556.4km ÷ 時速4km ＝ 139.1時間（計算だけの値。まねしないでください）')
def s_learn(t, Tt, gt, pre):
    im, km = base_frame(gt, met=False); dim(im, 175, 0)
    a = appear(t, 0.05); box(im, 260, 170, 1400, 700, a, GRN)
    alpha_text(im, (960, 260), '本当に 電車が止まったときは', Fo(64), GRN, a, sw=0)
    t1 = at('learn', '大きな', pre); t2 = at('learn', 'むやみに', pre); t3 = at('learn', '会社', pre)
    if t > t1: alpha_text(im, (960, 400), '大きな地震などで 電車が止まったら', Fo(54), WHITE, appear(t, t1), sw=0)
    if t > t2: alpha_text(im, (960, 540), 'むやみに 歩いて帰らない', Fo(80), MON, appear(t, t2), sw=0)
    if t > t3: alpha_text(im, (960, 700), '会社や学校など 安全な場所に とどまる', Fo(54), WHITE, appear(t, t3), sw=0)
    return finish(im, src='出典：内閣府（防災）「帰宅困難者対策のガイドライン」（一斉帰宅の抑制）')
def s_verdict(t, Tt, gt, pre):
    im, km = base_frame(gt, met=False); dim(im, 165, 0)
    big(im, 'まとめ', appear(t, 0.05), 110, 64, GREY, x=W / 2)
    rows = [('東京 → 大阪', '約556km', MON, at('verdict', '東京から', pre)), ('1日8時間 歩くと', '18日目に到着', RED, at('verdict', '1日8時間', pre)),
            ('新幹線 2時間21分', '歩く時間の 約60分の1', ACC, at('verdict', '新幹線', pre))]
    for i, (a_, b_, col, tc) in enumerate(rows):
        if t > tc:
            a = appear(t, tc); y = 300 + i * 220; box(im, 300, y - 80, 1320, 170, a, col)
            alpha_text(im, (350, y), a_, Fo(54), col, a, anchor='lm', sw=0); alpha_text(im, (1580, y), b_, Fo(62), WHITE, a, anchor='rm', sw=0)
    return finish(im, src='139.1時間 ÷ 2.35時間 ＝ 約59')
def s_outro(t, Tt, gt, pre):
    im, km = base_frame(gt, met=False); dim(im, 140, 0)
    big(im, 'あなたなら', appear(t, 0.05), 300, 84, x=W / 2)
    big(im, '歩いて どこまで', appear(t, at('outro', '歩いて', pre)), 460, 110, MON, x=W / 2)
    big(im, '行ってみたい？', appear(t, at('outro', '行って', pre)), 620, 120, WHITE, x=W / 2)
    big(im, 'コメントで 教えてね！', appear(t, at('outro', 'コメント', pre)), 820, 70, x=W / 2)
    return finish(im)
def s_end(t, Tt, gt, pre):
    im = kb('shin.jpg', W, H, 0.5, bright=0.35, blue=0.25, z0=1.2, z1=1.2, blur=8).copy(); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
FN = {k: (globals()['s_' + k] if 's_' + k in globals() else s_day(k)) for k in ORDER + ['end']}
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        os.makedirs(f'{G}/still', exist_ok=True); only = sys.argv[3] if len(sys.argv) > 3 else None
        for k, off, Tt in P:
            if only and k != only: continue
            for j, u in enumerate((0.15, 0.45, 0.7, 0.95)):
                FN[k](Tt * u, Tt, off + Tt * u, PRE).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', TOTAL); sys.exit()
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    json.dump({'scenes': [(k, off, Tt, PRE) for k, off, Tt in P], 'total': TOTAL}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(TOTAL * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
    for i in rng_:
        gt = i / 30
        while idx + 1 < len(P) and gt >= P[idx + 1][1]: idx += 1
        k, off, Tt = P[idx]
        p.stdin.write(FN[k](gt - off, Tt, gt, PRE).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', TOTAL)
