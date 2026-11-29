"""縦型ショート（4時枠：E1-B＝最初の1秒にいちばん衝撃的な数字）"""
import json, math, sys
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, ICE, ctext, ease, fade, alpha_text
import room as RM
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/shd'; D = json.load(open(f'{G}/dur.json'))
LCOL = M.LCOL
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = D['vhook'] + 0.45; S2 = S1 + D['v1'] + 0.35; S3 = S2 + D['v2'] + 0.35; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.2; TH = TC + D['vcta'] + 0.3; dur = TH + 2.5
CUES = [(0.15, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.4): return ease((t - t0) / d)
_BG = None
def bg():
    global _BG
    if _BG is None: _BG = R.darkbg(W, H, (16, 18, 26))
    return _BG.copy()
def fin(im):
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((W / 2, H - 80), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 46), '出典：気象庁「震度階級関連解説表」ほか（部屋の動きはイメージ）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    return im
def roomat(t, cfg, y=560, dim=0.0):
    im = bg(); rm, dx = RM.draw(t, cfg); rm = rm.convert('RGB').resize((1080, 761))
    if dim: rm = Image.blend(rm, Image.new('RGB', rm.size, (0, 0, 0)), dim)
    im.paste(rm, (int(dx * 0.8), y)); return im
def lvtag(im, idx, y=1430, a=1.0, txt=None):
    alpha_text(im, (540, y), '震度' + M.LV[idx], Mi(150), LCOL[idx], a, sw=4)
    if txt: alpha_text(im, (540, y + 170), txt, Mi(70), PALE, a)
CF = {
 3: dict(amp=5, lamp=6, rattle=2, start=0.0),
 4: dict(amp=9, lamp=15, rattle=3, start=0.0, ev=dict(fig_fall=1.0, fig_floor=1.3)),
 5: dict(amp=14, lamp=22, rattle=4, start=0.0, ev=dict(dish=0.3, book=0.4, vase_fall=0.6, fig_fall=0.4, fig_floor=0.7, tansu_slide=0.5, tansu_rock=0.5), dish_fall=4, book_fall=6),
 6: dict(amp=19, lamp=28, rattle=5, start=0.0, ev=dict(fig_fall=0.2, fig_floor=0.5, vase_fall=0.3, dish=0.2, book=0.3, tv_fall=0.7, tansu_fall=1.2), dish_fall=9, book_fall=14),
 8: dict(amp=32, lamp=36, rattle=7, start=0.0, ev=dict(fig_fall=0.2, fig_floor=0.4, vase_fall=0.3, dish=0.2, book=0.2, tv_fall=0.5, tansu_fall=0.6, cup_slide=0.2, cup_tilt=0.8, shelf_slide=0.2), dish_fall=15, book_fall=30, bslide=-26, slide=50, cslide=40, ctilt=9, fall_dur=0.6),
 9: dict(amp=42, lamp=40, rattle=8, start=0.0, ev=dict(fig_fall=0.2, fig_floor=0.4, vase_fall=0.3, dish=0.2, book=0.2, tv_fall=0.6, cup_slide=0.2, shelf_slide=0.2, tansu_rock=0.3), dish_fall=15, book_fall=30, bslide=-30, cslide=40),
}
def frame(t):
    if t < 0.3:
        im = roomat(3.0, dict(M.LVS['s7'], start=0, ev=dict(fig_fall=0.2, vase_fall=0.3, dish=0.2, book=0.2, tv_fall=0.6, tansu_fly=1.5, tansu_fall=2.4)))
        alpha_text(im, (540, 330), '約1000倍', Mi(170), (255, 90, 110), 1.0, sw=6); alpha_text(im, (540, 1500), '震度7', Mi(200), LCOL[8], 1.0, sw=5); return fin(im)
    if t < S1:
        k = min(1.0, t / S1); im = roomat(t, dict(amp=2 + 10 * k, lamp=4 + 10 * k, rattle=2 * k, start=0.0))
        alpha_text(im, (540, 150), '震度7の揺れは', Mi(90), PALE, 1.0)
        alpha_text(im, (540, 290), '震度1の', Mi(90), PALE, 1.0)
        alpha_text(im, (540, 450), '約1000倍', Mi(180), (255, 90, 110), 1.0, sw=5)
        alpha_text(im, (540, 1440), 'あなたの部屋は', Mi(96), PALE, ap(t, at('vhook', 'あなたの', 0.15)))
        alpha_text(im, (540, 1580), 'どうなる？', Mi(130), GOLD, ap(t, at('vhook', 'あなたの', 0.15) + 0.2))
        return fin(im)
    if t < S2:
        t4 = at('v1', '震度四', S1)
        if t < t4: im = roomat(t - S1, CF[3]); lvtag(im, 2, txt='食器が カタカタ'); alpha_text(im, (540, 300), '揺れ 約10倍', Mi(80), LCOL[2], 1.0)
        else: im = roomat(t - t4, CF[4]); lvtag(im, 3, txt='置物が 倒れることも'); alpha_text(im, (540, 300), '揺れ 約30倍', Mi(80), LCOL[3], 1.0)
        return fin(im)
    if t < S3:
        tb = at('v2', '五強で', S2); tc = at('v2', '六強', S2)
        if t < tb: im = roomat(t - S2, CF[5]); lvtag(im, 4, txt='部屋が 一気に変わる'); alpha_text(im, (540, 300), '揺れ 約100倍', Mi(80), LCOL[4], 1.0)
        elif t < tc: im = roomat(t - tb, CF[6]); lvtag(im, 5, txt='テレビが 台から落ちることも'); alpha_text(im, (540, 300), '揺れ 約180倍', Mi(80), LCOL[5], 1.0)
        else:
            im = roomat(t - tc, CF[8]); lvtag(im, 7, txt='はわないと 動けない'); alpha_text(im, (540, 300), '揺れ 約560倍', Mi(80), LCOL[7], 1.0)
        return fin(im)
    if t < END0:
        im = roomat(t - S3, CF[9]); lvtag(im, 8, txt=None); alpha_text(im, (540, 300), '揺れ 約1000倍', Mi(90), LCOL[8], 1.0, sw=4)
        alpha_text(im, (540, 1620), '部屋の「ある物」が', Mi(76), PALE, ap(t, at('v3', '部屋の', S3))); alpha_text(im, (540, 1740), '飛ぶことがある', Mi(90), GOLD, ap(t, at('v3', '飛ぶ', S3)))
        return fin(im)
    im = roomat(2.0, CF[9], dim=0.55)
    alpha_text(im, (540, 250), '飛ぶのは', Mi(110), PALE, ap(t, END0)); alpha_text(im, (540, 420), 'なに？', Mi(170), GOLD, ap(t, END0 + 0.2))
    if t < TH:
        alpha_text(im, (540, 1500), '答えは 画面の下の', Fo(64), PALE, ap(t, at('vcta', '答え', TC))); alpha_text(im, (540, 1610), '関連動画で ↓', Fo(76), GOLD, ap(t, at('vcta', '答え', TC) + 0.2))
    else:
        th = Image.open(f'{G}/shd_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1300, W, 1830), fill=(0, 0, 0, int(170 * a)))
        d.rounded_rectangle((540 - 350, 1340 - 8, 540 + 350, 1340 + 383 + 8), 14, fill=(255, 210, 80, int(255 * a)))
        im.paste(th, (200, 1340)); alpha_text(im, (540, 1250), '↓ 続きは本編で', Mi(80), GOLD, a)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.1, 1.0, 3.5, S1 + 1, S1 + 4, S2 + 1, S2 + 4, S2 + 7, S3 + 2, END0 + 1.5, TH - 0.5, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
