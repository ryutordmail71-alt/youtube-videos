import eng
from eng import *
from hz import draw_horse, overlay
import random, json

PJ = 'dartmoor-te/'
Z, K = 3, 13
GREEN = (140, 240, 122); BLUE = (170, 205, 255)
exec(open('/home/claude/youtube-videos/pipeline/examples/hyo/skparts.py').read())  # fx_count, ring, cap_draw, horses_and_sub

def night(name, size, t, dur=6, zoom=(1.0, 1.10), focus=(0.5, 0.5), grade=True):
    im = photo(PJ + name, size, t, zoom, dur, focus)
    if not grade: return im
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True)
    a = a * 0.18 + lum * np.array([0.30, 0.40, 0.62]) * 0.75 + np.array([4, 6, 14])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def hand(d, x, y, s, ang=0.0, alpha=235, fur=True):
    """毛むくじゃらの手の影（イメージ）。x,y=手首、s=大きさ、ang=指の向き（0=上）"""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(px, py): return (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)
    col = (12, 10, 14, alpha)
    d.polygon([P(-0.36, 0.05), P(-0.48, -0.25), P(-0.46, -0.58), P(0.0, -0.64), P(0.46, -0.56), P(0.44, -0.2), P(0.34, 0.05)], fill=col)      # 手のひら
    fingers = [(-0.40, -0.50, 0.40, -0.25), (-0.15, -0.55, 0.52, -0.05), (0.10, -0.55, 0.55, 0.0), (0.34, -0.50, 0.45, 0.08)]
    for fx, fy, ln, tilt in fingers:
        pts = [P(fx + tilt * k * ln - 0.075 + 0.015 * k, fy - ln * k) for k in (0, 0.5, 1)] + [P(fx + tilt * k * ln + 0.075 - 0.015 * k, fy - ln * k) for k in (1, 0.5, 0)]
        d.polygon(pts, fill=col)
        cx_, cy_ = P(fx + tilt * ln, fy - ln); rr = 0.062 * s
        d.ellipse((cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr), fill=col)
    d.polygon([P(-0.42, -0.15), P(-0.85, -0.45), P(-0.80, -0.58), P(-0.40, -0.40)], fill=col)  # 親指
    d.polygon([P(-0.38, 0.0), P(0.38, 0.0), P(0.38, 0.35), P(-0.38, 0.35)], fill=col)  # 手首
    if fur:
        rnd = random.Random(int(x) + int(y))
        for i in range(70):
            px, py = rnd.uniform(-0.55, 0.55), rnd.uniform(-0.6, 0.35)
            a, b = P(px, py), P(px + rnd.uniform(-0.12, 0.12), py + rnd.uniform(0.05, 0.14))
            d.line((a, b), fill=(40, 34, 38, alpha), width=max(1, int(s / 60)))

def glow_paste(ov, hl):
    a = hl.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, v * 2) * 0.55)
    g = Image.new('RGBA', hl.size, (170, 190, 230, 0)); g.putalpha(a.convert('L'))
    ov.alpha_composite(g); ov.alpha_composite(hl.filter(ImageFilter.GaussianBlur(max(1.5, hl.width / 500))))

def wheel(d, cx, cy, r, rot=0.0, a=255):
    col = (40, 42, 50, a)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=int(r * 0.16))
    for k in (0, 2.1, 4.2):
        ang = rot + k + math.pi / 2
        d.line((cx, cy, cx + math.cos(ang) * r * 0.9, cy + math.sin(ang) * r * 0.9), fill=col, width=int(r * 0.13))
    d.ellipse((cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22), fill=col)

