"""本編のオープニング（3秒。ユーザー指示 2026-12-14：「動画が急に始まるのはあれ。オープニングほしい」→ 0秒目から3秒・本編だけ）

使い方：
  python3 pipeline/opening.py make "<その回の問い（16字くらいまで）>" <op.mp4> [--bg <フックの1枚.jpg>] [--dark]
  python3 pipeline/opening.py prepend <op.mp4> <本編.mp4> <出力.mp4>
  ・make：2頭の馬（左＝ちゃるめら、右＝博士）が下から跳ねて出て、真ん中に「ちゃるめら」と「『へぇ』が見つかるチャンネル」、
    つづいてその回の問いが帯で出て、最後に白くはじけて本編へ。音は小さく丸い3音（ド・ミ・ソ、倍音なし）。
  ・--bg：その回の主役の写真（フックの絵）をぼかして背景に敷く。なしなら夜空の青のグラデーション。
  ・--dark：ホラー・心霊・都市伝説・災害の回。光を落とし、馬は跳ねずにすっと出る、音も低め・小さめ。
  ・prepend：本編の前に足す（解像度・fps・音をそろえて1本に）。説明欄の章（0:00 …）は、0:00 をそのままに、2つ目からは +3秒 する。
  ・ショートには入れない。本編の途中のチャンネルの合図（sting.py）は、オープニングを入れた回には入れない（2回は多い）。
"""
import math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, 'assets', 'branding')
FD = '/usr/share/fonts/opentype/noto/'
W, H, FPS, DUR, SR = 1920, 1080, 30, 3.0, 48000
_fc = {}
def font(s, w='Black'):
    k = (s, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + f'NotoSansCJK-{w}.ttc', s, index=0)
    return _fc[k]
def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u, s=1.9): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1

def load_horse(name):
    im = Image.open(os.path.join(B, name)).convert('RGBA')
    a = np.asarray(im.getchannel('A')).astype(np.float32); h = a.shape[0]
    a *= np.clip((h * 0.97 - np.arange(h)) / (h * 0.12), 0, 1)[:, None]   # 下の切れ目をぼかす
    im.putalpha(Image.fromarray(a.astype(np.uint8))); return im

def background(bg, dark):
    if bg:
        im = Image.open(bg).convert('RGB'); s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(22))
        im = ImageEnhance.Brightness(im).enhance(0.45 if dark else 0.7)
        tint = Image.new('RGB', (W, H), (4, 10, 30) if dark else (10, 30, 70)); im = Image.blend(im, tint, 0.25)
    else:
        y = np.linspace(0, 1, H)[:, None, None]
        top, bot = (np.array([6, 12, 30]), np.array([2, 4, 12])) if dark else (np.array([18, 46, 104]), np.array([6, 14, 40]))
        im = Image.fromarray(np.broadcast_to(top * (1 - y) + bot * y, (H, W, 3)).astype(np.uint8))
    # 真ん中にやわらかい光
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((W * 0.2, H * 0.05, W * 0.8, H * 0.85), fill=90 if dark else 150)
    g = g.filter(ImageFilter.GaussianBlur(160))
    im = Image.composite(Image.new('RGB', (W, H), (90, 150, 255) if not dark else (60, 90, 160)), im, g)
    return im.convert('RGBA')

def spaced(im, cx, y, text, size, w, fill, sp, a=1.0, shadow=True):
    f = font(size, w); d = ImageDraw.Draw(im)
    tw = sum(d.textlength(c, font=f) for c in text) + sp * (len(text) - 1); x = cx - tw / 2
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    if shadow:
        sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh); xx = x
        for c in text: ds.text((xx + 4, y + 7), c, font=f, fill=int(210 * a), anchor='ls'); xx += ds.textlength(c, font=f) + sp
        im.alpha_composite(Image.merge('RGBA', [Image.new('L', im.size, 0)] * 3 + [sh.filter(ImageFilter.GaussianBlur(10))]))
    xx = x
    for c in text: dl.text((xx, y), c, font=f, fill=fill + (int(255 * a),), anchor='ls'); xx += dl.textlength(c, font=f) + sp
    im.alpha_composite(lay)

