"""縦型ショート（0時枠：E1-A＝最初の1秒に結論を伏せた問いの文字）"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import oscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/ovs'; D = json.load(open(f'{G}/dur.json'))
ORC, SHK = M.ORC, M.SHK
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = D['vhook'] + 0.45; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 0.4; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.2; TH = TC + D['vcta'] + 0.3; dur = TH + 2.5
CUES = [(0.15, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.4): return ease((t - t0) / d)
def fin(im, t, k=0.04, caption=None):
    if k: fog(im, t, k, col=(60, 100, 150))
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '大きさ・力は記録や資料による目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.2); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.85):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.15, z0=1.0, z1=1.1), (0, 0)); im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.15, z0=1.1, z1=1.0), (0, H // 2 + 6)); return im
def frame(t):
    if t < 0.3:
        im = ph('o2.jpg', 0.5, 1.0, z0=1.3, z1=1.3, cx0=0.4, cx1=0.4); ctext(ImageDraw.Draw(im), (540, 400), '勝ったのは？', Mi(130), GOLD, sw=5); return fin(im, t, 0)
    if t < S1:
        im = vsplit(t / 8, 'o2.jpg', 's2.jpg', 1.0)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 840, W, 1080), fill=(0, 0, 0, 170))
        alpha_text(im, (540, 120), 'シャチ', Mi(130), ORC, 1.0); alpha_text(im, (540, 1830 - 120), 'ホホジロザメ', Mi(110), SHK, 1.0)
        alpha_text(im, (540, 960), '勝つのは どっち？', Mi(110), GOLD, 1.0)
        return fin(im, t, 0, M.CAP['o2.jpg'])
    if t < S2:
        ts = at('v1', 'ホホジロ', S1); u = (t - S1) / 8
        im = vsplit(u, 'o1.jpg', 's4.jpg', 0.85); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 820, W, 1100), fill=(0, 0, 0, 180)); ppm = 85; x0 = 60
        ua = ease((t - S1 - 0.2) / 0.8); d.rounded_rectangle((x0, 870, x0 + 9.8 * ppm * ua, 930), 14, fill=ORC + (240,))
        alpha_text(im, (x0, 790), 'シャチ 最大9.8m・10トン以上', Mi(56), ORC, ap(t, S1), anchor='lm')
        if t > ts:
            ub = ease((t - ts) / 0.8); d.rounded_rectangle((x0, 990, x0 + 6 * ppm * ub, 1050), 14, fill=SHK + (240,))
            alpha_text(im, (x0, 1150), 'ホホジロザメ 約6m・2トン', Mi(56), SHK, ap(t, ts), anchor='lm')
        return fin(im, t, 0, M.CAP['o1.jpg'])
    if t < S3:
        tm = at('v2', 'シャチは', S2)
        if t < tm:
            im = ph('s2.jpg', (t - S2) / 6, 0.9, z0=1.0, z1=1.15, cx0=0.55, cx1=0.6)
            alpha_text(im, (540, 300), 'かむ力は サメ', Mi(110), SHK, ap(t, S2)); alpha_text(im, (540, 1350), '最大 約1.8トン', Mi(140), GOLD, ap(t, at('v2', '計算', S2)))
            alpha_text(im, (540, 1500), '（コンピューターで計算）', Mi(50), PALE, ap(t, at('v2', '計算', S2)))
            return fin(im, t, 0, M.CAP['s2.jpg'])
        im = ph('o4.jpg', (t - tm) / 5, 0.85, z0=1.1, z1=1.2, cx0=0.4, cx1=0.45)
        alpha_text(im, (540, 300), 'シャチは 群れで狩る', Mi(100), ORC, ap(t, tm)); return fin(im, t, 0, M.CAP['o4.jpg'])
    if t < END0:
        im = ph('f1.jpg', (t - S3) / 6, 0.55, z0=1.0, z1=1.15)
        alpha_text(im, (540, 330), '本物の海では', Mi(110), PALE, ap(t, S3)); alpha_text(im, (540, 500), '研究者も おどろくことが…', Mi(70), GOLD, ap(t, at('v3', '研究者', S3)))
        return fin(im, t, 0.06, M.CAP['f1.jpg'])
    im = vsplit(0.9, 'o2.jpg', 's2.jpg', 0.4)
    alpha_text(im, (540, 330), '勝ったのは', Mi(110), PALE, ap(t, END0)); alpha_text(im, (540, 500), 'どっち？', Mi(150), GOLD, ap(t, END0 + 0.2))
    if t < TH:
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 1480, W, 1720), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 1550), '答えは 画面の下の', Fo(64), PALE, ap(t, at('vcta', '答え', TC))); alpha_text(im, (540, 1650), '関連動画で ↓', Fo(76), GOLD, ap(t, at('vcta', '答え', TC) + 0.2))
    else:
        th = Image.open(f'{G}/ovs_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1080, W, 1720), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1120 - 8, 540 + 350, 1120 + 383 + 8), 14, fill=(255, 210, 80, int(255 * a)))
        im.paste(th, (200, 1120)); alpha_text(im, (540, 1600), '↓ 続きは本編で', Mi(80), GOLD, a)
    return fin(im, t, 0, M.CAP['o2.jpg'])
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.1, 1.0, S1 + 1, S1 + 5, S2 + 1, S2 + 6, S3 + 1, S3 + 4, END0 + 1.5, TC + 3, TH + 1.5, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