_land = {}
def uk_map(size, lt):
    w, h = size
    if 'p' not in _land:
        js = json.load(open('/home/claude/ne/land.json'))['features']
        L0, L1, A0, A1 = -11.5, 3.5, 48.8, 59.5
        polys = []
        for ft in js:
            g = ft['geometry']; ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            for p in ps:
                xs = [c[0] for c in p[0]]; ys = [c[1] for c in p[0]]
                if max(xs) < L0 or min(xs) > L1 or max(ys) < A0 or min(ys) > A1: continue
                polys.append(p[0])
        _land['p'] = polys; _land['b'] = (L0, L1, A0, A1)
    L0, L1, A0, A1 = _land['b']
    def P(lon, lat):
        return ((lon - L0) / (L1 - L0) * w, (A1 - lat) / (A1 - A0) * h)
    im = Image.new('RGB', size, (10, 18, 32)); d = ImageDraw.Draw(im)
    for p in _land['p']:
        d.polygon([P(*c) for c in p], fill=(52, 60, 58), outline=(110, 125, 130))
    d.text(P(-2.0, 53.2), 'イギリス', font=font(int(w * 0.075)), fill=(220, 225, 230), anchor='mm', stroke_width=5, stroke_fill=(10, 18, 32))
    d.text(P(1.0, 57.0), '北海', font=font(int(w * 0.05)), fill=(120, 150, 180), anchor='mm')
    x, y = P(-3.9, 50.57)
    k = ease(lt / 0.6); r = 18 + 50 * (1 - k)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 80, 70), width=8)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 80, 70))
    if lt > 0.4:
        d.text((x - 10, y - 58), 'ダートムーア', font=font(int(w * 0.055)), fill=(255, 120, 110), anchor='mm', stroke_width=6, stroke_fill=(10, 18, 32))
    lx, ly = P(-0.13, 51.5)
    d.ellipse((lx - 8, ly - 8, lx + 8, ly + 8), fill=(230, 230, 230)); d.text((lx - 14, ly - 34), 'ロンドン', font=font(int(w * 0.045)), fill=(220, 220, 225), anchor='rm', stroke_width=4, stroke_fill=(10, 18, 32))
    return im

