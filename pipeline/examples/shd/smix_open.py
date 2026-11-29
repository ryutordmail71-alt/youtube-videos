import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/shd'); sys.path.insert(0, '/home/claude/shd')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/shd'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.07, f=880):
    y = tone(f, 2.4, g, 2.0); y[:int(2.0 * SR)] += tone(f * 1.5, 2.0, g * 0.5, 2.6); y[:int(1.6 * SR)] += tone(f * 2, 1.6, g * 0.25, 3.4); return y
def whoosh(L=1.0, g=0.08):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.05, f=1800):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * g).astype(np.float32)
def clink(g=0.03):
    f = rng.uniform(2600, 3800); y = tone(f, 0.25, g, 25); y[:int(0.2 * SR)] += tone(f * 1.37, 0.2, g * 0.5, 30); return y
def thud(g=0.08):
    y = tone(160, 0.3, g, 14); y[:int(0.2 * SR)] += tone(240, 0.2, g * 0.5, 18); return y
def pad(L, f=220, g=0.03):
    n = int(L * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.2 * t) * 0.3 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25
    env = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, L - t) / 1.5); return (y * env * g).astype(np.float32)
import os
V=os.environ.get('OPENV','A')
def OPEN():
    if V=='A': return whoosh(1.2, 0.035)            # やわらかい「スッ」
    if V=='B': return tone(523.25, 1.6, 0.022, 3.5)    # 小さく丸い1音（倍音なし）
    return np.zeros(10, np.float32)                     # 音なし（BGMだけ）
if mode == 'main':
    import sscn as M
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k not in ('hook', 'end'): X.put(sfx, off, whoosh(0.9, 0.05))
        if k == 'hook': X.put(sfx, 0.0, OPEN()); X.put(sfx, at(k, '震度七の', off, pre) + 0.6, chime(0.06, 660))
        if k == 'title':
            for sub in ('天井の電灯', '食器だな', '本だな', 'テレビ', '置物', 'タンス'): X.put(sfx, at(k, sub, off, pre), tick(0.05))
        if k == 'rule':
            for j in range(7): X.put(sfx, at(k, '揺れの強さ', off, pre) + 1.4 + j * 0.35, tick(0.045, 1500 + j * 120))
        if k in M.LVS:
            c = M.LVS[k]; idx = c['idx']; X.put(sfx, off + 0.05, chime(0.045, 660 + idx * 40))
            cfg = M.lvcfg(k, pre); ev = cfg['ev']
            for sub, txt, kind in c['items']: X.put(sfx, at(k, sub, off, pre) - 0.1, tick(0.04))
            if 'dish' in ev:
                for j in range(min(8, cfg.get('dish_fall', 0) + 2)): X.put(sfx, off + ev['dish'] + 0.35 + j * 0.33, clink(0.025))
            if 'rattle' in c and c['rattle'] > 0:
                t0 = off + 1.0
                while t0 < off + d - 0.5: X.put(sfx, t0, clink(0.006 + 0.0015 * c['rattle'])); t0 += rng.uniform(0.25, 0.6)
            for e in ('tansu_fall', 'tv_fall'):
                if e in ev: X.put(sfx, off + ev[e] + (0.7 if e == 'tansu_fall' else 0.45), thud(0.07))
            if k == 's7': X.put(sfx, at(k, '飛ぶこと', off, pre) - 0.3, chime(0.06, 520))
        if k == 'rh': X.put(sfx, at(k, 'でも', off, pre), pad(d - 2, 196, 0.012))
        if k == 's5i':
            for sub in ('ガスメーター', 'エレベーター', '断水', '停電'): X.put(sfx, at(k, sub, off, pre), tick(0.05))
        if k == 'key': X.put(sfx, at(k, 'それが', off, pre), chime(0.05, 740))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.05)); X.put(sfx, off, pad(d, 220, 0.025)); X.put(sfx, off + 4.0, chime(0.04)); X.put(sfx, off + 8.0, chime(0.04))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, '/home/claude/bgm/INS_long.wav', f'{G}/shd_main_open{V}.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN())
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.05))
    t0 = S1
    while t0 < END0: X.put(sfx, t0, clink(0.01)); t0 += rng.uniform(0.3, 0.6)
    X.put(sfx, END0 + 0.1, chime(0.06)); X.put(sfx, TH, tick(0.06))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, '/home/claude/bgm/INS_long.wav', f'{G}/shd_short_open{V}.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
