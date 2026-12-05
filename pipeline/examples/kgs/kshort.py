"""縦型ショート：問い「日本でいちばん人の命をうばう野生の生き物は、クマ？」→ クマ238人・13人 → 答えはスズメバチ（年約17人）→ 3位は数ミリの… → 本編へ"""
import json, sys, math
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, ease, kb, vignette, alpha_text
import pcont as C
import kscn as M
W, H = 1080, 1920; G = '/home/claude/kgs'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY; GREY = M.GREY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.4; S2 = S1 + D['v1'] + 0.35; S3 = S2 + D['v2'] + 0.35; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数字は国の統計・資料による', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.04); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def bar2(im, t, t0, a):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); g = ease((t - t0) / 1.4); x0 = 90; sc = 38
    d.rounded_rectangle((50, 1180, W - 50, 1560), 24, fill=(8, 10, 16, int(210 * a)), outline=(200, 205, 215, int(255 * a)), width=4)
    for i, (nm, sub, v, col) in enumerate((('クマ', 'いちばん多い年（2025年度）', 13, (200, 205, 215)), ('ハチ', 'ふつうの年（5年の平均）', 17, ACC))):
        y = 1270 + i * 160; L = sc * v * g
        alpha_text(im, (x0, y), nm, Fo(56), WHITE, a, anchor='lm', sw=0); alpha_text(im, (x0, y + 52), sub, Fb(28), GREY, a, anchor='lm', sw=0)
        d.rounded_rectangle((x0 + 150, y - 28, x0 + 150 + L, y + 28), 10, fill=col + (int(255 * a),))
        alpha_text(im, (x0 + 170 + L, y), f'{int(round(v * g))}人', Fo(54), col, a, anchor='lm', sw=0)
def frame(t):
    if t < S1:
        im = ph('hb1.jpg', t / S1, 0.9, z0=1.0, z1=1.12, cx0=0.4, cx1=0.42); band(im, 150, 900, 0.5)
        alpha_text(im, (540, 250), '日本で いちばん', Fo(96), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 410), '人の命をうばう', Fo(106), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 570), '野生の生き物は', Fo(106), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 770), 'クマ？', Fo(170), ACC, 1.0, sw=7)
        if t > 2.0: alpha_text(im, (540, 1620), '予想してみて！', Fo(80), CY, ap(t, 2.0), sw=4)
        return fin(im, M.credit('hb1.jpg'))
    if t < S2:
        im = ph('hb2.jpg', (t - S1) / (S2 - S1), 0.85, z0=1.15, z1=1.35, cx0=0.45, cx1=0.5); band(im, 150, 860, 0.5)
        alpha_text(im, (540, 260), 'クマにおそわれた人', Fo(84), WHITE, ap(t, S1), sw=4)
        alpha_text(im, (540, 420), '2025年度 238人', Fo(116), ACC, ap(t, at('v1', '二百', S1) - 0.3), sw=6)
        alpha_text(im, (540, 560), '過去最多', Fo(72), CY, ap(t, at('v1', 'これまで', S1)), sw=4)
        alpha_text(im, (540, 740), '亡くなった人 13人', Fo(100), WHITE, ap(t, at('v1', '亡くなった', S1)), sw=5)
        return fin(im, M.credit('hb2.jpg'))
    if t < S3:
        im = ph('hfly.jpg', (t - S2) / (S3 - S2), 0.9, z0=1.0, z1=1.15, cx0=0.48, cx1=0.48); band(im, 150, 900, 0.5)
        alpha_text(im, (540, 260), 'でも 答えは', Fo(90), WHITE, ap(t, S2), sw=4)
        alpha_text(im, (540, 440), 'スズメバチ', Fo(170), ACC, ap(t, at('v2', 'スズメ', S2) - 0.2), sw=7)
        alpha_text(im, (540, 640), '亡くなる人 年に約17人', Fo(80), WHITE, ap(t, at('v2', 'ハチに', S2)), sw=4)
        alpha_text(im, (540, 790), 'クマのいちばん多い年より 多い', Fo(58), CY, ap(t, at('v2', 'クマの', S2)), sw=3)
        bar2(im, t, at('v2', 'クマの', S2), ap(t, at('v2', 'クマの', S2)))
        return fin(im, M.credit('hfly.jpg') + '　出典：人口動態統計・環境省')
    if t < END0:
        u = (t - S3) / max(1, END0 - S3)
        im = ph('dan0.jpg', u, 0.35, z0=1.6, z1=1.3, blur=10); band(im, 200, 900, 0.4)
        alpha_text(im, (540, 320), 'そして 第3位は', Fo(100), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 520), '体が たった数ミリ', Fo(110), ACC, ap(t, at('v3', '体が', S3)), sw=6)
        alpha_text(im, (540, 700), 'の あの生き物', Fo(90), WHITE, ap(t, at('v3', 'あの', S3)), sw=4)
        alpha_text(im, (540, 1300), '？', Fo(400), (255, 255, 255), 0.6 * ap(t, S3 + 0.5), sw=0)
        return fin(im)
    im = R.darkbg(W, H, (30, 14, 12)).copy()
    alpha_text(im, (540, 380), '日本の危険生物', Fo(120), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 560), '20選', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    if t < TH:
        for i, nm in enumerate(['hab0.jpg', 'mam1.jpg', 'kat3.jpg', 'hyx0.jpg', 'sh2.jpg', 'ino1.jpg']):
            a = ap(t, END0 + 0.3 + i * 0.4, 0.3)
            if a > 0: x = 60 + (i % 3) * 330; y = 720 + (i // 3) * 200; im.paste(M.thumb(nm, 300, 169), (x, y), Image.new('L', (300, 169), int(255 * a)))
        alpha_text(im, (540, 1300), '全部は 本編で', Fo(100), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/kgs_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 5, S2 + 1, S2 + 7, S3 + 0.8, S3 + 3.5, END0 + 1, TC + 2.5, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
