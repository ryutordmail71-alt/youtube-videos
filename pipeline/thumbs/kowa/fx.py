"""派手なサムネ文字（グラデーション＋ひび割れの質感＋立体＋外側の光）"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SERIF = '/home/claude/youtube-videos/assets/fonts/KaiseiTokumin-ExtraBold.ttf'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'

def _noise(w, h, seed, scales=(4, 8, 16, 32, 64)):
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for s in scales:
        g = rng.standard_normal((h // s + 2, w // s + 2)).astype(np.float32)
        im = Image.fromarray(g).resize((w + s * 2, h + s * 2), Image.BICUBIC)
        out += np.asarray(im)[:h, :w] * amp; tot += amp; amp *= 0.6
    return out / tot

def crack_tex(w, h, seed=1):
    n = _noise(w, h, seed, (6, 12, 24, 48))
    r = np.abs(n); cr = np.clip(1 - r / 0.06, 0, 1) ** 2          # 細いひび
    n2 = _noise(w, h, seed + 7, (3, 6, 12))
    grain = 0.85 + 0.15 * np.tanh(n2 * 2)
    return np.clip(grain * (1 - 0.75 * cr), 0, 1)

def text_mask(text, font, size, pad, spacing=0):
    f = ImageFont.truetype(font, size)
    if spacing:
        ws = [f.getbbox(c) for c in text]; W = sum(b[2] - b[0] + spacing for b in ws) + pad * 2
    else:
        b = f.getbbox(text); W = b[2] - b[0] + pad * 2
    H = int(size * 1.35) + pad * 2
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    if spacing:
        x = pad
        for c, b in zip(text, ws):
            d.text((x - b[0], pad + int(size * 0.05)), c, font=f, fill=255); x += b[2] - b[0] + spacing
    else:
        d.text((pad - f.getbbox(text)[0], pad + int(size * 0.05)), text, font=f, fill=255)
    bb = m.getbbox(); m = m.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(W, bb[2] + pad), min(H, bb[3] + pad)))
    return m

def fancy(text, size, stops, glow, font=SERIF, stroke=None, seed=1, spacing=0, glow_r=None, glow_a=1.0, bevel=1.0):
    """stops: [(位置0..1, (r,g,b)), ...] 上から下へのグラデーション。glow: 外側の光の色"""
    pad = int(size * 0.45)
    m = text_mask(text, font, size, pad, spacing)
    w, h = m.size
    A = np.asarray(m).astype(np.float32) / 255
    ys = np.linspace(0, 1, h)[:, None]
    # 文字の上下の範囲でグラデーション
    rows = np.where(A.max(axis=1) > 0.5)[0]; y0, y1 = rows.min() / h, rows.max() / h
    t = np.clip((ys - y0) / max(1e-3, y1 - y0), 0, 1)
    col = np.zeros((h, w, 3), np.float32)
    for i in range(len(stops) - 1):
        (p0, c0), (p1, c1) = stops[i], stops[i + 1]
        k = np.clip((t - p0) / max(1e-3, p1 - p0), 0, 1)
        sel = (t >= p0) & (t <= p1)
        c = np.array(c0)[None, None, :] * (1 - k[..., None]) + np.array(c1)[None, None, :] * k[..., None]
        col = np.where(sel[..., None], np.broadcast_to(c, (h, w, 3)), col)
    tex = crack_tex(w, h, seed)[..., None]
    col = col * (0.38 + 0.62 * tex) + 40 * np.clip(_noise(w, h, seed + 3, (2, 4))[..., None] * 3 - 1.2, 0, 1)
    # 立体（左上から光）
    bl = np.asarray(m.filter(ImageFilter.GaussianBlur(size / 28))).astype(np.float32) / 255
    gy, gx = np.gradient(bl)
    sh = np.clip(-(gx + gy) * size / 9, -1, 1) * bevel
    sh = sh[..., None]; col = col * (1 + 0.55 * np.clip(sh, 0, 1)) * (1 - 0.45 * np.clip(-sh, 0, 1))
    # 上の縁のつや
    top = np.clip(1 - t / 0.25, 0, 1)[..., None] * 0.18
    col = col + 255 * top * (0.6 + 0.4 * tex)
    er = np.asarray(m.filter(ImageFilter.MinFilter(max(3, (size // 45) | 1)))).astype(np.float32) / 255
    edge = np.clip(A - er, 0, 1)[..., None]
    col = col * (1 - edge * 0.7) + np.array(stops[0][1])[None, None, :] * 0.4 * edge + 150 * edge
    fill = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert('RGBA'); fill.putalpha(m)
    # ふち（暗い）
    sw = stroke or max(4, size // 22)
    st = m.filter(ImageFilter.MaxFilter(sw * 2 + 1))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gr = glow_r or size / 9
    g = st.filter(ImageFilter.GaussianBlur(gr)).point(lambda v: min(255, int(v * 1.8 * glow_a)))
    gl = Image.new('RGBA', (w, h), glow + (0,)); gl.putalpha(g); out.alpha_composite(gl)
    g2 = st.filter(ImageFilter.GaussianBlur(gr * 0.35)).point(lambda v: min(255, int(v * 1.2 * glow_a)))
    gl2 = Image.new('RGBA', (w, h), tuple(min(255, c + 60) for c in glow) + (0,)); gl2.putalpha(g2); out.alpha_composite(gl2)
    s = Image.new('RGBA', (w, h), (8, 6, 12, 0)); s.putalpha(st); out.alpha_composite(s)
    out.alpha_composite(fill)
    return out

def plate(text, size, fg=(235, 235, 240), border=(200, 200, 210)):
    f = ImageFont.truetype(SERIF, size); b = f.getbbox(text)
    w, h = b[2] - b[0] + size, b[3] - b[1] + int(size * 0.7)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=(20, 16, 24, 230), outline=border, width=max(3, size // 14))
    d.rectangle((6, 6, w - 7, h - 7), outline=border, width=2)
    d.text((size // 2 - b[0], int(size * 0.35) - b[1]), text, font=f, fill=fg)
    return im
