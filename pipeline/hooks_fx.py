"""「続けて見てしまう」演出を、できた動画（主にショート）に後から重ねる道具
（ユーザー指示 2026-12-15：パチンコの演出と同じ原理＝期待を高めてから当てる・あと少しを見せる・集めたくなる、を使う。
 同日「大袈裟に。発展しそうで発展しない→モヤモヤ、発展しそう→きた〜、が結局いい」→ v2：ハズレのリーチと、発展するリーチを追加）

使い方：
  python3 pipeline/hooks_fx.py <できた動画.mp4> <hooks.json> <出力.mp4>

hooks.json の例（マリアナ海溝のショート。pipeline/examples/hooks/shinkai_hooks.json）：
  {"window": [540, 680, 372],                    # 丸窓の中心x・中心y・半径（縦 1080×1920 の座標）
   "meter": {"x": 76, "y": 470},                 # へぇメーター（たて）の位置
   "payoffs": [0.8, 11.3, 16.8, 21.8],           # 「へぇ」が出る瞬間（答えの数字・裏切りが見えた瞬間）。最後がいちばん大きい当たり
   "reach": [{"a": 14.4, "b": 16.8},                      # ふつうのリーチ → 当たり
             {"a": 18.4, "b": 20.2, "miss": true},        # 発展しそうで発展しない（ハズレ）→ モヤモヤ
             {"a": 20.3, "b": 21.8, "level": 2}]}         # 発展リーチ（赤く・強く）→ きた〜（いちばん大きい当たり）
  （古い形 [[a, b], ...] もそのまま使える＝ふつうのリーチ）

演出：
  1. へぇメーター（集める・あと少し）：画面の端にたてに「へぇ ○○○○ あと3」。答えが出るたびに1つ埋まる。リーチ中は次の丸が色づいて予告（発展すると赤く速く脈打つ）。
  2. リーチ（ふつう＝青）：丸窓の外が暗くなり、カメラが寄り、ふちを光の線が回って閉じ、刻みの音がだんだん速くなる。
  3. ハズレのリーチ（miss）：同じように盛り上がって、線が閉じる直前で止まり、光がちらついて消え、暗さとズームが戻り、色が一瞬あせ、
     音は下がる2音（ソ→ミ）。メーターは埋まらない＝「え、来ないの？」のモヤモヤ。台本では「…と思うじゃん？」の直前に置く。
  4. 発展リーチ（level 2＝赤）：途中で「ドン」と止まって一段寄り（小さなゆれ）、ふちの線が赤い2本（逆回り）になり、画面の端に深紅の光、
     刻みの音が一段高く速くなる。→ いちばん大きい当たり。
  5. 当たり：白い輪が広がり、丸窓の中が明るくなり、光の粒が飛び散り、ほんの少し画面がゆれ、決まった2音（ド→ソ）。
     最後の当たり（payoffs のいちばん後ろ）は輪が3重・粒が多く・3音（ド→ソ→高いド）。
決まり（品質・信頼のため）：
  ・ハズレのあとには、必ず発展リーチ→本当の大きい答えを続ける（ハズレだけで終わらせない）。リーチのあとには必ず本当の答え。中身のない「ため」は作らない。
  ・お金・メダル・スロット・「大当たり」「激アツ」の文字など、ギャンブルを思わせる見た目・言葉は使わない（子どもも見るチャンネル）。
  ・画面全体の強い点滅はしない（光は丸窓の中と輪だけ・1回ずつ）。音は声より小さく。
  ・ショートはリーチ3回まで（ふつう1＋ハズレ1＋発展1が目安）。本編は1〜2分に1回。当たりの間隔はそろえない。
  ・心霊・災害の回は "calm": true（ゆれ・粒・端の赤をなくし、音を小さく）。
  ・"hype": true（ユーザー指示 2026-12-15「もっと中毒性ある感じ。ドパガキを攻略」）：話し始めごとにズームの「パンチ」（3%寄ってすぐ戻る・ほんの少し傾く。ユーザー評価 2026-12-15「ガブレで目が酔うから少し控えめに」で弱めた）、
    カメラがいつもゆっくり動く、上の端に「あとどれくらい」の進み具合の線。"speed": 1.12 で全体を少し速く（声の高さは変えない）。
    心霊・災害の回は hype を使わない（calm のまま）。
"""
import json, math, subprocess, sys, os, tempfile
import numpy as np, cv2

SR = 48000

def probe(p):
    o = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                                            '-show_entries', 'format=duration', '-of', 'json', p]))
    s = o['streams'][0]; n, d = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(n) / float(d), float(o['format']['duration'])

