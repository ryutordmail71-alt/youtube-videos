"""縦型ショート：問い「人間が息を止めて潜れる深さは何m？」→ ダイビング40m → 答え214m（スカイツリーの約1/3）→ でも海の底は10,900m（たった2%）→ 本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/dsh/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import dscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/dsh'; D = json.load(open(f'{G}/dur.json'))
WHITE, RED, ACC, HUM, SKY = (255, 255, 255), (255, 70, 60), M.ACC, M.HUM, M.SKY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S2 = S1 + D['v1'] + 0.8; S3 = S2 + D['v2'] + 1.1; END0 = S3 + D['v3'] + 0.9
TC = END0 + 0.1; TH = END0 + 0.9; dur = TC + D['vcta'] + 3.4
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
YC = 1000
def sc_of(cam): return 0.45 * H / max(32.0, cam * 0.92)
def yd(d, cam): return YC + (d - cam) * sc_of(cam)
KF = [(0, 0.0), (S1, 3.0), (S1 + 2.2, 40.0), (S2, 46.0), (S2 + 1.6, 214.0), (S3, 225.0), (S3 + 4.2, 10900.0), (dur, 10900.0)]
def cam_at(t):
    for (a, da), (b, db) in zip(KF, KF[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return math.exp(math.log(da + 6) + (math.log(db + 6) - math.log(da + 6)) * u) - 6
    return KF[-1][1]
rng = np.random.default_rng(9); NP = 6000
PD = np.exp(rng.uniform(math.log(2), math.log(11500), NP)) - 2; PX = rng.uniform(20, W - 20, NP); PS = rng.uniform(1.0, 3.6, NP); PPH = rng.uniform(0, 6.28, NP)
def section(t):
    cam = cam_at(t); sc = sc_of(cam); ys = np.arange(H); dep = cam + (ys - YC) / sc
    cols = np.array([M.col_at(x) if x >= 0 else (200, 228, 248) for x in dep], np.float32)
    im = Image.fromarray(np.ascontiguousarray(np.broadcast_to(cols[:, None, :], (H, W, 3)).astype(np.uint8)))
    d = ImageDraw.Draw(im, 'RGBA'); ys0 = yd(0, cam)
    if -20 < ys0 < H: d.line([(x, ys0 + 6 * math.sin(x / 60 + t * 2)) for x in range(0, W + 20, 20)], fill=(240, 250, 255, 230), width=5)
    vel = (cam_at(t + 0.05) - cam_at(t - 0.05)) / 0.1; st = min(22.0, abs(vel) * sc * 0.03)
    y = YC + (PD - cam) * sc + 6 * np.sin(t * 0.7 + PPH); m = (y > 0) & (y < H)
    for xi, yi, s in zip(PX[m], y[m], PS[m]):
        if st > 2: d.line((xi, yi - st, xi, yi), fill=(200, 225, 245, 75), width=max(1, int(s * 0.6)))
        else: d.ellipse((xi - s, yi - s, xi + s, yi + s), fill=(200, 225, 245, 140))
    return im, cam
def meter(im, cam):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((30, 1230, 470, 1430), 24, fill=(0, 0, 0, 150))
    alpha_text(im, (60, 1270), '深さ', Fb(32), GREY, 1.0, anchor='lm', sw=2)
    txt = f'{int(round(cam)):,}'; f = BE(120); alpha_text(im, (60, 1360), txt, f, WHITE, 1.0, anchor='lm', sw=2)
    alpha_text(im, (66 + f.getlength(txt), 1378), 'm', BE(60), GREY, 1.0, anchor='lm', sw=2)
def mark(im, cam, dep, lab, col, a=1.0):
    y = yd(dep, cam)
    if y < 130 or y > H or a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, W, 30): d.line((x, y, x + 18, y), fill=col + (int(220 * a),), width=4)
    alpha_text(im, (W - 30, y - 34), lab, Fo(44), col, a, anchor='rm', sw=3)
def fin(im, cap=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(20), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '深さは公表された記録・目安。息止めの潜水のまねは危険です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def photo(im, name, u, x, y, w, h, a=1.0):
    ph = kb(name, w, h, u, bright=1.0, blue=0.03, z0=1.0, z1=1.1)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=int(255 * a))
    ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x - 6, y - 6, x + w + 6, y + h + 6), 26, fill=(235, 242, 250, int(235 * a))); im.paste(ph, (x, y), m)
def frame(t):
    im, cam = section(t)
    if t < S1:
        photo(im, 'fd3.jpg', t / 6, 240, 1000, 600, 640)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 170, W, 900), fill=(0, 20, 50, 90))
        alpha_text(im, (540, 280), '人間が 息を止めて', Fo(92), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 430), '潜れる深さは', Fo(110), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 640), '何m？', Fo(220), RED, 1.0, sw=8)
        return fin(im, M.CAP['fd3.jpg'])
    if t < S2:
        mark(im, cam, 40, '40m', ACC, ap(t, S1 + 0.3)); meter(im, cam)
        alpha_text(im, (540, 260), 'ふつうのダイビング', Fo(80), WHITE, ap(t, S1), sw=5)
        alpha_text(im, (540, 400), '目安は 40mまで', Fo(100), ACC, ap(t, at('v1', '四十', S1)), sw=5)
        return fin(im)
    if t < S3:
        mark(im, cam, 40, '40m ダイビング', ACC); mark(im, cam, 214, '214m', HUM, ap(t, S2)); meter(im, cam)
        alpha_text(im, (540, 220), '息を止めて潜った 世界記録', Fo(64), WHITE, ap(t, S2), sw=5)
        tr = at('v2', '二百', S2)
        if t > tr: alpha_text(im, (540, 400), '214m', Fo(240), HUM, ap(t, tr), sw=8)
        ts = at('v2', 'スカイツリー', S2)
        if t > ts:   # スカイツリーとくらべる棒
            a = ap(t, ts); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((60, 1480, 1020, 1760), 24, fill=(0, 0, 0, int(170 * a)))
            L = 760; d.rounded_rectangle((220, 1540, 220 + L, 1590), 12, fill=SKY + (int(235 * a),)); alpha_text(im, (200, 1565), 'スカイツリー', Fb(30), SKY, a, anchor='rm', sw=2)
            u = ease((t - ts) / 0.8); d.rounded_rectangle((220, 1650, 220 + max(10, L * 214 / 634 * u), 1700), 12, fill=HUM + (int(235 * a),)); alpha_text(im, (200, 1675), '人間の記録', Fb(30), HUM, a, anchor='rm', sw=2)
            alpha_text(im, (220 + L * 214 / 634 + 30, 1675), '約3分の1', Fo(48), WHITE, ap(t, ts + 0.8), anchor='lm', sw=3)
            alpha_text(im, (220 + L - 10, 1520), '634m', Fb(30), WHITE, a, anchor='rs', sw=2)
        return fin(im, '出典：ギネス世界記録（2007年）')
    if t < END0:
        mark(im, cam, 214, '214m 人間', HUM); mark(im, cam, 10900, '約10,900m', RED, ap(t, S3 + 1.0)); meter(im, cam)
        alpha_text(im, (540, 230), 'でも 海のいちばん深い所は', Fo(64), WHITE, ap(t, S3), sw=5)
        tb = at('v3', '一万', S3)
        if t > tb: alpha_text(im, (540, 400), '約10,900m', Fo(150), RED, ap(t, tb), sw=7)
        tp = at('v3', '人間の', S3)
        if t > tp:
            a = ap(t, tp); d = ImageDraw.Draw(im, 'RGBA'); x0, x1 = 120, 960; y = 1560
            d.rounded_rectangle((60, 1470, 1020, 1700), 24, fill=(0, 0, 0, int(170 * a)))
            d.rounded_rectangle((x0, y - 30, x1, y + 30), 12, fill=(30, 80, 150, int(255 * a))); d.rounded_rectangle((x0, y - 30, x0 + max(8, (x1 - x0) * 0.0196), y + 30), 6, fill=HUM + (int(255 * a),))
            alpha_text(im, (x0, y + 80), '↑ 人間の記録', Fb(34), HUM, a, anchor='lm', sw=2)
            alpha_text(im, (540, 1060), 'たった 2%', Fo(170), HUM, ap(t, at('v3', 'たった', S3)), sw=7)
        return fin(im, '出典：NOAA（チャレンジャー海淵）')
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 140))
    alpha_text(im, (540, 380), 'その途中に 何がいる？', Fo(84), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 560), '本編で', Fo(150), RED, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/dsh_thumb.jpg').resize((720, 405)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0
    if a > 0:
        d.rounded_rectangle((540 - 370, 980 - 10, 540 + 370, 980 + 405 + 10), 16, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (180, 980), Image.new('L', (720, 405), int(255 * a))); alpha_text(im, (540, 1520 + 10 * math.sin(t * 4)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 2.5, S2 + 1, S2 + 4.5, S3 + 0.8, S3 + 3.5, S3 + 6.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save('/tmp/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
