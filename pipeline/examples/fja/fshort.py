"""縦型ショート（9時枠：E1-A＝最初の1秒は問いの文字＋主役の絵）"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/fja/ph'
from prnd import Fo, Fb, PALE, GREY, ease, kb, alpha_text
import fscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/fja'; D = json.load(open(f'{G}/dur.json'))
RED, SILV, ACC = M.RED, M.SILV, M.ACC
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.15 + D['vhook'] + 0.3; S2 = S1 + D['v1'] + 0.25; S3 = S2 + D['v2'] + 0.25; END0 = S3 + D['v3'] + 0.3
TC = END0; TH = TC + D['vcta'] + 0.2; dur = TH + 2.2
CUES = [(0.15, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.4): return ease((t - t0) / d)
def ph(name, t, T, bright=0.6, **kw):
    kw.setdefault('blue', 0.15); return kb(name + '.jpg', W, H, t / max(T, 1), bright=bright, **kw).copy()
def fin(im):
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((W / 2, H - 80), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 46), '出典：内閣府「広域降灰対策」報告・ガイドライン（国の想定）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    return im
def cap(im, key):
    ImageDraw.Draw(im).text((W - 20, 30), M.CAP[key], font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
def big(im, mm, sub, y=1180, a=1.0):
    alpha_text(im, (W / 2, y), mm, Fo(230), RED, a, sw=7); alpha_text(im, (W / 2, y + 190), sub, Fo(84), PALE, a, sw=4)
def frame(t):
    if t < S1:
        im = ph('shinjuku', t, S1, 0.7, z0=1.0, z1=1.08, cx0=0.3, cx1=0.32); M.ashtint(im, 0.1 + 0.3 * ease(t / S1)); M.ashfall(im, t, 0.5 + 0.5 * ease(t / S1))
        alpha_text(im, (W / 2, 260), '富士山の灰', Fo(130), PALE, 1.0, sw=5)
        alpha_text(im, (W / 2, 450), '何mm積もると', Fo(120), SILV, 1.0, sw=5)
        alpha_text(im, (W / 2, 1450), '東京の電車は', Fo(110), PALE, 1.0, sw=5); alpha_text(im, (W / 2, 1620), '止まる？', Fo(170), RED, 1.0, sw=6)
        cap(im, 'shinjuku'); return fin(im)
    if t < S2:
        u = t - S1; im = ph('yama', u, S2 - S1, 0.6, z0=1.0, z1=1.15, cx0=0.62, cx1=0.6); M.ashtint(im, 0.35); M.ashfall(im, t, 1.0)
        alpha_text(im, (W / 2, 200), '答え', Fo(90), PALE, ap(t, S1), sw=4)
        s = 1 + 0.3 * (1 - ap(t, S1 + 0.5, 0.3)); alpha_text(im, (W / 2, 420), '0.5mm', Fo(int(250 * s)), RED, ap(t, S1 + 0.5, 0.3), sw=7)
        M.coin_compare(im, W / 2, 900, ap(t, at('v1', '1円玉', S1) - 0.1), 0.5, 140)
        alpha_text(im, (W / 2, 1150), '1円玉の 3分の1', Fo(90), PALE, ap(t, at('v1', '3分の1', S1)), sw=4)
        tl = at('v1', 'レール', S1)
        if t > tl: M.board(im, 75, 1340, {'train': ease((t - tl - 1.0) / 0.6)}, ap(t, tl), 1.45)
        cap(im, 'yama'); return fin(im)
    if t < S3:
        tw = at('v2', '停電すれば', S2); u = t - S2
        im = ph('ins' if t < tw else 'water', u if t < tw else t - tw, (tw - S2) if t < tw else (S3 - tw), 0.6, z0=1.0, z1=1.12); M.ashtint(im, 0.3); M.ashfall(im, t, 0.8)
        alpha_text(im, (W / 2, 200), '雨が降ると', Fo(100), ACC, 1.0, sw=4)
        big(im, '3mm', '停電', 430)
        if t > tw: alpha_text(im, (W / 2, 900), 'ポンプも止まって 断水', Fo(90), PALE, ap(t, tw), sw=4)
        M.board(im, 75, 1340, {'train': 1, 'power': ease((t - at('v2', '停電', S2)) / 0.6), 'water': ease((t - at('v2', '断水', S2)) / 0.6)}, 1.0, 1.45)
        cap(im, 'ins' if t < tw else 'water'); return fin(im)
    if t < END0:
        u = t - S3; im = ph('road', u, END0 - S3, 0.6, z0=1.0, z1=1.12, cx0=0.55, cx1=0.6); M.ashtint(im, 0.4); M.ashfall(im, t, 1.0)
        big(im, '3cm', '車も 走れない', 330)
        if t > at('v3', '電車も', S3): alpha_text(im, (W / 2, 900), '電車も 車も 動けない', Fo(90), RED, ap(t, at('v3', '電車も', S3)), sw=4)
        M.board(im, 75, 1340, {'train': 1, 'power': 1, 'water': 1, 'car': ease((t - S3 - 0.5) / 0.6)}, 1.0, 1.45)
        cap(im, 'road'); return fin(im)
    im = ph('dome', t - END0, dur - END0, 0.4, blur=2, z0=1.0, z1=1.2, cx0=0.4, cx1=0.6); M.ashfall(im, t, 0.6)
    alpha_text(im, (W / 2, 260), '本当にやっかいなのは', Fo(90), PALE, ap(t, END0), sw=4)
    alpha_text(im, (W / 2, 430), '別の数字', Fo(150), RED, ap(t, at('vcta', '別の', TC)), sw=6)
    if t < TH:
        alpha_text(im, (W / 2, 1550), '続きは 本編で ↓', Fo(90), SILV, ap(t, at('vcta', '続き', TC)), sw=4)
    else:
        th = Image.open(f'{G}/fja_thumb.jpg').resize((760, 428)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1180, W, 1800), fill=(0, 0, 0, int(170 * a)))
        d.rounded_rectangle((540 - 390, 1290 - 10, 540 + 390, 1290 + 428 + 10), 16, fill=SILV + (int(255 * a),))
        im.paste(th, (160, 1290)); alpha_text(im, (540, 1210), '↓ 続きは本編で', Fo(80), SILV, a)
    cap(im, 'dome'); return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.5, S1 - 0.2, S1 + 1, S1 + 4, S2 - 0.3, S2 + 1.5, S3 - 0.5, S3 + 2, END0 + 1, TH - 0.3, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
