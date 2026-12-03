"""人体の不思議20選：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/jtf'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
ACC = (255, 92, 72); CY = (120, 220, 255); WHITE = (245, 246, 250)
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（順位はおどろきの大きさで決めた目安。数字は資料による目安）'
R.PH = f'{G}/ph'
_M = json.load(open(f'{G}/cand/meta.json'))
def credit(name):
    m = _M[name]; a = re.sub(r'\s+', ' ', m['artist']).strip().replace(' from ', '／')[:28]; lic = m['lic'].replace('Public domain', 'パブリックドメイン')
    return f'写真：{a}（{lic}）' if a else f'写真：Wikimedia Commons（{lic}）'
NOTEPH0 = {'mite3.jpg': '写真は別の種類のダニ（イメージ）', 'orib1.jpg': '写真はササラダニの仲間（別の種）', 'orib2.jpg': '写真はササラダニの仲間（別の種）',
          'tiger1.jpg': '写真は日本のハンミョウ', 'tiger2.jpg': '写真は日本のハンミョウ', 'beetle1.jpg': '写真は日本のカブトムシ', 'beetle2.jpg': '写真は日本のカブトムシ',
          'frog1.jpg': '写真はアワフキムシの仲間', 'frog2.jpg': '写真はアワフキムシの仲間', 'hummer1.jpg': '写真はハチドリの仲間', 'hummer2.jpg': '写真はハチドリの仲間',
          'tardi1.jpg': '電子顕微鏡写真', 'pistol2.jpg': '左がテッポウエビ（右はハゼ）'}
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
# ---------- 部品 ----------
def finish(im, caption=None, src=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(205, 208, 218), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.78, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC, fill=(8, 10, 16)):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=fill + (int(215 * a),), outline=col + (int(255 * a),), width=4)
def shade_left(im, a=1.0):
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    for x in range(0, 1300, 10): gd.rectangle((x, 0, x + 10, H), fill=int(170 * a * (1 - x / 1300) ** 1.3))
    im.paste((0, 0, 0), (0, 0), g)
def human(d, x, yb, hp, a=1.0, col=(220, 225, 235)):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
def ladder(im, no, a=1.0):
    """右上：20→1 の進み具合（いまの順位を赤く）"""
    d = ImageDraw.Draw(im, 'RGBA'); x0, y = 1180, 112; step = 34
    for i, n in enumerate(range(20, 0, -1)):
        x = x0 + i * step; r = 13 if n == no else 7
        col = ACC if n == no else ((235, 238, 245) if n > no else (110, 115, 128))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(240 * a),))
    alpha_text(im, (x0 - 30, y), '20位', Fb(26), GREY, a, anchor='rm', sw=2); alpha_text(im, (x0 + 19 * step + 30, y), '1位', Fb(26), GREY, a, anchor='lm', sw=2)
def rankhead(im, no, name, tag, t):
    a = appear(t, 0.0, 0.5)
    g = Image.new('L', (W, 280), 0); gd = ImageDraw.Draw(g)
    for i in range(280): gd.line((0, i, W, i), fill=int(200 * (1 - i / 280) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 280), g.point(lambda v: int(v * a)))
    alpha_text(im, (60, 100), f'{no}位', Fo(120), ACC, a, anchor='lm', sw=3)
    nx = 60 + Fo(120).getbbox(f'{no}位')[2] + 40
    alpha_text(im, (nx, 82), name, Fo(80 if len(name) < 9 else 56 if len(name) < 14 else 44), WHITE, appear(t, 0.25, 0.5), anchor='lm', sw=3)
    d = ImageDraw.Draw(im, 'RGBA'); ta = appear(t, 0.45, 0.5); f = Fo(34); tw = f.getbbox(tag)[2]
    d.rounded_rectangle((nx, 140, nx + tw + 36, 194), 12, fill=CY + (int(230 * ta),)); ctext(d, (nx + 18 + tw / 2, 167), tag, f, (10, 20, 30) + (int(255 * ta),))
    ladder(im, no, a)
def bigtxt(im, s, y, a, size=96, col=WHITE, x=70):
    alpha_text(im, (x + (1 - a) * 30, y), s, Fo(size), col, a, anchor='lm', sw=4)
def fact(im, s, a, y=560, size=54, x=70):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70
    box(im, x, y - size * 0.95, w, size * 1.9, a, col=CY); alpha_text(im, (x + 35, y), s, f, WHITE, a, anchor='lm', sw=0)
def humanbar(im, s, a):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); y0 = 790; d.rounded_rectangle((50, y0, 50 + 140 + Fo(58).getbbox(s)[2] + 60, y0 + 160), 24, fill=(120, 20, 15, int(200 * a)), outline=ACC + (int(255 * a),), width=4)
    human(d, 120, y0 + 140, 120, a); alpha_text(im, (200, y0 + 52), 'くらべると', Fo(36), (255, 210, 200), a, anchor='lm', sw=0)
    alpha_text(im, (200, y0 + 112), s, Fo(58), WHITE, a, anchor='lm', sw=0)
