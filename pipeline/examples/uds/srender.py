"""総集編（都市伝説 6話）の新しく作る場面：オープニング・各話の扉・エンディング・進み具合・ショート"""
import sys, json, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
G = '/home/claude/sou/w'; P = '/home/claude/youtube-videos/assets/photos/'
FPS = 30
D = json.load(open(f'{G}/dur.json'))
DISC = '※言い伝え・うわさをもとにした紹介です。実在の場所の立ち入り禁止区域には入らないでください'
EPS = [  # (番号, 名前, ひとこと, 写真, イメージか)
    (1, '時空のおっさん', 'だれもいない街に現れる作業着の男', P + 'jikuu-ossan/passage1.jpg', True),
    (2, '幻の駅', '東京の地下に眠る、明かりの消えたホーム', P + 'maboroshi-eki/05.jpg', True),
    (3, 'ブラックアイド・キッズ', '夜にドアをたたく、黒い目の子どもたち', P + 'black-eyed-kids/door1.jpg', True),
    (4, 'スカイフィッシュ', 'カメラにだけ写る、なぞの生き物', P + 'skyfish/sky.jpg', True),
    (5, 'ポリビアス', '遊ぶとおかしくなる、黒いゲーム機', P + 'polybius/06.jpg', True),
    (6, 'ビーレフェルト', '存在しないと言われた、人口34万人の町', P + 'bielefeld/09.jpg', False),
]
RED = (235, 50, 45); WHITE = (245, 245, 245); BLUE = (150, 200, 255)

def F(s, bold=False):
    from PIL import ImageFont
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-' + ('Bold' if bold else 'Black') + '.ttc', s, index=0)

