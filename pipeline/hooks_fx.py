"""「続けて見てしまう」演出を、できた動画（主にショート）に後から重ねる道具
（ユーザー指示 2026-12-15：パチンコの演出と同じ原理＝期待を高めてから当てる・あと少しを見せる・集めたくなる、を使って続けて見てもらう）

使い方：
  python3 pipeline/hooks_fx.py <できた動画.mp4> <hooks.json> <出力.mp4>

hooks.json の例（マリアナ海溝のショート）：
  {"window": [540, 680, 372],                 # 丸窓の中心x・中心y・半径（縦 1080×1920 の座標）
   "meter": {"x": 78, "y": 430},              # へぇメーター（たて）の位置。丸窓の横のあいている所に。文字・数字にかぶせない
   "payoffs": [0.8, 11.3, 16.8, 21.8],        # 「へぇ」が出る瞬間（答えの数字・裏切りが見えた瞬間）
   "reach":   [[14.4, 16.8], [20.6, 21.8]]}   # 期待を高める区間（終わり＝当たりの瞬間）

入る演出（それぞれ、なぜ続けて見てしまうか）：
  1. へぇメーター（集める・あと少し）：画面の端に、たてに「へぇ ○○○○ あと3」。1つずつ埋まると、全部埋まるまで見たくなる
     （ゴールに近いほど人は急ぐ＝目標勾配。図鑑・スタンプを集めたくなるのと同じ）。最後の1つの手前で、残りの丸がうすく光って「次が来る」と予告する。
  2. リーチ（期待を高めてから当てる）：答えの直前の1〜2秒、丸窓のまわりを少しずつ暗くし、丸窓のふちを光の線が回って閉じていき、
     小さな刻みの音がだんだん速くなる。画面もほんの少し寄る。→ 答えの瞬間に「当たり」。
  3. 当たり（いつも同じ合図＝覚えてもらう）：丸窓のふちから白い輪が広がり、丸窓の中が一瞬明るくなり、決まった2音（ド→ソ、倍音なし）。
     毎回同じ合図にして「この音＝すごい答え」と覚えてもらう。
  ・当たりの大きさをわざと変える：最後の当たり（payoffs のいちばん後ろ）だけ、輪を2重にして音も3音にする（毎回同じ強さだと慣れる）。
決まり（品質・信頼のため）：
  ・リーチのあとには必ず本当の答えを出す。中身のない「ため」だけ・あおりだけは作らない（がっかりは低評価とスワイプのもと）。
  ・お金・メダル・スロットの絵や「大当たり」の文字など、ギャンブルを思わせる見た目は使わない（子どもも見るチャンネル）。
  ・強い点滅・大きな音で驚かせるのはしない（光は1回・やわらかく、音は声より小さく）。
  ・リーチはショートで2回まで、本編は1〜2分に1回。当たりの間隔はそろえない（8〜15秒でばらす）。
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

def build_audio(orig, cfg, dur):
    n = len(orig); fx = np.zeros(n, np.float32); duck = np.ones(n, np.float32)
    def put(s, t):
        a = int(t * SR); e = min(n, a + len(s))
        if a < n: fx[a:e] += s[:e - a].astype(np.float32)
    for a, b in cfg.get('reach', []):
        # 刻みの音：間隔 0.36秒 → 0.11秒 にだんだん速く、少しずつ大きく（高めの澄んだ音・倍音なし）
        t = a
        while t < b - 0.08:
            u = (t - a) / max(0.01, b - a)
            put(tone(1046.5, 0.06, 0.035 + 0.035 * u, 60), t)
            t += 0.36 - 0.25 * u
        i0, i1 = int(a * SR), int(b * SR); duck[i0:i1] = np.minimum(duck[i0:i1], np.linspace(1.0, 0.8, max(1, i1 - i0)))   # 元の音を少しだけ下げる
    pays = cfg.get('payoffs', [])
    for k, t in enumerate(pays):
        last = k == len(pays) - 1
        put(tone(1046.5, 0.7, 0.07, 6), t); put(tone(1567.98, 0.8, 0.06, 5), t + 0.09)
        if last: put(tone(2093.0, 0.9, 0.045, 4.5), t + 0.18)
    kk = int(0.05 * SR); duck = np.convolve(duck, np.ones(kk) / kk, 'same').astype(np.float32)
    out = orig * duck[:, None] + fx[:, None]
    return out / max(1.0, np.abs(out).max() / 0.97)

class FX:
    def __init__(self, W, H, cfg):
        self.W, self.H, self.cfg = W, H, cfg
        self.cx, self.cy, self.r = cfg.get('window', [W // 2, int(H * 0.35), int(W * 0.34)])
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.dist = np.sqrt((xx - self.cx) ** 2 + (yy - self.cy) ** 2)
        self.outside = (np.clip((self.dist - self.r) / 60, 0, 1) * np.clip((self.cy + self.r + 40 - yy) / 40, 0, 1))[..., None]  # 丸窓の外（字幕の帯より上だけ暗くする）
        self.inside = np.clip((self.r - 8 - self.dist) / 12, 0, 1)[..., None]   # 丸窓の中（当たりで明るくする）
        self.pays = cfg.get('payoffs', []); self.reach = cfg.get('reach', [])
        m = cfg.get('meter', {}); self.mx = m.get('x', 78); self.my = m.get('y', self.cy - 200); self.vert = m.get('vertical', True)
        from PIL import ImageFont
        self.f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', 40, index=0)
        self.fs = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 30, index=0)

    def frame(self, img, t):
        f = img.astype(np.float32)
        z = 1.0
        for a, b in self.reach:                                  # リーチ
            if a <= t <= b + 0.15:
                u = ease((t - a) / max(0.01, b - a))
                f = f * (1 - self.outside * 0.4 * u)
                z = 1 + 0.025 * u
                # 丸窓のふちを光の線が回って閉じていく
                ang = 360 * eout((t - a) / max(0.01, b - a))
                ov = np.zeros((self.H, self.W), np.float32)
                cv2.ellipse(ov, (int(self.cx), int(self.cy)), (int(self.r + 14), int(self.r + 14)), -90, 0, ang, 1.0, 6, cv2.LINE_AA)
                ov = cv2.GaussianBlur(ov, (0, 0), 2) + cv2.GaussianBlur(ov, (0, 0), 10) * 0.8
                f += ov[..., None] * np.array([150, 215, 255], np.float32) * 0.9
        for k, tp in enumerate(self.pays):                       # 当たり
            dt = t - tp
            if 0 <= dt <= 0.7:
                last = k == len(self.pays) - 1
                f += self.inside * 55 * (1 - ease(dt / 0.35))
                for j, lag in enumerate([0.0, 0.12] if last else [0.0]):
                    u = (dt - lag) / 0.6
                    if 0 <= u <= 1:
                        rr = self.r + 20 + 170 * eout(u)
                        ring = np.exp(-((self.dist - rr) / (5 + 10 * u)) ** 2) * (1 - u)
                        f += ring[..., None] * 230
        if z != 1.0:
            M = cv2.getRotationMatrix2D((self.cx, self.cy), 0, z); f = cv2.warpAffine(f, M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        out = np.clip(f, 0, 255).astype(np.uint8)
        if self.pays: out = self.meter(out, t)
        return out

    def meter(self, out, t):
        """へぇメーター（たて）：上に「へぇ」、下へ丸が並び、いちばん下に「あと○つ」。埋まった丸は白く光る。"""
        from PIL import Image, ImageDraw
        n = len(self.pays); got = sum(1 for tp in self.pays if t >= tp)
        im = Image.fromarray(out); d = ImageDraw.Draw(im, 'RGBA')
        dotr, gap = 19, 62; x = self.mx; y0 = self.my
        h = 70 + n * gap + 70
        d.rounded_rectangle((x - 50, y0 - 40, x + 50, y0 - 40 + h), 46, fill=(8, 12, 24, 165), outline=(255, 255, 255, 55), width=2)
        d.text((x, y0), 'へぇ', font=self.f, fill=(255, 255, 255, 235), anchor='mm')
        near = 0.0
        for a, b in self.reach:
            if a <= t < b: near = ease((t - a) / max(0.01, b - a))
        for i, tp in enumerate(self.pays):
            cy = y0 + 62 + i * gap; dt = t - tp
            if dt >= 0:
                s = 1 + 0.4 * math.sin(math.pi * min(1, dt / 0.3)) if dt < 0.3 else 1
                rr = dotr * s
                d.ellipse((x - rr - 7, cy - rr - 7, x + rr + 7, cy + rr + 7), fill=(120, 200, 255, 70))
                d.ellipse((x - rr, cy - rr, x + rr, cy + rr), fill=(238, 250, 255, 255))
            else:
                col = (255, 255, 255, 90)
                if i == got and near > 0:   # 次が来る予告：うすく色づき、少し大きくなる
                    col = (int(255 - 70 * near), int(255 - 25 * near), 255, int(90 + 140 * near))
                rr = dotr * (1 + 0.15 * near if i == got else 1)
                d.ellipse((x - rr, cy - rr, x + rr, cy + rr), outline=col, width=4)
        rest = f'あと{n - got}' if got < n else '全部'
        d.text((x, y0 + 62 + n * gap - 6), rest, font=self.fs, fill=(200, 220, 240, 230), anchor='mm')
        return np.asarray(im)

def main(src, cj, out):
    cfg = json.load(open(cj)); W, H, fps, dur = probe(src)
    tmp = tempfile.mkdtemp(); aud = os.path.join(tmp, 'a.f32')
    build_audio(rd_audio(src), cfg, dur).astype(np.float32).tofile(aud)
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
    enc.stdin.close(); enc.wait(); dec.wait(); print('ok', out)

if __name__ == '__main__':
    main(*sys.argv[1:4])
