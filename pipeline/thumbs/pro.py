"""プロっぽいサムネの部品（2026-11-30 ユーザー指示：まだ安っぽい、もっとクオリティ高く）。

考え方（伸びているチャンネルのサムネに共通すること）
- 主役は「切り抜いた本物の写真」を大きく1〜2つ。背景から浮かせる（縁の光・落ち影・背景ぼかし）。
- 背景は暗く、2色（寒色＋暖色）にまとめる。ごちゃごちゃした写真をそのまま使わない。
- 文字は短く（8〜12字）、極太ゴシック1種類。白＋1か所だけ強い色。小さい英語・ラベル・棒グラフは基本入れない。
- 「何かが起きている瞬間」を作る（動き・傾き・ひび・光）。ただ物が置いてあるだけの写真にしない。

使い方の例は examples_2026-11-30.py。切り抜きは rembg（setup.sh で入る。初回にモデルを GitHub から取得）。
"""
import os, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops

W, H = 1920, 1080
FONTDIR = '/usr/share/fonts/opentype/noto/'
def BLACK(s): return ImageFont.truetype(FONTDIR + 'NotoSansCJK-Black.ttc', s, index=0)
def SERIF(s): return ImageFont.truetype(FONTDIR + 'NotoSerifCJK-Black.ttc', s, index=0)

_sess = None
def cutout(path, cache_dir='/home/claude/.cutcache'):
    """写真から主役だけを切り抜いた RGBA（キャッシュあり）。"""
    global _sess
    os.makedirs(cache_dir, exist_ok=True)
    key = hashlib.md5(open(path, 'rb').read()).hexdigest()
    cp = f'{cache_dir}/{key}.png'
    if os.path.exists(cp): return Image.open(cp).convert('RGBA')
    from rembg import remove, new_session
    if _sess is None: _sess = new_session('isnet-general-use')
    out = remove(Image.open(path).convert('RGB'), session=_sess, post_process_mask=True)
    bb = out.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    if bb: out = out.crop(bb)
    out.save(cp); return out

def background(path, blur=18, dark=0.45, tint=(10, 30, 60), tint_a=0.45, cx=0.5, cy=0.5, zoom=1.15):
    """写真をぼかして暗くし、色をかぶせた背景。"""
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * cx); y = int((im.height - H) * cy)
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Brightness(im).enhance(dark)
    im = Image.blend(im, Image.new('RGB', (W, H), tint), tint_a)
    return im.convert('RGBA')

def gradient_bg(c1, c2, angle_left=True):
    a = np.linspace(0, 1, W)[None, :, None] if angle_left else np.linspace(0, 1, H)[:, None, None]
    arr = np.array(c1)[None, None, :] * (1 - a) + np.array(c2)[None, None, :] * a
    arr = np.broadcast_to(arr, (H, W, 3)).astype(np.uint8)
    return Image.fromarray(arr).convert('RGBA')

def grade(im, contrast=1.15, sat=1.1, bright=1.0):
    rgb = im.convert('RGB')
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast); rgb = ImageEnhance.Color(rgb).enhance(sat); rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    out = rgb.convert('RGBA'); out.putalpha(im.getchannel('A')); return out

def rim(sub, col, width=10, strength=230, blur=14):
    """切り抜きの縁に色の光をつける（背景から浮かせる）。"""
    a = sub.getchannel('A')
    edge = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(width * 2 + 1)), a).filter(ImageFilter.GaussianBlur(blur))
    glow = Image.new('RGBA', sub.size, col + (0,)); glow.putalpha(edge.point(lambda v: min(255, int(v * strength / 255 * 1.6))))
    pad = width * 3
    out = Image.new('RGBA', (sub.width + pad * 2, sub.height + pad * 2), (0, 0, 0, 0))
    g2 = Image.new('RGBA', out.size, (0, 0, 0, 0)); g2.paste(glow, (pad, pad), glow)
    g2 = g2.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(g2); out.alpha_composite(sub, (pad, pad)); return out

def place(canvas, sub, cx, cy, h=None, w=None, flip=False, rot=0, shadow=True):
    """中心 (cx,cy) に高さ h（または幅 w）で置く。落ち影つき。"""
    if flip: sub = sub.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: sub = sub.rotate(rot, expand=True, resample=Image.BICUBIC)
    s = (h / sub.height) if h else (w / sub.width)
    sub = sub.resize((int(sub.width * s), int(sub.height * s)), Image.LANCZOS)
    x, y = int(cx - sub.width / 2), int(cy - sub.height / 2)
    if shadow:
        sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        m = Image.new('RGBA', sub.size, (0, 0, 0, 170)); m.putalpha(sub.getchannel('A').point(lambda v: int(v * 0.7)))
        sh.paste(m, (x + 18, y + 28), m); canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)))
    _paste_clip(canvas, sub, x, y)
    return (x, y, sub.width, sub.height)

def _paste_clip(canvas, sub, x, y):
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); layer.paste(sub, (x, y), sub); canvas.alpha_composite(layer)

def light(canvas, x, y, r, col, a=160):
    g = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (a,)); canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.6)))

