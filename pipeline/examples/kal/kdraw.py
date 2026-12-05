"""地球カレンダー：描画部品（日めくり・1年の帯・時計）"""
import math, datetime as dt
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ease, fade, alpha_text
WHITE = (255, 255, 255); RED2 = (240, 60, 55); ORG = (255, 150, 70); LIME = (150, 230, 120); TEAL = (110, 220, 200); BLUE = (120, 180, 255)
T = 4.6e9; YEAR = 365 * 86400
MD = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def cal(ago):
    """何年前 → カレンダー上の日時"""
    return dt.datetime(2026, 1, 1) + dt.timedelta(seconds=(1 - ago / T) * YEAR)
def frac(ago): return 1 - ago / T
def u_of(mon, day, h=0, mi=0, s=0):
    d = sum(MD[:mon - 1]) + day - 1; return (d * 86400 + h * 3600 + mi * 60 + s) / YEAR
def date_of(u):
    return dt.datetime(2026, 1, 1) + dt.timedelta(seconds=min(u, 0.999999) * YEAR)
# ---- 日めくりカレンダー ----
def calpage(im, cx, cy, s, mon, day, time=None, a=1.0, flip=0.0, sub=None):
    """cx,cy：中心、s：高さ。flip：0→1 でめくる途中（上の紙が上へ消える）"""
    if a <= 0.01: return
    w = s * 0.82; L = Image.new('RGBA', (int(w) + 60, int(s) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ox, oy = 30, 30
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((ox + 8, oy + 14, ox + w + 8, oy + s + 14), 18, fill=(0, 0, 0, 150))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d.rounded_rectangle((ox, oy, ox + w, oy + s), 18, fill=(250, 250, 247, 255))
    d.rounded_rectangle((ox, oy, ox + w, oy + s * 0.24), 18, fill=(205, 45, 45, 255)); d.rectangle((ox, oy + s * 0.12, ox + w, oy + s * 0.24), fill=(205, 45, 45, 255))
    for k in (0.3, 0.7):
        d.ellipse((ox + w * k - 10, oy + 10, ox + w * k + 10, oy + 30), fill=(60, 20, 20, 255))
    d.text((ox + w / 2, oy + s * 0.135), f'{mon}月', font=Fo(int(s * 0.15)), fill=WHITE, anchor='mm')
    big = Fo(int(s * (0.46 if day < 10 else 0.42)))
    d.text((ox + w / 2, oy + s * 0.55), str(day), font=big, fill=(25, 25, 30), anchor='mm')
    if time: d.text((ox + w / 2, oy + s * 0.87), time, font=Fo(int(s * 0.1)), fill=(190, 40, 40), anchor='mm')
    elif sub: d.text((ox + w / 2, oy + s * 0.87), sub, font=Fb(int(s * 0.085)), fill=(90, 90, 100), anchor='mm')
    if flip > 0.01:
        f = ease(flip); L = L.transform(L.size, Image.AFFINE, (1, 0, 0, 0, 1, f * s * 1.2), Image.BILINEAR)
        L.putalpha(L.getchannel('A').point(lambda v: int(v * (1 - f))))
    if a < 0.99: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    sc = 0.9 + 0.1 * a; L2 = L.resize((int(L.width * sc), int(L.height * sc)), Image.BILINEAR)
    im.paste(L2, (int(cx - L2.width / 2), int(cy - L2.height / 2)), L2)
def calflip(im, cx, cy, s, pages, t, t0, step=0.9, a=1.0):
    """pages：[(mon,day,time,sub)...]。t0 から step 秒ごとに1枚めくる"""
    k = int(max(0, (t - t0)) / step); k = min(k, len(pages) - 1)
    u = (t - t0 - k * step) / 0.35 if k < len(pages) - 1 else 0
    if k + 1 < len(pages) and t > t0 + k * step + step - 0.35:
        p = pages[k + 1]; calpage(im, cx, cy, s, p[0], p[1], p[2] if len(p) > 2 else None, a, sub=p[3] if len(p) > 3 else None)
        p = pages[k]; calpage(im, cx, cy, s, p[0], p[1], p[2] if len(p) > 2 else None, a, flip=(t - (t0 + k * step + step - 0.35)) / 0.35, sub=p[3] if len(p) > 3 else None)
    else:
        p = pages[k]; calpage(im, cx, cy, s, p[0], p[1], p[2] if len(p) > 2 else None, a, sub=p[3] if len(p) > 3 else None)
# ---- 1年の帯 ----
MCOL = [(70, 90, 160), (80, 100, 170), (60, 140, 120), (70, 150, 110), (90, 160, 90), (200, 160, 70), (220, 130, 60), (220, 110, 70), (180, 110, 80), (160, 90, 80), (120, 90, 130), (90, 110, 170)]
def yearbar(im, x, y, w, h, u, a=1.0, marks=(), label=True, life=None):
    """u：今の位置（0〜1）。marks：[(u, '文字', col)]。life：(u0,u1,col,'文字') の帯を上に重ねる"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.rounded_rectangle((x - 8, y - 8, x + w + 8, y + h + 8), 14, fill=(5, 8, 16, int(200 * a)))
    acc = 0
    for m in range(12):
        x0 = x + w * acc / 365; acc += MD[m]; x1 = x + w * acc / 365
        c = MCOL[m]; d.rectangle((x0 + 1, y, x1 - 1, y + h), fill=tuple(int(v * 0.35) for v in c) + (A,))
        uu = min(max((u * 365 - (acc - MD[m])) / MD[m], 0), 1)
        if uu > 0: d.rectangle((x0 + 1, y, x0 + 1 + (x1 - x0 - 2) * uu, y + h), fill=c + (A,))
        if label: d.text(((x0 + x1) / 2, y + h / 2), f'{m + 1}月', font=Fb(int(h * 0.48)), fill=(255, 255, 255, A), anchor='mm')
    if life:
        for u0, u1, col, txt in life:
            d.rectangle((x + w * u0, y - h * 0.55, x + w * u1, y - 6), fill=col + (A,))
            if txt: d.text((x + w * (u0 + u1) / 2, y - h * 0.3), txt, font=Fb(int(h * 0.38)), fill=(20, 20, 20, A), anchor='mm')
    for mu, txt, col in marks:
        mx = x + w * mu; d.polygon([(mx, y + h + 4), (mx - 14, y + h + 30), (mx + 14, y + h + 30)], fill=col + (A,))
        if txt: alpha_text(im, (mx, y + h + 62), txt, Fo(int(h * 0.5)), col, a, sw=3)
    mx = x + w * min(u, 1)
    d.line((mx, y - 14, mx, y + h + 14), fill=(255, 255, 255, A), width=5)
    d.ellipse((mx - 12, y - 26, mx + 12, y - 2), fill=(255, 255, 255, A))
def zoombar(im, x, y, w, h, u, a=1.0, n=31, lab=lambda i: f'{i + 1}', title=None, marks=(), col=(110, 150, 220), every=1):
    """日・時間・秒の帯。u：0〜1。n 区切り"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.rounded_rectangle((x - 8, y - 8, x + w + 8, y + h + 8), 14, fill=(5, 8, 16, int(200 * a)))
    for i in range(n):
        x0 = x + w * i / n; x1 = x + w * (i + 1) / n
        c = col if (i % 2 == 0) else tuple(int(v * 0.8) for v in col)
        uu = min(max(u * n - i, 0), 1)
        d.rectangle((x0 + 1, y, x1 - 1, y + h), fill=tuple(int(v * 0.32) for v in c) + (A,))
        if uu > 0: d.rectangle((x0 + 1, y, x0 + 1 + (x1 - x0 - 2) * uu, y + h), fill=c + (A,))
        if i % every == 0: d.text(((x0 + x1) / 2, y + h + 26), lab(i), font=Fb(26), fill=(220, 225, 235, A), anchor='mm')
    if title: alpha_text(im, (x, y - 40), title, Fo(40), PALE, a, anchor='lm', sw=2)
    for mu, txt, mc in marks:
        mx = x + w * mu; d.polygon([(mx, y - 4), (mx - 14, y - 30), (mx + 14, y - 30)], fill=mc + (A,))
        if txt: alpha_text(im, (mx, y - 66), txt, Fo(40), mc, a, sw=3)
    mx = x + w * min(max(u, 0), 1); d.line((mx, y - 12, mx, y + h + 12), fill=(255, 255, 255, A), width=5)
# ---- 時計 ----
def clock(im, cx, cy, r, h, m, s=0.0, a=1.0, sec=False, hi=None):
    """アナログ時計。hi=(m0,m1,col)：分の範囲を扇形で塗る（例：最後の34分）"""
    if a <= 0.01: return
    L = Image.new('RGBA', (int(2 * r) + 40, int(2 * r) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = r + 20
    d.ellipse((c - r - 6, c - r - 6, c + r + 6, c + r + 6), fill=(200, 205, 215, 255)); d.ellipse((c - r, c - r, c + r, c + r), fill=(248, 248, 245, 255))
    if hi:
        m0, m1, col = hi; d.pieslice((c - r * 0.92, c - r * 0.92, c + r * 0.92, c + r * 0.92), -90 + m0 * 6, -90 + m1 * 6, fill=col + (255,))
    for i in range(60):
        ang = math.radians(i * 6 - 90); r0 = r * (0.86 if i % 5 else 0.78)
        d.line((c + r0 * math.cos(ang), c + r0 * math.sin(ang), c + r * 0.94 * math.cos(ang), c + r * 0.94 * math.sin(ang)), fill=(40, 40, 50, 255), width=max(2, int(r * (0.025 if i % 5 == 0 else 0.01))))
    for i in range(1, 13):
        ang = math.radians(i * 30 - 90); d.text((c + r * 0.64 * math.cos(ang), c + r * 0.64 * math.sin(ang)), str(i), font=Fo(int(r * 0.17)), fill=(30, 30, 40, 255), anchor='mm')
    ha = math.radians((h % 12 + m / 60) * 30 - 90); ma = math.radians((m + s / 60) * 6 - 90)
    d.line((c, c, c + r * 0.5 * math.cos(ha), c + r * 0.5 * math.sin(ha)), fill=(30, 30, 40, 255), width=int(r * 0.06))
    d.line((c, c, c + r * 0.78 * math.cos(ma), c + r * 0.78 * math.sin(ma)), fill=(30, 30, 40, 255), width=int(r * 0.04))
    if sec:
        sa = math.radians(s * 6 - 90); d.line((c, c, c + r * 0.86 * math.cos(sa), c + r * 0.86 * math.sin(sa)), fill=(220, 40, 40, 255), width=max(3, int(r * 0.015)))
    d.ellipse((c - r * 0.05, c - r * 0.05, c + r * 0.05, c + r * 0.05), fill=(220, 40, 40, 255))
    if a < 0.99: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (int(cx - c), int(cy - c)), L)
def digital(im, cx, cy, txt, size, a=1.0, col=WHITE, jp=False):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); f = Fo(int(size * 0.75)) if jp else BE(size); bb = f.getbbox(txt)
    w = bb[2] - bb[0] + size * 0.5; hh = size * 1.05
    d.rounded_rectangle((cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2), int(size * 0.15), fill=(6, 8, 14, int(220 * a)), outline=(255, 255, 255, int(120 * a)), width=3)
    alpha_text(im, (cx, cy + size * 0.03), txt, f, col, a, sw=0, blur=6)
def trilobite(im, cx, cy, s, ang=0.0, a=1.0, col=(150, 120, 90)):
    """三葉虫（化石のようなシンプルな形）。s：長さ"""
    if a <= 0.01: return
    L = Image.new('RGBA', (int(s * 1.4), int(s * 1.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = s * 0.7
    w = s * 0.62; A = int(255 * a); dk = tuple(int(v * 0.55) for v in col) + (A,); lt = tuple(min(255, int(v * 1.25)) for v in col) + (A,)
    d.pieslice((c - w / 2, c - s / 2, c + w / 2, c - s / 2 + w * 0.8), 180, 360, fill=col + (A,), outline=dk, width=4)   # 頭
    d.ellipse((c - w * 0.3, c - s / 2 + w * 0.12, c - w * 0.16, c - s / 2 + w * 0.26), fill=dk); d.ellipse((c + w * 0.16, c - s / 2 + w * 0.12, c + w * 0.3, c - s / 2 + w * 0.26), fill=dk)
    y0 = c - s / 2 + w * 0.4; n = 10
    for i in range(n):
        f = i / n; ww = w * (0.98 - 0.45 * f); y = y0 + i * s * 0.055
        d.rounded_rectangle((c - ww / 2, y, c + ww / 2, y + s * 0.05), 8, fill=col + (A,), outline=dk, width=3)
    yp = y0 + n * s * 0.055; d.ellipse((c - w * 0.28, yp - s * 0.02, c + w * 0.28, yp + s * 0.16), fill=col + (A,), outline=dk, width=3)
    d.rounded_rectangle((c - w * 0.11, c - s / 2 + w * 0.05, c + w * 0.11, yp + s * 0.1), 12, fill=lt, outline=dk, width=3)   # 真ん中のすじ
    L = L.rotate(ang, resample=Image.BICUBIC, expand=False)
    im.paste(L, (int(cx - c), int(cy - c)), L)
