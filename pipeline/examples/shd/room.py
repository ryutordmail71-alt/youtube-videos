"""あなたの部屋（横から見た断面）。震度ごとに揺らし、気象庁の解説表の文に合わせて物を動かす。
動きの大きさはイメージ（実際の揺れ幅ではない）。"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
RW, RH, FY = 1220, 860, 760   # 部屋の絵の大きさ、床の高さ
WOOD = (150, 108, 68); WOOD2 = (118, 84, 54); WOOD3 = (100, 72, 48)
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
# ---------- 背景（壁・床・窓）----------
_BG = None
def background():
    global _BG
    if _BG is not None: return _BG
    yy = np.linspace(0, 1, FY)[:, None]
    wall = np.zeros((RH, RW, 3), np.float32)
    top = np.array((70, 66, 70), np.float32); bot = np.array((104, 94, 84), np.float32)
    wall[:FY] = top * (1 - yy[..., None]) + bot * yy[..., None]
    xx = np.linspace(-1, 1, RW)[None, :, None]; wall[:FY] *= (1 - 0.18 * xx[0] ** 2)[None, :, :] if False else 1
    fl = np.zeros((RH - FY, RW, 3), np.float32) + np.array((96, 70, 48), np.float32)
    wall[FY:] = fl
    im = Image.fromarray(np.clip(wall, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x in range(-200, RW + 200, 150): d.line((x, FY, x - 120, RH), fill=(80, 58, 40), width=3)   # 床の板
    d.rectangle((0, FY - 14, RW, FY), fill=(70, 52, 38))          # 幅木
    d.rectangle((0, 0, RW, 16), fill=(52, 50, 56))                 # 天井
    # 窓（夜の東京の写真）
    x0, y0, x1, y1 = 640, 110, 880, 370
    ph = R.photo('tt.jpg', x1 - x0, y1 - y0, bright=0.95, blue=0.15, over=1.6)
    im.paste(ph.crop((int(ph.width * 0.25), int(ph.height * 0.2), int(ph.width * 0.25) + x1 - x0, int(ph.height * 0.2) + y1 - y0)), (x0, y0))
    d.rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), outline=(210, 205, 196), width=10); d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=(210, 205, 196), width=8)
    d.rectangle((x0 - 24, y1 + 10, x1 + 24, y1 + 22), fill=(200, 194, 184))
    _BG = im; return im
# ---------- 家具の絵（RGBA）----------
def _tansu():
    w, h = 170, 390; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=WOOD + (255,), outline=(70, 50, 32, 255), width=4)
    d.rectangle((10, 10, w - 11, 150), fill=WOOD2 + (255,), outline=(70, 50, 32, 255), width=3)
    d.line((w / 2, 10, w / 2, 150), fill=(70, 50, 32, 255), width=3)
    for i in range(4):
        y = 162 + i * 55; d.rectangle((10, y, w - 11, y + 48), fill=WOOD2 + (255,), outline=(70, 50, 32, 255), width=3)
        d.rounded_rectangle((w / 2 - 18, y + 19, w / 2 + 18, y + 29), 4, fill=(210, 180, 110, 255))
    d.rectangle((0, h - 12, w - 1, h - 1), fill=(80, 58, 38, 255))
    return im
def _cupboard():
    w, h = 170, 360; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=WOOD3 + (255,), outline=(60, 44, 30, 255), width=4)
    d.rectangle((10, 10, w - 11, 236), fill=(40, 46, 58, 255))
    for y in (82, 158): d.rectangle((10, y, w - 11, y + 6), fill=WOOD2 + (255,))
    d.rectangle((10, 246, w - 11, h - 12), fill=WOOD2 + (255,), outline=(60, 44, 30, 255), width=3); d.line((w / 2, 246, w / 2, h - 12), fill=(60, 44, 30, 255), width=3)
    return im
def _shelf():
    w, h = 110, 290; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=WOOD + (255,), outline=(70, 50, 32, 255), width=4)
    d.rectangle((8, 8, w - 9, h - 9), fill=(64, 48, 34, 255))
    for y in (96, 190): d.rectangle((8, y, w - 9, y + 6), fill=WOOD + (255,))
    return im
def _tvstand():
    w, h = 240, 100; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=(60, 60, 66, 255), outline=(30, 30, 34, 255), width=3); d.line((w / 2, 8, w / 2, h - 8), fill=(30, 30, 34, 255), width=3)
    return im
def _tv():
    w, h = 200, 140; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, 120), fill=(14, 14, 18, 255)); d.rectangle((8, 8, w - 9, 112), fill=(30, 40, 62, 255))
    d.polygon([(20, 22), (70, 22), (30, 70)], fill=(48, 60, 88, 255))
    d.rectangle((w / 2 - 12, 120, w / 2 + 12, 132), fill=(20, 20, 24, 255)); d.rectangle((w / 2 - 50, 132, w / 2 + 50, 139), fill=(20, 20, 24, 255))
    return im
def _vase():
    w, h = 44, 70; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 18, w - 3, h - 2), fill=(70, 140, 170, 255)); d.rectangle((14, 0, 30, 26), fill=(70, 140, 170, 255)); d.ellipse((10, 12, 20, 40), fill=(130, 200, 220, 255))
    return im
def _figure():
    w, h = 30, 56; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((4, h - 8, w - 5, h - 1), fill=(90, 80, 70, 255)); d.polygon([(w / 2, 2), (w - 4, h - 8), (4, h - 8)], fill=(220, 200, 150, 255))
    return im
SPR = {}
def spr():
    if not SPR:
        SPR.update(tansu=_tansu(), cup=_cupboard(), shelf=_shelf(), stand=_tvstand(), tv=_tv(), vase=_vase(), fig=_figure())
        rng = random.Random(5); books = []
        for row, yb in enumerate((96, 190, 282)):
            x = 10
            while x < 92:
                bw = rng.randint(10, 17); bh = rng.randint(58, 80)
                c = rng.choice([(180, 70, 60), (60, 110, 160), (210, 170, 80), (90, 140, 90), (200, 200, 190), (140, 90, 150)])
                books.append((x, yb - bh, bw, bh, c, row)); x += bw + 1
        SPR['books'] = books
        dishes = []
        for row, yb in enumerate((82, 158, 236)):
            for j in range(5):
                kind = 'plate' if row < 2 else 'cup'
                dishes.append((18 + j * 28, yb, kind, row))
        SPR['dishes'] = dishes
    return SPR
# 置き場所（部屋の座標、各家具の左下）
POS = dict(tansu=(40, FY), cup=(905, FY), shelf=(1090, FY), stand=(640, FY), tv=(660, FY - 100), vase=(968, FY - 360), fig=(838, FY - 100))
def put(room, im, x, y, ang=0.0, piv=None, alpha=1.0):
    """im の左下を (x, y) に置く。ang（度、反時計回り）で piv（im 内の点）を中心に回す"""
    w, h = im.size
    if abs(ang) < 0.05:
        if alpha < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
        room.paste(im, (int(round(x)), int(round(y - h))), im); return
    px, py = piv if piv else (w / 2, h)
    S = int(math.hypot(w, h)) * 2 + 4; L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); L.paste(im, (int(S / 2 - px), int(S / 2 - py)))
    L = L.rotate(ang, resample=Image.BICUBIC, center=(S / 2, S / 2))
    if alpha < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    gx = x + px; gy = y - h + py
    room.paste(L, (int(round(gx - S / 2)), int(round(gy - S / 2))), L)
def fall_ang(t, t0, dur=0.7, to=-90.0):
    """t0 から倒れ始め、dur 秒で to 度に。最後に小さくはねる"""
    u = (t - t0) / dur
    if u <= 0: return 0.0
    if u < 1: return to * u * u
    k = (u - 1) * 6; return to * (1 - 0.06 * math.exp(-k) * abs(math.sin(k * 2.5)))
def drop(t, t0, y0, y1, g=2600.0):
    """t0 に y0 から落ちて y1 で止まる。戻り値 (y, 落ちたか)"""
    if t <= t0: return y0, False
    y = y0 + 0.5 * g * (t - t0) ** 2
    return (y, False) if y < y1 else (y1, True)
# ---------- 1コマ ----------
def draw(t, cfg):
    """cfg: amp(px), lamp(度), rattle(px), ev={名前: 時刻}。t は場面の中の時間"""
    S = spr(); room = background().convert('RGBA').copy(); d = ImageDraw.Draw(room)
    amp = cfg.get('amp', 0); ev = cfg.get('ev', {}); t0 = cfg.get('start', 0.0)
    on = ease((t - t0) / 1.2); sh = math.sin(2 * math.pi * 2.1 * t) * 0.7 + math.sin(2 * math.pi * 3.3 * t + 1) * 0.3
    jit = lambda k: (math.sin(2 * math.pi * 7.3 * t + k * 1.7) * cfg.get('rattle', 0) * on)
    ccx, ccy = 545, 150; d.ellipse((ccx - 46, ccy - 46, ccx + 46, ccy + 46), fill=(235, 232, 222, 255), outline=(60, 50, 40, 255), width=6)
    for k in range(12): a_ = k * math.pi / 6; d.line((ccx + 36 * math.sin(a_), ccy - 36 * math.cos(a_), ccx + 41 * math.sin(a_), ccy - 41 * math.cos(a_)), fill=(60, 60, 60, 255), width=3)
    hm = 2 * math.pi * (10 / 12 + t / 3600); mm = 2 * math.pi * (0.1 + t / 600); ss = 2 * math.pi * (t / 60)
    d.line((ccx, ccy, ccx + 22 * math.sin(hm), ccy - 22 * math.cos(hm)), fill=(40, 40, 40, 255), width=5); d.line((ccx, ccy, ccx + 33 * math.sin(mm), ccy - 33 * math.cos(mm)), fill=(40, 40, 40, 255), width=3)
    d.line((ccx, ccy, ccx + 36 * math.sin(ss), ccy - 36 * math.cos(ss)), fill=(200, 60, 50, 255), width=2)
    # ランプ（振り子）
    la = math.radians(cfg.get('lamp', 0) * on * math.sin(2 * math.pi * 0.75 * t))
    lx, ly = 420, 16; Lc = 210; ex = lx + Lc * math.sin(la); ey = ly + Lc * math.cos(la)
    d.line((lx, ly, ex, ey), fill=(30, 30, 30, 255), width=4)
    shade = [(ex + dx * math.cos(la) + dy * math.sin(la), ey - dx * math.sin(la) + dy * math.cos(la)) for dx, dy in ((-18, 0), (18, 0), (60, 60), (-60, 60))]
    gl = Image.new('RGBA', room.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((ex - 160, ey - 40, ex + 160, ey + 260), fill=(255, 220, 160, 40))
    room.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(room)
    d.polygon(shade, fill=(235, 210, 160, 255)); d.ellipse((ex - 14, ey + 44, ex + 14, ey + 72), fill=(255, 245, 210, 255))
    # タンス
    tx, ty = POS['tansu']; ang = 0; dx = 0; dy = 0
    if 'tansu_slide' in ev: dx += cfg.get('slide', 24) * ease((t - ev['tansu_slide']) / 1.5) + (2 * math.sin(2 * math.pi * 2.1 * t) if t > ev['tansu_slide'] else 0)
    if 'tansu_rock' in ev and t > ev['tansu_rock'] and 'tansu_fall' not in ev: ang = -4 * abs(math.sin(2 * math.pi * 1.0 * t)) * on
    if 'tansu_fly' in ev:
        u = (t - ev['tansu_fly'])
        if u > 0:
            hop = max(0.0, math.sin(min(u, 0.9) / 0.9 * math.pi)) * 70; dy -= hop; dx += 90 * ease(u / 0.9)
    if 'tansu_fall' in ev:
        ang = fall_ang(t, ev['tansu_fall'], cfg.get('fall_dur', 0.75))
    put(room, S['tansu'], tx + dx, ty + dy, ang, piv=(170, 390))
    # テレビ台とテレビ
    put(room, S['stand'], POS['stand'][0], POS['stand'][1])
    tvx, tvy = POS['tv']; tang = 0; tdx = jit(3) * 0.4; tdy = 0
    if 'tv_fall' in ev and t > ev['tv_fall']:
        u = t - ev['tv_fall']; tang = -14 * ease(u / 0.3) + 6 * ease((u - 0.35) / 0.2); y, landed = drop(t, ev['tv_fall'] + 0.12, 0, 150); tdy = y; tdx = -30 * ease(u / 0.5)
    put(room, S['tv'], tvx + tdx, tvy + tdy, tang, piv=(0, 140))
    # 置物（テレビ台の上）
    fx, fy = POS['fig']; fa = 0; fdy = 0
    if 'fig_fall' in ev and t > ev['fig_fall']:
        fa = -90 * ease((t - ev['fig_fall']) / 0.35)
        if 'fig_floor' in ev: y, _ = drop(t, ev['fig_floor'], 0, 100); fdy = y
    put(room, S['fig'], fx + jit(5) * 0.5, fy + fdy, fa, piv=(26, 56))
    # 食器だな
    cx, cy = POS['cup']; cdx = 0; cang = 0
    if 'cup_slide' in ev: cdx += cfg.get('cslide', 14) * ease((t - ev['cup_slide']) / 1.5)
    if 'cup_tilt' in ev: cang = -cfg.get('ctilt', 9) * ease((t - ev['cup_tilt']) / 0.6)
    cupL = Image.new('RGBA', (170, 360), (0, 0, 0, 0)); cupL.alpha_composite(S['cup'])
    cd = ImageDraw.Draw(cupL); nfall = cfg.get('dish_fall', 0); tdish = ev.get('dish', 1e9); fallen = []
    for i, (x, yb, kind, row) in enumerate(S['dishes']):
        k = i * 7 % len(S['dishes'])
        if k < nfall and t > tdish + (k % 6) * 0.35: fallen.append((i, x, yb, kind, row, tdish + (k % 6) * 0.35)); continue
        j = jit(i)
        if kind == 'plate': cd.ellipse((x - 11 + j, yb - 52, x + 11 + j, yb - 2), fill=(236, 236, 230, 255), outline=(170, 170, 170, 255), width=2)
        else: cd.rounded_rectangle((x - 10 + j, yb - 26, x + 10 + j, yb - 2), 4, fill=(236, 230, 220, 255))
    gl = Image.new('RGBA', (150, 226), (190, 220, 240, 36)); cupL.alpha_composite(gl, (10, 10))
    ImageDraw.Draw(cupL).line((85, 10, 85, 236), fill=(60, 44, 30, 255), width=3)
    put(room, cupL, cx + cdx, cy, cang, piv=(0, 360))
    # 落ちた食器（床へ）
    for n_, (i, x, yb, kind, row, tf) in enumerate(fallen):
        sx = cx + cdx + x - 40 - (n_ % 4) * 26; y0 = cy - 360 + yb
        y, landed = drop(t, tf, y0, FY - 8 - (n_ % 3) * 5)
        xx = sx - min(1.0, (t - tf) / 0.6) * (30 + 20 * (n_ % 3))
        if kind == 'plate':
            if landed: d.ellipse((xx - 24, y - 8, xx + 24, y + 4), fill=(236, 236, 230, 255), outline=(170, 170, 170, 255), width=2)
            else: d.ellipse((xx - 12, y - 46, xx + 12, y), fill=(236, 236, 230, 255), outline=(170, 170, 170, 255), width=2)
        else: d.rounded_rectangle((xx - 10, y - 22, xx + 10, y), 4, fill=(236, 230, 220, 255))
    # 花びん（食器だなの上）
    vx, vy = POS['vase']; va = 0; vdy = 0; vdx = cdx
    if 'vase_fall' in ev and t > ev['vase_fall']:
        u = t - ev['vase_fall']; va = 90 * ease(u / 0.35); vdx += -60 * ease(u / 0.6); y, _ = drop(t, ev['vase_fall'] + 0.3, 0, 360 - 12); vdy = y
    put(room, S['vase'], vx + vdx + jit(9) * 0.5, vy + vdy, va, piv=(0, 70))
    # 本だな
    bx, by = POS['shelf']; bdx = cfg.get('bslide', 0) * ease((t - ev.get('shelf_slide', 1e9)) / 1.5)
    shL = S['shelf'].copy(); sd = ImageDraw.Draw(shL); nb = cfg.get('book_fall', 0); tb = ev.get('book', 1e9); bf = []
    for i, (x, y, bw, bh, c, row) in enumerate(S['books']):
        k = (i * 5) % len(S['books'])
        if k < nb and t > tb + (k % 7) * 0.3: bf.append((x, y, bw, bh, c, tb + (k % 7) * 0.3)); continue
        tilt = jit(i) * 0.3; sd.rectangle((x + tilt, y, x + bw + tilt, y + bh), fill=c + (255,))
    put(room, shL, bx + bdx, by)
    for n_, (x, y, bw, bh, c, tf) in enumerate(bf):
        X0 = bx + bdx + x; Y0 = by - 290 + y + bh
        yy, landed = drop(t, tf, Y0, FY - 4 - (n_ % 3) * 6); xx = X0 - min(1.0, (t - tf) / 0.5) * (40 + 18 * (n_ % 5))
        if landed: d.rectangle((xx - bh, yy - bw, xx, yy), fill=c + (255,))
        else: d.rectangle((xx, yy - bh, xx + bw, yy), fill=c + (255,))
    return room, amp * on * sh
