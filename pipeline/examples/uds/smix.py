import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); import mixlib as X
SR = X.SR; G = '/home/claude/sou/w'
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.05):
    y = tone(880, 2.4, g, 2.0); y[:int(2.0 * SR)] += tone(1320, 2.0, g * 0.5, 2.6); return y
def whoosh(L=1.0, g=0.05):
    rng = np.random.default_rng(1); n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.05):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * g).astype(np.float32)
def knock2(g=0.07):
    rng = np.random.default_rng(2)
    def k1(g):
        n = int(0.12 * SR); t = np.arange(n) / SR
        y = (np.sin(2 * np.pi * 210 * t) * 0.8 + np.sin(2 * np.pi * 470 * t) * 0.35) * np.exp(-t * 45)
        nz = rng.normal(0, 1, n); nz = (X.lp(nz, 6) - X.lp(nz, 30)) * np.exp(-t * 120) * 1.2; return ((y + nz) * g).astype(np.float32)
    z = np.zeros(int(0.5 * SR), np.float32); a = k1(g); z[:len(a)] += a; s = int(0.3 * SR); z[s:s + len(a)] += k1(g * 0.9); return z
def seg(name, T, cues, extra):
    n = int(T * SR) + SR; v = np.zeros(n, np.float32); s = np.zeros(n, np.float32)
    for k, t in cues: X.put(v, t, X.rd(f'{G}/voice/{k}.wav'))
    for t, y in extra: X.put(s, t, y)
    X.finish(f'{G}/{name}_v.mp4', v, s, T, '/home/claude/bgm/Investigations.mp3', f'{G}/{name}.mp4', '8000k', maxrate='12000k', bgm_gain=0.16)
I = json.load(open(f'{G}/intro.json')); C = dict(I['cues'])
ex = [(0.0, tone(523.25, 1.6, 0.022, 3.5)), (0.9, knock2(0.06)), (C['title'] - 0.2, whoosh(0.9)), (C['title'], chime(0.045))]
for q in range(1, 7): ex.append((C[f'l{q}'] - 0.15, tick(0.05)))
ex.append((C['calm'] - 0.2, whoosh(0.9, 0.04)))
seg('intro', I['T'], I['cues'], ex)
CT = json.load(open(f'{G}/cards.json'))
for n in range(1, 7): seg(f'card{n}', CT[str(n)], [(f'c{n}', 0.35)], [(0.05, chime(0.045)), (0.0, whoosh(0.8, 0.035))])
O = json.load(open(f'{G}/outro.json'))
seg('outro', O['T'], [('outro', 0.3)], [(0.3 + j * 0.45, tick(0.045)) for j in range(6)])
print('ok')
