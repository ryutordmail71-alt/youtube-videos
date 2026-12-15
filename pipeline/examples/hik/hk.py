"""光る海（ミルキーシー）の回の共通部品：丸窓の中身（写真・白い海の絵・地図・細菌・ニンジン・広さ比べ）とHUD"""
import eng
from eng import *
from hz import draw_horse, overlay
import random, json

PJ = 'hikaru-umi/'
Z, K = 3, 13
GREEN = (140, 240, 122); BLUE = (170, 205, 255)
exec(open('/home/claude/hik/skparts.py').read())

# ---------- 地図（Natural Earth、パブリックドメイン）----------
_land = None
def land():
    global _land
    if _land is None:
        _land = []
        for ft in json.load(open('/home/claude/dl/land.geojson'))['features']:
            g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            for p in polys: _land.append(p)
    return _land

_mapc = {}
def world_map(view, size):
    """view=(lon0, lon1, lat0, lat1)"""
    key = (view, size)
    if key in _mapc: return _mapc[key]
    w, h = size; L0, L1, A0, A1 = view
    def P(lon, lat): return ((lon - L0) / (L1 - L0) * w, (A1 - lat) / (A1 - A0) * h)
    im = Image.new('RGB', size, (8, 22, 44)); d = ImageDraw.Draw(im)
    for i in range(0, w, 40):
        d.line((i, 0, i, h), fill=(12, 28, 52))
    for j in range(0, h, 40):
        d.line((0, j, w, j), fill=(12, 28, 52))
    for p in land():
        xs = [c[0] for c in p[0]]; ys = [c[1] for c in p[0]]
        if max(xs) < L0 - 5 or min(xs) > L1 + 5 or max(ys) < A0 - 5 or min(ys) > A1 + 5: continue
        d.polygon([P(*c) for c in p[0]], fill=(62, 70, 60), outline=(120, 130, 115))
    _mapc[key] = (im, P)
    return im, P

def glow_blob(im, cx, cy, rx, ry, k, t, col=(225, 245, 245)):
    """地図や衛星写真の上に、白く光る海の広がり（イメージ）"""
    w, h = im.size
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    rnd = random.Random(3)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.2, 0.6)
        x = cx + math.cos(a) * rx * r; y = cy + math.sin(a) * ry * r
        rr = rnd.uniform(0.35, 0.6)
        d.ellipse((x - rx * rr, y - ry * rr, x + rx * rr, y + ry * rr), fill=int(170 * k))
    m = m.filter(ImageFilter.GaussianBlur(max(4, rx * 0.25)))
    br = 0.85 + 0.15 * math.sin(t * 2.2)
    lay = Image.new('RGB', (w, h), tuple(int(c * br) for c in col))
    return Image.composite(lay, im, m)

