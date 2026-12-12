"""縦型ショート：「百獣の王ライオンは、何回戦で負ける？」→ ルール → 相手はホッキョクグマ → 1回戦で負け・ネコ科全員 → 優勝は本編"""
import json, sys
from PIL import Image, ImageDraw, ImageEnhance
import prnd as R
from prnd import Fo, Fb, BE, ease, kb, vignette, alpha_text
import pcont as C
import lscn as M
W, H = 1080, 1920; G = '/home/claude/lbt'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY; GREY = M.GREY; SIL = M.SIL; DIM = M.DIM
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S2 = S1 + D['v1'] + 0.35; S3 = S2 + D['v2'] + 0.4; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, H - 92), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '勢い＝体重（トン）×速さ（時速km）／数字は大きなオスの目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.04); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def half(im, name, y, h, u, lose=0.0):
    src = kb(name, W, h, u, z0=1.02, z1=1.12, bright=0.92, blue=0.0, over=1.12)
    if lose > 0.01: g = ImageEnhance.Brightness(ImageEnhance.Color(src).enhance(0)).enhance(0.45); src = Image.blend(src, g, min(1, lose))
    im.paste(src, (0, y))
def frame(t):
    if t < S1:
        im = ph('lio1.jpg', t / S1, 0.95, z0=1.25, z1=1.4, cx0=0.45, cx1=0.45); band(im, 150, 820, 0.5)
        alpha_text(im, (540, 270), '百獣の王 ライオンは', Fo(92), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 460), '何回戦で', Fo(150), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 650), '負ける？', Fo(170), ACC, 1.0, sw=7)
        if t > 1.6: alpha_text(im, (540, 1550), '陸の猛獣16頭 トーナメント', Fo(70), CY, ap(t, 1.6), sw=4)
        return fin(im, M.credit('lio1.jpg'))
    if t < S2:
        im = R.darkbg(W, H, (20, 24, 34)).copy()
        alpha_text(im, (540, 230), '陸の猛獣16頭', Fo(110), WHITE, ap(t, S1), sw=5)
        alpha_text(im, (540, 380), 'トーナメント', Fo(110), WHITE, ap(t, S1 + 0.2), sw=5)
        for i, k in enumerate(C.SEED):
            a = ap(t, S1 + 0.2 + i * 0.07, 0.3)
            if a <= 0: continue
            x = 150 + (i % 4) * 260; y = 560 + (i // 4) * 230; th_ = M.thumb(C.A[k][7][0], 190, 190, 0.95, circle=True)
            th2 = th_.copy(); th2.putalpha(th_.getchannel('A').point(lambda v: int(v * a))); im.paste(th2, (x - 95, y - 95), th2)
            alpha_text(im, (x, y + 112), C.A[k][0], Fo(28 if len(C.A[k][0]) < 7 else 22), ACC if k == 'lio' else WHITE, a, sw=2)
        tl = S1 + 2.4
        if t > tl:
            x = 150 + 1 * 260; y = 560 + 2 * 230; a = ap(t, tl); dd = ImageDraw.Draw(im, 'RGBA')
            dd.ellipse((x - 105, y - 105, x + 105, y + 105), outline=ACC + (int(255 * a),), width=8)
        tr = at('v1', 'ルール', S1)
        if t > tr + 1.6: alpha_text(im, (540, 1450), '例：ゾウ 6トン × 時速40km ＝ 240', Fo(50), WHITE, ap(t, tr + 1.6), sw=3)
        if t > tr:
            M.box(im, 60, 1520, 960, 230, ap(t, tr), col=CY)
            alpha_text(im, (540, 1590), 'ルール：体重 × 速さ', Fo(70), WHITE, ap(t, tr), sw=0)
            alpha_text(im, (540, 1685), '＝ ぶつかる勢い が大きいほうが勝ち', Fo(48), CY, ap(t, tr + 0.4), sw=0)
        return fin(im, '写真：iNaturalist（クレジットは説明欄）')
    if t < S3:
        u = (t - S2) / (S3 - S2); im = R.darkbg(W, H, (20, 24, 34)).copy()
        half(im, 'pol4.jpg', 120, 620, u); half(im, 'lio1.jpg', 760, 620, u)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 120, W, 740), outline=ACC + (255,), width=6); d.rectangle((0, 760, W, 1380), outline=CY + (255,), width=6)
        alpha_text(im, (40, 700), 'ホッキョクグマ', Fo(78), WHITE, ap(t, S2), anchor='ls', sw=4); alpha_text(im, (1040, 1340), 'ライオン', Fo(78), WHITE, ap(t, S2 + 0.2), anchor='rs', sw=4)
        alpha_text(im, (540, 70), '1回戦の相手は', Fo(64), WHITE, ap(t, S2), sw=3)
        dd = ImageDraw.Draw(im, 'RGBA'); dd.ellipse((900 - 70, 750 - 70, 900 + 70, 750 + 70), fill=(20, 22, 30, 255), outline=(255, 255, 255, 255), width=6); alpha_text(im, (900, 754), 'VS', BE(100), WHITE, 1.0, sw=0)
        ts = at('v2', '速さは', S2); tw = at('v2', '体重は', S2)
        M.box(im, 40, 1420, 1000, 400, ap(t, ts - 0.2), col=(90, 96, 110))
        for j, (lab, va, vb, sa, sb, t0) in enumerate((('速さ', 40, 60, '時速40km', '時速60km', ts), ('体重', 450, 190, '450kg', '190kg', tw))):
            a = ap(t, t0); y = 1520 + j * 180
            if a <= 0: continue
            g = ease((t - t0) / 1.0); mx = max(va, vb)
            alpha_text(im, (100, y), lab, Fo(52), WHITE, a, anchor='lm', sw=0)
            for k_, (v, s_, col, yy) in enumerate(((va, sa, ACC, y - 38), (vb, sb, CY, y + 38))):
                L = 520 * v / mx * g; c = col if v >= (vb if k_ == 0 else va) else DIM
                d.rounded_rectangle((260, yy - 26, 260 + max(8, L), yy + 26), 10, fill=c + (int(255 * a),))
                alpha_text(im, (280 + max(8, L), yy), s_, Fo(44), c if c != DIM else (210, 212, 220), a, anchor='lm', sw=2)
        return fin(im, '写真 上：' + M.credit('pol4.jpg').replace('写真：', '') + '　下：' + M.credit('lio1.jpg').replace('写真：', ''))
    if t < END0:
        im = R.darkbg(W, H, (20, 24, 34)).copy(); tn = at('v3', 'しかも', S3)
        if t < tn:
            half(im, 'lio5.jpg', 300, 900, (t - S3) / (tn - S3), lose=ap(t, S3 + 0.3, 0.6))
            alpha_text(im, (540, 180), '答えは', Fo(90), WHITE, ap(t, S3), sw=4)
            M.stamp(im, 540, 750, '1回戦で負け', ACC, ap(t, S3 + 0.4, 0.35), size=120, rot=-6)
            alpha_text(im, (540, 1380), '勢い 18 対 11.4', Fo(80), WHITE, ap(t, S3 + 0.9), sw=4)
            alpha_text(im, (540, 1500), '（ホッキョクグマ の勝ち）', Fo(56), CY, ap(t, S3 + 1.2), sw=3)
            return fin(im, M.credit('lio5.jpg'))
        alpha_text(im, (540, 220), 'しかも ネコの仲間は', Fo(90), WHITE, ap(t, tn), sw=4)
        for i, (k, cue) in enumerate([('tig', 'トラ'), ('lio', 'しかも'), ('che', 'チーター'), ('jag', '全員')]):
            t0 = at('v3', cue, S3) if cue != 'しかも' else tn; a = ap(t, t0)
            if a <= 0: continue
            x = 60 + (i % 2) * 500; y = 380 + (i // 2) * 560; th_ = M.thumb(C.A[k][7][0], 460, 460, 0.95)
            g = ImageEnhance.Brightness(ImageEnhance.Color(th_).enhance(0)).enhance(0.5); im.paste(Image.blend(th_, g, ap(t, t0 + 0.4, 0.4)), (x, y))
            alpha_text(im, (x + 230, y + 500), C.A[k][0], Fo(50), WHITE, a, sw=3)
            M.stamp(im, x + 230, y + 230, '敗退', ACC, ap(t, t0 + 0.4, 0.3), size=80)
        tz = at('v3', '全員', S3)
        if t > tz: alpha_text(im, (540, 1560), '全員 1回戦で負け', Fo(100), ACC, ap(t, tz), sw=5)
        return fin(im, '写真：iNaturalist（クレジットは説明欄）')
    im = R.darkbg(W, H, (20, 24, 34)).copy()
    alpha_text(im, (540, 300), '優勝したのは', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 470), 'どの動物？', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    if t < TH:
        for i, k in enumerate(['ele', 'rhi', 'hip', 'gir', 'bis', 'buf', 'pol', 'bea']):
            a = ap(t, END0 + 0.3 + i * 0.12, 0.3)
            if a > 0:
                x = 150 + (i % 4) * 260; y = 760 + (i // 4) * 250; th_ = M.thumb(C.A[k][7][0], 200, 200, 0.95, circle=True)
                th2 = th_.copy(); th2.putalpha(th_.getchannel('A').point(lambda v: int(v * a))); im.paste(th2, (x - 100, y - 100), th2)
                alpha_text(im, (x, y + 125), '？', Fo(40), WHITE, a, sw=2)
        alpha_text(im, (540, 1400), '全部は 本編で', Fo(100), WHITE, ap(t, at('vcta', '全部', TC)), sw=5)
    else:
        th = Image.open(f'{G}/lbt_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.8, S1 + 1, S1 + 4, S2 + 1, S2 + 5, S3 + 0.3, S3 + 2, END0 - 0.5, TC + 2, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0], 'ticks': [at('v2', '速さは', S2), at('v2', '体重は', S2), S3 + 0.4], 'win': S3 + 0.4, 'end': END0}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