_cache = {}
def photo(path, W=1920, H=1080, dark=0.55, tint=(8, 22, 48), tint_a=0.35, over=1.12, blur=0):
    k = (path, W, H, dark, tint_a, blur)
    if k in _cache: return _cache[k]
    im = Image.open(path).convert('RGB'); s = max(W * over / im.width, H * over / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Color(im).enhance(0.8)
    im = ImageEnhance.Brightness(im).enhance(dark); im = Image.blend(im, Image.new('RGB', im.size, tint), tint_a)
    _cache[k] = im; return im

def kb(im, t, T, W=1920, H=1080, z0=1.0, z1=1.06, dx=0.0):
    """ゆっくり寄る（Ken Burns）"""
    u = min(1, max(0, t / max(T, 0.01))); u = u * u * (3 - 2 * u)
    z = z0 + (z1 - z0) * u
    # 画像はすでに W*over 以上。中央を基準に、幅 W*over/z を切り出して縮小
    cw = im.width / z; ch = im.height / z
    cx = im.width / 2 + dx * u * (im.width - cw) / 2; cy = im.height / 2
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.resize((W, H), Image.BILINEAR, box=box)

rng = np.random.default_rng(3)
def _fogtex(W, H):
    n = rng.normal(0, 1, (H // 8, (W * 2) // 8)).astype(np.float32)
    im = Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((W * 2, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
    a = np.asarray(im).astype(np.float32) / 255; a = np.clip((a - 0.35) * 2.2, 0, 1)
    return a
FOG = {}
def fog(arr, t, k=0.16):
    H, W = arr.shape[:2]
    if (W, H) not in FOG: FOG[(W, H)] = _fogtex(W, H)
    f = FOG[(W, H)]; x = int(t * 18) % W
    a = f[:, x:x + W][..., None] * k
    return arr * (1 - a) + np.array([170, 185, 205], np.float32) * a

def layer(W=1920, H=1080): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def txt(L, xy, s, size, fill=WHITE, anchor='la', stroke=0, shadow=True, bold=False):
    return pro.title(L, xy, s, size, fill=fill, anchor=anchor, stroke=stroke, shadow=shadow, font=(lambda z: F(z, bold)))
def small(L, xy, s, size=24, fill=(215, 220, 230), anchor='la'):
    d = ImageDraw.Draw(L); f = F(size, True)
    d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=(0, 0, 0, 200), anchor=anchor); d.text(xy, s, font=f, fill=fill + (255,), anchor=anchor)
def arr(L): return np.asarray(L).astype(np.float32)
def comp(base, ov, f=1.0):
    a = ov[..., 3:4] / 255 * f; return base * (1 - a) + ov[..., :3] * a

def disc_layer(W=1920, H=1080, size=26, y=None):
    L = layer(W, H); small(L, (W // 2, y or H - 34), DISC, size, anchor='mm'); return arr(L)

def dots(L, cx, cy, n, cur, r=9, gap=30):
    d = ImageDraw.Draw(L); x0 = cx - gap * (n - 1) / 2
    for i in range(n):
        x = x0 + i * gap; on = i + 1 <= cur
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=(RED + (255,)) if i + 1 == cur else ((235, 235, 240, 255) if on else (255, 255, 255, 60)), outline=(255, 255, 255, 150), width=2)

class Out:
    def __init__(s, path, W=1920, H=1080):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    def w(s, a): s.p.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()

def fade_in(t, t0, d=0.4): return min(1, max(0, (t - t0) / d))

# ---------------- オープニング ----------------
def intro():
    cues = []; t = 0.3
    for k, gap in [('hook', 0.45), ('title', 0.35), ('l1', 0.25), ('l2', 0.25), ('l3', 0.25), ('l4', 0.25), ('l5', 0.25), ('l6', 0.4), ('calm', 0.7)]:
        cues.append((k, t)); t += D[k] + gap
    T = t; C = dict(cues)
    tag = layer(); small(tag, (60, 52), '都市伝説 総集編｜全6話', 30, fill=(230, 235, 245)); tag = arr(tag)
    dl = disc_layer()
    # hook
    h1 = layer(); txt(h1, (120, 500), '夜、ドアをたたく', 110, anchor='ls', stroke=3)
    h2 = layer(); txt(h2, (120, 700), '黒い目', 170, fill=RED, anchor='ls', stroke=5); txt(h2, (120 + 3 * 170 + 14, 700), 'の子どもたち', 110, anchor='ls', stroke=3); h1, h2 = arr(h1), arr(h2)
    im1 = layer(); small(im1, (1880, 52), '写真はイメージ', 22, anchor='ra'); im1 = arr(im1)
    # title
    t1 = layer(); txt(t1, (960, 400), '都市伝説', 210, anchor='mm', stroke=4)
    t2 = layer(); txt(t2, (960, 610), '総集編', 130, fill=RED, anchor='mm', stroke=4); txt(t2, (960, 770), '世界と日本の6つの話', 70, anchor='mm', stroke=2); t1, t2 = arr(t1), arr(t2)
    # list
    lst = []
    for n, name, sub, ph, im in EPS:
        L = layer(); small(L, (120, 360), f'第{n}話', 54, fill=(210, 225, 245))
        txt(L, (120, 570), name, 150 if len(name) <= 8 else 118, anchor='ls', stroke=4)
        txt(L, (124, 620), sub, 54, fill=(225, 230, 240), stroke=2, bold=True)
        dots(L, 1580, 900, 6, n)
        if im: small(L, (1880, 52), '写真はイメージ', 22, anchor='ra')
        lst.append(arr(L))
    c1 = layer(); txt(c1, (960, 420), '寝る前に・作業のおともに', 92, anchor='mm', stroke=3)
    txt(c1, (960, 560), 'ゆっくり聞いてください', 70, anchor='mm', stroke=2, bold=True)
    small(c1, (960, 760), '※言い伝え・うわさをもとにした紹介です', 40, anchor='mm')
    small(c1, (960, 820), '実在の場所の立ち入り禁止区域には入らないでください', 40, anchor='mm'); c1 = arr(c1)
    o = Out(f'{G}/intro_v.mp4'); N = int(T * FPS)
    for i in range(N):
        t = i / FPS
        if t < C['title'] - 0.2:
            b = np.asarray(kb(photo(P + 'black-eyed-kids/door1.jpg', dark=0.6), t, C['title'], z0=1.0, z1=1.12)).astype(np.float32)
            b = fog(b, t, 0.12); b = comp(b, h1, fade_in(t, 0.15, 0.5)); b = comp(b, h2, fade_in(t, 2.6, 0.5)); b = comp(b, im1)
        elif t < C['l1'] - 0.15:
            b = np.asarray(kb(photo(P + 'jikuu-ossan/fogstreet.jpg', dark=0.5), t - C['title'], 6, z0=1.02, z1=1.1)).astype(np.float32)
            b = fog(b, t, 0.18); b = comp(b, t1, fade_in(t, C['title'] - 0.2, 0.4)); b = comp(b, t2, fade_in(t, C['title'] + 1.6, 0.4))
        elif t < C['calm'] - 0.2:
            j = 0
            for q in range(6):
                if t >= C[f'l{q + 1}'] - 0.15: j = q
            st = C[f'l{j + 1}'] - 0.15; ph = EPS[j][3]
            b = np.asarray(kb(photo(ph, dark=0.55), t - st, 3.5, z0=1.0, z1=1.07, dx=0.5 if j % 2 else -0.5)).astype(np.float32)
            b = fog(b, t, 0.1); g = np.linspace(0.85, 0.15, 1920)[None, :, None]; b = b * (1 - g * 0.6)
            b = comp(b, lst[j], fade_in(t, st, 0.25))
        else:
            st = C['calm'] - 0.2
            b = np.asarray(kb(photo(P + 'black-eyed-kids/park3.jpg', dark=0.45), t - st, 5, z0=1.0, z1=1.06)).astype(np.float32)
            b = fog(b, t, 0.2); b = comp(b, c1, fade_in(t, st, 0.4))
        b = comp(b, tag);
        if t < C['calm'] - 0.2: b = comp(b, dl)
        if t > T - 0.5: b = b * max(0, (T - t) / 0.5)
        o.w(b)
    o.close(); json.dump({'T': T, 'cues': cues}, open(f'{G}/intro.json', 'w'))

# ---------------- 各話の扉 ----------------
def card(n):
    _, name, sub, ph, im = EPS[n - 1]; k = f'c{n}'; t0 = 0.35; T = t0 + D[k] + 0.9
    L = layer(); small(L, (960, 330), f'第{n}話　／　全6話', 44, fill=(210, 225, 245), anchor='mm')
    txt(L, (960, 500), name, 150 if len(name) <= 8 else 120, anchor='mm', stroke=4)
    txt(L, (960, 640), sub, 56, anchor='mm', stroke=2, bold=True, fill=(225, 230, 240))
    dots(L, 960, 760, 6, n, r=11, gap=40)
    if im: small(L, (1880, 52), '写真はイメージ', 22, anchor='ra')
    L = arr(L); dl = disc_layer()
    o = Out(f'{G}/card{n}_v.mp4'); N = int(T * FPS)
    for i in range(N):
        t = i / FPS
        b = np.asarray(kb(photo(ph, dark=0.42, blur=3), t, T, z0=1.0, z1=1.08)).astype(np.float32)
        b = fog(b, t + n * 7, 0.16)
        b = comp(b, L, fade_in(t, 0.1, 0.4)); b = comp(b, dl)
        b = b * min(1, t / 0.35) * min(1, (T - t) / 0.3)
        o.w(b)
    o.close(); return T

# ---------------- 最後の質問 ----------------
def outro():
    t0 = 0.3; T = t0 + D['outro'] + 1.0
    tiles = []
    for n, name, sub, ph, im in EPS:
        x = photo(ph, W=520, H=292, dark=0.6, over=1.0).resize((520, 292))
        tiles.append(x)
    base = Image.new('RGB', (1920, 1080), (8, 12, 22))
    bg = photo(P + 'jikuu-ossan/fogstreet.jpg', dark=0.3, blur=12).resize((1920, 1080)); base.paste(bg)
    L = layer(); txt(L, (960, 115), 'いちばん怖かったのは？', 86, anchor='mm', stroke=3)
    small(L, (960, 1036), 'コメントで「第○話」と教えてください', 42, anchor='mm', fill=(235, 238, 245))
    pos = []
    for i, (n, name, *_r) in enumerate(EPS):
        x = 130 + (i % 3) * 570; y = 220 + (i // 3) * 380; pos.append((x, y))
    lays = []
    for i, (n, name, *_r) in enumerate(EPS):
        x, y = pos[i]; Ti = layer()
        Ti.paste(tiles[i].convert('RGBA'), (x, y)); d = ImageDraw.Draw(Ti); d.rectangle((x, y, x + 519, y + 291), outline=(255, 255, 255, 120), width=2)
        d.ellipse((x + 16, y + 16, x + 86, y + 86), fill=RED + (255,)); d.text((x + 51, y + 51), str(n), font=F(48), fill=(255, 255, 255, 255), anchor='mm')
        small(Ti, (x + 260, y + 330), name, 38, anchor='mm', fill=(240, 242, 248)); lays.append(arr(Ti))
    L = arr(L); b0 = np.asarray(base).astype(np.float32)
    o = Out(f'{G}/outro_v.mp4'); N = int(T * FPS)
    for i in range(N):
        t = i / FPS; b = fog(b0.copy(), t, 0.12); b = comp(b, L, fade_in(t, 0.1, 0.4))
        for j in range(6): b = comp(b, lays[j], fade_in(t, 0.3 + j * 0.45, 0.3))
        b = b * min(1, t / 0.3); o.w(b)
    o.close(); return T

# ---------------- 進み具合（本編の右下） ----------------
def progress(n):
    L = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y0, x1, y1 = 1560, 968, 1890, 1012
    d.rounded_rectangle((x0, y0, x1, y1), 22, fill=(0, 0, 0, 120))
    d.text((x0 + 22, (y0 + y1) / 2), f'第{n}話／全6話', font=F(24, True), fill=(235, 238, 245, 235), anchor='lm')
    for i in range(6):
        cx = x0 + 200 + i * 20; cy = (y0 + y1) / 2; r = 6
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(RED + (235,)) if i + 1 == n else ((230, 230, 235, 220) if i + 1 < n else (255, 255, 255, 70)))
    L.save(f'{G}/prog{n}.png')

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'intro': intro()
    elif what == 'cards':
        TT = {n: card(n) for n in range(1, 7)}; json.dump(TT, open(f'{G}/cards.json', 'w'))
    elif what == 'outro': json.dump({'T': outro()}, open(f'{G}/outro.json', 'w'))
    elif what == 'prog':
        for n in range(1, 7): progress(n)
