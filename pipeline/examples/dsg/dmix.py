import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/dsg')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/dsg'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.07):
    y = tone(880, 2.4, g, 2.0); y[:int(2.0 * SR)] += tone(1320, 2.0, g * 0.5, 2.6); y[:int(1.6 * SR)] += tone(1760, 1.6, g * 0.25, 3.4); return y
def whoosh(L=1.0, g=0.08):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def pad(L, f=220, g=0.03):
    n = int(L * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.2 * t) * 0.3 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25
    env = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, L - t) / 1.5); return (y * env * g).astype(np.float32)
def tick(g=0.05):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * g).astype(np.float32)
def knock1(g=0.12):   # 木のドアを1回たたく音（短い・やや高め）
    n = int(0.12 * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 210 * t) * 0.8 + np.sin(2 * np.pi * 470 * t) * 0.35) * np.exp(-t * 45)
    nz = rng.normal(0, 1, n); nz = (X.lp(nz, 6) - X.lp(nz, 30)) * np.exp(-t * 120) * 1.2
    return ((y + nz) * g).astype(np.float32)
def knock2(g=0.12):
    z = np.zeros(int(0.5 * SR), np.float32); a = knock1(g); z[:len(a)] += a; s = int(0.3 * SR); z[s:s + len(a)] += knock1(g * 0.9); return z
def drop(L=1.2, g=0.05):   # 下へ降りていく小さな音（880→330Hz）
    n = int(L * SR); t = np.arange(n) / SR; f = 880 * (330 / 880) ** (t / L); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.minimum(1, t / 0.02) * np.exp(-t * 1.6) * g).astype(np.float32)
if mode == 'main':
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    BIG = {'r8': '確かな記録', 'r7': '長さは', 'r6': '脚を広げる', 'r5': '確かな記録', 'r4': '確かな記録', 'r3': 'その長さは', 'r2': '合わせて', 'r1': 'その長さは'}
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k not in ('hook', 'end'): X.put(sfx, off, whoosh(0.9, 0.05))
        if k.startswith('r') and k != 'rh': X.put(sfx, off + 0.05, chime(0.06)); X.put(sfx, at(k, BIG[k], off, pre) - 0.25, drop(1.0, 0.04))
        if k == 'title': X.put(sfx, off + 0.05, chime(0.06)); X.put(sfx, at(k, '光が', off, pre), drop(1.4, 0.05))
        if k == 'hook': X.put(sfx, 0.0, chime(0.05)); X.put(sfx, 0.0, pad(d, 220, 0.012))
        if k == 'rh':
            X.put(sfx, off, pad(d, 233, 0.016)); t0 = at(k, '残り', off, pre)
            for j in range(2): X.put(sfx, t0 + j * 0.4, tick(0.05))
        if k == 'quiz':
            for sub in ('一、', '二、', '三、'): X.put(sfx, at(k, sub, off, pre), tick(0.06))
            X.put(sfx, off, pad(d, 196, 0.014))
        if k == 'cmp':
            for j in range(8): X.put(sfx, off + 0.6 + j * 0.45, tick(0.04))
        if k == 'outro': X.put(sfx, off, pad(d, 196, 0.014))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.05)); X.put(sfx, off, pad(d, 220, 0.03)); X.put(sfx, off + 4.0, chime(0.04)); X.put(sfx, off + 8.0, chime(0.04))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, '/home/claude/bgm/Investigations.mp3', f'{G}/dsg_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S2, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, chime(0.05))
    for s in (S1, S2, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.05))
    for k, t0 in (('v1', S1), ('v2', S2)):
        s_ = C.NAR[k]; i2 = s_.index('、', s_.index('。') + 1) if False else None
    X.put(sfx, S1 + 0.3, tick(0.05)); X.put(sfx, S2 + 0.3, tick(0.05))
    X.put(sfx, S3, pad(END0 - S3, 196, 0.018)); X.put(sfx, END0 + 0.1, chime(0.06)); X.put(sfx, TH, tick(0.06))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, '/home/claude/bgm/Investigations.mp3', f'{G}/dsg_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
