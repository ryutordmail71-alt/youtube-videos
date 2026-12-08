"""チャンネルの馬が、ナレーションの合間にツッコミ・リアクションを入れる（後から重ねる道具）

使い方：
  python3 pipeline/uma_react.py <できた動画.mp4> <reactions.json> <出力.mp4>

reactions.json の例：
  {"items": [
     {"t": 4.25, "say": "たかそう…", "text": "高そう…"},
     {"t": 12.6, "say": "やすっ！", "text": "安っ！", "pos": "left", "y": 1100}
  ]}
  t    : 馬がしゃべり始める秒（ナレーションの「間」に置く。間は 声の長さ＋0.3秒 以上あける）
  say  : VOICEVOX に読ませる文（ひらがな。カタカナは小さい「ョ」などを読みまちがえる）
  text : ふきだしの文字（6〜10字くらい）
  pos  : right（既定）/ left。y：馬の足もとの高さ（縦の既定 1250、横の既定 1000）
  size : 馬の高さ px（縦の既定 420、横の既定 360）

- 声は VOICEVOX「ずんだもん」（speaker 3）。VOICEVOX を先に起動しておく。
- 2つのモード：
  ・ふつう（既定）：馬は 画面の端から ぴょこっと出て、言い終わると引っこむ。
  ・常駐（"mode": "resident"）：馬が画面の端に小さくずっといて、ゆっくりゆれながらナレーションに小さくうなずく。
    ツッコむときだけ少し大きくなって跳ねる。"rpos"（right/left）"ry"（足もとの高さ）"rsize"（高さ）、
    "hide": [[開始秒, 終了秒], ...] で隠す区間（本編の終了画面の12秒など）。
- 元の音（ナレーション＋BGM）は、馬がしゃべる間だけ少し下げる。
- 間にナレーションが重なっていそうなら警告を出す（その t は直す）。
"""
import json, math, os, subprocess, sys, urllib.parse, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HORSE_PNG = os.path.join(ROOT, 'assets', 'branding', 'horse_cutout.png')
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
SR = 48000; FPS = 30
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
_op = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def tts(say, out, speaker=3, speed=1.2):
    def post(path, data=None, raw=False):
        req = urllib.request.Request('http://127.0.0.1:50021' + path, data=json.dumps(data).encode() if data is not None else b'',
                                     headers={'Content-Type': 'application/json'}, method='POST')
        r = _op.open(req, timeout=120).read(); return r if raw else json.loads(r)
    q = post('/audio_query?' + urllib.parse.urlencode(dict(text=say, speaker=speaker)))
    q['speedScale'] = speed; q['prePhonemeLength'] = 0.02; q['postPhonemeLength'] = 0.08; q['intonationScale'] = 1.3
    open(out, 'wb').write(post(f'/synthesis?speaker={speaker}', q, raw=True))
    with wave.open(out) as w: return w.getnframes() / w.getframerate(), w.getframerate()


def rd(p, sr=SR, ch=1):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(sr), '-'])
    a = np.frombuffer(raw, np.float32).copy(); return a.reshape(-1, ch) if ch > 1 else a


def probe(p):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                                 '-show_entries', 'format=duration', '-of', 'json', p])
    j = json.loads(o); s = j['streams'][0]; n, d = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(n) / float(d), float(j['format']['duration'])


