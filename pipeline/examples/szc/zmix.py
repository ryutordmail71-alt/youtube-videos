import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/szc')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/szc'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
BGM = '/home/claude/bgm/Floating_Cities.mp3'
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.04, f=880):
    y = tone(f, 2.0, g, 2.4); y[:int(1.6 * SR)] += tone(f * 1.5, 1.6, g * 0.3, 3.0); return y
def whoosh(L=1.6, g=0.04):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 10) - X.lp(y, 50)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.04, f=1600):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * g).astype(np.float32)
def OPEN(): return tone(523.25, 1.6, 0.022, 3.5)
if mode == 'main':
    import zscn as M
    T = M.TOTAL; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for k, pre, off, Tt in M.P:
        if k == 'end': X.put(voice, off + pre, X.rd(f'{G}/voice/end.wav')); X.put(sfx, off + 0.1, chime(0.035)); continue
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook': X.put(sfx, 0.0, OPEN()); continue
        X.put(sfx, off, whoosh(1.8, 0.035))
        if k in M.STG:
            no = M.STG[k]['no']; X.put(sfx, off + 1.2, chime(0.032, 440 * 2 ** ((no - 1) / 24)))
            for c, _ in M.STG[k]['facts']: X.put(sfx, M.g(k, c) - 0.05, tick(0.035))
        if k in ('rh1', 'rh2', 'quiz'): X.put(sfx, off + 0.2, chime(0.04, 523))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/szc_main.mp4', '1000k', bgm_gain=0.17)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    X.put(sfx, 0.0, OPEN())
    for s in m['S']: X.put(sfx, s - 0.1, whoosh(0.8, 0.04))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/szc_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.17)
print('mixed', mode)
