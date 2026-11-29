import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/pho')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/pho'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.07):
    y = tone(880, 2.4, g, 2.0); y[:int(2.0 * SR)] += tone(1320, 2.0, g * 0.5, 2.6); y[:int(1.6 * SR)] += tone(1760, 1.6, g * 0.25, 3.4); return y
def jingle(g=0.07):
    z = np.zeros(int(1.4 * SR), np.float32)
    for i, f in enumerate((660, 880, 1320)): a = tone(f, 0.9, g, 4.0); s = int(i * 0.12 * SR); z[s:s + len(a)] += a
    return z
def whoosh(L=0.8, g=0.05):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.05):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * g).astype(np.float32)
def pop(g=0.08):   # 「ドン」の代わりの短く澄んだ音（低音なし）
    y = tone(523, 0.5, g, 7.0); y += tone(784, 0.5, g * 0.6, 8.0); return y
def rise(L=1.2, g=0.04):
    n = int(L * SR); t = np.arange(n) / SR; f = 330 * (880 / 330) ** (t / L); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.minimum(1, t / 0.05) * np.minimum(1, (L - t) / 0.2) * g).astype(np.float32)
def birds(L, g=0.02):   # 小さな鳥の声（朝の雰囲気、高い音だけ）
    z = np.zeros(int(L * SR), np.float32)
    for k in range(int(L / 1.6)):
        s = int((0.4 + k * 1.6 + rng.random() * 0.5) * SR); n = int(0.12 * SR); t = np.arange(n) / SR
        f = 2600 + 900 * np.sin(2 * np.pi * 18 * t); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12) * g
        if s + n < len(z): z[s:s + n] += y.astype(np.float32)
    return z
if mode == 'main':
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(cue, off, k, sub): s_ = C.NAR[k]; return off + cue[k] + D[k] * s_.index(sub) / len(s_)
    for name, off, d, cue in P['scenes']:
        for k, c in cue.items(): X.put(voice, off + c, X.rd(f'{G}/voice/{k}.wav'))
        if name not in ('hook', 'end', 'jingle', 'rh1', 'rh2', 'wow3'): X.put(sfx, off, whoosh(0.8, 0.04))
        if name == 'hook': X.put(sfx, 0.0, chime(0.05))
        if name == 'jingle': X.put(sfx, off, jingle(0.07))
        if name in ('rh1', 'rh2'): X.put(sfx, off, rise(1.0, 0.04))
        if name == 'wow3': X.put(sfx, off + 0.05, pop(0.09))
        if name == 'r1': X.put(sfx, at(cue, off, 'r1a', 'スタート'), chime(0.05)); X.put(sfx, off, birds(d, 0.012))
        if name == 'res1': X.put(sfx, at(cue, off, 'res1', 'たった'), pop(0.08))
        if name == 'area1': X.put(sfx, at(cue, off, 'area1', '六十六'), pop(0.07))
        if name == 'table':
            for sub in ('もし、理論', '必要なのは'): X.put(sfx, at(cue, off, 'table', sub), tick(0.06))
        if name == 'r3':
            for k in ('r3b', 'r3c', 'r3d'): X.put(sfx, off + cue[k], tick(0.06))
            X.put(sfx, at(cue, off, 'r3a', 'この条件'), rise(1.2, 0.035))
        if name == 'outro': X.put(sfx, at(cue, off, 'outro', 'あなたは'), chime(0.045))
        if name == 'end': X.put(sfx, off + 0.1, chime(0.05)); X.put(sfx, off + 5.0, chime(0.035)); X.put(sfx, off + 9.5, chime(0.035))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, '/home/claude/bgm/Investigations.mp3', f'{G}/pho_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, chime(0.05))
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.7, 0.04))
    s_ = C.NAR['v2']; X.put(sfx, S2 + D['v2'] * s_.index('たった') / len(s_), pop(0.08))
    X.put(sfx, TH, tick(0.06))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, '/home/claude/bgm/Investigations.mp3', f'{G}/pho_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
