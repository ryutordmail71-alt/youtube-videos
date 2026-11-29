"""音のミックス（BGM：Inspired＝災害・防災の題材。冒頭は小さく丸い1音）python3 fmix.py main|short"""
import json, sys
import numpy as np
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/fja'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
BGM = '/home/claude/bgm/Inspired.mp3'
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.05, f=880):
    y = tone(f, 2.4, g, 2.0); y[:int(2.0 * SR)] += tone(f * 1.5, 2.0, g * 0.5, 2.6); return y
def whoosh(L=1.0, g=0.05):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.045, f=1800):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * g).astype(np.float32)
def stop(g=0.05):   # 止まった合図：短い2音（下がる）
    y = np.zeros(int(0.5 * SR), np.float32); a = tone(660, 0.25, g, 12); b = tone(440, 0.3, g, 10); y[:len(a)] += a; y[int(0.14 * SR):int(0.14 * SR) + len(b)] += b; return y
def rain(L, g=0.008):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = y - X.lp(y, 6)
    env = np.minimum(1, t / 0.8) * np.minimum(1, (L - t) / 0.8); return (y * env * g).astype(np.float32)
OPEN = lambda: tone(523.25, 1.6, 0.022, 3.5)   # 小さく丸い1音（倍音なし）
if mode == 'main':
    import fscn as M
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k not in ('hook', 'end'): X.put(sfx, off, whoosh(0.9, 0.04))
        if k == 'hook': X.put(sfx, 0.0, OPEN()); X.put(sfx, at(k, '答えは', off, pre) + 0.3, chime(0.05, 660))
        if k == 'hoei':
            for sub in ('千七百七年', '十六日間', '十七億'): X.put(sfx, at(k, sub, off, pre), tick())
        if k == 'wind': X.put(sfx, at(k, '上空の西風', off, pre), whoosh(2.0, 0.03))
        if k == 'q':
            for j in range(int((d - 1) * 3)): X.put(sfx, off + j / 3, tick(0.02, 1500))
        if k == 'l1': X.put(sfx, at(k, '電車です', off, pre), stop())
        if k == 'l3': X.put(sfx, at(k, '停電が', off, pre), stop())
        if k == 'l4': X.put(sfx, at(k, '断水', off, pre), stop())
        if k == 'l5': X.put(sfx, at(k, '走れなく', off, pre), stop())
        if k == 'rh': X.put(sfx, at(k, 'でも', off, pre), rain(d - at(k, 'でも', 0, pre), 0.006))
        if k == 'key':
            for sub in ('0.5ミリで', '3ミリで', '断水', '3センチ'): X.put(sfx, at(k, sub, off, pre), tick())
        if k == 'vol': X.put(sfx, at(k, '東京ドーム', off, pre), chime(0.04, 740))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.04)); X.put(sfx, off + 6.0, chime(0.03))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/fja_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN())
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.04))
    X.put(sfx, S1 + 0.5, chime(0.05, 660)); X.put(sfx, TH, tick(0.05))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/fja_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
