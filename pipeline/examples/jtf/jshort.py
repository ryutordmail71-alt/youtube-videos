"""縦型ショート：問い「体の血管を全部つなぐと、地球を何周する？」→ よく言われる答え 2周半 → でも100年前の計算 → 本当にすごいのは細菌38兆 → 本編へ"""
import json, sys, math
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, ease, fade, kb, vignette, alpha_text
import pcont as C
import jscn as M
W, H = 1080, 1920; G = '/home/claude/jtf'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.5; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 0.5; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数字は資料による目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def earthring(im, t, cx, cy, r, laps):
    """地球のまわりを赤い線がまわる（laps 周まで伸びる）"""
    d = ImageDraw.Draw(im, 'RGBA'); pts = []
    n = int(400 * laps / 2.5) + 2
    for i in range(n):
        th = 2 * math.pi * laps * i / (n - 1); pts.append((cx + r * 1.25 * math.cos(th + t), cy + r * 0.28 * math.sin(th + t) + (i / max(1, n - 1) - 0.5) * r * 1.1 * laps / 2.5))
    if len(pts) > 1: d.line(pts, fill=(235, 40, 40, 235), width=14, joint='curve')
def frame(t):
    if t < S2:
        im = ph('earth1.jpg', t / 10, 0.85, z0=1.0, z1=1.08, cx0=0.55, cx1=0.55); band(im, 140, 700)
        if t < S1:
            alpha_text(im, (540, 250), '体の血管を', Fo(110), WHITE, 1.0, sw=5)
            alpha_text(im, (540, 420), '全部つなぐと', Fo(110), WHITE, 1.0, sw=5)
            alpha_text(im, (540, 600), '地球を何周する？', Fo(116), ACC, 1.0, sw=6)
            earthring(im, t * 0.6, 540, 1150, 380, min(2.5, 0.4 + t * 0.6))
        else:
            alpha_text(im, (540, 260), 'よく言われる答え', Fo(84), WHITE, ap(t, S1), sw=4)
            alpha_text(im, (540, 440), '約10万km', Fo(150), WHITE, ap(t, at('v1', '十万', S1)), sw=6)
            alpha_text(im, (540, 620), '地球 2周半', Fo(130), ACC, ap(t, at('v1', '地球', S1)), sw=6)
            earthring(im, t * 0.6, 540, 1150, 380, 2.5)
        return fin(im, M.credit('earth1.jpg'))
    if t < S3:
        im = R.darkbg(W, H, (30, 18, 22)).copy(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 240), 'でも この数字は', Fo(90), WHITE, ap(t, S2), sw=4)
        alpha_text(im, (540, 420), '100年前の計算', Fo(120), ACC, ap(t, at('v2', '百年前', S2)), sw=6)
        a = ap(t, at('v2', '体重', S2))
        if a > 0:
            M.box(im, 90, 560, 900, 420, a, col=CY)
            alpha_text(im, (540, 650), 'もとにした人', Fo(54), GREY, a, sw=0)
            alpha_text(im, (540, 770), '体重 約143kg', Fo(96), WHITE, a, sw=0)
            alpha_text(im, (540, 900), '筋肉だけで 50kg', Fo(72), WHITE, ap(t, at('v2', '体重', S2) + 0.6), sw=0)
        a2 = ap(t, at('v2', '今の', S2))
        if a2 > 0:
            u = ease((t - at('v2', '今の', S2) - 0.3) / 1.6); M.kmline(im, 110, 1200, 860, 1.0 - 0.8 * u, a2, ACC)
            alpha_text(im, (540, 1110), '今の考え方で直すと', Fo(60), WHITE, a2, sw=3)
            alpha_text(im, (540, 1330), 'ずっと短いはず', Fo(100), ACC, ap(t, at('v2', 'ずっと', S2)), sw=5)
        return fin(im, '出典：Poole ほか 2020')
    if t < END0:
        im = ph('ecoli1.jpg', (t - S3) / 5, 0.8, z0=1.05, z1=1.2); band(im, 160, 760)
        alpha_text(im, (540, 270), '本当にすごいのは', Fo(96), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 450), '体の中の細菌', Fo(110), WHITE, ap(t, at('v3', '体の中', S3)), sw=5)
        alpha_text(im, (540, 650), '38兆個', Fo(200), ACC, ap(t, at('v3', 'その数', S3)), sw=8)
        return fin(im, M.credit('ecoli1.jpg') + '　大腸菌（電子顕微鏡）')
    im = ph('rbc1.jpg', (t - END0) / 6, 0.3, blur=8, z0=1.1, z1=1.35)
    alpha_text(im, (540, 420), '人体の不思議', Fo(130), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 590), '20選', Fo(130), ACC, ap(t, END0 + 0.15), sw=5)
    if t < TH:
        for i, nm in enumerate(['xray1.jpg', 'smell1.jpg', 'heart2.jpg', 'brain1.jpg', 'dna1.jpg', 'tennis1.jpg']):
            a = ap(t, END0 + 0.3 + i * 0.5, 0.3)
            if a > 0: x = 60 + (i % 3) * 330; y = 720 + (i // 3) * 200; im.paste(M.thumb(nm, 300, 169), (x, y), Image.new('L', (300, 169), int(255 * a)))
        alpha_text(im, (540, 1300), '全部は 本編で', Fo(100), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/jtf_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.credit('rbc1.jpg'))
GREY = M.GREY
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 3, S2 + 1, S2 + 6, S3 + 0.8, S3 + 3, END0 + 1, TC + 2, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
