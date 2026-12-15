import json, subprocess, wave, os, math, urllib.request, urllib.parse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
P = '/home/claude/youtube-videos/assets/photos/'
HORSE = '/home/claude/youtube-videos/assets/branding/horse_cutout.png'
VV = 'http://127.0.0.1:50021'
_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FB, sz)
    return _fc[sz]

def tts(text, spk, out, speed=1.12):
    import hashlib, shutil
    ck = '/tmp/ttscache/' + hashlib.md5(f'{text}|{spk}|{speed}'.encode()).hexdigest() + '.wav'
    if os.path.exists(ck):
        shutil.copy(ck, out)
        with wave.open(out) as w: return w.getnframes() / w.getframerate()
    os.makedirs('/tmp/ttscache', exist_ok=True)
    r = _tts(text, spk, out, speed); shutil.copy(out, ck); return r

def _tts(text, spk, out, speed=1.12):
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    q = op.open(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(text)}&speaker={spk}', method='POST')).read()
    qj = json.loads(q); qj['speedScale'] = speed; qj['prePhonemeLength'] = 0.05; qj['postPhonemeLength'] = 0.08
    if spk == 3: qj['intonationScale'] = 1.25
    wav = op.open(urllib.request.Request(f'{VV}/synthesis?speaker={spk}', data=json.dumps(qj).encode(), headers={'Content-Type': 'application/json'}, method='POST')).read()
    open(out, 'wb').write(wav)
    with wave.open(out) as w: return w.getnframes() / w.getframerate()

def build_voice(lines, tag, gap=0.12):
    """lines: list of dict(spk, say, ...). returns lines with t0,t1 and writes voice wav"""
    t = 0.15; chunks = []; sr = 24000
    for i, L in enumerate(lines):
        f = f'/tmp/{tag}_{i}.wav'
        d = tts(L['say'], L['spk'], f, L.get('speed', 1.12 if L['spk'] == 13 else 1.15))
        with wave.open(f) as w: sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        L['t0'] = t; L['t1'] = t + d
        chunks.append((t, a)); t += d + L.get('gap', gap)
    total = t + 0.3
    buf = np.zeros(int(total * sr) + sr, np.int32)
    for t0, a in chunks:
        s = int(t0 * sr); buf[s:s + len(a)] += a
    buf = np.clip(buf, -32768, 32767).astype(np.int16)
    with wave.open(f'/tmp/{tag}_voice.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(buf.tobytes())
    return total

def sfx_pop(tag, times):
    sr = 48000; dur = max(times) + 1 if times else 1
    buf = np.zeros(int(dur * sr))
    for t in times:
        n = int(0.25 * sr); x = np.arange(n) / sr
        s = np.sin(2 * np.pi * 587.3 * x) * np.exp(-x * 18) * np.minimum(1, x / 0.004) * 0.10  # 倍音なしの小さく丸い1音
        i = int(t * sr); buf[i:i + n] += s
    a = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    with wave.open(f'/tmp/{tag}_sfx.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())

def mix(tag, total, bgm, out_audio):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', f'/tmp/{tag}_voice.wav', '-stream_loop', '-1', '-i', bgm, '-i', f'/tmp/{tag}_sfx.wav',
           '-filter_complex',
           f'[0:a]aresample=48000,asplit=2[v][vs];[1:a]aresample=48000,volume=0.16,atrim=0:{total}[b];'
           f'[b][vs]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[bd];'
           f'[2:a]aresample=48000,volume=0.7[s];[v][bd][s]amix=inputs=3:normalize=0,'
           f'acompressor,loudnorm=I=-14:TP=-2.5,alimiter=limit=0.89,atrim=0:{total}[o]',
           '-map', '[o]', '-ac', '2', out_audio]
    subprocess.run(cmd, check=True)

def render(tag, total, frame_fn, out):
    n = int(total * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'/tmp/{tag}_mix.m4a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_fn(i / FPS).tobytes())
    p.stdin.close(); p.wait()

# ---- drawing helpers ----
_img = {}
def photo(name, size, t=0.0, zoom=(1.0, 1.12), dur=4.0, focus=(0.5, 0.5)):
    key = name
    if key not in _img: _img[key] = Image.open(P + name).convert('RGB')
    im = _img[key]; w, h = size
    z = zoom[0] + (zoom[1] - zoom[0]) * min(1, max(0, t / dur))
    sc = max(w / im.width, h / im.height) * z
    nw, nh = int(im.width * sc), int(im.height * sc)
    r = im.resize((nw, nh), Image.BILINEAR)
    x = int((nw - w) * focus[0]); y = int((nh - h) * focus[1])
    return r.crop((x, y, x + w, y + h))

def text_c(d, xy, s, sz, fill='white', stroke=8, sc='black', anchor='mm'):
    d.text(xy, s, font=font(sz), fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)

def wrap_lines(s, n):
    out = []; cur = ''
    for ch in s:
        cur += ch
        if len(cur) >= n and ch not in '、。！？…」': out.append(cur); cur = ''
    if cur: out.append(cur)
    return out

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def pop_scale(t, t0, d=0.18):
    x = (t - t0) / d
    if x < 0: return 0
    if x > 1: return 1
    return 1.0 + 0.25 * math.sin(math.pi * x) if x > 0.5 else ease(x * 2) * 1.15

def cur_line(lines, t):
    c = None
    for L in lines:
        if t >= L['t0'] - 0.05: c = L
    return c