def rd_audio(p):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def tone(fq, dur, amp, decay):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * fq * t) * (1 - np.exp(-t * 400)) * np.exp(-t * decay) * amp

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def eout(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3

def reaches(cfg):
    out = []
    for r in cfg.get('reach', []):
        r = {'a': r[0], 'b': r[1]} if isinstance(r, (list, tuple)) else dict(r)
        r.setdefault('level', 1); r.setdefault('miss', False)
        r['up'] = r['a'] + (r['b'] - r['a']) * r.get('up_at', 0.35) if r['level'] >= 2 else None   # 発展する瞬間
        out.append(r)
    return out

def build_audio(orig, cfg):
    n = len(orig); fx = np.zeros(n, np.float32); duck = np.ones(n, np.float32); k = 0.6 if cfg.get('calm') else 1.0
    def put(s, t):
        a = int(t * SR); e = min(n, a + len(s))
        if 0 <= a < n: fx[a:e] += s[:e - a].astype(np.float32) * k
    for r in reaches(cfg):
        a, b = r['a'], r['b']; t = a
        while t < b - 0.08:
            u = (t - a) / max(0.01, b - a); up = r['up'] is not None and t >= r['up']
            if r['miss'] and u > 0.86: break                   # ハズレ：最後で刻みが止まる
            put(tone(1396.9 if up else 1046.5, 0.06, 0.04 + 0.05 * u, 60), t)
            t += (0.34 - 0.24 * u) * (0.6 if up else 1.0)
        if r['up'] is not None:                                  # 発展の「ドン」：澄んだ2音を重ねる
            put(tone(523.25, 0.5, 0.09, 7), r['up']); put(tone(784.0, 0.5, 0.07, 7), r['up'])
        if r['miss']:                                            # ハズレ：下がる2音（ソ→ミ）
            put(tone(783.99, 0.35, 0.06, 9), b - 0.05); put(tone(659.25, 0.5, 0.06, 7), b + 0.13)
        i0, i1 = int(a * SR), min(n, int(b * SR)); duck[i0:i1] = np.minimum(duck[i0:i1], np.linspace(1.0, 0.72, max(1, i1 - i0))[:i1 - i0])
    pays = cfg.get('payoffs', [])
    for j, t in enumerate(pays):
        put(tone(1046.5, 0.8, 0.08, 5.5), t); put(tone(1567.98, 0.9, 0.07, 4.5), t + 0.09)
        if j == len(pays) - 1: put(tone(2093.0, 1.1, 0.055, 3.5), t + 0.18); put(tone(1318.5, 1.1, 0.04, 3.5), t + 0.18)
    kk = int(0.05 * SR); duck = np.convolve(duck, np.ones(kk) / kk, 'same').astype(np.float32)
    out = orig * duck[:, None] + fx[:, None]
    return out / max(1.0, np.abs(out).max() / 0.97)

def onsets(orig, min_gap=1.5):
    """話し始め（声の立ち上がり）を見つける：直前0.25秒のいちばん小さい音から、急に大きくなった所。ズームの「パンチ」に使う。"""
    mono = orig.mean(1); k = int(0.02 * SR); n = len(mono) // k
    env = np.sqrt((mono[:n * k].reshape(n, k) ** 2).mean(1)) + 1e-6
    hi = np.percentile(env, 60); out = []
    for i in range(13, n):
        t = i * 0.02; prev = env[i - 13:i - 1].min()
        if env[i] > hi and env[i] / prev > 2.2 and (not out or t - out[-1] >= min_gap): out.append(t)
    return out

class FX:
    def __init__(self, W, H, cfg):
        self.W, self.H = W, H; self.calm = cfg.get('calm', False)
        self.cx, self.cy, self.r = cfg.get('window', [W // 2, int(H * 0.35), int(W * 0.34)])
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.dist = np.sqrt((xx - self.cx) ** 2 + (yy - self.cy) ** 2)
        band = np.clip((self.cy + self.r + 40 - yy) / 40, 0, 1)            # 字幕の帯より上だけ
        self.outside = (np.clip((self.dist - self.r) / 60, 0, 1) * band)[..., None]
        self.inside = np.clip((self.r - 8 - self.dist) / 12, 0, 1)[..., None]
        edge = np.clip(np.maximum(np.abs(xx - W / 2) / (W / 2), np.abs(yy - H / 2) / (H / 2)) - 0.55, 0, 1) / 0.45
        self.edge = (edge ** 1.5 * band)[..., None]                       # 画面の端（発展リーチの深紅の光）
        self.pays = cfg.get('payoffs', []); self.reach = reaches(cfg)
        m = cfg.get('meter', {}); self.mx = m.get('x', 78); self.my = m.get('y', self.cy - 200)
        from PIL import ImageFont
        self.f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', 40, index=0)
        self.fs = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 30, index=0)
        self.hype = cfg.get('hype', False); self.punch = cfg.get('_onsets', []); self.dur = cfg.get('_dur', 30)
        rnd = np.random.RandomState(5); self.spark = [(rnd.uniform(0, 6.283), rnd.uniform(0.6, 1.4), rnd.uniform(3, 7)) for _ in range(60)]

    def arc(self, ang0, ang, col, th, rr):
        ov = np.zeros((self.H, self.W), np.float32)
        cv2.ellipse(ov, (int(self.cx), int(self.cy)), (int(rr), int(rr)), ang0, 0, ang, 1.0, th, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 2) + cv2.GaussianBlur(ov, (0, 0), 12)
        return ov[..., None] * np.array(col, np.float32)

    def frame(self, img, t):
        f = img.astype(np.float32); z = 1.0; sx = sy = 0.0; desat = 0.0
        for r in self.reach:
            a, b = r['a'], r['b']
            if r['miss']:
                if a <= t <= b + 0.6:
                    u = ease((t - a) / max(0.01, b - a))
                    fade = 1 - ease((t - b) / 0.35) if t > b else 1.0
                    f = f * (1 - self.outside * 0.55 * u * fade); z = 1 + 0.035 * u * fade
                    ang = 340 * eout((t - a) / max(0.01, b - a))                  # 閉じる直前で止まる
                    flick = 1.0 if t < b else max(0.0, 1 - (t - b) / 0.3) * (0.5 + 0.5 * math.sin(t * 90))
                    f += self.arc(-90, ang, (150, 215, 255), 7, self.r + 14) * 0.9 * flick
                    if t > b: desat = 0.55 * (1 - ease((t - b - 0.15) / 0.45))
                continue
            if a <= t <= b + 0.15:
                u = ease((t - a) / max(0.01, b - a)); up = r['up'] is not None and t >= r['up']
                if not up:
                    f = f * (1 - self.outside * 0.55 * u); z = 1 + 0.035 * u
                    end = r['up'] or b
                    f += self.arc(-90, 360 * eout((t - a) / max(0.01, end - a)), (150, 215, 255), 7, self.r + 14) * 0.9
                else:                                                               # 発展：赤い2本（逆回り）・端に深紅・一段寄る
                    v = ease((t - r['up']) / max(0.01, b - r['up'])); jolt = math.exp(-(t - r['up']) * 14)
                    f = f * (1 - self.outside * (0.65 + 0.1 * v))
                    if not self.calm: f += self.edge * np.array([200, 20, 40], np.float32) * (0.55 + 0.35 * v)
                    z = 1.05 + 0.025 * v + 0.015 * jolt
                    rot = (t - r['up']) * 420
                    f += self.arc(rot, 300 * eout(v) + 60, (255, 70, 80), 8, self.r + 14)
                    f += self.arc(-rot + 180, 300 * eout(v) + 60, (255, 160, 150), 5, self.r + 30) * 0.8
                    if not self.calm and jolt > 0.05: sx, sy = 2.5 * jolt * math.sin(t * 95), 1.5 * jolt * math.cos(t * 83)
        for k, tp in enumerate(self.pays):                                          # 当たり
            dt = t - tp
            if 0 <= dt <= 0.9:
                last = k == len(self.pays) - 1
                f += self.inside * (80 if last else 60) * (1 - ease(dt / 0.4))
                for lag in ([0.0, 0.1, 0.2] if last else [0.0, 0.12]):
                    u = (dt - lag) / 0.65
                    if 0 <= u <= 1:
                        rr = self.r + 20 + (260 if last else 190) * eout(u)
                        f += (np.exp(-((self.dist - rr) / (5 + 12 * u)) ** 2) * (1 - u))[..., None] * 240
                if not self.calm:
                    for (th, sp, sz) in self.spark[:60 if last else 28]:          # 光の粒が飛び散る
                        dd = self.r * (0.95 + sp * 0.9 * eout(dt / 0.8)); a_ = max(0.0, 1 - dt / 0.85)
                        cv2.circle(f, (int(self.cx + math.cos(th) * dd), int(self.cy + math.sin(th) * dd)), int(sz), (255 * a_, 250 * a_, 240 * a_), -1, cv2.LINE_AA)
                    if dt < 0.25:
                        s_ = (1 - dt / 0.25) * (3 if last else 1.5); sx, sy = s_ * math.sin(dt * 120), s_ * math.cos(dt * 97)
        rot = 0.0
        if self.hype:                                                               # 話し始めごとにズームの「パンチ」＋ほんの少し傾く
            for j, tp in enumerate(self.punch):
                dt = t - tp
                if 0 <= dt < 0.4:
                    p = (dt / 0.07) if dt < 0.07 else math.exp(-(dt - 0.07) * 9)
                    z *= 1 + 0.03 * p; rot = (0.25 if j % 2 else -0.25) * p
            z *= 1 + 0.005 * math.sin(t * 1.2)                                      # いつもゆっくり動いているカメラ
        if desat > 0:
            g = f.mean(-1, keepdims=True); f = f * (1 - desat) + g * desat * 0.85
        if z != 1.0 or sx or sy or rot:
            M = cv2.getRotationMatrix2D((self.cx, self.cy), rot, z); M[0, 2] += sx; M[1, 2] += sy
            f = cv2.warpAffine(f, M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        out = np.clip(f, 0, 255).astype(np.uint8)
        if self.pays: out = self.meter(out, t)
        if self.hype:                                                               # 上の端に「あとどれくらい」の進み具合の線
            w = int(self.W * min(1.0, t / max(0.1, self.dur)))
            out = out.copy(); out[0:8, :w] = (out[0:8, :w] * 0.2 + np.array([235, 245, 255]) * 0.8).astype(np.uint8)
            if w > 4: cv2.circle(out, (w, 4), 8, (255, 255, 255), -1, cv2.LINE_AA)
        return out

    def meter(self, out, t):
        """へぇメーター（たて）：上に「へぇ」、下へ丸が並び、いちばん下に「あと○」。"""
        from PIL import Image, ImageDraw
        n = len(self.pays); got = sum(1 for tp in self.pays if t >= tp)
        im = Image.fromarray(out); d = ImageDraw.Draw(im, 'RGBA')
        dotr, gap = 19, 62; x = self.mx; y0 = self.my
        d.rounded_rectangle((x - 50, y0 - 40, x + 50, y0 + 100 + n * gap), 46, fill=(8, 12, 24, 165), outline=(255, 255, 255, 55), width=2)
        d.text((x, y0), 'へぇ', font=self.f, fill=(255, 255, 255, 235), anchor='mm')
        near, hot = 0.0, False
        for r in self.reach:
            if r['a'] <= t < r['b']:
                near = ease((t - r['a']) / max(0.01, r['b'] - r['a'])); hot = r['up'] is not None and t >= r['up']
        for i, tp in enumerate(self.pays):
            cy = y0 + 62 + i * gap; dt = t - tp
            if dt >= 0:
                rr = dotr * (1 + 0.5 * math.sin(math.pi * min(1, dt / 0.3)) if dt < 0.3 else 1)
                d.ellipse((x - rr - 8, cy - rr - 8, x + rr + 8, cy + rr + 8), fill=(120, 200, 255, 80))
                d.ellipse((x - rr, cy - rr, x + rr, cy + rr), fill=(238, 250, 255, 255))
            else:
                col, rr = (255, 255, 255, 90), dotr
                if i == got and near > 0:
                    pulse = 0.5 + 0.5 * math.sin(t * (22 if hot else 12))
                    col = (255, 80, 90, int(150 + 100 * pulse)) if hot else (int(255 - 70 * near), int(255 - 25 * near), 255, int(90 + 140 * near))
                    rr = dotr * (1 + (0.3 if hot else 0.15) * near + 0.08 * pulse)
                d.ellipse((x - rr, cy - rr, x + rr, cy + rr), outline=col, width=5 if (i == got and hot) else 4)
        d.text((x, y0 + 62 + n * gap - 6), f'あと{n - got}' if got < n else '全部', font=self.fs, fill=(200, 220, 240, 230), anchor='mm')
        return np.asarray(im)

def main(src, cj, out):
    cfg = json.load(open(cj)); W, H, fps, dur = probe(src)
    tmp = tempfile.mkdtemp(); aud = os.path.join(tmp, 'a.f32'); orig = rd_audio(src)
    cfg['_onsets'] = onsets(orig); cfg['_dur'] = dur
    build_audio(orig, cfg).astype(np.float32).tofile(aud)
    speed = float(cfg.get('speed', 1.0)); final = out
    if speed != 1.0: out = os.path.join(tmp, 'pre.mp4')
    fx = FX(W, H, cfg)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    vert = H > W
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}', '-i', '-',
                            '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', aud, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'libx264', '-preset', 'medium', '-b:v', '2500k' if vert else '1100k', '-maxrate', '4000k' if vert else '2000k', '-bufsize', '4000k',
                            '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.89:level=false',
                            '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    sz = W * H * 3; i = 0
    while True:
        b = dec.stdout.read(sz)
        if len(b) < sz: break
        enc.stdin.write(fx.frame(np.frombuffer(b, np.uint8).reshape(H, W, 3), i / fps).tobytes()); i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    if speed != 1.0:   # 少し速くする（声の高さは変えない）
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', out, '-filter_complex', f'[0:v]setpts=PTS/{speed}[v];[0:a]atempo={speed}[a]',
                               '-map', '[v]', '-map', '[a]', '-r', f'{fps}', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '2500k' if vert else '1100k',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', final])
    print('ok', final, 'パンチ', len(cfg['_onsets']), '回')

if __name__ == '__main__':
    main(*sys.argv[1:4])
