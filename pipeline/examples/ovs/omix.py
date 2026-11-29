import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/ovs')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/ovs'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.07):
    y = tone(880, 2.4, g, 2.0); y[:int(2.0 * SR)] += tone(1320, 2.0, g * 0.5, 2.6); y[:int(1.6 * SR)] += tone(1760, 1.6, g * 0.25, 3.4); return y
def whoosh(L=1.0, g=0.08):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.05):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * g).astype(np.float32)
def win(g=0.06):   # 勝ちの合図（明るい2音）
    y = np.zeros(int(1.2 * SR), np.float32); a = tone(784, 0.6, g, 4); y[:len(a)] += a; b = tone(1175, 0.9, g, 3); s = int(0.14 * SR); y[s:s + len(b)] += b; return y
def pad(L, f=220, g=0.03):
    n = int(L * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.2 * t) * 0.3 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25
    env = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, L - t) / 1.5); return (y * env * g).astype(np.float32)
if mode == 'main':
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    WIN = {'r1': '一回戦は', 'r2': '二回戦も', 'r3': '三回戦は', 'r4': '四回戦は'}
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k not in ('hook', 'end'): X.put(sfx, off, whoosh(0.9, 0.05))
        if k in WIN: X.put(sfx, off + 0.05, chime(0.05)); X.put(sfx, at(k, WIN[k], off, pre) + 0.4, win(0.05))
        if k == 'hook': X.put(sfx, 0.0, chime(0.05))
        if k == 'title':
            for sub in ('長さ', '重さ', '武器', 'チーム'): X.put(sfx, at(k, sub, off, pre), tick(0.05))
        if k == 'rh': X.put(sfx, at(k, 'でも', off, pre), pad(d - 2, 196, 0.014))
        if k in ('rec1', 'rec2', 'rec3'): X.put(sfx, off + 0.05, chime(0.045))
        if k == 'rec2':
            t0 = at(k, '十七匹のサメ', off, pre)
            for j in range(6): X.put(sfx, t0 + j * 0.4, tick(0.035))
        if k == 'rec2b':
            for j in range(4): X.put(sfx, off + 0.5 + j * 0.6, tick(0.04))
        if k == 'verdict': X.put(sfx, off + pre + 0.1, win(0.055))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.05)); X.put(sfx, off, pad(d, 220, 0.025)); X.put(sfx, off + 4.0, chime(0.04)); X.put(sfx, off + 8.0, chime(0.04))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, '/home/claude/bgm/Investigations.mp3', f'{G}/ovs_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, chime(0.05))
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.05))
    X.put(sfx, S1 + 0.3, tick(0.05)); X.put(sfx, S2 + 0.3, tick(0.05))
    X.put(sfx, S3, pad(END0 - S3, 196, 0.018)); X.put(sfx, END0 + 0.1, chime(0.06)); X.put(sfx, TH, tick(0.06))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, '/home/claude/bgm/Investigations.mp3', f'{G}/ovs_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