def vignette(canvas, k=0.6):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = np.clip(1 - k * np.clip(d - 0.35, 0, 1) ** 1.5, 0, 1)
    arr = np.asarray(canvas).astype(np.float32); arr[..., :3] *= m[..., None]
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def title(canvas, xy, text, size, fill=(255, 255, 255), anchor='la', stroke=0, stroke_fill=(0, 0, 0), shadow=True, grad=None, font=None):
    """極太の文字。やわらかい影＋細い縁。grad=(上の色,下の色) で縦グラデーション。"""
    f = (font or BLACK)(size)
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    if shadow:
        sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((xy[0] + 6, xy[1] + 10), text, font=f, fill=(0, 0, 0, 230), anchor=anchor, stroke_width=stroke + 10, stroke_fill=(0, 0, 0, 230))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    if grad:
        mask = Image.new('L', canvas.size, 0); ImageDraw.Draw(mask).text(xy, text, font=f, fill=255, anchor=anchor)
        bb = mask.getbbox() or (0, 0, W, H)
        g = np.zeros((H, W, 4), np.uint8); t = np.clip((np.arange(H) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None]
        for c in range(3): g[..., c] = (grad[0][c] * (1 - t) + grad[1][c] * t).astype(np.uint8)
        g[..., 3] = 255; gi = Image.fromarray(g, 'RGBA')
        if stroke: d.text(xy, text, font=f, fill=stroke_fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)
        canvas.alpha_composite(layer); layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); layer.paste(gi, (0, 0), mask)
    else:
        d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)
    canvas.alpha_composite(layer)
    return ImageDraw.Draw(canvas).textbbox(xy, text, font=f, anchor=anchor, stroke_width=stroke)

def grain(canvas, amt=4):
    arr = np.asarray(canvas).astype(np.int16); n = np.random.default_rng(0).normal(0, amt, arr.shape[:2])[..., None]
    arr[..., :3] = np.clip(arr[..., :3] + n, 0, 255); return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def save(canvas, path):
    canvas.convert('RGB').resize((1280, 720), Image.LANCZOS).save(path, quality=93)
    canvas.convert('RGB').resize((360, 203), Image.LANCZOS).save(path.replace('.jpg', '_small.png'))


# ---- 「P3型」（ユーザー決定 2026-12-13：赤が安っぽい → 深紅・光なし・うすい立体） ----
def MED(s): return ImageFont.truetype(FONTDIR + 'NotoSansCJK-Bold.ttc', s, index=0)

def _mask(size, xy, text, s, stroke=0, font=None):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).text(xy, text, font=(font or BLACK)(s), fill=255, anchor='ls', stroke_width=stroke, stroke_fill=255)
    return m

def _solid(canvas, m, col, a=255):
    l = Image.new('RGBA', canvas.size, tuple(col) + (0,)); l.putalpha(m.point(lambda v: v * a // 255)); canvas.alpha_composite(l)

def spaced(canvas, x, y, text, size, font=None, fill=(245, 247, 250), sp=6, shadow=True):
    """上の行の文字。少し細い太字（MED）で字の間を少しあける。左下が (x, y)。"""
    f = (font or MED)(size)
    if shadow:
        sh = Image.new('L', canvas.size, 0); d = ImageDraw.Draw(sh); xx = x
        for ch in text: d.text((xx + 4, y + 6), ch, font=f, fill=200, anchor='ls'); xx += d.textlength(ch, font=f) + sp
        _solid(canvas, sh.filter(ImageFilter.GaussianBlur(10)), (0, 0, 0), 220)
    d = ImageDraw.Draw(canvas); xx = x
    for ch in text: d.text((xx, y), ch, font=f, fill=fill, anchor='ls'); xx += d.textlength(ch, font=f) + sp
    return xx

def deep_red(canvas, xy, text, size, ext=10, font=None):
    """決めの一言（数字など）を深紅で。白フチ・赤い光は使わない。後ろを少し暗くして締め、うすい立体と上の縁の細いつや。左下が xy。"""
    x, y = xy; S = canvas.size
    _solid(canvas, _mask(S, xy, text, size, 30, font).filter(ImageFilter.GaussianBlur(60)), (0, 0, 8), 170)
    _solid(canvas, _mask(S, (x + 8, y + 12), text, size, 0, font).filter(ImageFilter.GaussianBlur(6)), (0, 0, 0), 200)
    for i in range(ext, 0, -1): _solid(canvas, _mask(S, (x + i * 0.6, y + i), text, size, 0, font), (88, 6, 14))
    m = _mask(S, xy, text, size, 0, font); bb = m.getbbox()
    t = np.clip((np.arange(S[1]) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None]
    g = np.zeros((S[1], S[0], 4), np.uint8)
    for c, (a0, a1) in enumerate(zip((196, 28, 38), (128, 6, 18))): g[..., c] = (a0 * (1 - t) + a1 * t).astype(np.uint8)
    g[..., 3] = np.asarray(m); canvas.alpha_composite(Image.fromarray(g, 'RGBA'))
    top = ImageChops.subtract(m, ImageChops.offset(m, 0, 4))
    _solid(canvas, top.filter(ImageFilter.GaussianBlur(1)), (255, 150, 140), 150)
    return bb

def sub_note(canvas, x, y, text, size=62):
    """「2012年まで」などの小さな条件：前に短い深紅の線を置く。"""
    ImageDraw.Draw(canvas).rectangle((x, y - 25, x + 70, y - 19), fill=(196, 28, 38))
    spaced(canvas, x + 90, y, text, size, MED, (190, 205, 225), 4, shadow=False)
