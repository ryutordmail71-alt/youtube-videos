"""縦型ショート：コースターと戦闘機、体にかかる力は何倍ちがう？→4.8G vs 9G→速さ8倍なのに力は2倍弱→くしゃみの数字は本編で"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/rcf/ph'
from prnd import Fo, Fb, BE, PALE, GOLD, GREY, ICE, ease, fade, kb, vignette, alpha_text
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/rcf'; D = json.load(open(f'{G}/dur.json'))
CST, JET = M.CST, M.JET; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.5; S1B = S1 + D['v1'] + 0.3; S2 = S1B + D['v1b'] + 0.5; S3 = S2 + D['v2'] + 0.6; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.6
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: cap = cap.replace('Airtime Thrills Raw Footage', 'Airtime Thrills').replace('divemasterking2000', 'divemasterking2000'); d.text((W - 20, 30), cap, font=Fb(17), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'ギネス世界記録・FAA・Wikipedia（G・速さは目安）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.9, tk=None, bk=None):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.03, **(tk or dict(z0=1.0, z1=1.1))), (0, 0))
    im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.03, **(bk or dict(z0=1.1, z1=1.0))), (0, H // 2 + 6)); return im
def band(im, y0, y1, a=0.55):
    ImageDraw.Draw(im, 'RGBA').rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def tagbox(im, txt, col, y, a, size=62):
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); f = Fo(int(size * (1 + 0.3 * (1 - a)))); w = f.getbbox(txt)[2] + 60
    d.rounded_rectangle((540 - w / 2, y - 55, 540 + w / 2, y + 55), 24, fill=(0, 0, 0, int(190 * a)), outline=col + (int(255 * a),), width=5); alpha_text(im, (540, y), txt, f, col, a, sw=3)
def frame(t):
    if t < S1:
        im = vsplit(t / 8, 'drop.jpg', 'jet_sky.jpg', 0.95, tk=dict(z0=1.0, z1=1.12, cy0=0.4, cy1=0.5), bk=dict(z0=1.3, z1=1.1)); band(im, 760, 1160, 0.6)
        alpha_text(im, (540, 150), 'ジェットコースター', Fo(96), CST, 1.0, sw=5); alpha_text(im, (540, 1770), '戦闘機', Fo(130), JET, 1.0, sw=5)
        alpha_text(im, (540, 850), '体にかかる力は', Fo(86), WHITE, 1.0, sw=5); alpha_text(im, (540, 1040), '何倍ちがう？', Fo(150), ACC, 1.0, sw=6)
        tagbox(im, '世界一 時速250km', CST, 560, ap(t, 0.9, 0.3)); tagbox(im, '時速2,000km以上', JET, 1330, ap(t, 2.0, 0.3))
        return fin(im, M.cap('drop.jpg', 'jet_sky.jpg'))
    if t < S2:
        tj = at('v1', '戦闘機', S1); jet = t > tj
        bgn = 'f15j.jpg' if t > S1B + 2.6 else ('jet_sky.jpg' if jet else 'rossa.jpg')
        im = ph(bgn, (t - S1) / 6, 0.4, blur=3, z0=1.2, z1=1.3)
        g = 1 + 3.8 * ease((t - S1 - 0.3) / 1.8) if not jet else 4.8 + 4.2 * ease((t - tj) / 1.2)
        alpha_text(im, (540, 250), '世界一のコースター' if not jet else '戦闘機', Fo(90), JET if jet else CST, 1.0, sw=5)
        alpha_text(im, (540, 380), 'いちばん大きい時', Fo(56), WHITE, 1.0, sw=4)
        M.gauge(im, 540, 900, 380, g, 1.0, JET if jet else CST)
        if t < S1B:
            alpha_text(im, (540, 1420), 'コースター 4.8G', Fo(70), CST, ap(t, tj - 0.4), sw=4)
            if jet: alpha_text(im, (540, 1540), '戦闘機 9G', Fo(90), JET, ap(t, tj + 0.6), sw=5)
        if t > S1B:
            a = ap(t, S1B); d = ImageDraw.Draw(im, 'RGBA'); band(im, 1140, 1700, 0.7 * a)
            kg = int(60 + 480 * ease((t - S1B - 0.5) / 3.5)); alpha_text(im, (540, 1400), f'体重60kg → {kg}kg', Fo(84), WHITE, a, sw=5)
            for i in range(9):
                if t > S1B + 1.0 + i * 0.5: M.human(d, 140 + i * 100, 1660, 170, 1.0, JET)
            if t > S1B + 4.6: tagbox(im, 'コースター 4.8G なら 288kg', CST, 1220, ap(t, S1B + 4.6), 52)
        return fin(im, M.cap(bgn))
    if t < S3:
        im = ph('jet_up.jpg', (t - S2) / 6, 0.35, blur=4, z0=1.2, z1=1.35); d = ImageDraw.Draw(im, 'RGBA')
        tb = at('v2', '力は', S2)
        for i, (lab, cv, jv, ts, res, rc) in enumerate((('速さ', 250, 2000, S2 + 0.2, '8倍以上', GOLD), ('力', 4.8, 9, tb, 'たった2倍弱', ACC))):
            u = ease((t - ts) / 0.8)
            if u <= 0: continue
            y = 520 + i * 520; alpha_text(im, (540, y - 150), lab, Fo(100), WHITE, fade(u * 3), sw=5)
            d.rounded_rectangle((100, y - 50, 100 + 880 * cv / jv * u, y + 10), 14, fill=CST + (245,)); d.rounded_rectangle((100, y + 40, 100 + 880 * u, y + 100), 14, fill=JET + (245,))
            alpha_text(im, (540, y + 220), res, Fo(120), rc, fade(u * 2 - 0.5), sw=6)
        alpha_text(im, (300, 1560), '■ コースター', Fo(44), CST, 1.0, sw=3); alpha_text(im, (780, 1560), '■ 戦闘機', Fo(44), JET, 1.0, sw=3)
        return fin(im, M.cap('jet_up.jpg'))
    if t < END0:
        im = ph('rossa3.jpg', (t - S3) / 5, 0.35, blur=3, z0=1.2, z1=1.35)
        alpha_text(im, (540, 600), 'でも 本当にすごいのは', Fo(84), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 830), 'くしゃみの数字', Fo(130), ACC, ap(t, at('v3', 'くしゃみ', S3)), sw=6)
        alpha_text(im, (540, 1080), 'くしゃみ ＝ ？G', Fo(130), GOLD, ap(t, at('v3', 'くしゃみ', S3) + 0.4), sw=4)
        return fin(im, M.cap('rossa3.jpg'))
    im = ph('rossa3.jpg', 1.0, 0.3, blur=8, z0=1.35, z1=1.35)
    alpha_text(im, (540, 480), 'くしゃみは何G？', Fo(100), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/rcf_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('rossa3.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.8, S1 + 4.5, S2 + 1, S2 + 4.0, S3 + 0.5, S3 + 2.5, END0 + 0.5, TH + 0.2, dur - 0.1, dur / 2]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