def year_at(lines, t):
    prev = lines[0].get('yr', 1921)
    for L in lines:
        if t < L['t0']: return prev
        if 'yr' not in L: continue
        if L.get('hold'):
            prev = L['yr']
            if t <= L['t1']: return prev
            continue
        if t <= L['t1']:
            x = ease((t - L['t0']) / max(0.3, L['t1'] - L['t0'])); return int(prev + (L['yr'] - prev) * x)
        prev = L['yr']
    return prev

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']
    if L.get('fx') == 'map':
        im = uk_map(size, lt)
    else:
        im = night(L.get('img', 'road.jpg'), size, lt, grade=L.get('grade', True), focus=L.get('focus', (0.5, 0.5)))
    fx = L.get('fx')
    if fx and fx != 'map':
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if fx == 'hands':   # ハンドルと、上からつかむ毛むくじゃらの手
            st = L.get('st', 1)
            rot = 0 if st < 2 else math.sin(lt * 3) * 0.35 * min(1, lt)
            if not L.get('nowheel'):
                d.rectangle((0, h * 0.55, w, h), fill=(0, 0, 0, 120)); wheel(d, w * 0.5, h * 0.88, w * 0.36, rot)
            k = ease(0.35 + lt / 1.2) if st >= 1 else 0
            if st >= 1:
                hl = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(hl)
                for sgn in (-1, 1):
                    hx = w * L.get('hx', 0.5) + sgn * w * 0.26 + sgn * (1 - k) * w * 0.15
                    hy = h * L.get('hy', 0.70) - (1 - k) * h * 0.35 + (math.sin(lt * 3) * 10 if st >= 2 else 0)
                    hand(d, hx, hy, w * 0.20, ang=math.pi * (1 - 0.15 * sgn), alpha=int(240 * k))
                glow_paste(ov, hl); d = ImageDraw.Draw(ov)
        elif fx == 'window':  # キャンピングトレーラーの窓（イメージ）。st:0=窓だけ 1=手がのぼる 2=消える
            st = L.get('st', 0)
            d.rectangle((0, 0, w, h), fill=(0, 0, 0, 90))
            d.rounded_rectangle((w * 0.12, h * 0.12, w * 0.88, h * 0.80), 40, outline=(120, 110, 95, 255), width=int(w * 0.05))
            d.line((w * 0.5, h * 0.12, w * 0.5, h * 0.80), fill=(120, 110, 95, 255), width=int(w * 0.03))
            if st == 1:
                k = ease(lt / 2.2); hl = Image.new('RGBA', size, (0, 0, 0, 0)); hand(ImageDraw.Draw(hl), w * 0.36, h * (0.95 - 0.40 * k), w * 0.22, 0.0, 230); glow_paste(ov, hl)
            elif st == 2:
                a = int(230 * max(0, 1 - lt / 1.2)); hl = Image.new('RGBA', size, (0, 0, 0, 0)); hand(ImageDraw.Draw(hl), w * 0.36, h * 0.55 - lt * 20, w * 0.22, 0.0, a, fur=a > 60); glow_paste(ov, hl)
        elif fx == 'curve':   # 道のカーブとかたむき（図・イメージ）
            st = L.get('st', 1)
            d.rectangle((0, 0, w, h), fill=(8, 10, 18, 215))
            pts = [(w * (0.25 + 0.5 * math.sin(math.pi * u * 0.9) * 0.9), h * (0.95 - 0.85 * u)) for u in [i / 30 for i in range(31)]]
            d.line(pts, fill=(90, 95, 105, 255), width=int(w * 0.17), joint='curve')
            d.line(pts, fill=(230, 230, 230, 255), width=4)
            if st >= 1:
                n = min(30, int(lt / 0.06) + 1); u = n / 30
                i = min(29, n); x0, y0 = pts[i]
                off = (w * 0.10 * ease(max(0, (lt - 0.8) / 1.2))) if st >= 2 else 0
                d.rounded_rectangle((x0 - 26 + off, y0 - 40, x0 + 26 + off, y0 + 40), 12, fill=(255, 200, 90, 255))
            if st >= 2:
                d.polygon([(w * 0.15, h * 0.83), (w * 0.45, h * 0.83), (w * 0.45, h * 0.75)], fill=(255, 110, 100, 230))
                d.text((w * 0.30, h * 0.89), 'かたむき', font=font(int(h * 0.045)), fill=(255, 140, 130, 255), anchor='mm')
        elif fx == 'count':
            fx_count(d, w, h, t, L)
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    if L.get('fog', True) and fx != 'map':
        fog = Image.new('L', (w // 8, h // 8), 0); fd = ImageDraw.Draw(fog)
        for i in range(5):
            fx_ = ((t * 6 + i * 47) % (w // 8 + 60)) - 30
            fd.ellipse((fx_ - 30, h // 8 * 0.62 + i * 4, fx_ + 30, h // 8 * 0.62 + 20 + i * 4), fill=45)
        fog = fog.filter(ImageFilter.GaussianBlur(6)).resize(size)
        im = Image.composite(Image.new('RGB', size, (170, 180, 200)), im, fog)
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

def ring(d, CX, CY, R):
    for w_, col in [(40, (58, 62, 60)), (12, (125, 135, 128))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(150, 160, 150))

def hud_year(d, x0, y0, x1, y1, yr, sz):
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(8, 10, 14), outline=(255, 70, 70) if yr >= 2000 else (80, 90, 100), width=5)
    cy = (y0 + y1) // 2; mid = (x0 + x1) // 2
    text_c(d, (mid - (x1 - x0) * 0.2, cy), f'{yr}年', sz, fill='white', stroke=0)
    text_c(d, (mid + (x1 - x0) * 0.25, cy), f'うわさ {yr - 1921}年目' if yr > 1921 else '新聞にのる', int(sz * 0.55), fill=(255, 120, 120) if yr - 1921 > 50 else (190, 200, 210), stroke=0)

def bg_moor(W, H):
    bgc = Image.new('RGB', (W, H), (12, 15, 16)); bd = ImageDraw.Draw(bgc)
    rnd = random.Random(3)
    for i in range(H // 50 + 1):   # 石垣っぽい暗い背景
        y = i * 50; x = -rnd.randint(0, 80)
        while x < W:
            ww = rnd.randint(70, 150); bd.rounded_rectangle((x + 3, y + 3, x + ww - 3, y + 47), 14, fill=(22, 25, 26)); x += ww
    return bgc
