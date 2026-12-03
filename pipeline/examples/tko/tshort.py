"""縦型ショート：問い「東京から大阪まで、歩いて何日？」→ 556km・1日8時間・時速4km → 名古屋12日目 → 答え18日目・約79万歩 → 1日1万歩なら？ → 本編で"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/tko/ph'
from prnd import Fo, Fb, BE, GREY, ease, fade, vignette, alpha_text
import tmap as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/tko'; D = json.load(open(f'{G}/dur.json'))
WHITE, RED, MON, ACC = (255, 255, 255), (255, 70, 60), (255, 196, 120), (120, 230, 255)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.4; S2 = S1 + D['v1'] + 0.9; S2b = S2 + D['v2'] + 0.9; S3 = S2b + D['v2b'] + 0.8; END0 = S3 + D['v3'] + 0.9
TC = END0 + 0.1; TH = END0 + 0.9; dur = TC + D['vcta'] + 4.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S2b, 'v2b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
TN = at('v2', '名古屋', S2); TA = at('v2', '答えは', S2)
KF = [(0, 0), (S1 + 0.8, 14), (S2 - 0.1, 366), (TN + 1.9, 368), (TA + 0.4, 556.4), (dur, 556.4)]
def km_at(t):
    for (a, ka), (b, kb_) in zip(KF, KF[1:]):
        if a <= t <= b: u = (t - a) / (b - a) if b > a else 1; return ka + (kb_ - ka) * u
    return 556.4
def cam(t):
    lon, lat = M.pos(km_at(t)); z = 0.72
    u = ease((t - TA - 0.6) / 7.8) if t > TA + 0.6 else 0.0
    if u > 0: lon = lon + (137.2 - lon) * u; lat = lat + (35.0 - lat) * u; z = 0.72 - 0.1 * u
    return M.Cam(lon, lat - (960 - 1150) / z / M.K * -1 * -1, z) if False else M.Cam(lon, lat + (1150 - 960) / z / M.K, z)
def world(t):
    c = cam(t); km = km_at(t); im = M.render(c, W, H); d = ImageDraw.Draw(im, 'RGBA')
    pts = [c.scr(lo, la, W, H) for _, lo, la, _ in M.ST]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 22))
        for j in range(0, n, 2):
            u0, u1 = j / n, min(1, (j + 1) / n); d.line((x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1), fill=(255, 255, 255, 170), width=6)
    if km > 0: d.line([c.scr(lo, la, W, H) for k_, lo, la, _ in M.ST if k_ < km] + [c.scr(*M.pos(km), W, H)], fill=(255, 90, 70, 255), width=12, joint='curve')
    for k_, lo, la, nm in M.ST:
        if not nm: continue
        x, y = c.scr(lo, la, W, H)
        if -40 < x < W + 40 and -40 < y < H + 40:
            r = 12; d.ellipse((x - r, y - r, x + r, y + r), fill=((255, 90, 70) if k_ <= km else (240, 240, 245)) + (255,), outline=(20, 20, 30, 255), width=3)
            alpha_text(im, (x, y + 44), nm, Fo(44), WHITE, 1.0, sw=3)
    x, y = c.scr(*M.pos(km), W, H); M.walker(ImageDraw.Draw(im, 'RGBA'), x, y, 62, t, t < TA + 0.4)
    return im, km
def meter(im, km):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((40, 1330, 1040, 1560), 26, fill=(0, 0, 0, 170))
    h = km / 4; day = max(1, int(math.ceil(h / 8 - 1e-9))) if km > 0 else 1
    alpha_text(im, (110, 1400), '何日目', Fb(34), GREY, 1.0, anchor='lm', sw=2); alpha_text(im, (110, 1480), f'{day}日目', Fo(90), MON, 1.0, anchor='lm', sw=3)
    alpha_text(im, (600, 1400), '歩いた距離', Fb(34), GREY, 1.0, anchor='lm', sw=2)
    v = f'{km:,.0f}'; f = BE(110); alpha_text(im, (600, 1485), v, f, WHITE, 1.0, anchor='lm', sw=2); alpha_text(im, (612 + f.getlength(v), 1500), 'km', Fo(44), GREY, 1.0, anchor='lm', sw=2)
def fin(im, cap=None):
    vignette(im, 0.3); d = ImageDraw.Draw(im, 'RGBA')
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(225, 228, 235), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '時速4km・1日8時間・道のり556.4km（東海道線の営業キロ）の目安', font=Fb(24), fill=(225, 228, 235), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def band(im, y0=130, y1=760, a=110):
    ImageDraw.Draw(im, 'RGBA').rectangle((0, y0, W, y1), fill=(0, 10, 30, a))
def frame(t):
    im, km = world(t)
    if t < S1:
        band(im); alpha_text(im, (540, 270), '東京から大阪まで', Fo(96), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 440), '歩いて', Fo(110), WHITE, 1.0, sw=5); alpha_text(im, (540, 630), '何日？', Fo(190), RED, 1.0, sw=8)
        meter(im, km); return fin(im)
    if t < S2:
        band(im, 130, 700); meter(im, km)
        alpha_text(im, (540, 260), '道のり 約556km', Fo(100), WHITE, ap(t, S1), sw=6)
        t1 = at('v1', '1日8時間', S1)
        if t > t1: alpha_text(im, (540, 430), '1日8時間', Fo(100), MON, ap(t, t1), sw=6); alpha_text(im, (540, 580), '時速4kmで歩くと…', Fo(76), WHITE, ap(t, at('v1', '時速', S1)), sw=5)
        return fin(im)
    if t < S3:
        band(im, 130, 760); meter(im, km)
        if t < TA:
            alpha_text(im, (540, 300), '名古屋で 12日目', Fo(96), WHITE, ap(t, TN) * (1 - fade((t - TN - 1.6) / 0.4)), sw=6)
            if t > TN + 1.8: alpha_text(im, (540, 300), 'そして…', Fo(96), WHITE, ap(t, TN + 1.8), sw=6)
        else:
            alpha_text(im, (540, 250), '答えは', Fo(84), WHITE, ap(t, TA), sw=5)
            alpha_text(im, (540, 450), '18日目！', Fo(200), RED, ap(t, TA + 0.3), sw=8)
            tb = at('v2', 'およそ', S2)
            if t > tb and t < S2b: alpha_text(im, (540, 650), '約79万歩', Fo(96), ACC, ap(t, tb), sw=6)
            if t > S2b:
                alpha_text(im, (540, 650), '新幹線なら 2時間21分', Fo(80), ACC, ap(t, S2b), sw=6)
                a = ap(t, S2b + 0.2, 0.5); w, h = 760, 400; x0 = 160 + (1 - a) * 300
                ph = R.kb('shin.jpg', w, h, (t - S2b) / 4, bright=1.0, blue=0.03, z0=1.0, z1=1.15)
                m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=int(255 * a))
                ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x0 - 8, 860 - 8, x0 + w + 8, 860 + h + 8), 24, fill=(240, 240, 245, int(235 * a))); im.paste(ph, (int(x0), 860), m)
                ImageDraw.Draw(im).text((1060, 1290), '写真：Takeshi Aida（CC BY-SA 2.0）', font=Fb(22), fill=(235, 238, 245), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
        return fin(im)
    if t < END0:
        band(im, 130, 760); meter(im, km)
        alpha_text(im, (540, 260), 'でも 1日1万歩の', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 420), 'ペースだと…', Fo(100), MON, ap(t, at('v3', 'ペース', S3)), sw=6)
        alpha_text(im, (540, 620), '？？日目', Fo(150), RED, ap(t, at('v3', 'もっと', S3)), sw=7)
        return fin(im)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 150))
    alpha_text(im, (540, 380), '1日1万歩だと 何日？', Fo(86), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 560), '本編で', Fo(150), RED, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/tko_thumb.jpg').resize((720, 405)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0
    if a > 0:
        d.rounded_rectangle((540 - 370, 980 - 10, 540 + 370, 980 + 405 + 10), 16, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (180, 980), Image.new('L', (720, 405), int(255 * a))); alpha_text(im, (540, 1520 + 10 * math.sin(t * 4)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 3.5, S2 + 1, TN + 0.5, TA + 1.0, S3 - 0.3, S3 + 1.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save('/tmp/claude-0/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH], 'TA': TA}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
