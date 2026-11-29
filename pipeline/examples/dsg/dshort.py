"""縦型ショート（20時枠：E1-A＝最初の1秒に結論を伏せた問いの文字）"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, CYAN, ICE, RED, ctext, ease, fade, kb, fog, vignette, alpha_text
import dscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/dsg'; D = json.load(open(f'{G}/dur.json'))
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = D['vhook'] + 0.45; S2 = S1 + D['v1'] + 0.5; S3 = S2 + D['v2'] + 0.5; END0 = S3 + D['v3'] + 0.6
TC = END0 + 0.2; TH = TC + D['vcta'] + 0.3; dur = TH + 2.5
CUES = [(0.15, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.4): return ease((t - t0) / d)
def fin(im, t, k=0.08, caption=None):
    if k: fog(im, t, k, col=(60, 100, 150))
    M.snow(im, t); vignette(im, 0.7); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '大きさは記録や資料による目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.3); return kb(name, W, H, u, bright=bright, **kw).copy()
def item(im, t, t0, name, size):
    alpha_text(im, (540, 1180), name, Mi(84 if len(name) < 9 else 72), PALE, ap(t, t0)); alpha_text(im, (540, 1380), size, Mi(190), GOLD, ap(t, t0 + 0.3, 0.3))
def bars(im, t, t0):
    d = ImageDraw.Draw(im, 'RGBA'); ppm = 15; x0 = 140; u = ease((t - t0) / 1.0)
    d.rounded_rectangle((x0, 900, x0 + 30 * ppm * u, 970), 14, fill=(170, 180, 195, 235)); alpha_text(im, (x0, 860), 'シロナガスクジラ 約30m', Fb(40), PALE, fade(u * 3), anchor='lm', sw=2)
    u2 = ease((t - t0 - 1.2) / 2.0)
    if u2 > 0:
        d.rounded_rectangle((x0, 1080, x0 + 52 * ppm * u2, 1150), 14, fill=GOLD + (240,)); alpha_text(im, (x0, 1040), '深海の1位', Fb(40), GOLD, fade(u2 * 3), anchor='lm', sw=2)
        alpha_text(im, (min(x0 + 52 * ppm * u2 + 20, 980), 1115), '？', Mi(90), GOLD, fade(u2 * 2 - 0.5), anchor='lm')
def frame(t):
    if t < 0.3:
        im = ph('pr1.jpg', 0.5, 1.0, z0=1.3, z1=1.3, cx0=0.45, cx1=0.45); ctext(ImageDraw.Draw(im), (540, 400), '1位は 何m？', Mi(130), GOLD, sw=5); return fin(im, t, 0.0)
    if t < S1:
        im = ph('pr3.jpg', t / 6, 1.05, blue=0.15, z0=1.0, z1=1.05, cx0=0.85, cx1=0.85)
        alpha_text(im, (540, 300), '深海で いちばん', Mi(96), PALE, 1.0); alpha_text(im, (540, 440), '長い生き物は', Mi(96), PALE, 1.0)
        alpha_text(im, (540, 1350), 'シロナガスクジラより', Mi(86), PALE, 1.0); alpha_text(im, (540, 1500), '長い？', Mi(150), GOLD, 1.0)
        return fin(im, t, 0.0, M.CAP['pr3.jpg'])
    if t < S2:
        tc = at('v1', 'タカアシ', S1)
        if t < tc: im = ph('iso2.jpg', (t - S1) / 3, 0.85, z0=1.0, z1=1.1, cx0=0.5, cx1=0.5); item(im, t, S1, 'ダイオウグソクムシ', '50cm'); cap = M.CAP['iso2.jpg']
        else: im = ph('crab2.jpg', (t - tc) / 3, 0.85, z0=1.0, z1=1.08); item(im, t, tc, 'タカアシガニ', '3.7m'); cap = M.CAP['crab2.jpg']
        alpha_text(im, (540, 260), '深海の 超巨大生物', Mi(80), GOLD, 1.0); return fin(im, t, 0.05, cap)
    if t < S3:
        ts = at('v2', 'ダイオウイカ', S2)
        if t < ts: im = ph('oar3.jpg', (t - S2) / 3, 0.85, z0=1.0, z1=1.1, cx0=0.4, cx1=0.6); item(im, t, S2, 'リュウグウノツカイ', '8m'); cap = M.CAP['oar3.jpg']
        else: im = ph('sq2.jpg', (t - ts) / 3, 0.85, z0=1.0, z1=1.1, cy0=0.4, cy1=0.5); item(im, t, ts, 'ダイオウイカ', '約12m'); cap = M.CAP['sq2.jpg']
        alpha_text(im, (540, 260), '深海の 超巨大生物', Mi(80), GOLD, 1.0); return fin(im, t, 0.05, cap)
    if t < END0:
        im = ph('pr3.jpg', (t - S3) / 6, 0.45, blur=4, z0=1.1, z1=1.2, cx0=0.85, cx1=0.85)
        alpha_text(im, (540, 320), 'でも 1位は', Mi(110), PALE, ap(t, S3)); alpha_text(im, (540, 470), 'そのどれよりも ずっと長い', Mi(70), GOLD, ap(t, at('v3', 'その', S3)))
        bars(im, t, at('v3', 'シロナガス', S3) - 0.3); return fin(im, t, 0.05, M.CAP['pr3.jpg'])
    q = t - END0
    im = ph('pr3.jpg', 0.8, 0.4, blur=5, z0=1.2, z1=1.2, cx0=0.85, cx1=0.85)
    alpha_text(im, (540, 330), '1位は', Mi(110), PALE, ap(q, 0)); alpha_text(im, (540, 500), '何メートル？', Mi(130), GOLD, ap(q, 0.2))
    if t < TH:
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 1480, W, 1720), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 1550), '答えは 画面の下の', Fo(64), PALE, ap(t, at('vcta', '答え', TC))); alpha_text(im, (540, 1650), '関連動画で ↓', Fo(76), GOLD, ap(t, at('vcta', '答え', TC) + 0.2))
    else:
        th = Image.open(f'{G}/dsg_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1080, W, 1720), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1120 - 8, 540 + 350, 1120 + 383 + 8), 14, fill=(255, 210, 80, int(255 * a)))
        im.paste(th, (200, 1120)); alpha_text(im, (540, 1600), '↓ 続きは本編で', Mi(80), GOLD, a)
    return fin(im, t, 0.05, M.CAP['pr3.jpg'])
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.1, 1.0, S1 + 1, S1 + 4, S2 + 1, S2 + 4, S3 + 1, S3 + 4.5, END0 + 1.5, TC + 3, TH + 1.5, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
