import sys, wave, json, os, pickle
sys.path.insert(0, '/home/claude/umi')
import sting as ST
import eng
from uk import *
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'umm'
from lines import lines

TIM = f'/tmp/{TAG}_tim.pkl'
if len(sys.argv) > 1 and sys.argv[1] == 'voice':
    import hashlib, shutil
    _tts = eng.tts; os.makedirs('/tmp/umc', exist_ok=True)
    def ctts(text, spk, out, speed=1.12):
        h = hashlib.md5(f'{text}|{spk}|{speed}'.encode()).hexdigest(); c = f'/tmp/umc/{h}.wav'
        if not os.path.exists(c): _tts(text, spk, c, speed)
        shutil.copy(c, out)
        with wave.open(out) as w: return w.getnframes() / w.getframerate()
    eng.tts = ctts
    voice_total = build_voice(lines, TAG)
    pickle.dump([(L['t0'], L['t1']) for L in lines], open(TIM, 'wb'))
    END0 = lines[-1]['t0']; total = END0 + 12.0
    with wave.open(f'/tmp/{TAG}_voice.wav') as w_: sr = w_.getframerate(); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16)
    a = np.concatenate([a, np.zeros(max(0, int((total + 1) * sr) - len(a)), np.int16)])
    with wave.open(f'/tmp/{TAG}_voice.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(a.tobytes())
    L8 = [L for L in lines if L.get('sting')][0]; ST0 = L8['t1'] + 0.15
    sr = 48000; buf = np.zeros(int((total + 1) * sr), np.float32)
    def put(t, s): i = int(t * sr); buf[i:i + len(s)] += s[:len(buf) - i]
    x = np.arange(int(0.25 * sr)) / sr
    pop = (np.sin(2 * np.pi * 587.3 * x) * np.exp(-x * 18) * np.minimum(1, x / 0.004) * 0.10).astype(np.float32)
    x2 = np.arange(int(0.12 * sr)) / sr
    tick = (np.sin(2 * np.pi * 784 * x2) * np.exp(-x2 * 30) * np.minimum(1, x2 / 0.004) * 0.08).astype(np.float32)
    for L in lines:
        if 'cap' in L or L.get('flash') or 'rank' in L: put(L['t0'], pop)
        if L.get('fx') == 'count':
            for k in range(3): put(L['t1'] + k, tick)
    put(ST0, ST.sound())
    aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
    mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')
    print('total', total); sys.exit()

for L, (a, b) in zip(lines, pickle.load(open(TIM, 'rb'))): L['t0'], L['t1'] = a, b
END0 = lines[-1]['t0']; total = END0 + 12.0
L8 = [L for L in lines if L.get('sting')][0]; ST0 = L8['t1'] + 0.15

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (8, 16, 28)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):  # 深い海の色のタイル
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(12, 24, 40))
_last = {}

def scene(t, L):
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud_rank(d, 1000, 30, 1880, 210, rank_at(lines, t), t)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 238, 1890, 244), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 700, 1040, 1880 - hakase.width, 380, 88, 1010, 860, sx=1440)
    text_c(d, (CX, 1003), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(170, 175, 180), stroke=0)
    text_c(d, (CX, 1035), '※観測・研究の記録と、言い伝え・うわさの紹介。数値は資料による目安', 20, fill=(150, 155, 160), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        b = photo(PJ + 'okeanos1.jpg', (W, H), 0).filter(ImageFilter.GaussianBlur(14))
        _es['bg'] = Image.blend(b, Image.new('RGB', (W, H), (0, 0, 0)), 0.55)
    fr = _es['bg'].copy(); d = ImageDraw.Draw(fr)
    x0, y0, x1, y1 = 130, 297, 994, 783
    d.rounded_rectangle((x0, y0, x1, y1), 16, outline=(230, 230, 235), width=6)
    text_c(d, ((x0 + x1) // 2, y0 - 60), '次に見るならコレ ▶', 60, fill='white', stroke=6)
    cx, cy, r = 1450, 540, 140
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(230, 230, 235), width=6)
    text_c(d, (cx, cy + r + 60), 'チャンネル登録', 56, fill=(255, 110, 110), stroke=6)
    lt = t - END0
    for img, bx, flip, who in ((horse, 1180, 1, Z), (hakase, 1600, -1, K)):
        im = img.resize((img.width * 2 // 3, img.height * 2 // 3))
        dy = -abs(math.sin(t * 14)) * 16 if (who == Z and lt < lines[-1]['t1'] - END0) else -math.sin(t * 2 + flip) * 4
        fr.paste(im, (bx, int(1060 - im.height + dy)), im)
    return fr

def frame(t):
    if t >= END0: return endscreen(t)
    if ST0 <= t < ST0 + ST.DUR:
        if 'hook' not in _last: _last['hook'] = scene(ST0 - 0.05, L8).filter(ImageFilter.GaussianBlur(8))
        return ST.sting(t - ST0, _last['hook'], W, H)
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t); return f'{t // 60}:{t % 60:02d}'

def render_part(i, n, out):
    N = int(total * FPS); a = N * i // n; b = N * (i + 1) // n
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '900k', '-maxrate', '1400k', '-bufsize', '2800k', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(a, b):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'chapters':
        chs = [('0:00', 'クジラより大きい謎の音？')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
        open('/home/claude/umi/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
        print('total', total, 'sting', ST0); print(open('/home/claude/umi/chapters.txt').read())
    elif cmd == 'part':
        render_part(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'still':
        for tt in sys.argv[2:]:
            frame(float(tt)).save(f'/tmp/umm_{tt}.jpg', quality=80)
    elif cmd == 'stills_all':
        # 各行の途中を1枚ずつ
        idx = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(lines))
        for i in idx:
            L = lines[i]; tt = round(min(L['t1'] - 0.05, L['t0'] + 0.9), 2)
            frame(tt).resize((960, 540)).save(f'/tmp/ums/{i:03d}.jpg', quality=70)
