"""光合成の皮膚：描画部品（人のシルエット・太陽の弧・メーター・面積の四角・テニスコート・電球・茶わん）"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, ICE, CYAN, alpha_text, ease, fade, glow
GREEN = (110, 220, 120); SKIN = (230, 190, 160)
def mix(c1, c2, u): return tuple(int(a + (b - a) * u) for a, b in zip(c1, c2))
# ---- 人のシルエット（なめらかな形。立ち姿／寝た姿）----
_BODY = {}
def _body_mask(h, lying=False):
    k = (h, lying)
    if k in _BODY: return _BODY[k]
    s = h / 100.0; W_ = int(60 * s) + 8; H_ = int(104 * s) + 8
    m = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(m); cx = W_ / 2
    def cap(p, q, w):
        d.line((p, q), fill=255, width=int(w)); r = w / 2
        for (x, y) in (p, q): d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    d.ellipse((cx - 7 * s, 2 * s, cx + 7 * s, 18 * s), fill=255)                 # 頭
    cap((cx, 17 * s), (cx, 20 * s), 6 * s)                                        # 首
    d.rounded_rectangle((cx - 11 * s, 20 * s, cx + 11 * s, 54 * s), int(7 * s), fill=255)   # 胴
    cap((cx - 11 * s, 24 * s), (cx - 17 * s, 52 * s), 6.5 * s); cap((cx + 11 * s, 24 * s), (cx + 17 * s, 52 * s), 6.5 * s)   # うで
    cap((cx - 6 * s, 52 * s), (cx - 8 * s, 97 * s), 9 * s); cap((cx + 6 * s, 52 * s), (cx + 8 * s, 97 * s), 9 * s)           # あし
    m = m.filter(ImageFilter.GaussianBlur(max(1, s * 0.6)))
    if lying: m = m.rotate(90, expand=True)
    _BODY[k] = m; return m
def body(im, cx, cy, h, green=0.0, a=1.0, lying=False, glow_a=0.0, half=None):
    """green：0=肌色 1=緑。half：(0..1) 上半分だけ金色の線でかこう（日が当たる側）"""
    m = _body_mask(int(h), lying)
    if a < 1: m = m.point(lambda v: int(v * a))
    x0, y0 = int(cx - m.width / 2), int(cy - m.height / 2)
    col = mix(SKIN, GREEN, green)
    if glow_a > 0:
        g = m.filter(ImageFilter.GaussianBlur(h * 0.06)).point(lambda v: int(v * glow_a))
        im.paste(mix(col, (255, 255, 200), 0.3), (x0, y0), g)
    shade = Image.new('RGB', m.size, col)
    gy = np.linspace(1.08, 0.78, m.height)[:, None, None] if not lying else np.linspace(1.08, 0.78, m.height)[:, None, None]
    arr = np.clip(np.asarray(shade).astype(np.float32) * gy, 0, 255).astype(np.uint8)
    im.paste(Image.fromarray(arr), (x0, y0), m)
    return (x0, y0, x0 + m.width, y0 + m.height)
# ---- 太陽の弧（朝6時〜夕方18時）----
def irr(hour):
    """晴れの日の日射の形（sin²）。0〜1"""
    u = (hour - 6) / 12
    return math.sin(math.pi * u) ** 2 if 0 <= u <= 1 else 0.0
def cum(hour):
    """1日の合計を1としたときの、hour までの割合（sin² の積分）"""
    u = min(1, max(0, (hour - 6) / 12)); return u - math.sin(2 * math.pi * u) / (2 * math.pi)
def sky(im, hour, a=1.0):
    W, H = im.size; u = min(1, max(0, (hour - 6) / 12)); e = math.sin(math.pi * u)
    top = mix((20, 30, 60), (70, 140, 220), e); bot = mix((230, 140, 90), (180, 215, 245), e)
    yy = np.linspace(0, 1, H)[:, None, None]; c = np.array(top, np.float32) * (1 - yy) + np.array(bot, np.float32) * yy
    sk = Image.fromarray(np.repeat(c, W, 1).astype(np.uint8))
    if a >= 1: im.paste(sk)
    else: im.paste(Image.blend(im, sk, a))
def sunpos(cx, cy, R, hour):
    u = min(1, max(0, (hour - 6) / 12)); ang = math.pi * (1 - u)
    return cx + R * math.cos(ang), cy - R * 0.75 * math.sin(ang)
def sundisk(im, x, y, r, a=1.0):
    glow(im, x, y, r * 3.0, (255, 230, 150), int(150 * a)); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 245, 210, int(255 * a)))
# ---- 横のメーター（数値つき）----
def meter(im, x, y, w, h, val, vmax, col, label, unit='kcal', a=1.0, mark=None, mark_label=None, fmt='{:,.0f}'):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(10, 14, 24, int(200 * a)), outline=(200, 205, 215, int(200 * a)), width=3)
    f = max(0.0, min(1.0, val / vmax)); fw = max(h, w * f) if f > 0 else 0
    if fw > 0: d.rounded_rectangle((x + 4, y + 4, x + fw - 4, y + h - 4), (h - 8) // 2, fill=col + (int(255 * a),))
    if mark is not None:
        mx = x + w * mark / vmax; d.line((mx, y - 16, mx, y + h + 16), fill=GOLD + (int(255 * a),), width=5)
        if mark_label: alpha_text(im, (mx, y + h + 44), mark_label, Fb(34), GOLD, a, sw=2)
    alpha_text(im, (x, y - 40), label, Fb(40), PALE, a, anchor='lm', sw=2)
    alpha_text(im, (x + w, y - 40), fmt.format(val) + ' ' + unit, Fo(52), col, a, anchor='rm', sw=3)
# ---- 面積の四角（上から見た図）----
def square(im, x, y, side, col, a=1.0, label=None, fill_a=70, f=None, lw=5, anchor='bl'):
    """x,y：左下。side：一辺(px)"""
    if a <= 0.01 or side <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0, x1, y1 = x, y - side, x + side, y
    d.rectangle((x0, y0, x1, y1), fill=col + (int(fill_a * a),), outline=col + (int(255 * a),), width=lw)
    if label: alpha_text(im, ((x0 + x1) / 2, y0 - 34), label, f or Fb(36), col, a, sw=2)
def grid(im, x0, y0, x1, y1, step, a=0.35):
    d = ImageDraw.Draw(im, 'RGBA'); c = (120, 140, 170, int(120 * a))
    x = x0
    while x <= x1: d.line((x, y0, x, y1), fill=c, width=1); x += step
    y = y1
    while y >= y0: d.line((x0, y, x1, y), fill=c, width=1); y -= step
def tennis(im, cx, cy, ppm, a=1.0, col=(240, 240, 240)):
    """ダブルスのコート 23.77m×10.97m を上から（横向き）"""
    if a <= 0.01: return
    L, Wd, Ws, sv = 23.77, 10.97, 8.23, 6.40
    d = ImageDraw.Draw(im, 'RGBA'); c = col + (int(255 * a),); lw = max(2, int(ppm * 0.08))
    X = lambda m: cx + (m - L / 2) * ppm; Y = lambda m: cy + (m - Wd / 2) * ppm
    d.rectangle((X(0), Y(0), X(L), Y(Wd)), fill=(40, 110, 80, int(170 * a)), outline=c, width=lw)
    o = (Wd - Ws) / 2
    d.line((X(0), Y(o), X(L), Y(o)), fill=c, width=lw); d.line((X(0), Y(Wd - o), X(L), Y(Wd - o)), fill=c, width=lw)
    d.line((X(L / 2), Y(-0.9), X(L / 2), Y(Wd + 0.9)), fill=(220, 220, 220, int(255 * a)), width=lw + 2)
    for s in (L / 2 - sv, L / 2 + sv): d.line((X(s), Y(o), X(s), Y(Wd - o)), fill=c, width=lw)
    d.line((X(L / 2 - sv), Y(Wd / 2), X(L / 2 + sv), Y(Wd / 2)), fill=c, width=lw)
    return (X(0), Y(0), X(L), Y(Wd))
# ---- 電球・茶わん ----
def bulb(im, x, y, s, on=1.0, a=1.0):
    if on > 0: glow(im, x, y, s * 2.2, (255, 220, 120), int(170 * on * a))
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - s, y - s, x + s, y + s), fill=mix((90, 90, 100), (255, 240, 190), on) + (int(255 * a),), outline=(240, 240, 240, int(200 * a)), width=3)
    d.rectangle((x - s * 0.45, y + s * 0.85, x + s * 0.45, y + s * 1.45), fill=(170, 175, 185, int(255 * a)))
    for k in range(3): d.line((x - s * 0.45, y + s * (1.0 + k * 0.15), x + s * 0.45, y + s * (1.0 + k * 0.15)), fill=(110, 115, 125, int(255 * a)), width=3)
def bowl(im, x, y, s, fill=1.0, a=1.0):
    """ごはん茶わん（fill：ごはんの量 0〜1、上から減る）"""
    d = ImageDraw.Draw(im, 'RGBA')
    if fill > 0:
        top = y - s * 0.55 * fill - s * 0.05
        d.ellipse((x - s * 0.95, top - s * 0.35, x + s * 0.95, top + s * 0.35), fill=(250, 250, 245, int(255 * a)))
        d.rectangle((x - s * 0.95, top, x + s * 0.95, y), fill=(250, 250, 245, int(255 * a)))
    d.chord((x - s, y - s * 0.9, x + s, y + s * 0.9), 0, 180, fill=(60, 90, 150, int(255 * a)), outline=(200, 210, 230, int(255 * a)), width=4)
    d.rectangle((x - s * 0.35, y + s * 0.85, x + s * 0.35, y + s * 1.0), fill=(50, 75, 125, int(255 * a)))
def panel_box(im, x0, y0, x1, y1, a=1.0, col=GOLD, fill=(8, 12, 22)):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x0, y0, x1, y1), 24, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
