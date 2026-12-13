"""本編のオープニング（約3秒。ユーザー指示 2026-12-14：「動画が急に始まるのはあれ。オープニングほしい」→ 0秒目から・本編だけ。
同日「もっとクオリティ上げたバージョン」→ v2：奥行き・光・ばねの動き・文字の1字ずつの登場・光の走り・丸窓で本編へ開く）

使い方：
  python3 pipeline/opening.py make "<その回の問い（16字くらいまで）>" <op.mp4> [--bg <主役の写真.jpg>] [--dark] [--voice]
  python3 pipeline/opening.py prepend <op.mp4> <本編.mp4> <出力.mp4>
  ・make：
      0.0s  その回の写真をぼかした奥の背景に、上から光の筋、手前と奥に光の粒（奥行き）。カメラはゆっくり寄る
      0.05s ちゃるめら（左下）、0.2s 博士（右下）が やわらかく弾んで出る（動きのぶれ・縁の光）
      0.42s 「ちゃるめら」が1字ずつふわっと降りてくる → 深紅の線がのびる → 「『へぇ』が見つかるチャンネル」が字間をつめながら出る
      1.0s  2頭がロゴのほうを見る、1.22s 博士の眼鏡がきらり、1.32s ロゴに光がすっと走る
      1.58s その回の問いの帯（すりガラスの板＋深紅の印）、文字が左から現れる
      2.5s  ふちのやわらかい丸窓が0.9秒かけて広がり、本編へ（prepend で重ねる）
      音：小さく丸い鈴の音（ド・ミ・ソ＋光の走りに高いド。倍音なし・短い響き）。--voice でちゃるめら（ずんだもん）の「はじまるよ！」を足せる（ふだんは無し：ユーザー評価 2026-12-14「雑学用は少し前のめり」→ 動きと音を落ち着かせた）
  ・--bg：その回の主役の写真。なしなら夜の青のグラデーション。
  ・--dark：ホラー・心霊・都市伝説・災害の回。光を落とし、跳ねずにすっと出る、声なし、音は低め・小さめ。
  ・prepend：オープニングの最後0.9秒と本編の頭を「丸窓が開く」切り替えで重ねて1本に。本編の音は 2.5秒 から始まる。
    説明欄の章は、0:00 はそのまま、2つ目からは +3秒（2.5秒ずれる）。
  ・ショートには入れない。オープニングを入れた本編には、途中のチャンネルの合図（sting.py）は入れない。
  ・声を使うときは VOICEVOX を先に起動しておく。ロゴの字は assets/fonts/MPLUSRounded1c-ExtraBold.ttf（SIL OFL）。
"""
import math, os, subprocess, sys, tempfile, json, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BR = os.path.join(ROOT, 'assets', 'branding')
LOGO_FONT = os.path.join(ROOT, 'assets', 'fonts', 'MPLUSRounded1c-ExtraBold.ttf')
FD = '/usr/share/fonts/opentype/noto/'
W, H, FPS, DUR, SR = 1920, 1080, 30, 3.4, 48000
XF = 2.5    # 本編へ切り替え始める秒
TD = 0.9    # 切り替えの長さ（ユーザー評価 2026-12-14「切り替えが急すぎる」→ 0.45秒の硬い丸から、0.9秒のふちのやわらかい丸に）
RED = (196, 28, 38)

def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def spring(u, k=9.0, d=5.0):  # 0→1 に弾んで落ち着く
    if u <= 0: return 0.0
    return 1 - math.exp(-d * u) * math.cos(k * u)
def noto(s, w='Black'): return ImageFont.truetype(FD + f'NotoSansCJK-{w}.ttc', s, index=0)

# ---------- 重ね方（float32・premultiplied） ----------
def _clip(dst, spr, x, y):
    x, y = int(round(x)), int(round(y)); h, w = spr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x0 >= x1 or y0 >= y1: return None
    return (y0, y1, x0, x1), spr[y0 - y:y1 - y, x0 - x:x1 - x]