def ease_back(x):
    x = max(0.0, min(1.0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


class Horse:
    def __init__(self):
        im = Image.open(HORSE_PNG).convert('RGBA')
        a = np.asarray(im.getchannel('A')).astype(np.float32); h = a.shape[0]
        # 切り抜きの下の切れ目をぼかして消す
        a *= np.clip((h * 0.97 - np.arange(h)) / (h * 0.15), 0, 1)[:, None]
        im.putalpha(Image.fromarray(a.astype(np.uint8))); self.src = im; self.cache = {}

    def get(self, h, rot, flip, sy):
        key = (int(h), int(rot), flip, round(sy, 2))
        if key not in self.cache:
            if len(self.cache) > 80: self.cache.clear()
            im = self.src.transpose(Image.FLIP_LEFT_RIGHT) if flip else self.src
            w0 = int(im.width * h / im.height); h0 = int(h * sy)
            self.cache[key] = im.resize((max(1, w0), max(1, h0)), Image.BILINEAR).rotate(rot, resample=Image.BICUBIC, expand=True)
        return self.cache[key]


def bubble(im, x, y, s, size, a, scale, tail_x):
    if a <= 0.01: return
    W, H = im.size; f = ImageFont.truetype(BLACK, max(8, int(size * scale)))
    d0 = ImageDraw.Draw(im); bb = d0.multiline_textbbox((0, 0), s, font=f, spacing=8, align='center')
    w, h = bb[2] - bb[0] + 70 * scale, bb[3] - bb[1] + 50 * scale
    x = min(max(x, w / 2 + 20), W - w / 2 - 20)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fill = (255, 255, 255, int(245 * a))
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(34 * scale), fill=fill, outline=(20, 24, 36, int(255 * a)), width=max(2, int(5 * scale)))
    tx = min(max(tail_x, x - w / 2 + 40), x + w / 2 - 40); ty = y + h / 2 - 3
    d.polygon([(tx - 22, ty), (tx + 22, ty), (tx + (tail_x - tx) * 0.5 + (18 if tail_x > x else -18), ty + 48 * scale)], fill=fill)
    d.line([(tx - 22, ty + 2), (tx + (tail_x - tx) * 0.5 + (18 if tail_x > x else -18), ty + 48 * scale), (tx + 22, ty + 2)], fill=(20, 24, 36, int(255 * a)), width=max(2, int(5 * scale)))
    d.multiline_text((x, y), s, font=f, fill=(20, 24, 36, int(255 * a)), anchor='mm', align='center', spacing=8)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(lay.getchannel('A').point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(10)))
    im.alpha_composite(sh, (0, 8)); im.alpha_composite(lay)


def bubble2(im, x, y, s, size, a, scale, right):
    """横向きのしっぽのふきだし（常駐モード用）"""
    if a <= 0.01: return
    W, H = im.size; f = ImageFont.truetype(BLACK, max(8, int(size * scale)))
    bb = ImageDraw.Draw(im).textbbox((0, 0), s, font=f)
    w, h = bb[2] - bb[0] + 60 * scale, bb[3] - bb[1] + 44 * scale
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fill = (255, 255, 255, int(245 * a)); ol = (20, 24, 36, int(255 * a)); lw = max(2, int(5 * scale))
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(30 * scale), fill=fill, outline=ol, width=lw)
    ex = x + w / 2 - 2 if right else x - w / 2 + 2; tip = ex + (36 if right else -36)
    d.polygon([(ex, y - 16), (ex, y + 16), (tip, y + 6)], fill=fill)
    d.line([(ex + (0 if right else 0), y - 16), (tip, y + 6), (ex, y + 16)], fill=ol, width=lw)
    d.text((x, y), s, font=f, fill=ol, anchor='mm')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(lay.getchannel('A').point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(10)))
    im.alpha_composite(sh, (0, 8)); im.alpha_composite(lay)


