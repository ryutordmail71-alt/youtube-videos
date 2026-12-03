"""縦型ショート：絶滅した巨大サイとアフリカゾウ、大きいのはどっち？→サイ（4.8m・17トン＝ゾウ約3頭分）→決勝の逆転は本編で"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/prh/ph'
from prnd import Fo, Fb, BE, PALE, GOLD, GREY, ICE, ease, fade, kb, vignette, alpha_text
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/prh'; D = json.load(open(f'{G}/dur.json'))
RHI, ELE, NAM = M.RHI, M.ELE, M.NAM; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S1B = S1 + D['v1'] + 0.5; S3 = S1B + D['v1b'] + 0.8; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 3.1
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap.replace('写真・絵：', ''), font=Fb(16), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'Larramendi（2016）・Wikipedia（大きさ・重さは推定）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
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
        im = vsplit(t / 8, 'para_model.jpg', 'ele0.jpg', 0.95, tk=dict(z0=1.0, z1=1.12, cx0=0.45, cx1=0.45), bk=dict(z0=1.2, z1=1.05)); band(im, 760, 1160, 0.6)
        alpha_text(im, (540, 150), '絶滅した巨大サイ', Fo(100), RHI, 1.0, sw=5); alpha_text(im, (540, 1770), 'アフリカゾウ', Fo(110), ELE, 1.0, sw=5)
        alpha_text(im, (540, 860), '大きいのは', Fo(110), WHITE, 1.0, sw=5); alpha_text(im, (540, 1050), 'どっち？', Fo(160), ACC, 1.0, sw=6)
        tagbox(im, '約3000万年前の サイの仲間', RHI, 560, ap(t, 1.0, 0.3), 54); tagbox(im, 'いま陸で いちばん大きい', ELE, 1330, ap(t, 2.2, 0.3), 54)
        return fin(im, M.cap('para_model', 'ele0'))
    if t < S1B:
        im = ph('gobi.jpg', (t - S1) / 8, 0.35, blur=4, z0=1.1, z1=1.2); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 200), '答えは サイ', Fo(120), RHI, ap(t, S1), sw=6); alpha_text(im, (540, 340), 'パラケラテリウム', Fo(84), WHITE, ap(t, at('v1', 'パラケラ', S1)), sw=5)
        YB = 1500; PX = 125; d.rectangle((0, YB, W, H), fill=(10, 12, 18, 220)); d.line((0, YB, W, YB), fill=(200, 205, 215, 220), width=4)
        ta = at('v1', '肩の高さ', S1); tb = at('v1', 'ゾウより', S1)
        M.put(im, 'para_art', 520, YB, 4.8 * PX, ap(t, S1 + 0.4, 0.6))
        if t > ta:
            a = ap(t, ta); y = YB - 4.8 * PX; d.line((0, y, W, y), fill=RHI + (int(230 * a),), width=6); alpha_text(im, (240, y - 50), '4.8m', Fo(100), RHI, a, sw=4)
        if t > tb:
            a = ap(t, tb, 0.5); M.put(im, 'ele0', 740, YB, 3.2 * PX, a); y = YB - 3.2 * PX; d.line((560, y, W, y), fill=ELE + (int(230 * a),), width=6)
            alpha_text(im, (900, y - 50), 'ゾウ 3.2m', Fo(64), ELE, a, sw=4)
            tagbox(im, 'ゾウより 1.6mも高い', ACC, 1680, ap(t, tb + 1.0), 70)
        return fin(im, M.cap('para_art', 'ele0'))
    if t < S3:
        im = ph('para_skel2.jpg', (t - S1B) / 6, 0.3, blur=4, z0=1.15, z1=1.3)
        alpha_text(im, (540, 300), '体重は', Fo(90), WHITE, 1.0, sw=5); alpha_text(im, (540, 470), '約17トン', Fo(170), RHI, ap(t, S1B + 0.3), sw=6)
        M.put(im, 'para_art', 540, 1050, 380, ap(t, S1B + 0.2))
        for i in range(3):
            b = ap(t, S1B + 1.8 + 0.4 * i); M.put(im, 'ele0', 220 + i * 320, 1500, 200, b)
        alpha_text(im, (540, 1650), 'ゾウ 約3頭分', Fo(110), ELE, ap(t, at('v1b', 'アフリカゾウ', S1B)), sw=6)
        return fin(im, M.cap('para_skel2', 'para_art', 'ele0'))
    if t < END0:
        im = ph('nam_art.jpg', (t - S3) / 5, 0.15 + 0.3 * ap(t, at('v3', 'ゾウの仲間', S3), 1.0), blur=2, z0=1.2, z1=1.35)
        alpha_text(im, (540, 520), 'でも 本当にすごいのは', Fo(84), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 700), '決勝', Fo(170), GOLD, ap(t, at('v3', '決勝', S3)), sw=6)
        alpha_text(im, (540, 1050), 'ゾウの仲間が', Fo(100), NAM, ap(t, at('v3', 'ゾウの仲間', S3)), sw=5); alpha_text(im, (540, 1210), 'まさかの逆転？', Fo(120), ACC, ap(t, at('v3', 'まさか', S3)), sw=6)
        return fin(im, M.cap('nam_art'))
    im = ph('nam_art.jpg', 1.0, 0.3, blur=8, z0=1.35, z1=1.35)
    alpha_text(im, (540, 480), '史上最大は どっち？', Fo(96), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/prh_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('nam_art'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.8, S1 + 5.0, S1 + 7.5, S1B + 1.0, S1B + 3.5, S3 + 1, S3 + 4.0, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
