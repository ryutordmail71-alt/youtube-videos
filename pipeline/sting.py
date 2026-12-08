"""チャンネルの合図（馬のロゴ風、約1.6秒。ユーザー承認 2026-12-08）
使い方（本編だけ。ショートには入れない）：
  import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
  ・場面の並び（ORDER/plan）で、フックの場面の直後に長さ ST.DUR の場面を1つ足す。
  ・その場面の絵は ST.sting(t, bg, W, H)。t＝0〜ST.DUR。
      bg＝None → 青空の背景（雑学・対決・お金など明るい回）
      bg＝フックの最後の1枚（PIL画像）→ その絵をぼかして敷く（ホラー・心霊・都市伝説・災害など）
  ・音：ST.sound()（48kHz・モノラル・小さく丸い2音）を、その場面の開始位置に置く（mixlib.put）。ナレーションは入れない。BGM はそのまま。
  ・見本の作り方は pipeline/examples/sting_demo.py（UVB-76 の本編に入れた例）。
"""
import math, sys, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
DUR = 1.6
HORSE = Image.open('/home/claude/youtube-videos/assets/branding/horse_cutout.png').convert('RGBA')
F = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
_f = {}
def font(s):
    if s not in _f: _f[s] = ImageFont.truetype(F, s, index=0)
    return _f[s]
def clamp(u): return max(0.0, min(1.0, u))
def back(u, s=1.9): u = clamp(u); u -= 1; return u * u * ((s + 1) * u + s) + 1
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
_sky = {}
def sky(W, H):
    if (W, H) not in _sky:
        im = Image.open('/home/claude/youtube-videos/assets/branding/banner_horse.jpg').convert('RGB')
        im = im.crop((0, 0, 1200, 430)) if W > H else im.crop((0, 0, 400, 430))
        s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)).crop((0, 0, W, H))
        _sky[(W, H)] = im.filter(ImageFilter.GaussianBlur(6))
    return _sky[(W, H)]
_bl = {}
def sting(t, bg=None, W=1920, H=1080):
    """t：0〜DUR"""
    vert = H > W
    if bg is None: base = sky(W, H).copy()
    else:
        k = id(bg)
        if k not in _bl: _bl[k] = ImageEnhance.Brightness(bg.convert('RGB').filter(ImageFilter.GaussianBlur(18))).enhance(0.55)
        a_in = ease(t / 0.18) * (1 - ease((t - DUR + 0.18) / 0.18))
        base = Image.blend(bg.convert('RGB'), _bl[k], a_in)
    out = ease((t - (DUR - 0.3)) / 0.3)   # 最後に下へ引っこむ
    # 馬：下からぴょこっと出て、首をかしげる
    hh = int(H * (0.62 if not vert else 0.36)); hw = int(HORSE.width * hh / HORSE.height)
    hx = int(W * (0.66 if not vert else 0.5)); 
    rise = back(t / 0.38) - 1.25 * out
    hy = int(H + hh * 0.06 + hh * (1 - rise))  # 下端の位置
    ang = 9 * math.sin(max(0, t - 0.3) * 9) * math.exp(-max(0, t - 0.3) * 2.2)
    sq = 1 + 0.08 * math.sin(clamp(t / 0.38) * math.pi)
    hz = HORSE.resize((int(hw / sq), int(hh * sq)), Image.BILINEAR).rotate(ang, expand=True, resample=Image.BICUBIC)
    im = base.convert('RGBA')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); m = hz.getchannel('A').point(lambda v: int(v * 0.5))
    sh.paste((0, 0, 0, 255), (hx - hz.width // 2 + 14, hy - hz.height + 20), m); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    im.alpha_composite(hz, (hx - hz.width // 2, hy - hz.height))
    # 文字
    d = ImageDraw.Draw(im)
    a1 = back((t - 0.16) / 0.3, 2.4); fade = 1 - out
    if t > 0.16 and fade > 0.01:
        size = int((150 if not vert else 130) * (0.55 + 0.45 * a1)); f = font(size)
        cx, cy = (int(W * 0.32), int(H * 0.46)) if not vert else (W // 2, int(H * 0.3))
        L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
        ld.text((cx, cy + 8), 'ちゃるめら', font=f, fill=(0, 0, 0, 120), anchor='mm', stroke_width=size // 9, stroke_fill=(0, 0, 0, 120))
        L = L.filter(ImageFilter.GaussianBlur(8)); ld = ImageDraw.Draw(L)
        ld.text((cx, cy), 'ちゃるめら', font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=size // 12, stroke_fill=(20, 40, 90, 255))
        a2 = ease((t - 0.36) / 0.25)
        if a2 > 0:
            fs = font(int(size * 0.33)); yy = cy + int(size * 0.78) + int(20 * (1 - a2))
            ld.text((cx, yy), '「へぇ」が見つかるチャンネル', font=fs, fill=(255, 255, 255, int(255 * a2)), anchor='mm', stroke_width=6, stroke_fill=(20, 40, 90, int(255 * a2)))
        if fade < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * fade)))
        if a1 < 1 and False: pass
        im.alpha_composite(L)
    return im.convert('RGB')
def sound(sr=48000, g=0.16):
    """小さく丸い2音（倍音なし）：ド→ソ。声と重ならない場所に置く"""
    n = int(DUR * sr); y = np.zeros(n, np.float32)
    for t0, f in ((0.06, 523.25), (0.22, 783.99)):
        L = 0.7; m = int(L * sr); tt = np.arange(m) / sr
        s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6) * np.minimum(1, tt / 0.005) * g
        i = int(t0 * sr); y[i:i + m] += s[:n - i].astype(np.float32)
    return y
