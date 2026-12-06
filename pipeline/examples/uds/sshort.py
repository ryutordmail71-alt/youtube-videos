"""総集編のショート：東京の地下の「幻のホーム」、使われたのは何か月？（1080x1920）"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sou/w'); import srender as R
G = R.G; P = R.P; D = R.D; W, H = 1080, 1920
cues = []; t = 0.25
for k, gap in [('s1', 0.3), ('s2', 0.3), ('s3', 0.3), ('s4', 0.3), ('s5', 0.0)]:
    cues.append((k, t)); t += D[k] + gap
C = dict(cues); END0 = C['s5'] + 1.6; T = C['s5'] + D['s5'] + 1.9
def L(): return R.layer(W, H)
def A(x): return R.arr(x)
def T_(l, xy, s, size, **k): return R.txt(l, xy, s, size, **k)
# 共通
pr = L(); R.small(pr, (W // 2, H - 60), '※言い伝え・うわさをもとにした紹介です', 30, anchor='mm'); pr = A(pr)
# s1：問い
q = L(); T_(q, (W // 2, 330), '東京の地下の', 92, anchor='mm', stroke=3)
T_(q, (W // 2, 500), '幻のホーム', 150, anchor='mm', fill=R.RED, stroke=5)
T_(q, (W // 2, 680), '使われたのは', 92, anchor='mm', stroke=3); T_(q, (W // 2, 820), '何か月？', 130, anchor='mm', stroke=4); q = A(q)
im05 = L(); R.small(im05, (W - 40, 40), '写真はイメージ', 26, anchor='ra'); im05 = A(im05)
# s2
a1 = L(); T_(a1, (W // 2, 360), '銀座線', 110, anchor='mm', stroke=3); T_(a1, (W // 2, 500), '新橋駅', 150, anchor='mm', stroke=4); a1 = A(a1)
a2 = L(); T_(a2, (W // 2, 1300), 'すぐそばに', 90, anchor='mm', stroke=3); T_(a2, (W // 2, 1440), 'もう一つのホーム', 110, anchor='mm', fill=R.RED, stroke=4); a2 = A(a2)
im16 = L(); R.small(im16, (W - 40, 40), '写真はイメージ（東京ではありません）', 26, anchor='ra'); im16 = A(im16)
# s3：答え
b1 = L(); T_(b1, (W // 2, 380), '答え', 80, anchor='mm', stroke=2); T_(b1, (W // 2, 640), '約8か月', 230, anchor='mm', fill=R.RED, stroke=6); b1 = A(b1)
def bar(u):
    l = L(); d = ImageDraw.Draw(l); x0, x1, y = 110, 970, 1050
    d.rounded_rectangle((x0, y - 26, x1, y + 26), 26, fill=(255, 255, 255, 40), outline=(255, 255, 255, 140), width=3)
    xe = x0 + (x1 - x0) * u
    if xe > x0 + 30: d.rounded_rectangle((x0, y - 26, xe, y + 26), 26, fill=R.RED + (255,))
    for m in range(1, 13):
        x = x0 + (x1 - x0) * (m - 0.5) / 12; d.text((x, y + 60), str(m), font=R.F(34, True), fill=(230, 230, 235, 230 if m <= 9 else 110), anchor='mm')
    R.small(l, (W // 2, y - 90), '1939年', 56, anchor='mm')
    R.small(l, (W // 2, y + 140), '1月15日 〜 9月15日', 52, anchor='mm', fill=(240, 240, 245))
    return A(l)
b2 = L(); R.small(b2, (W // 2, 1380), '東京高速鉄道の新橋駅', 54, anchor='mm', fill=(240, 240, 245)); R.small(b2, (W // 2, 1450), '（のちに銀座線とつながった会社の駅）', 40, anchor='mm'); b2 = A(b2)
# s4
c1 = L(); T_(c1, (W // 2, 520), 'いまは', 90, anchor='mm', stroke=3); T_(c1, (W // 2, 680), '倉庫・会議室', 120, anchor='mm', stroke=4); c1 = A(c1)
c2 = L(); T_(c2, (W // 2, 1300), 'ふだんは入れない', 96, anchor='mm', fill=R.RED, stroke=4); c2 = A(c2)
# s5：本編へ
e1 = L(); T_(e1, (W // 2, 420), 'こんな都市伝説を', 84, anchor='mm', stroke=3); T_(e1, (W // 2, 580), '6話まとめて', 120, anchor='mm', fill=R.RED, stroke=4); e1 = A(e1)
th = Image.open('/home/claude/sou/th/uds_thumb.jpg').convert('RGB').resize((860, 484), Image.LANCZOS)
e2 = L(); e2.paste(th.convert('RGBA'), ((W - 860) // 2, 800)); d = ImageDraw.Draw(e2); d.rectangle(((W - 860) // 2, 800, (W + 860) // 2 - 1, 1283), outline=(255, 255, 255, 220), width=4)
T_(e2, (W // 2, 1420), '続きは本編で ↓', 90, anchor='mm', stroke=3); e2 = A(e2)
e3 = L(); R.small(e3, (W // 2, 1560), '全6話・約28分', 56, anchor='mm', fill=(240, 240, 245)); e3 = A(e3)
def ph(name, t, TT, z1=1.1, dark=0.5, dx=0.0):
    return np.asarray(R.kb(R.photo(P + name, W=W, H=H, dark=dark), t, TT, W=W, H=H, z0=1.0, z1=z1, dx=dx)).astype(np.float32)
o = R.Out(f'{G}/short_v.mp4', W, H); N = int(T * R.FPS)
for i in range(N):
    t = i / R.FPS
    if t < C['s2'] - 0.15:
        b = ph('maboroshi-eki/05.jpg', t, C['s2'], 1.12, 0.6); b = R.fog(b, t, 0.1); b = R.comp(b, q); b = R.comp(b, im05)
    elif t < C['s3'] - 0.15:
        st = C['s2'] - 0.15; b = ph('maboroshi-eki/05.jpg', t - st, D['s2'], 1.45, 0.5, dx=0.8); b = R.fog(b, t, 0.1)
        b = R.comp(b, a1, R.fade_in(t, st, 0.3)); b = R.comp(b, a2, R.fade_in(t, C['s2'] + D['s2'] * 0.45, 0.3)); b = R.comp(b, im05)
    elif t < C['s4'] - 0.15:
        st = C['s3'] - 0.15; b = ph('maboroshi-eki/05.jpg', t - st, 6, 1.05, 0.25); b = R.fog(b, t, 0.08)
        b = R.comp(b, b1, R.fade_in(t, st, 0.25)); u = min(1, max(0, (t - (C['s3'] + 1.4)) / 2.2)) * (8.5 / 12)
        b = R.comp(b, bar(u), R.fade_in(t, C['s3'] + 1.0, 0.3)); b = R.comp(b, b2, R.fade_in(t, C['s3'] + 4.0, 0.3)); b = R.comp(b, im05)
    elif t < C['s5'] - 0.15:
        st = C['s4'] - 0.15; b = ph('maboroshi-eki/16.jpg', t - st, 5, 1.08, 0.45, dx=-0.6); b = R.fog(b, t, 0.14)
        b = R.comp(b, c1, R.fade_in(t, st, 0.3)); b = R.comp(b, c2, R.fade_in(t, C['s4'] + 2.0, 0.3)); b = R.comp(b, im16)
    else:
        st = C['s5'] - 0.15; b = ph('maboroshi-eki/05.jpg', t - st, 6, 1.06, 0.3); b = R.fog(b, t, 0.12)
        b = R.comp(b, e1, R.fade_in(t, st, 0.3)); b = R.comp(b, e2, R.fade_in(t, C['s5'] + 2.3, 0.3)); b = R.comp(b, e3, R.fade_in(t, C['s5'] + 4.1, 0.3)); b = R.comp(b, im05)
    b = R.comp(b, pr); o.w(b)
o.close(); json.dump({'T': T, 'cues': cues, 'END0': END0}, open(f'{G}/short.json', 'w')); print(T)
