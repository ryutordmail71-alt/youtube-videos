import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/tko')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/tko'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.05, f=880):
    y = tone(f, 2.0, g, 2.4); y[:int(1.6 * SR)] += tone(f * 1.5, 1.6, g * 0.35, 3.0); return y
def whoosh(L=0.9, g=0.05):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.045, f=1600):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * g).astype(np.float32)
def steps(L, g=0.012):   # 小さな足音（2歩/秒）
    y = np.zeros(int(L * SR), np.float32); k = 0
    while k * 0.5 < L - 0.1:
        n = int(0.05 * SR); t = np.arange(n) / SR; s = int(k * 0.5 * SR)
        y[s:s + n] += (np.sin(2 * np.pi * (700 if k % 2 else 620) * t) * np.exp(-t * 90) * g).astype(np.float32); k += 1
    return y
def OPEN(): return tone(523.25, 1.6, 0.022, 3.5)
def pad(L, f=220, g=0.012):
    n = int(L * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25
    env = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, L - t) / 1.5); return (y * env * g).astype(np.float32)
BGM = '/home/claude/bgm/Investigations.mp3'
CUE = {'rule': ['歩く速さ', '1日に', '夜は', '道のり'], 'quiz': ['1週間', '2週間半', 'それとも'], 'steps': ['体重', 'おにぎり'], 'cmp': ['新幹線', '自転車', '江戸時代', '私たち'],
       'nonstop': ['でも', '休む'], 'learn': ['むやみに', '会社'], 'verdict': ['1日8時間', '新幹線']}
DAYK = {'d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd9', 'd10', 'd12', 'd14', 'd16', 'd17', 'd18'}
if mode == 'main':
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook': X.put(sfx, 0.0, OPEN())
        elif k in DAYK: X.put(sfx, off, tick(0.035, 1200)); X.put(sfx, off + 0.3, steps(d - 1.0))
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.035))
        for c in CUE.get(k, []): X.put(sfx, at(k, c, off, pre), tick(0.04))
        if k == 'd18': X.put(sfx, at(k, 'ついに', off, pre), chime(0.045)); X.put(sfx, at(k, '答えは', off, pre), chime(0.04, 1046.5))
        if k == 'rh': X.put(sfx, at(k, '3分の1', off, pre), whoosh(1.4, 0.045))
        if k == 'manpo': X.put(sfx, at(k, 'なんと', off, pre), whoosh(1.3, 0.045))
        if k == 'verdict': X.put(sfx, off + 0.2, chime(0.035))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.04)); X.put(sfx, off, pad(d, 220, 0.02)); X.put(sfx, off + 4.0, chime(0.03)); X.put(sfx, off + 8.0, chime(0.03))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/tko_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN()); X.put(sfx, S1 + 0.8, steps(S2 + D['v2'] - S1 - 1.0, 0.016))
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.035))
    X.put(sfx, m['TA'], chime(0.045)); X.put(sfx, TH, chime(0.04))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/tko_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