def frame(t, base, horses, title, dark):
    im = base.copy()
    # 細い光の粒（ゆっくり上へ）
    rnd = np.random.RandomState(3); d = ImageDraw.Draw(im)
    for i in range(46):
        x = rnd.rand() * W; y0 = rnd.rand() * H; sp = 20 + rnd.rand() * 40; r = 1.5 + rnd.rand() * 2.5
        y = (y0 - t * sp) % H; a = int((60 + rnd.rand() * 90) * ease(t / 0.4))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 225, 255, a))
    # 2頭の馬（左＝ちゃるめら、右＝博士）。少しずらして下から出る
    for k, (hz, cx, t0, flip) in enumerate(((horses[0], W * 0.085, 0.0, False), (horses[1], W * 0.915, 0.14, True))):
        u = (t - t0) / 0.42
        rise = (ease(u) if dark else back(u, 2.2))
        if rise <= 0: continue
        hh = int(H * 0.5); sq = 1.0
        if not dark:   # 着地のつぶれ→戻り
            land = t - t0 - 0.42
            if 0 < land < 0.3: sq = 1 - 0.07 * math.sin(land / 0.3 * math.pi)
        bob = 0 if dark else 8 * math.sin((t - t0) * 6.5) * clamp((t - t0 - 0.5) / 0.3)
        ang = (-1 if flip else 1) * (5 * math.sin(max(0, t - t0 - 0.45) * 7) * math.exp(-max(0, t - t0 - 0.45) * 1.6))
        h1 = hz.transpose(Image.FLIP_LEFT_RIGHT) if flip else hz
        w1 = int(h1.width * hh / h1.height / sq); h2 = int(hh * sq)
        hs = h1.resize((w1, h2), Image.BILINEAR).rotate(ang, expand=True, resample=Image.BICUBIC)
        by = H * 1.0 + hh * 1.05 * (1 - rise) + bob   # 下の角から出て、あごが画面の下の端
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); m = hs.getchannel('A').point(lambda v: int(v * 0.45))
        sh.paste((0, 0, 0, 255), (int(cx - hs.width / 2 + 14), int(by - hs.height + 22)), m)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        im.alpha_composite(hs, (int(cx - hs.width / 2), int(by - hs.height)))
        # 名札
        na = ease((t - t0 - 0.35) / 0.2)
        if na > 0:
            nm = 'ちゃるめら' if k == 0 else '博士'; f = font(40, 'Bold'); tw = ImageDraw.Draw(im).textlength(nm, font=f)
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); yy = by - hs.height - 6
            dl.rounded_rectangle((cx - tw / 2 - 22, yy - 34, cx + tw / 2 + 22, yy + 26), 30, fill=(255, 255, 255, int(40 * na)), outline=(255, 255, 255, int(170 * na)), width=2)
            dl.text((cx, yy - 3), nm, font=f, fill=(255, 255, 255, int(255 * na)), anchor='mm'); im.alpha_composite(lay)
    # ロゴ文字
    a1 = ease((t - 0.25) / 0.3); s1 = 0.9 + 0.1 * back((t - 0.25) / 0.35)
    if a1 > 0:
        spaced(im, W / 2, int(H * 0.36), 'ちゃるめら', int(150 * s1), 'Black', (255, 255, 255), 10, a1)
        a2 = ease((t - 0.55) / 0.3)
        if a2 > 0:
            d2 = ImageDraw.Draw(im); lw = int(260 * a2)
            d2.rectangle((W / 2 - lw, int(H * 0.36) + 30, W / 2 + lw, int(H * 0.36) + 34), fill=(196, 28, 38, int(255 * a2)))
            spaced(im, W / 2, int(H * 0.36) + 110, '「へぇ」が見つかるチャンネル', 56, 'Bold', (215, 228, 245), 4, a2, shadow=False)
    # その回の問い（帯）
    if title:
        a3 = ease((t - 1.25) / 0.3) * (1 - ease((t - 2.75) / 0.2))
        if a3 > 0:
            f = font(62, 'Black'); tw = ImageDraw.Draw(im).textlength(title, font=f); y = int(H * 0.62)
            band = Image.new('RGBA', im.size, (0, 0, 0, 0)); db = ImageDraw.Draw(band)
            wv = (tw / 2 + 60) * ease((t - 1.25) / 0.35)
            db.rectangle((W / 2 - wv, y - 60, W / 2 + wv, y + 50), fill=(8, 12, 26, int(200 * a3)))
            db.rectangle((W / 2 - wv, y - 60, W / 2 - wv + 8, y + 50), fill=(196, 28, 38, int(255 * a3)))
            im.alpha_composite(band)
            ta = ease((t - 1.4) / 0.25) * a3
            if ta > 0: spaced(im, W / 2, y + 24, title, 62, 'Black', (255, 255, 255), 2, ta, shadow=False)
    # 最後：白くはじけて本編へ
    fl = ease((t - 2.72) / 0.18) * (1 - ease((t - 2.92) / 0.08)) if t < 2.99 else 0
    if fl > 0: im.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, int((150 if not dark else 90) * fl))))
    return im.convert('RGB')

def sound(dark):
    n = int(DUR * SR); out = np.zeros(n, np.float32); t = np.arange(int(0.9 * SR)) / SR
    notes = [(0.05, 523.25), (0.33, 659.25), (0.62, 783.99)] if not dark else [(0.05, 392.0), (0.45, 466.16), (0.9, 587.33)]
    for st, fq in notes:
        env = (1 - np.exp(-t * 400)) * np.exp(-t * (4.5 if not dark else 3.0))
        s = np.sin(2 * np.pi * fq * t) * env * (0.22 if not dark else 0.15); a = int(st * SR); out[a:a + len(s)] += s[:n - a]
    # 終わりの小さな丸い1音（本編へ）
    st = 2.72; fq = 1046.5 if not dark else 783.99; env = (1 - np.exp(-t * 400)) * np.exp(-t * 7)
    s = np.sin(2 * np.pi * fq * t) * env * 0.12; a = int(st * SR); out[a:a + len(s)] += s[:n - a]
    return out

def make(title, outp, bg=None, dark=False):
    base = background(bg, dark); horses = [load_horse('horse_cutout.png'), load_horse('horse_hakase.png')]
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, 'op.f32'); sound(dark).tofile(wav)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-b:v', '2500k',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest', outp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): enc.stdin.write(frame(i / FPS, base, horses, title, dark).tobytes())
    enc.stdin.close(); enc.wait(); print('ok', outp)

def prepend(op, main, outp):
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', op, '-i', main, '-filter_complex',
        '[0:v]scale=1920:1080,fps=30,setsar=1[v0];[1:v]scale=1920:1080,fps=30,setsar=1[v1];'
        '[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];'
        '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-preset', 'medium', '-b:v', '1100k', '-maxrate', '2000k', '-bufsize', '4000k', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', outp]); print('ok', outp)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'make':
        bg = a[a.index('--bg') + 1] if '--bg' in a else None
        make(a[1], a[2], bg, '--dark' in a)
    elif a[0] == 'prepend': prepend(a[1], a[2], a[3])