def main(src, rjson, out):
    cfg = json.load(open(rjson)); items = cfg['items']
    W, H, fps, dur = probe(src); vert = H > W
    work = out + '.uma'; os.makedirs(work, exist_ok=True)
    # 1) 声
    for i, it in enumerate(items):
        it['wav'] = f'{work}/r{i}.wav'
        it['d'], _ = tts(it['say'], it['wav'], cfg.get('speaker', 3), cfg.get('speed', 1.2))
        it.setdefault('pos', 'right'); it.setdefault('y', 1250 if vert else 1000); it.setdefault('size', 420 if vert else 360)
    # 2) 音：元の音を読み、重なりチェック、ダック、声を足す
    orig = rd(src, SR, 2); n = len(orig)
    mono = np.abs(orig.mean(1)); k = int(0.05 * SR); env = np.sqrt(np.convolve(mono ** 2, np.ones(k) / k, 'same'))
    base = np.percentile(env, 92) * 0.75  # ナレーションの大きさの目安
    voice = np.zeros(n, np.float32); duck = np.ones(n, np.float32); envh = np.zeros(int(dur * FPS) + 2)
    for it in items:
        v = rd(it['wav']); a = int(it['t'] * SR); e = min(n, a + len(v))
        seg = env[a:e]
        if len(seg) and np.percentile(seg, 80) > base:
            print(f"!! t={it['t']:.2f}「{it['text']}」：ナレーションと重なっていそう（ほかの間に移す）")
        voice[a:e] += v[:e - a]
        d0, d1 = max(0, a - int(0.15 * SR)), min(n, e + int(0.15 * SR)); duck[d0:d1] = 0.55
        hop = SR // FPS
        for j in range(len(v) // hop):
            f = int(it['t'] * FPS) + j
            if f < len(envh): envh[f] = np.sqrt(np.mean(v[j * hop:(j + 1) * hop] ** 2))
    kk = int(0.08 * SR); duck = np.convolve(duck, np.ones(kk) / kk, 'same').astype(np.float32)
    # 声の大きさを元のナレーションにそろえる（元の音の大きい部分の RMS に合わせる）
    loud = base / 0.75; vr = np.sqrt(np.mean(voice[voice != 0] ** 2)) if np.any(voice) else 1
    voice *= (loud / max(vr, 1e-6)) * 0.95
    mix = orig * duck[:, None] + voice[:, None]
    mix = mix / max(1.0, np.abs(mix).max() / 0.97)
    mix.astype(np.float32).tofile(f'{work}/mix.f32')
    envh = np.clip(envh / (envh.max() + 1e-6) * 1.6, 0, 1); envh = np.convolve(envh, np.ones(3) / 3, 'same')
    # 3) 絵：元の動画にフレームごとに馬を重ねる
    horse = Horse()
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    br = cfg.get('bitrate', '2500k' if vert else '1100k')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                            '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{work}/mix.f32',
                            '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-b:v', br, '-maxrate', '4000k' if vert else '2000k', '-bufsize', '4000k',
                            '-pix_fmt', 'yuv420p', '-af', 'highpass=f=40,loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.8:level=false',
                            '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    # 常駐モード：馬が画面の端に小さくずっといて、ナレーションに小さくうなずき、ツッコむときだけ大きくなる
    resident = cfg.get('mode') == 'resident'
    rs = cfg.get('rsize', 230 if vert else 200); rright = cfg.get('rpos', 'right') == 'right'
    rby = cfg.get('ry', H - 95 if vert else H - 20)
    nar = np.array([env[min(n - 1, int(j / FPS * SR))] for j in range(int(dur * FPS) + 2)])
    nar = np.clip(nar / (np.percentile(nar, 95) + 1e-6), 0, 1); nar = np.convolve(nar, np.ones(5) / 5, 'same')
    def draw_resident(im, t, act, hidden):
        f = min(int(t * FPS), len(envh) - 1)
        g = 0.0; it = act[0] if act else None
        if it:
            lt = t - (it['t'] - 0.3); out_t = it['t'] + it['d'] + 0.55 - t
            g = min(ease_back(lt / 0.3), max(0.0, min(1.0, out_t / 0.25)))
        vis = 1.0 if not hidden else g
        e = envh[f] * g
        scale = 1 + 0.12 * g + 0.05 * e
        hh = rs * scale
        # ふだん：ゆっくり息をするように小さくゆれ、ナレーションに合わせて小さくうなずく
        nod = 5 * nar[min(f, len(nar) - 1)] * (1 - g) * math.sin(t * 7)
        rot = (4 if rright else -4) + 2.0 * math.sin(t * 0.9) + nod + 6 * math.sin(t * 9) * e
        hs = horse.get(hh, rot, not rright, 1 + 0.015 * math.sin(t * 2.2) + 0.05 * e)
        cx = (W - hs.width * 0.40) if rright else hs.width * 0.40
        cx += (hs.width * 0.8 * (1 - vis)) * (1 if rright else -1)
        by = rby - 18 * e + 140 * (1 - vis)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((cx - hh * 0.3, by - 16, cx + hh * 0.3, by + 16), fill=(0, 0, 0, int(80 * vis)))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        im.alpha_composite(hs, (int(cx - hs.width / 2), int(by - hs.height)))
        if it:
            lt = t - (it['t'] - 0.3); out_t = it['t'] + it['d'] + 0.55 - t
            ba = min(1.0, max(0.0, (lt - 0.15) / 0.12)) * max(0.0, min(1.0, out_t / 0.2))
            bs = 0.85 + 0.15 * ease_back(min(1.0, max(0.0, (lt - 0.15) / 0.2)))
            # ふきだしは馬の横（画面の下の端）に出して、真ん中の文字・答えを隠さない
            fs = int(it.get('fs', 58 if vert else 50))
            bw = ImageDraw.Draw(im).textlength(it['text'], font=ImageFont.truetype(BLACK, fs)) + 70
            bx = cx - hs.width * 0.5 - bw / 2 - 10 if rright else cx + hs.width * 0.5 + bw / 2 + 10
            bubble2(im, bx, by - hs.height * 0.55, it['text'], fs, ba, bs, rright)
    fsz = W * H * 3; i = 0
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz: break
        t = i / fps; i += 1
        act = [it for it in items if it['t'] - 0.3 <= t <= it['t'] + it['d'] + 0.55]
        if resident:
            hidden = any(a <= t <= b for a, b in cfg.get('hide', []))
            if hidden and not act: enc.stdin.write(buf); continue
            im = Image.frombuffer('RGB', (W, H), buf).convert('RGBA')
            draw_resident(im, t, act, hidden)
            enc.stdin.write(im.convert('RGB').tobytes()); continue
        if not act: enc.stdin.write(buf); continue
        im = Image.frombuffer('RGB', (W, H), buf).convert('RGBA')
        for it in act:
            lt = t - (it['t'] - 0.3); out_t = it['t'] + it['d'] + 0.55 - t
            pin = ease_back(lt / 0.3); pout = min(1.0, out_t / 0.25)
            vis = min(pin, max(0.0, pout))
            e = envh[min(int(t * FPS), len(envh) - 1)]
            hh = it['size']; right = it['pos'] == 'right'
            rot = (8 if right else -8) + 6 * math.sin(t * 9) * e
            hs = horse.get(hh * (1 + 0.05 * e), rot, not right, 1 + 0.05 * e)
            hide = hs.width * 0.75
            cx = (W - hs.width * 0.42 + hide * (1 - vis)) if right else (hs.width * 0.42 - hide * (1 - vis))
            by = it['y'] - 22 * e
            im.alpha_composite(hs, (int(cx - hs.width / 2), int(by - hs.height)))
            ba = min(1.0, max(0.0, (lt - 0.15) / 0.12)) * max(0.0, min(1.0, out_t / 0.2))
            bs = 0.85 + 0.15 * ease_back(min(1.0, max(0.0, (lt - 0.15) / 0.2)))
            bx = cx - hs.width * 0.62 if right else cx + hs.width * 0.62
            bubble(im, bx, it['y'] - hs.height * 0.98, it['text'], int(it.get('fs', 66 if vert else 58)), ba, bs, cx + (-hs.width * 0.2 if right else hs.width * 0.2))
        enc.stdin.write(im.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    print('ok', out, [(round(it['t'], 2), round(it['d'], 2), it['text']) for it in items])


if __name__ == '__main__':
    main(*sys.argv[1:4])
