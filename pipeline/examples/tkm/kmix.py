import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/tkm')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/tkm'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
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
def win(g=0.05):
    y = np.zeros(int(1.2 * SR), np.float32); a = tone(784, 0.6, g, 4); y[:len(a)] += a; b = tone(1175, 0.9, g * 0.8, 3); s = int(0.14 * SR); y[s:s + len(b)] += b; return y
def OPEN(): return tone(523.25, 1.6, 0.022, 3.5)   # 小さく丸い1音（倍音なし）
def pad(L, f=220, g=0.012):
    n = int(L * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25
    env = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, L - t) / 1.5); return (y * env * g).astype(np.float32)
BGM = '/home/claude/bgm/Investigations.mp3'
if mode == 'main':
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    WIN = {'t1b': '第一のテスト', 't2': '第二のテスト、クマムシ', 't3': '第三のテスト、クマムシ', 't4': '第四のテスト、それでも', 't5': '第五のテスト、人間'}
    HEAD = ('t1', 't2', 't3', 't4', 't5')
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook':
            X.put(sfx, 0.0, OPEN())
            for i in range(5): X.put(sfx, at(k, '人間と', off, pre) + 0.6 + i * 0.25, tick(0.035))
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.045))
        if k in HEAD: X.put(sfx, off + 0.05, chime(0.04))
        if k in WIN: X.put(sfx, at(k, WIN[k], off, pre) + 0.35, win(0.045))
        if k == 'tun': X.put(sfx, at(k, 'では', off, pre), chime(0.04, 1047))
        if k == 'intro': X.put(sfx, at(k, '一円玉', off, pre), tick(0.045))
        if k == 't1': X.put(sfx, at(k, '南極の', off, pre), tick(0.045)); X.put(sfx, at(k, 'でも', off, pre) + 0.8, tick(0.045))
        if k == 't1b':
            for cue in ('十九個', '十四個'): X.put(sfx, at(k, cue, off, pre), tick(0.045))
        if k == 't2':
            for cue in ('マリアナ', '七・五', 'マリアナ海溝の底の'): X.put(sfx, at(k, cue, off, pre), tick(0.045))
        if k == 't3':
            for cue in ('人間は', '五千', '人間の、千倍'): X.put(sfx, at(k, cue, off, pre), tick(0.045))
        if k == 'rh': X.put(sfx, at(k, 'でも', off, pre), pad(d - 1.5, 196, 0.012))
        if k == 't4':
            for cue in ('十日間', '人間は', 'ただし'): X.put(sfx, at(k, cue, off, pre), tick(0.04))
            X.put(sfx, off + d - 1.2, pad(1.8, 247, 0.014))
        if k == 't5':
            for cue in ('八十三度', '三十七度で', '人間の体は'): X.put(sfx, at(k, cue, off, pre), tick(0.045))
        if k == 'verdict': X.put(sfx, off + 0.4, win(0.04))
        if k == 'dsup': X.put(sfx, at(k, '名前は', off, pre), tick(0.045)); X.put(sfx, at(k, '減った', off, pre), tick(0.045))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.04)); X.put(sfx, off, pad(d, 220, 0.02)); X.put(sfx, off + 4.0, chime(0.03)); X.put(sfx, off + 8.0, chime(0.03))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/tkm_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN())
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.045))
    X.put(sfx, END0 + 0.1, chime(0.05)); X.put(sfx, TH, tick(0.05))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/tkm_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