def map_window(t, L, size):
    w, h = size; lt = t - L['t0']
    view = L['map']
    im, P = world_map(view, size)
    im = im.copy()
    for (lon, lat, rx, ry, k0) in L.get('blobs', []):
        k = ease(lt / 1.2) if L.get('grow') else 1
        x, y = P(lon, lat)
        im = glow_blob(im, x, y, rx * w * k0 * (0.4 + 0.6 * k), ry * w * k0 * (0.4 + 0.6 * k), k, t)
    d = ImageDraw.Draw(im)
    for it in L.get('labels', []):
        lon, lat, s = it[:3]; sz = it[3] if len(it) > 3 else w // 15
        col = it[4] if len(it) > 4 else (255, 255, 255)
        a = ease(lt / 0.3)
        if a > 0.05:
            d.text(P(lon, lat), s, font=font(sz), fill=col, anchor='mm', stroke_width=max(3, sz // 9), stroke_fill=(10, 20, 35))
    for (lon, lat) in L.get('pins', []):
        x, y = P(lon, lat); r = w * 0.025 * (1 + 0.25 * abs(math.sin(t * 4)))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 90, 80), width=max(4, w // 120))
        d.ellipse((x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35), fill=(255, 90, 80))
    if L.get('route'):
        (a0, b0), (a1, b1) = L['route']; x0, y0 = P(a0, b0); x1, y1 = P(a1, b1)
        u = ease(lt / 2.5); xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        d.line((x0, y0, xe, ye), fill=(255, 200, 120), width=max(5, w // 90))
        d.ellipse((xe - 12, ye - 12, xe + 12, ye + 12), fill=(255, 230, 180))
    return im

# ---------- 白く光る海の絵（イメージ）----------
_noise = {}
def noise_tex(w, h):
    if (w, h) not in _noise:
        rnd = np.random.default_rng(5)
        a = rnd.random((h // 8 + 2, w // 8 + 2)).astype(np.float32)
        im = Image.fromarray((a * 255).astype(np.uint8)).resize((w * 2, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
        _noise[(w, h)] = np.asarray(im).astype(np.float32) / 255
    return _noise[(w, h)]

_stars = {}
def sea_scene(t, L, size):
    """g＝海の光り方（0＝暗い海、1＝白い海）、ship＝船を描く、bow＝船の前の波を暗く、blue＝青くキラッと光る波（ふつうの光る海）"""
    w, h = size; lt = t - L['t0']
    g = L.get('g', 1.0)
    if isinstance(g, tuple): g = g[0] + (g[1] - g[0]) * ease(lt / 1.5)
    hz_ = int(h * 0.40)
    arr = np.zeros((h, w, 3), np.float32)
    yy = np.linspace(0, 1, hz_)[:, None]
    arr[:hz_] = (np.array([6, 10, 26]) * (1 - yy) + np.array([16, 24, 46]) * yy)[:, None, :] if False else 0
    sky = np.array([6, 10, 26], np.float32) * (1 - yy[..., None]) + np.array([20, 30, 54], np.float32) * yy[..., None]
    arr[:hz_] = sky
    # 海：手前ほど明るく見える面＋ゆっくり流れるもや
    n = noise_tex(w, h - hz_)
    off = int((t * 18) % w)
    nn = n[:, off:off + w]
    ys = np.linspace(0, 1, h - hz_)[:, None]
    base_dark = np.array([8, 16, 30], np.float32)
    milk = np.array([228, 250, 246], np.float32)
    k = np.clip((0.72 + 0.28 * ys) * (0.8 + 0.35 * nn), 0, 1) * g
    arr[hz_:] = base_dark * (1 - k[..., None]) + milk * k[..., None]
    # 地平線のあたりのぼんやりした光（空に少しにじむ）
    gl = np.exp(-((np.arange(hz_) - hz_) / (hz_ * 0.18)) ** 2)[:, None, None] * g
    arr[:hz_] = arr[:hz_] * (1 - gl * 0.6) + np.array([150, 190, 195], np.float32) * gl * 0.6
    if g < 0.3 and L.get('blue'):
        rnd = random.Random(int(t * 3))
        for _ in range(0): pass
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    if (w, h) not in _stars:
        rnd = random.Random(9); _stars[(w, h)] = [(rnd.random() * w, rnd.random() * hz_ * 0.95, rnd.uniform(1, 3)) for _ in range(120)]
    for (x, y, r) in _stars[(w, h)]:
        a = int(140 + 100 * math.sin(t * 1.5 + x))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))
    # 地平線の光
    d.rectangle((0, hz_ - 3, w, hz_ + 3), fill=(230, 245, 245, int(120 * g)))
    if L.get('blue'):  # ふつうの光る海：波の線が青く一瞬光る
        for i in range(7):
            ph = (lt * 0.9 + i * 0.37) % 1.4
            if ph < 0.6:
                a = int(255 * (1 - ph / 0.6))
                y = hz_ + (h - hz_) * (0.25 + i * 0.1)
                pts = [(x, y + 10 * math.sin(x * 0.02 + i)) for x in range(0, w + 20, 20)]
                d.line(pts, fill=(60, 200, 255, a), width=8 + i)
    if L.get('ship'):
        sx = w * 0.5 + 20 * math.sin(t * 0.6); sy = h * 0.74 + 6 * math.sin(t * 1.3)
        s = w / 800
        if L.get('bow'):  # 船の前の波だけ暗い
            bw = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(bw)
            bd.polygon([(sx - 60 * s, sy - 10 * s), (sx + 60 * s, sy - 10 * s), (sx + 230 * s, sy - 120 * s), (sx - 230 * s, sy - 120 * s)], fill=int(160 * min(1, lt / 0.8)))
            bw = bw.filter(ImageFilter.GaussianBlur(18 * s))
            img = Image.composite(Image.new('RGB', (w, h), (20, 34, 50)), img, bw); d = ImageDraw.Draw(img, 'RGBA')
        # 船（後ろ姿のシルエット）
        hull = [(sx - 95 * s, sy), (sx + 95 * s, sy), (sx + 70 * s, sy + 80 * s), (sx - 70 * s, sy + 80 * s)]
        d.polygon(hull, fill=(14, 18, 26, 255))
        d.rectangle((sx - 55 * s, sy - 70 * s, sx + 55 * s, sy), fill=(18, 22, 32, 255))
        d.rectangle((sx - 30 * s, sy - 120 * s, sx + 30 * s, sy - 70 * s), fill=(20, 24, 34, 255))
        d.line((sx, sy - 120 * s, sx, sy - 190 * s), fill=(20, 24, 34, 255), width=int(6 * s))
        for i in range(4):
            d.rectangle((sx - 45 * s + i * 25 * s, sy - 50 * s, sx - 35 * s + i * 25 * s, sy - 40 * s), fill=(255, 210, 140, 230))
        a = 150 + 100 * math.sin(t * 5)
        d.ellipse((sx - 5 * s, sy - 195 * s, sx + 5 * s, sy - 185 * s), fill=(255, 80, 80, int(a)))
    if not L.get('noimg'):
        d.text((w / 2, h * 0.955), 'イメージ', font=font(max(20, w // 32)), fill=(60, 80, 90, 230) if g > 0.5 else (220, 230, 235, 230), anchor='mm')
    return img

# ---------- 細菌がそろって光る（クオラムセンシング、イメージ）----------
_dots = [(random.Random(i).random(), random.Random(i * 7 + 1).random()) for i in range(400)]
def qs_scene(t, L, size):
    w, h = size; lt = t - L['t0']
    img = Image.new('RGB', size, (6, 12, 22)); d = ImageDraw.Draw(img)
    stage = L.get('qs', 1)
    n = {1: 3, 2: 400}[stage] if stage < 3 else 400
    if stage == 2: n = int(3 + 397 * ease(lt / 2.0))
    lit = stage == 3 or (stage == 2 and lt > 2.2)
    for i in range(n):
        x = w * (0.12 + 0.76 * _dots[i][0]) + 6 * math.sin(t * 2 + i); y = h * (0.15 + 0.7 * _dots[i][1]) + 6 * math.cos(t * 1.7 + i)
        r = w * (0.035 if n < 10 else 0.012)
        if lit:
            d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=(40, 110, 110))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 255, 245))
        else:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(70, 90, 100))
    if lit:
        img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(14)), 0.4)
        d = ImageDraw.Draw(img)
    lab = {1: '1匹だけ…光らない', 2: '集まってくると…', 3: 'そろって光る！'}[stage]
    if stage == 2 and lit: lab = 'そろって光る！'
    text_c(d, (w / 2, h * 0.8), lab, int(w * 0.07), fill=(220, 255, 245) if lit else (190, 200, 210), stroke=8)
    d.text((w / 2, h * 0.06), 'イメージ', font=font(max(20, w // 32)), fill=(200, 210, 220), anchor='mm')
    return img

# ---------- ニンジン（天丼）----------
def carrot(d, x, y, s, rot=0):
    pts = [(-0.18, -0.5), (0.18, -0.5), (0, 0.55)]
    ca, sa_ = math.cos(rot), math.sin(rot)
    P = [(x + (px * ca - py * sa_) * s, y + (px * sa_ + py * ca) * s) for px, py in pts]
    d.polygon(P, fill=(255, 140, 40), outline=(190, 90, 20))
    for k in (-1, 0, 1):
        lx, ly = x + (k * 0.12 * ca + 0.62 * sa_) * s, y + (k * 0.12 * sa_ - 0.62 * ca) * s
        d.line((x + 0.5 * sa_ * s, y - 0.5 * ca * s, lx, ly), fill=(60, 170, 60), width=max(2, int(s * 0.07)))
_rc = random.Random(4)
carrots = [(_rc.uniform(-0.42, 0.42), _rc.uniform(-0.42, 0.42), _rc.uniform(0, 6.28), _rc.uniform(0.06, 0.11)) for _ in range(70)]
def carrot_scene(t, L, size, base):
    w, h = size; lt = t - L['t0']
    img = Image.blend(base, Image.new('RGB', size, (20, 25, 40)), 0.55); d = ImageDraw.Draw(img)
    if L['carrot'] == 'up':
        n = min(len(carrots), int(lt * 40))
        for (cx, cy, rot, s) in carrots[:n]: carrot(d, w / 2 + cx * w, h / 2 + cy * h, s * w, rot + t)
        text_c(d, (w / 2, h * 0.18), f'{n * 7}本…', int(w * 0.11), fill=(255, 170, 70), stroke=10)
    else:
        for (cx, cy, rot, s) in carrots:
            yy = h / 2 + cy * h + 1100 * max(0, lt - 0.1) ** 2
            if yy < h + 100: carrot(d, w / 2 + cx * w, yy, s * w, rot)
    return img

# ---------- 広さ比べ（面積に比例した四角）----------
def area_scene(t, L, size):
    w, h = size; lt = t - L['t0']
    img = Image.new('RGB', size, (8, 16, 30)); d = ImageDraw.Draw(img)
    rows = L['areas']; mx = max(r[1] for r in rows)
    base = h * 0.68; side_max = w * 0.42
    n = len(rows)
    for i, (lab_, v, txt, col) in enumerate(rows):
        k = ease(min(1, max(0, (lt - i * 0.5) / 0.6)))
        sd = side_max * math.sqrt(v / mx) * k
        cx = w * (0.30 + 0.40 * i) if n == 2 else w / 2
        d.rectangle((cx - sd / 2, base - sd, cx + sd / 2, base), fill=col)
        if k > 0.5:
            text_c(d, (cx, base - sd - w * 0.05), txt, int(w * 0.06), fill='white', stroke=6)
            text_c(d, (cx, base + w * 0.06), lab_, int(w * 0.05), fill=(210, 220, 235), stroke=5)
    return img

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']
    if 'map' in L: im = map_window(t, L, size)
    elif 'sea' in L: im = sea_scene(t, L, size)
    elif 'qs' in L: im = qs_scene(t, L, size)
    elif 'areas' in L: im = area_scene(t, L, size)
    else:
        im = photo(PJ + L.get('img', 'andaman.jpg'), size, lt, L.get('zoom', (1.0, 1.10)), 6, L.get('focus', (0.5, 0.5)))
        if L.get('dark'): im = Image.blend(im, Image.new('RGB', size, (0, 0, 0)), L['dark'])
    if 'carrot' in L:
        im = carrot_scene(t, L, size, im)
    fx = L.get('fx')
    if fx == 'count':
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        fx_count(d, w, h, t, L)
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    if L.get('note'):
        d = ImageDraw.Draw(im)
        text_c(d, (w / 2, h * 0.87), L['note'], max(22, w // 32), fill=(225, 230, 235), stroke=4)
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

# ---------- HUD：あなたの船の時計と距離 ----------
def hud_state(lines, t):
    st = None
    for L in lines:
        if t < L['t0']: break
        if 'hud' in L: st = (L, L['hud'])
    return st

def hud(d, x0, y0, x1, y1, lines, t, sz):
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(6, 10, 18), outline=(70, 130, 160), width=5)
    w = x1 - x0; r1 = y0 + (y1 - y0) * 0.36; r2 = y0 + (y1 - y0) * 0.76
    st = hud_state(lines, t)
    if not st:
        text_c(d, (x0 + w * 0.5, r1), '白い海の中　?時間', sz, fill=(200, 240, 245), stroke=0)
        text_c(d, (x0 + w * 0.5, r2), '夜・インド洋', int(sz * 0.62), fill=(190, 200, 215), stroke=0); return
    L, hv = st
    if hv[0] == 'voy':
        a, b = hv[1], hv[2]; u = ease((t - L['t0']) / (0.5 if L.get('big') else max(0.5, (L['t1'] - L['t0']) * 0.9))) if a != b else 1
        hrs = (a + (b - a) * u) * 6
        hh = int(hrs); mm = int((hrs - hh) * 60)
        text_c(d, (x0 + w * 0.5, r1), f'白い海の中　{hh}時間{mm:02d}分', sz, fill=(200, 240, 245), stroke=0)
        text_c(d, (x0 + w * 0.5, r2), f'走った距離　{int(round(hrs / 6 * 146))}km', int(sz * 0.62), fill=(255, 210, 150), stroke=0)
    else:
        text_c(d, (x0 + w * 0.5, r1), hv[1], sz, fill=(200, 240, 245), stroke=0)
        text_c(d, (x0 + w * 0.5, r2), hv[2], int(sz * 0.62), fill=(190, 200, 215), stroke=0)
