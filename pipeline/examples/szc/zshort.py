"""縦型ショート：問い「宇宙は地球の何倍大きい？」→ ズームアウト → 答え 約7,000京倍 → ベテルギウス → 本編へ"""
import json, sys, math
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, BE, ease, alpha_text, vignette
import pcont as C
import zw as Z
import zscn as M
VW, VH = 1080, 1920; G = '/home/claude/szc'; D = json.load(open(f'{G}/dur.json'))
ACC, WHITE, CY = Z.ACC, Z.WHITE, Z.CY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.9; S2 = S1 + D['v1'] + 1.6; S3 = S2 + D['v2'] + 1.3; END0 = S3 + D['v3'] + 1.2
TC = END0 + 0.1; TH = TC + D['vcta'] + 1.0; dur = TH + 2.6
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fr(c, d, k=0.39): V = d / k; return ('C', c[0], c[1], V)
F_E = fr((0.0, 0.0), 2 * Z.R_E); F_J = fr(Z.JUP, 2 * Z.R_J); F_S = fr(Z.SUN, 2 * Z.R_S); F_SS = fr(Z.SUN, 60.2 * Z.AU); F_MW = fr(Z.MW_C, Z.MW_D); F_U = fr(Z.MW_C, 2 * Z.R_U); F_B = fr(Z.BET_SIDE, 2 * Z.R_B)
PATH = [F_E, F_J, F_S, F_SS, F_MW]
def world(c, st_t=9e9, cur=None):
    cam = Z.Cam(c[1], c[2], c[3]); im = Z.renderC(cam, M.state(st_t, c[3]), cur, True)
    return im.crop((420, 0, 1500, 1080))
def base():
    return Image.new('RGB', (VW, VH), (3, 4, 9))
def fin(im, cap=None):
    d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((VW - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((VW / 2, VH - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((VW / 2, VH - 18), '大きさは資料をもとにした目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def put(im, sq): im.paste(sq, (0, 430))
def frame(t):
    im = base()
    if t < S1:
        c = (F_E[0], F_E[1], F_E[2], F_E[3] * (1.7 - 0.65 * ease(t / 1.6))); put(im, world(c, 0))
        alpha_text(im, (540, 170), '宇宙は 地球の', Fo(110), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 330), '何倍大きい？', Fo(140), ACC, 1.0, sw=6)
        alpha_text(im, (540, 1640), '地球 直径 約12,700km', Fo(64), CY, 1.0, sw=4)
        return fin(im, '写真：NASA（パブリックドメイン）')
    if t < S2:
        u = (t - S1) / (S2 - S1); idx = u * (len(PATH) - 1); i = min(len(PATH) - 2, int(idx)); c = M.lerpcam(PATH[i], PATH[i + 1], M.sstep(idx - i))
        put(im, world(c, M.SC['s15'][1] + 3))
        names = ['地球', '木星', '太陽', '太陽系', '天の川銀河']; nm = names[min(len(names) - 1, int(round(idx)))]
        alpha_text(im, (540, 230), 'ズームアウト', Fo(90), WHITE, 1.0, sw=4)
        alpha_text(im, (540, 1640), nm, Fo(110), ACC, 1.0, sw=5)
        alpha_text(im, (540, 1780), f'画面の横はば {M.fmtw(c[3] * 0.5625)}', Fb(40), WHITE, 1.0, sw=2)
        return fin(im, '写真・絵：NASA ほか（説明欄）')
    if t < S3:
        c = (F_U[0], F_U[1], F_U[2], F_U[3] * (0.9 + 0.1 * (t - S2) / (S3 - S2))); put(im, world(c, 9e9, 's19'))
        alpha_text(im, (540, 200), '観測できる宇宙は', Fo(90), WHITE, ap(t, S2), sw=4)
        alpha_text(im, (540, 340), '地球の', Fo(90), WHITE, ap(t, S2 + 0.3), sw=4)
        alpha_text(im, (540, 1600), '約7,000京倍', Fo(150), ACC, ap(t, at('v2', 'およそ', S2) - 0.1), sw=7)
        alpha_text(im, (540, 1760), '京＝1兆の1万倍', Fo(60), CY, ap(t, at('v2', '京は', S2)), sw=3)
        return fin(im, '写真：NASA and the European Space Agency（パブリックドメイン）')
    if t < END0:
        c = (F_B[0], F_B[1], F_B[2], F_B[3] * (1.0 + 0.1 * (t - S3) / (END0 - S3))); put(im, world(c, M.SC['s14'][1] + 1, 's14'))
        alpha_text(im, (540, 200), 'でも とちゅうには', Fo(90), WHITE, ap(t, S3), sw=4)
        alpha_text(im, (540, 1600), '太陽の 760倍の星', Fo(120), ACC, ap(t, at('v3', '太陽', S3)), sw=6)
        alpha_text(im, (540, 1760), 'ベテルギウス（星の絵はイメージ）', Fo(50), CY, ap(t, at('v3', '太陽', S3) + 0.4), sw=3)
        return fin(im)
    c = (F_U[0], F_U[1], F_U[2], F_U[3] * 1.4); sq = world(c, 9e9, 's19'); im.paste(Image.blend(sq, Image.new('RGB', sq.size), 0.5), (0, 430))
    alpha_text(im, (540, 200), 'アリから宇宙まで', Fo(100), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 350), '全21段', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    if t < TH:
        for i, k in enumerate(M.KEYS):
            a = ap(t, END0 + 0.1 + i * 0.17, 0.25)
            if a <= 0: continue
            x = 120 + (i % 7) * 140; y = 560 + (i // 7) * 150; th = M.thumbimg(k, 110)
            im.paste(th, (int(x - th.width / 2), int(y - th.height / 2)), th.getchannel('A').point(lambda v, a=a: int(v * a)))
            alpha_text(im, (x, y + 62), str(i + 1), Fb(28), ACC if k == 's11' else WHITE, a, sw=2)
        alpha_text(im, (540, 1180), '全部は 本編で', Fo(110), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/szc_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, VW, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, '写真：NASA and the European Space Agency（パブリックドメイン）')
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 3.5, S2 + 1, S2 + 4.5, S3 + 0.8, S3 + 2.5, END0 + 1, TC + 2, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', VW, VH)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
