import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/grp'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/grp'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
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
    RES = {'r1': '失敗', 'r2': '楽々', 'g3': 'ゴリラも'}
    import sting as ST
    for k, off, d, pre in P['scenes']:
        if k == 'sting':
            snd = ST.sound(sr=SR); X.put(sfx, off, (snd * 0.4).astype(np.float32)); continue
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook': X.put(sfx, 0.0, OPEN())
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.045))
        if k in RES:
            X.put(sfx, off + 0.05, chime(0.04))
            X.put(sfx, at(k, RES[k], off, pre) - 0.2, win(0.045) if k != 'r1' else tick(0.05, 600))
        if k == 'title':
            for sub in ('ふつうの', '人間の世界', 'そして', 'お題'): X.put(sfx, at(k, sub, off, pre), tick(0.045))
        if k == 'how':
            for sub in ('人さし指', '右と左', 'それぞれ'): X.put(sfx, at(k, sub, off, pre), tick(0.04))
        if k == 'g1': X.put(sfx, at(k, 'ありません', off, pre), tick(0.05)); X.put(sfx, at(k, 'じつは', off, pre), pad(6, 196, 0.012))
        if k == 'g2':
            for sub in ('百年', 'でも、一九', '二〇一七'): X.put(sfx, at(k, sub, off, pre), tick(0.045))
        if k == 'res':
            for sub in ('ふつうの大人', 'ゴリラ、計算', '世界記録、百'): X.put(sfx, at(k, sub, off, pre), tick(0.045))
            X.put(sfx, at(k, 'なんと', off, pre), win(0.045))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.04)); X.put(sfx, off, pad(d, 220, 0.02)); X.put(sfx, off + 4.0, chime(0.03)); X.put(sfx, off + 8.0, chime(0.03))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/grp_main_pre.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN())
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.045))
    X.put(sfx, END0 + 0.1, chime(0.05)); X.put(sfx, TH, tick(0.05))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/grp_short_pre.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