def over(dst, spr, x, y, k=1.0):
    r = _clip(dst, spr, x, y)
    if r is None: return
    (y0, y1, x0, x1), s = r; s = s * k
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - s[..., 3:4]) + s[..., :3]

def add(dst, rgb, x, y, k=1.0):
    r = _clip(dst, rgb, x, y)
    if r is None: return
    (y0, y1, x0, x1), s = r; dst[y0:y1, x0:x1] += s[..., :3] * k

def xform(spr, sx, sy, rot, pivot=(0.5, 1.0)):
    """拡大縮小と回転。返り値：(絵, 絵の中の pivot の位置)"""
    h, w = spr.shape[:2]; px, py = pivot[0] * w, pivot[1] * h
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    A = np.array([[c * sx, s * sy], [-s * sx, c * sy]], np.float32)
    corners = np.array([[0, 0], [w, 0], [0, h], [w, h]], np.float32) - [px, py]
    tc = corners @ A.T; mn = tc.min(0); mx = tc.max(0)
    M = np.zeros((2, 3), np.float32); M[:, :2] = A; M[:, 2] = -np.array([px, py]) @ A.T - mn
    out = cv2.warpAffine(spr, M, (int(mx[0] - mn[0]) + 2, int(mx[1] - mn[1]) + 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return out, -mn

# ---------- 素材 ----------
def text_sprite(text, f, fill=(255, 255, 255), grad=None, track=0.0):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d0.textlength(c, font=f) for c in text]; tw = int(sum(ws) + track * (len(text) - 1)) + 40
    asc, desc = f.getmetrics(); hh = asc + desc + 40
    m = Image.new('L', (tw, hh), 0); d = ImageDraw.Draw(m); x = 20.0
    for c, w in zip(text, ws): d.text((x, 20), c, font=f, fill=255); x += w + track
    a = np.asarray(m).astype(np.float32) / 255
    rgb = np.zeros((hh, tw, 3), np.float32)
    if grad:
        t = np.linspace(0, 1, hh)[:, None]
        for c in range(3): rgb[..., c] = (grad[0][c] * (1 - t) + grad[1][c] * t) / 255
    else: rgb[:] = np.array(fill, np.float32) / 255
    return np.concatenate([rgb * a[..., None], a[..., None]], -1)

def shadow_of(spr, blur, alpha):
    pad = int(blur * 3); a = cv2.copyMakeBorder(spr[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    a = cv2.GaussianBlur(a, (0, 0), blur) * alpha
    return np.concatenate([np.zeros(a.shape + (3,), np.float32), a[..., None]], -1)

def horse_sprite(name, flip, hh, dark):
    im = Image.open(os.path.join(BR, name)).convert('RGBA')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    s = hh / im.height; im = im.resize((int(im.width * s), hh), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255; h = a.shape[0]
    a[..., 3] *= np.clip((h * 0.98 - np.arange(h)) / (h * 0.10), 0, 1)[:, None]   # 下の切れ目をぼかす
    al = a[..., 3]
    er = cv2.erode(al, np.ones((7, 7), np.uint8)); edge = cv2.GaussianBlur(np.clip(al - er, 0, 1), (0, 0), 2.5)
    edge *= np.linspace(1.0, 0.15, h)[:, None]                                       # 上から当たる縁の光
    rimc = np.array([0.75, 0.86, 1.0], np.float32) * (0.5 if dark else 1.0)
    rgb = a[..., :3] * (0.78 if dark else 1.0) + edge[..., None] * rimc * 0.9
    if dark: rgb *= np.array([0.85, 0.9, 1.05], np.float32)
    rgb = np.clip(rgb, 0, 1)
    return np.concatenate([rgb * al[..., None], al[..., None]], -1).astype(np.float32)

def disc(r, blur):
    n = int(r * 2 + blur * 6 + 6); m = np.zeros((n, n), np.float32)
    cv2.circle(m, (n // 2, n // 2), max(1, int(r)), 1.0, -1, cv2.LINE_AA)
    if blur > 0: m = cv2.GaussianBlur(m, (0, 0), blur)
    return m

def flare():
    n = 140; m = np.zeros((n, n), np.float32); c = n // 2
    cv2.line(m, (8, c), (n - 8, c), 1.0, 2, cv2.LINE_AA); cv2.line(m, (c, 26), (c, n - 26), 0.7, 2, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.2); d = disc(5, 4); o = (n - d.shape[0]) // 2
    m[o:o + d.shape[0], o:o + d.shape[1]] += d * 1.2
    return np.clip(m, 0, 1)

def background(bg, dark):
    bw, bh = int(W * 1.15), int(H * 1.15)
    if bg:
        im = cv2.cvtColor(cv2.imread(bg), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        s = max(bw / im.shape[1], bh / im.shape[0])
        im = cv2.resize(im, (int(im.shape[1] * s) + 2, int(im.shape[0] * s) + 2), interpolation=cv2.INTER_AREA)
        y0, x0 = (im.shape[0] - bh) // 2, (im.shape[1] - bw) // 2; im = im[y0:y0 + bh, x0:x0 + bw]
        im = cv2.GaussianBlur(im, (0, 0), 18); g = im.mean(-1, keepdims=True); im = im * 0.55 + g * 0.45
        tint = np.array([0.03, 0.08, 0.20] if not dark else [0.02, 0.03, 0.08], np.float32)
        im = im * (0.55 if not dark else 0.32) + tint * 0.6
    else:
        y = np.linspace(0, 1, bh)[:, None, None]
        top, bot = (np.array([0.07, 0.17, 0.38]), np.array([0.02, 0.05, 0.14])) if not dark else (np.array([0.03, 0.05, 0.11]), np.array([0.01, 0.015, 0.04]))
        im = np.broadcast_to(top * (1 - y) + bot * y, (bh, bw, 3)).copy()
    return im.astype(np.float32)

def god_rays(dark):
    q = 4; w, h = W // q, H // q; m = np.zeros((h, w), np.float32); rnd = np.random.RandomState(7)
    ox, oy = w * 0.5, -h * 0.25
    for i in range(26):
        ang = math.radians(90 + rnd.uniform(-38, 38)); L = h * 1.6
        cv2.line(m, (int(ox), int(oy)), (int(ox + math.cos(ang) * L), int(oy + math.sin(ang) * L)), float(rnd.uniform(0.25, 1.0)), int(rnd.uniform(3, 13)), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 6) * np.linspace(1, 0, h)[:, None] ** 1.4
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    col = np.array([0.55, 0.75, 1.0] if not dark else [0.35, 0.45, 0.7], np.float32)
    return (m[..., None] * col * (0.22 if not dark else 0.10)).astype(np.float32)

def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    return (1 - 0.55 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)

# ---------- 音 ----------
def tts(text, speaker=3, speed=1.15):
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def post(path, data=None, raw=False):
        req = urllib.request.Request('http://127.0.0.1:50021' + path, data=json.dumps(data).encode() if data is not None else b'',
                                     headers={'Content-Type': 'application/json'}, method='POST')
        r = op.open(req, timeout=120).read(); return r if raw else json.loads(r)
    q = post('/audio_query?' + urllib.parse.urlencode(dict(text=text, speaker=speaker)))
    q['speedScale'] = speed; q['intonationScale'] = 1.35; q['prePhonemeLength'] = 0.02; q['postPhonemeLength'] = 0.05
    tmp = tempfile.mktemp(suffix='.wav'); open(tmp, 'wb').write(post(f'/synthesis?speaker={speaker}', q, raw=True))
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', tmp, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).copy()

def chime(fq, dur=1.4, amp=0.2, decay=3.2):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * fq * t) * (1 - np.exp(-t * 300)) * np.exp(-t * decay) * amp).astype(np.float32)

def sound(dark, voice):
    n = int(DUR * SR) + SR; out = np.zeros(n, np.float32)
    def put(s, st, k=1.0):
        a = int(st * SR); out[a:a + len(s)] += s[:n - a] * k
    if not dark:
        for st, fq in [(0.08, 523.25), (0.36, 659.25), (0.64, 783.99)]: put(chime(fq, amp=0.12, decay=2.6), st)
        put(chime(1046.5, amp=0.05, decay=4.5), 1.34)
    else:
        for st, fq in [(0.1, 392.0), (0.55, 466.16), (1.0, 587.33)]: put(chime(fq, amp=0.11, decay=2.2), st)
        put(chime(783.99, amp=0.05, decay=5), 2.45)
    dry = out.copy()   # 短い響き（遅らせて重ねるだけ。ノイズは使わない）
    for ms, g in [(41, 0.28), (67, 0.22), (97, 0.17), (131, 0.12), (173, 0.08)]:
        d = int(ms / 1000 * SR); out[d:] += dry[:-d] * g
    if voice and not dark:
        try: put(tts('はじまるよ！'), 0.62, 0.9)
        except Exception as e: print('声なしで作ります：', e)
    return out[:int(DUR * SR)]

# ---------- 1こま ----------
class Opening:
    def __init__(self, title, bg, dark):
        self.title, self.dark = title, dark
        self.bg = background(bg, dark); self.rays = god_rays(dark); self.vig = vignette()
        hh = int(H * 0.47); self.hs = hh / 895.0
        self.h1 = horse_sprite('horse_cutout.png', False, hh, dark); self.h2 = horse_sprite('horse_hakase.png', True, hh, dark)
        lf = ImageFont.truetype(LOGO_FONT, 196); self.track = 14
        self.letters = [text_sprite(c, lf, grad=((255, 255, 255), (212, 224, 243))) for c in 'ちゃるめら']
        self.lsh = [shadow_of(s, 10, 0.6) for s in self.letters]
        # 文字のまわりの青いうすい光（ロゴを背景から浮かせる）
        self.lglow = []
        for sp in self.letters:
            g = shadow_of(sp, 16, 0.55); g[..., :3] = g[..., 3:4] * np.array([0.35, 0.6, 1.0], np.float32); self.lglow.append(g)
        # 文字の下にうすい厚み（暗い青の層を少し下にずらす）
        self.ldepth = []
        for sp in self.letters:
            d = sp.copy(); d[..., :3] = d[..., 3:4] * np.array([0.32, 0.4, 0.58], np.float32); self.ldepth.append(d)
        d0 = ImageDraw.Draw(Image.new('L', (1, 1))); self.adv = [d0.textlength(c, font=lf) for c in 'ちゃるめら']
        self.logo_w = sum(self.adv) + self.track * 4
        self.qspr = text_sprite(title, noto(54, 'Black'), track=2) if title else None
        self.tag_f = noto(52, 'Bold')
        rnd = np.random.RandomState(11); self.bokeh = []
        for i in range(34):
            dp = int(rnd.choice([0, 1, 2], p=[0.5, 0.35, 0.15])); s = disc([3, 7, 16][dp] * rnd.uniform(0.7, 1.3), [1.0, 3.0, 9.0][dp])
            self.bokeh.append(dict(x=rnd.rand() * W, y=rnd.rand() * H, sp=[18, 34, 60][dp] * rnd.uniform(0.7, 1.3), dp=dp,
                                   spr=np.dstack([s, s, s]) * np.array([0.75, 0.88, 1.0], np.float32), a=[0.55, 0.35, 0.22][dp] * rnd.uniform(0.6, 1.0), ph=rnd.rand() * 6.28))
        f = flare(); self.flare = np.dstack([f, f, f]) * np.array([1, 0.97, 0.9], np.float32)
        # ロゴの文字の形（光の走り用）
        self.logo_mask = None

    def horses(self, cv, t):
        dark = self.dark
        for k, (spr, cx, t0, sgn) in enumerate(((self.h1, W * 0.1, 0.05, 1), (self.h2, W * 0.9, 0.2, -1))):
            u = t - t0
            if u <= 0: continue
            if dark: rise, sy, rot = ease(u / 0.6), 1.0, 0.0
            else:
                rise = spring(u / 1.25, 7.5, 7.5); vel = (spring((u + 0.01) / 1.25, 7.5, 7.5) - rise) / 0.01
                sy = 1 + 0.025 * math.tanh(vel / 4)                   # のびる・つぶれる
                rot = sgn * 4 * math.exp(-4 * u) * math.cos(7 * u)
            look = ease((t - 0.95) / 0.3) * (1 - 0.6 * ease((t - 1.9) / 0.4))   # ロゴのほうを見る
            rot += sgn * -4 * look
            bob = 0 if dark else 3 * math.sin(u * 3.5) * ease((u - 0.8) / 0.5)
            out, p = xform(spr, 1 / math.sqrt(sy), sy, rot, (0.5, 1.0))
            by = H + 6 + (1 - rise) * spr.shape[0] * 1.05 + bob
            over(cv, out, cx - p[0], by - p[1])
            if k == 1 and not dark:   # 眼鏡のきらり
                g = ease((t - 1.22) / 0.12) * (1 - ease((t - 1.42) / 0.2))
                if g > 0:
                    lx, ly = (651 - 500 - 40) * self.hs, (285 - 45) * self.hs
                    px, py = lx - spr.shape[1] / 2, ly - spr.shape[0]
                    a = math.radians(rot); gx = cx + px * math.cos(a) + py * math.sin(a); gy = by - px * math.sin(a) + py * math.cos(a)
                    add(cv, self.flare, gx - self.flare.shape[1] / 2, gy - self.flare.shape[0] / 2, 0.9 * g)

    def frame(self, t):
        dark = self.dark
        z = 1.0 - 0.06 * eout(t / DUR); bh, bw = self.bg.shape[:2]                     # 奥：ゆっくり寄る
        sw, sh = int(bw * 0.87 * z), int(bh * 0.87 * z); x0, y0 = (bw - sw) // 2, (bh - sh) // 2
        cv = cv2.resize(self.bg[y0:y0 + sh, x0:x0 + sw], (W, H), interpolation=cv2.INTER_LINEAR)
        cv += self.rays * (ease(t / 0.8) * (0.85 + 0.15 * math.sin(t * 2.2)))
        for b in self.bokeh:                                                             # 光の粒（奥行き）
            y = (b['y'] - t * b['sp']) % (H + 80) - 40; x = b['x'] + math.sin(t * 0.8 + b['ph']) * 8 * (b['dp'] + 1)
            x = W / 2 + (x - W / 2) * (1 + 0.04 * (b['dp'] + 1) * eout(t / DUR)); s = b['spr']
            add(cv, s, x - s.shape[1] / 2, y - s.shape[0] / 2, b['a'] * ease(t / 0.5) * (0.6 if dark else 1.0))
        if not dark and t < 0.95:                                                        # 動きのぶれ
            acc = np.zeros_like(cv)
            for dt in (0.0, 1 / 90, 2 / 90):
                c2 = cv.copy(); self.horses(c2, t - dt); acc += c2
            cv = acc / 3
        else: self.horses(cv, t)
        # ロゴ：1字ずつふわっと降りてくる
        cy = int(H * 0.36); x = W / 2 - self.logo_w / 2; lm = np.zeros((H, W), np.float32)
        for i, (spr, shs, adv, gl, dpth) in enumerate(zip(self.letters, self.lsh, self.adv, self.lglow, self.ldepth)):
            u = t - (0.42 + 0.065 * i)
            if u > 0:
                s = spring(u / 1.2, 9, 9) if not dark else ease(u / 0.5); a = ease(u / 0.28)
                sc = 0.85 + 0.15 * s; dy = -34 * (1 - s)
                ax, ay = x - 20 + spr.shape[1] / 2, cy + dy                           # 字の足もとのまん中
                o, p = xform(spr, sc, sc, 0, (0.5, 0.78)); so, sp_ = xform(shs, sc, sc, 0, (0.5, 0.78))
                go, gp = xform(gl, sc, sc, 0, (0.5, 0.78)); do, dp_ = xform(dpth, sc, sc, 0, (0.5, 0.78))
                over(cv, so, ax - sp_[0] + 4, ay - sp_[1] + 14, a)
                add(cv, go, ax - gp[0], ay - gp[1], 0.5 * a * (0.5 if dark else 1.0))
                for k in (5, 3): over(cv, do, ax - dp_[0], ay - dp_[1] + k, a)
                over(cv, o, ax - p[0], ay - p[1], a)
                if t > 1.3:
                    r = _clip(lm[..., None], o[..., 3:4], ax - p[0], ay - p[1])
                    if r is not None: (yy0, yy1, xx0, xx1), aa = r; lm[yy0:yy1, xx0:xx1] = np.maximum(lm[yy0:yy1, xx0:xx1], aa[..., 0])
            x += adv + self.track
        sw_t = (t - 1.32) / 0.5                                                          # ロゴに光が走る
        if 0 < sw_t < 1 and not dark:
            band = np.zeros((H, W), np.float32); bx = W / 2 - self.logo_w / 2 - 200 + (self.logo_w + 400) * eout(sw_t)
            pts = np.array([[bx + 60, cy - 220], [bx + 140, cy - 220], [bx - 20, cy + 80], [bx - 100, cy + 80]], np.int32)
            cv2.fillConvexPoly(band, pts, 1.0, cv2.LINE_AA); band = cv2.GaussianBlur(band, (0, 0), 9)
            cv += (band * lm)[..., None] * 0.6
        ul = eout((t - 0.98) / 0.35)                                                     # 深紅の線
        if ul > 0:
            half = 300 * ul; yl = cy + 46
            cv2.rectangle(cv, (int(W / 2 - half), yl), (int(W / 2 + half), yl + 6), tuple(float(c) / 255 for c in RED), -1, cv2.LINE_AA)
        ta = ease((t - 1.05) / 0.35)                                                     # キャッチ：字間をつめながら
        if ta > 0:
            tr = 6 + 26 * (1 - eout((t - 1.05) / 0.6))
            spr = text_sprite('「へぇ」が見つかるチャンネル', self.tag_f, fill=(222, 232, 248), track=tr)
            over(cv, spr, W / 2 - spr.shape[1] / 2, cy + 70, ta)
        if self.qspr is not None:                                                        # その回の問い
            qa = ease((t - 1.58) / 0.25); q = self.qspr
            if qa > 0:
                bw_ = q.shape[1] + 80; bh_ = 96; bx0 = int(W / 2 - bw_ / 2); by0 = int(H * 0.63 - bh_ / 2)
                x1 = int(bx0 + bw_ * eout((t - 1.58) / 0.35)); roi = cv[by0:by0 + bh_, bx0:x1]
                if roi.size:
                    glass = cv2.GaussianBlur(roi, (0, 0), 14) * 0.45 + np.array([0.02, 0.03, 0.07], np.float32) * 0.55
                    cv[by0:by0 + bh_, bx0:x1] = roi * (1 - 0.92 * qa) + glass * 0.92 * qa
                    cv[by0:by0 + 2, bx0:x1] += 0.22 * qa
                    cv2.rectangle(cv, (bx0, by0), (bx0 + 9, by0 + bh_), tuple(float(c) / 255 * qa for c in RED), -1)
                rev = eout((t - 1.7) / 0.4)
                if rev > 0:
                    ramp = np.clip((q.shape[1] * rev - np.arange(q.shape[1])) / 60, 0, 1)[None, :, None].astype(np.float32)
                    over(cv, q * ramp, W / 2 - q.shape[1] / 2 + 10, by0 + bh_ / 2 - q.shape[0] / 2 + 4)
        cv *= self.vig
        if t > 2.3:                                                                      # 最後に少し寄る
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.02 * ease((t - 2.3) / 0.7)); cv = cv2.warpAffine(cv, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        out = np.clip(cv * 255, 0, 255).astype(np.uint8)
        nz = np.random.RandomState(int(t * 1000)).randint(-3, 4, (H // 2, W // 2)).astype(np.int16)   # うすい粒子感
        nz = cv2.resize(nz, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
        return np.clip(out.astype(np.int16) + nz, 0, 255).astype(np.uint8)

def make(title, outp, bg=None, dark=False, voice=True):
    op = Opening(title, bg, dark)
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, 'op.f32'); sound(dark, voice).tofile(wav)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', outp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): enc.stdin.write(op.frame(i / FPS).tobytes())
    enc.stdin.close(); enc.wait(); print('ok', outp)

def _frames(path, n, start=0.0):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-frames:v', str(n),
                                   '-vf', f'scale={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

def prepend(op, main, outp, br='1100k'):
    """オープニング（XF 秒まで）→ TD 秒かけて、ふちのやわらかい丸窓が広がって本編へ（本編は少し寄った状態から元の大きさに）。"""
    nx, nt = int(round(XF * FPS)), int(round(TD * FPS))
    opf = _frames(op, nx + nt); mf = _frames(main, nt)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dist = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
    edge = 220.0; R = math.hypot(W / 2, H / 2) + edge
    tmp = tempfile.mkdtemp(); seg = os.path.join(tmp, 'seg.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', seg], stdin=subprocess.PIPE)
    for k in range(nx): enc.stdin.write(opf[k].tobytes())
    for k in range(nt):
        u = (k + 1) / nt; e = ease(u)
        r = R * (1 - (1 - u) ** 2.2)
        m = np.clip((r - dist) / edge, 0, 1)[..., None]                  # ふちを広くぼかした丸
        z = 1.06 - 0.06 * eout(u)                                         # 本編は少し寄った状態から戻る
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        mm = cv2.warpAffine(mf[k], M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        o = opf[nx + k].astype(np.float32) * (1 - 0.35 * e)              # オープニングは少し暗くなりながら下がる
        ring = np.exp(-((dist - r + edge * 0.5) / 18) ** 2)[..., None] * 40 * (1 - e)   # 丸窓のふちのうすい光
        f = o * (1 - m) + mm * m + ring
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    d = int(XF * 1000)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', seg, '-ss', f'{TD:.3f}', '-i', main, '-i', op, '-i', main, '-filter_complex',
        f'[0:v]setsar=1,format=yuv420p[v0];[1:v]scale={W}:{H},fps={FPS},setsar=1,format=yuv420p[v1];[v0][v1]concat=n=2:v=1:a=0[v];'
        f'[3:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}|{d}[a1];'
        '[2:a]aresample=48000,aformat=channel_layouts=stereo[a0];[a0][a1]amix=inputs=2:normalize=0:duration=longest[a]',
        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-b:v', br, '-maxrate', '2000k', '-bufsize', '4000k',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', outp]); print('ok', outp)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'make':
        bg = a[a.index('--bg') + 1] if '--bg' in a else None
        make(a[1], a[2], bg, '--dark' in a, '--voice' in a)
    elif a[0] == 'prepend': prepend(a[1], a[2], a[3])
