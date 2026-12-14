"""参考サムネの文字の見た目に寄せる：黒いふちなし・2色のまだら模様＋暗いひび・外側の色の光と暗い影"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fx import _noise, text_mask

def marble(text, size, c1, c2, vein, glow, font, seed=1, spacing=0, light=None):
    pad = int(size * 0.5)
    m = text_mask(text, font, size, pad, spacing); w, h = m.size
    A = np.asarray(m).astype(np.float32) / 255
    rows = np.where(A.max(axis=1) > 0.5)[0]
    t = np.clip((np.arange(h)[:, None] - rows.min()) / max(1, rows.max() - rows.min()), 0, 1)
    n = _noise(w, h, seed, (8, 16, 32, 64, 128))
    k = np.clip(0.5 + n * 0.7 + (t - 0.5) * 1.5, 0, 1)[..., None]        # 上は c1、下は c2 に寄りつつまだら
    col = np.array(c1)[None, None] * (1 - k) + np.array(c2)[None, None] * k
    if light:  # 明るいまだら
        l = (np.clip(_noise(w, h, seed + 11, (16, 32, 64)) * 2.2 - 0.7, 0, 1) * np.clip(1 - t * 1.4, 0, 1))[..., None]
        col = col * (1 - 0.6 * l) + np.array(light)[None, None] * 0.6 * l
    # 暗いひび（網目）
    r1 = np.abs(_noise(w, h, seed + 3, (12, 24, 48)))
    r2 = np.abs(_noise(w, h, seed + 5, (6, 12, 24)))
    cr = np.clip(1 - r1 / 0.03, 0, 1) ** 1.5 + 0.3 * np.clip(1 - r2 / 0.02, 0, 1) ** 2
    cr = np.clip(cr, 0, 1)[..., None]
    col = col * (1 - 0.85 * cr) + np.array(vein)[None, None] * 0.85 * cr
    # ざらつき
    g = _noise(w, h, seed + 9, (2, 3))[..., None]
    col = col * (0.94 + 0.10 * np.tanh(g * 3))
    # うすい立体
    bl = np.asarray(m.filter(ImageFilter.GaussianBlur(size / 30))).astype(np.float32) / 255
    gy, gx = np.gradient(bl); sh = np.clip(-(gx + gy) * size / 10, -1, 1)[..., None]
    col = col * (1 + 0.35 * np.clip(sh, 0, 1)) * (1 - 0.35 * np.clip(-sh, 0, 1))
    fill = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert('RGBA'); fill.putalpha(m)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    # 外側の色の光（広く）
    big = m.filter(ImageFilter.MaxFilter(max(3, (size // 30) | 1)))
    gl = Image.new('RGBA', (w, h), glow + (0,)); gl.putalpha(big.filter(ImageFilter.GaussianBlur(size / 7)).point(lambda v: min(255, int(v * 1.6)))); out.alpha_composite(gl)
    # 暗い影（文字のすぐ外）
    sd = Image.new('RGBA', (w, h), (5, 4, 10, 0)); sd.putalpha(big.filter(ImageFilter.GaussianBlur(size / 30)).point(lambda v: min(255, int(v * 1.3)))); out.alpha_composite(sd)
    out.alpha_composite(fill)
    return out

def plate(text, size, font):
    f = ImageFont.truetype(font, size); b = f.getbbox(text)
    w, h = b[2] - b[0] + int(size * 0.8), b[3] - b[1] + int(size * 0.6)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=(14, 12, 16, 235), outline=(190, 170, 120), width=max(3, size // 16))
    d.rectangle((7, 7, w - 8, h - 8), outline=(140, 125, 90), width=2)
    d.text((int(size * 0.4) - b[0], int(size * 0.3) - b[1]), text, font=f, fill=(240, 236, 228), stroke_width=2, stroke_fill=(0, 0, 0))
    return im
