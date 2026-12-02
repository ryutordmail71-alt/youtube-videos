"""アリから宇宙まで：ワールドの描画（A＝地上の横から、C＝宇宙）。座標はすべてメートル、y は上向き"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from prnd import Fo, Fb, BE, alpha_text, ease
W, H = 1920, 1080
PH = '/home/claude/szc/ph/'
KM = 1000.0; LY = 9.4607e15; AU = 1.496e11
ACC = (255, 92, 72); CY = (120, 220, 255); WHITE = (245, 246, 250); GREY = (175, 180, 192)
# ---------- 画像（ミップマップつき） ----------
class Spr:
    def __init__(self, path):
        im = Image.open(path).convert('RGBA'); self.levels = [im]
        while min(im.size) > 64: im = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.LANCZOS); self.levels.append(im)
        self.w, self.h = self.levels[0].size; self.asp = self.h / self.w
    def pick(self, tw):
        lv = self.levels[0]
        for l in self.levels:
            if l.width >= tw * 1.3: lv = l
        return lv
_S = {}
def spr(name):
    if name not in _S: _S[name] = Spr(PH + name)
    return _S[name]
def blit(im, s, cx, cy, w, alpha=1.0, h=None):
    """スクリーン座標 (cx,cy) を中心に、幅 w px で貼る（見える部分だけ縮小）"""
    if alpha <= 0.01 or w < 1: return
    h = h if h is not None else w * s.asp
    x0, y0 = cx - w / 2, cy - h / 2
    if x0 > W or y0 > H or x0 + w < 0 or y0 + h < 0: return
    lv = s.pick(min(w, 4000)); kx = lv.width / w; ky = lv.height / h
    vx0, vy0, vx1, vy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if vx1 - vx0 < 1 or vy1 - vy0 < 1: return
    box = ((vx0 - x0) * kx, (vy0 - y0) * ky, (vx1 - x0) * kx, (vy1 - y0) * ky)
    tw, th = max(1, int(round(vx1 - vx0))), max(1, int(round(vy1 - vy0)))
    r = lv.resize((tw, th), Image.BILINEAR, box=box)
    a = r.getchannel('A')
    if alpha < 0.99: a = a.point(lambda v: int(v * alpha))
    im.paste(r.convert('RGB'), (int(round(vx0)), int(round(vy0))), a)
class Cam:
    def __init__(self, cx, cy, V): self.cx, self.cy, self.V = cx, cy, V; self.s = W / V
    def P(self, x, y): return (x - self.cx) * self.s + W / 2, H / 2 - (y - self.cy) * self.s
def label(im, x, y, t, a=1.0, size=28, col=WHITE):
    alpha_text(im, (x, y), t, Fb(size), col, a, sw=2, blur=6)
def dot(im, x, y, r, col, a=1.0, glow=True):
    d = ImageDraw.Draw(im, 'RGBA')
    if glow: d.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), fill=col + (int(50 * a),))
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))
# ================= ワールドA（地上） =================
def fuji_h(x):   # x：山頂からの距離(m)
    u = abs(x) / 19000.0
    return 3776 * max(0, 1 - u) ** 1.9
_rng = np.random.default_rng(5); _EVN = _rng.normal(0, 1, 400)
def ev_h(x):
    u = abs(x) / 21000.0
    if u >= 1: return 0
    n = 0.05 * math.sin(x / 900.0) + 0.035 * math.sin(x / 410.0 + 1.3) + 0.02 * math.sin(x / 170.0 + 0.4)
    return 8849 * (1 - u) ** 1.45 * (1 + n * min(1, u * 4))
A = {}
def layoutA():
    x = 0.0; L = []
    def add(key, spr_name, size, by='h', gap=0.0, lab=None):
        nonlocal x
        s = spr(spr_name) if spr_name else None
        if by == 'w': w = size; h = w * s.asp
        else: h = size; w = h / s.asp if s else size * 0.28
        x0 = x + gap; L.append(dict(key=key, spr=spr_name, x0=x0, w=w, h=h, lab=lab)); x = x0 + w
    add('s1', 'ant.png', 0.016, 'w', 0.0, 'アリ')
    add('s2', 'cat.png', 0.85, 'w', 0.04, 'ネコ')
    add('s3', None, 1.71, 'h', 0.25, '人間')
    add('s4', 'giraffe.png', 5.0, 'h', 0.5, 'キリン')
    add('s5', 'whale.png', 30.0, 'w', 1.5, 'シロナガスクジラ')
    add('s6', 'tt.png', 333.0, 'h', 12.0, '東京タワー')
    add('s7', 'sky.png', 634.0, 'h', 60.0, 'スカイツリー')
    for o in L: A[o['key']] = o
    sk = A['s7']; fx = sk['x0'] + sk['w'] / 2 + 4000
    A['s8'] = dict(key='s8', mount='fuji', px=fx, w=38000, h=3776, x0=fx - 19000, lab='富士山')
    A['s9'] = dict(key='s9', mount='ev', px=fx + 14000, w=42000, h=8849, x0=fx + 14000 - 21000, lab='エベレスト')
layoutA()
def frameA(key, k=1.0):
    o = A[key]
    if 'mount' in o: cxo = o['px']; w = 14000 if o['mount'] == 'fuji' else 32000; h = o['h']
    else: cxo = o['x0'] + o['w'] / 2; w, h = o['w'], o['h']
    V = max(w / 0.42, h / 0.50 * 16 / 9) * k
    if 'mount' in o: V = h / 0.52 * 16 / 9 * k
    return ('A', cxo - (0.15 if 'mount' in o else 0.12) * V, 0.30 * V * 9 / 16, V)
def human(d, x, yb, hp, a=1.0, col=(225, 230, 240)):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    d.rectangle((x - bw / 2 - hp * 0.07, yb - hp + 2.4 * hr, x - bw / 2, yb - hp * 0.5), fill=c); d.rectangle((x + bw / 2, yb - hp + 2.4 * hr, x + bw / 2 + hp * 0.07, yb - hp * 0.5), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
_SKY = {}
def skyA(V):
    k = min(1.0, max(0.0, (math.log10(V) - 3.5) / 2.0))   # 高くなるほど暗い空
    key = round(k, 2)
    if key not in _SKY:
        top = np.array((40, 80, 150)) * (1 - key) + np.array((4, 8, 22)) * key; bot = np.array((150, 190, 225)) * (1 - key) + np.array((40, 70, 120)) * key
        g = np.linspace(0, 1, H)[:, None, None]; a = top * (1 - g) + bot * g
        _SKY[key] = Image.fromarray(np.repeat(a, W, 1).astype(np.uint8))
    return _SKY[key].copy()
def renderA(cam, cur=None, labels=True, la=1.0):
    im = skyA(cam.V); d = ImageDraw.Draw(im, 'RGBA'); _, gy = cam.P(0, 0)
    # 山（奥）
    for key, fn, col, snow in (('s9', ev_h, (92, 98, 114), 0.70), ('s8', fuji_h, (40, 56, 82), 0.80)):
        o = A[key]; px0, _ = cam.P(o['x0'], 0); px1, _ = cam.P(o['x0'] + o['w'], 0)
        if px1 < 0 or px0 > W or o['h'] * cam.s < 0.8: continue
        xs = np.linspace(max(-10, px0), min(W + 10, px1), 500); wx = (xs - W / 2) / cam.s + cam.cx
        ys = [cam.P(0, fn(x - o['px']))[1] for x in wx]
        d.polygon([(xs[0], gy)] + list(zip(xs, ys)) + [(xs[-1], gy)], fill=col + (255,))
        sl = o['h'] * snow; pts = [(x, y) for x, y, w_ in zip(xs, ys, wx) if fn(w_ - o['px']) > sl]
        if len(pts) > 2: d.polygon(pts, fill=(235, 240, 248, 255))
    # 地面
    if gy < H:
        d.rectangle((0, gy, W, H), fill=(52, 66, 44, 255)); d.rectangle((0, gy, W, gy + 3), fill=(90, 110, 70, 255))
    for key in ['s1', 's2', 's3', 's4', 's5', 's6', 's7']:
        o = A[key]; x0, yb = cam.P(o['x0'], 0); wp = o['w'] * cam.s; hp = o['h'] * cam.s
        if x0 > W or x0 + wp < 0: continue
        if max(wp, hp) < 1.2: continue
        if o['spr']: blit(im, spr(o['spr']), x0 + wp / 2, yb - hp / 2, wp, 1.0, hp)
        else: human(ImageDraw.Draw(im, 'RGBA'), x0 + wp / 2, yb, hp)
    if labels:
        for key in ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8', 's9']:
            if key == cur: continue
            o = A[key]; hp = o['h'] * cam.s
            if 'mount' in o: x, y = cam.P(o['px'], o['h'])
            else: x, y = cam.P(o['x0'] + o['w'] / 2, o['h'])
            if 12 < hp < 700 and -50 < x < W + 50 and 30 < y < H: label(im, x, y - 26, o['lab'], la * min(1, (hp - 12) / 20), 26)
    return im
# ================= ワールドC（宇宙） =================
R_E = 6371 * KM
JAPAN = (-740 * KM, 4149 * KM); JW, JH = 1560 * KM, 1340 * KM; FUJI_C = (-605 * KM, 3895 * KM)
MOONCOPY = (-740 * KM, 8500 * KM); R_M = 1737 * KM
MOON_AVG = (-384400 * KM, 0.0); MOON_APO = (-405500 * KM, 0.0)
R_J = 69911 * KM; JUP = (R_E + 15000 * KM + R_J, 0.0)
R_S = 696340 * KM; SUN = (JUP[0] + R_J + 150000 * KM + R_S, 0.0)
R_B = 764 * 696340 * KM; BET_SIDE = (SUN[0] + R_S + 2.0e10 + R_B, 0.0)
PROX = (SUN[0] + 4.246 * LY * math.cos(0.12), 4.246 * LY * math.sin(0.12))
MW_D = 1.0e5 * LY; MW_SPR_W = MW_D / 0.80; MW_C = (SUN[0], 2.6e4 * LY)
M31 = (MW_C[0] + 2.5e6 * LY * math.cos(0.30), MW_C[1] + 2.5e6 * LY * math.sin(0.30)); M31_W = 2.6e5 * LY
R_U = 4.65e10 * LY
PLANETS = [('水星', 4879, (170, 165, 160)), ('金星', 12104, (225, 200, 150)), ('火星', 6779, (200, 110, 70)), ('木星', 139820, None), ('土星', 116460, (215, 190, 140)), ('天王星', 50724, (160, 215, 225)), ('海王星', 49244, (90, 130, 230))]
ORBITS = [('水星', 0.387), ('金星', 0.723), ('地球', 1.0), ('火星', 1.524), ('木星', 5.203), ('土星', 9.537), ('天王星', 19.19), ('海王星', 30.07)]
_ST = []
def stars():
    if not _ST:
        for seed in (1, 2):
            rng = np.random.default_rng(seed); a = np.zeros((H, W, 3), np.float32); n = 1400
            xs = rng.integers(0, W, n); ys = rng.integers(0, H, n); b = rng.random(n) ** 3
            for x, y, v in zip(xs, ys, b):
                c = 90 + 165 * v; a[y, x] = (c, c, min(255, c * 1.08))
                if v > 0.6 and 0 < x < W - 1 and 0 < y < H - 1: a[y, x - 1] = a[y, x + 1] = a[y - 1, x] = a[y + 1, x] = (c * 0.5,) * 3
            _ST.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return _ST
def starfield(V):
    base = np.full((H, W, 3), (2, 3, 8), np.uint8); lv = math.log10(V)
    for j, st in enumerate(stars()):
        p = (lv * 0.45 + j * 0.5) % 1.0; z = 2 ** p; a = math.sin(math.pi * p) * 0.95
        bw, bh = W / z, H / z; r = st.resize((W, H), Image.BILINEAR, box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2))
        base = np.maximum(base, (np.asarray(r) * a).astype(np.uint8))
    return Image.fromarray(base)
def circle(d, cam, c, r, col, a, width=2, dash=False):
    x, y = cam.P(*c); rp = r * cam.s
    if rp < 2 or rp > 40000: return
    if dash:
        n = int(min(180, max(24, rp / 6)))
        for i in range(0, n, 2):
            a0, a1 = 360 * i / n, 360 * (i + 1) / n; d.arc((x - rp, y - rp, x + rp, y + rp), a0, a1, fill=col + (int(255 * a),), width=width)
    else: d.ellipse((x - rp, y - rp, x + rp, y + rp), outline=col + (int(255 * a),), width=width)
def planet_disc(im, x, y, rp, col, a=1.0):
    if rp < 0.6: return
    d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - rp, y - rp, x + rp, y + rp), fill=col + (int(255 * a),))
    if rp > 6: d.ellipse((x - rp * 0.55, y - rp * 0.75, x + rp * 0.25, y - rp * 0.05), fill=(255, 255, 255, int(40 * a)))
_BT = None
def betel_spr():
    global _BT
    if _BT is None:
        n = 900; yy, xx = np.mgrid[0:n, 0:n]; r = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / (n / 2)
        rng = np.random.default_rng(9); noise = np.asarray(Image.fromarray((rng.random((40, 40)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
        limb = np.clip(1 - r, 0, 1) ** 0.4; v = (0.55 + 0.45 * noise) * (0.35 + 0.65 * limb)
        rgb = np.dstack([255 * np.clip(v * 1.25, 0, 1), 255 * np.clip(v * 0.62, 0, 1), 255 * np.clip(v * 0.25, 0, 1)])
        al = np.clip((1.0 - r) * 60, 0, 1) * 255; glow = 0 * r
        im = Image.fromarray(np.dstack([rgb, np.maximum(al, glow)]).astype(np.uint8), 'RGBA'); im.save(PH + 'betel.png')
        _BT = spr('betel.png')
    return _BT
CURNAME = {'s10': '日本', 'm11': '月', 's11': '地球', 's12': '木星', 's13': '太陽', 's14': 'ベテルギウス', 's17': '天の川銀河', 's18': 'アンドロメダ銀河', 's19': '観測できる宇宙'}
def renderC(cam, st, cur=None, labels=True, la=1.0):
    cur = CURNAME.get(cur, cur)
    """st：動く物の状態（時間で変わる）。moon_copy(0..1 → 本物へ)、moon_apo、planets(0..7)、bet_move(0..1)、bet_ghost、orbits(0..1)、prox(0..1)"""
    im = starfield(cam.V); d = ImageDraw.Draw(im, 'RGBA'); L = []
    def ob(name, c, rad, sp=None, col=None, a=1.0, lab=True, lab_t=None):
        x, y = cam.P(*c); rp = rad * cam.s
        if x + rp < -50 or x - rp > W + 50 or y + rp < -50 or y - rp > H + 50: return
        if sp and rp > 4 * W: a = a * max(0.0, 1 - (rp - 4 * W) / (6 * W))
        if a <= 0.01: return
        if sp and rp >= 1.0: blit(im, sp, x, y, 2 * rp, a)
        elif col and rp >= 0.6: planet_disc(im, x, y, rp, col, a)
        if rp < 2.0 and col: dot(im, x, y, 2.2, col, a)
        if lab and labels and name != cur: L.append((x, y - max(rp, 3) - 24, lab_t or name, rp, a))
    # 宇宙の全体
    x, y = cam.P(*MW_C); rp = R_U * cam.s
    if rp > 3:
        if rp < 10 * W: blit(im, spr('hudf_c.png'), x, y, 2 * rp, min(1, rp / 40) * st.get('univ', 1.0) * max(0.0, 1 - (rp - 4 * W) / (6 * W)))
        L.append((x, y - rp - 30, '観測できる宇宙', rp, st.get('univ', 1.0))) if cur != '観測できる宇宙' else None
    # 銀河
    rp = M31_W / 2 * cam.s
    if rp > 1: ob('アンドロメダ銀河', M31, M31_W / 2, spr('m31.png'), (190, 200, 255))
    else: ob('アンドロメダ銀河', M31, M31_W / 2, None, (190, 200, 255))
    ob('天の川銀河', MW_C, MW_SPR_W / 2, spr('mw.png'), (200, 210, 255), lab_t='天の川銀河')
    # 太陽系の軌道
    oa = st.get('orbits', 0.0)
    if oa > 0:
        for nm, au in ORBITS:
            circle(d, cam, SUN, au * AU, (120, 170, 230) if nm != '地球' else CY, oa * 0.8, 2)
            x, y = cam.P(SUN[0] + au * AU * 0.7071, au * AU * 0.7071)
            if 0 < x < W and 0 < y < H and au * AU * cam.s > 40 and nm in st.get('orbit_labels', ()): L.append((x + 10, y - 16, nm, 30, oa))
    if st.get('belt', 0) > 0:
        x, y = cam.P(*SUN); r0, r1 = 2.2 * AU * cam.s, 3.3 * AU * cam.s
        if 4 < r1 < 20000: d.ellipse((x - r1, y - r1, x + r1, y + r1), outline=(200, 190, 170, int(90 * st['belt'])), width=max(2, int(r1 - r0)))
    # 近い星
    if st.get('prox', 0) > 0:
        x0, y0 = cam.P(*SUN); x1, y1 = cam.P(*PROX)
        if abs(x1 - x0) > 20: d.line((x0, y0, x0 + (x1 - x0) * st['prox'], y0 + (y1 - y0) * st['prox']), fill=(255, 200, 150, 200), width=3)
    ob('プロキシマ・ケンタウリ', PROX, 0.154 * R_S, None, (255, 120, 90), st.get('proxa', 0.0) if st.get('proxa') is not None else 1.0)
    # ベテルギウス
    bm = st.get('bet_move', 0.0); bc = (BET_SIDE[0] + (SUN[0] - BET_SIDE[0]) * ease(bm), 0.0)
    ba = st.get('bet_a', 1.0)
    if ba > 0: ob('ベテルギウス', bc, R_B, betel_spr(), (255, 140, 60), ba)
    if st.get('bet_ghost', 0) > 0: circle(d, cam, SUN, R_B, (255, 150, 80), st['bet_ghost'], 3, dash=True)
    # 太陽
    ob('太陽', SUN, R_S, spr('sun.png'), (255, 200, 90), 1.0)
    # 惑星の列（地球と月のすき間）
    npl = st.get('planets', 0.0)
    if npl > 0:
        x = -R_E
        for i, (nm, dkm, col) in enumerate(PLANETS):
            a = max(0.0, min(1.0, npl - i)) * st.get('pl_a', 1.0); r = dkm * KM / 2; c = (x - r, 0.0); x -= 2 * r
            if a <= 0: continue
            px, py = cam.P(*c)
            if col is None: blit(im, spr('jup.png'), px, py, 2 * r * cam.s, a)
            else: planet_disc(im, px, py, r * cam.s, col, a)
            if r * cam.s > 2.5 and labels: L.append((px, py + r * cam.s + 30 + (i % 2) * 34, nm, 40, a))
    ob('木星', JUP, R_J, spr('jup.png'), (230, 200, 160), st.get('jup_a', 1.0))
    # 月
    mc = st.get('moon', 0.0); mp = st.get('moon_apo', 0.0)
    true = (MOON_AVG[0] + (MOON_APO[0] - MOON_AVG[0]) * ease(mp), 0.0)
    pos = (MOONCOPY[0] + (true[0] - MOONCOPY[0]) * ease(mc), MOONCOPY[1] + (true[1] - MOONCOPY[1]) * ease(mc))
    if st.get('moon_a', 1.0) > 0: ob('月', pos, R_M, spr('moon.png'), (200, 200, 200), st.get('moon_a', 1.0))
    # 地球と日本
    ob('地球', (0.0, 0.0), R_E, spr('earth.png'), (90, 150, 230))
    ja = st.get('japan', 0.0)
    if ja > 0:
        x, y = cam.P(*JAPAN); blit(im, spr('japan_f.png'), x, y, JW * cam.s, ja, JH * cam.s)
    if st.get('japan_ring', 0) > 0:
        x, y = cam.P(*JAPAN); rp = max(12, 900 * KM * cam.s); dd = ImageDraw.Draw(im, 'RGBA')
        dd.ellipse((x - rp, y - rp, x + rp, y + rp), outline=ACC + (int(255 * st['japan_ring']),), width=4); L.append((x - rp - 60, y - 10, '日本', 30, st['japan_ring']))
    if cur == '観測できる宇宙':
        x, y = cam.P(*MW_C); dd = ImageDraw.Draw(im, 'RGBA'); dd.ellipse((x - 14, y - 14, x + 14, y + 14), outline=ACC + (220,), width=3); L.insert(0, (x, y - 40, 'ここに 天の川銀河（小さすぎて見えない）', 100, 1.0))
    if labels:
        keep = []
        for x, y, t, rp, a in L:
            if rp < 2 and t not in ('太陽', '天の川銀河', 'アンドロメダ銀河', 'プロキシマ・ケンタウリ'): continue
            if rp < 2 and t == '太陽' and cam.V > 1e15: t = 'ここに 太陽'
            if t == 'プロキシマ・ケンタウリ' and cam.V > 5e17: continue
            if t == 'アンドロメダ銀河' and cur == '観測できる宇宙': continue
            if any(abs(x - x2) < 120 and abs(y - y2) < 30 for x2, y2, *_ in keep): continue
            keep.append((x, y, t, rp, a))
        for x, y, t, rp, a in keep:
            if 30 < y < H - 120 and -40 < x < W + 40 and rp < 600: label(im, x, y, t, a * la, 26)
    return im
