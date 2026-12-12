import json, sys
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/lbt'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/lbt'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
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
def OPEN(): return tone(523.25, 1.6, 0.022, 3.5)
def pad(L, f=220, g=0.012):
    n = int(L * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 1.5 * t) * 0.25
    env = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, L - t) / 1.5); return (y * env * g).astype(np.float32)
BGM = '/home/claude/bgm/Investigations.mp3'
def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
if mode == 'main':
    import sting as ST
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for k, off, d, pre in P['scenes']:
        if k == 'sting':
            snd = ST.sound(sr=SR); X.put(sfx, off, (snd * 0.4).astype(np.float32)); continue
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook': X.put(sfx, 0.0, OPEN()); X.put(sfx, at(k, '一回戦で', off, pre) - 0.05, tick(0.05, 1200))
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.045))
        if k.startswith('m') and k[1:].isdigit():
            for cue in ('体重は', '速さは', '勢いポイントは'): X.put(sfx, at(k, cue, off, pre) - 0.05, tick(0.045))
            X.put(sfx, at(k, '勝ったのは', off, pre) + 0.3, chime(0.04, 660))
        if k in ('intro1', 'intro2'):
            for kk, *_ in (C.INTRO[:8] if k == 'intro1' else C.INTRO[8:]): X.put(sfx, at(k, C.A[kk][0], off, pre) - 0.5, tick(0.04))
        if k == 'rule':
            for cue in ('体重と', 'たとえば', 'ろくかける'): X.put(sfx, at(k, cue, off, pre) - 0.05, tick(0.045))
        if k == 'sum1':
            for cue in ('トラ', 'ライオン', 'ジャガー', 'チーター'): X.put(sfx, at(k, cue, off, pre) + 0.35, tick(0.045, 1200))
        if k == 'best4':
            for cue in ('ゾウ', 'キリン', 'カバ', 'サイ'): X.put(sfx, at(k, cue, off, pre), tick(0.045))
        if k == 'quiz': X.put(sfx, off, pad(d, 196, 0.012))
        if k == 'champ': X.put(sfx, off + 0.1, chime(0.05, 523)); X.put(sfx, off + 0.5, chime(0.04, 784))
        if k == 'table':
            for cue in ('速さだけ', '体重だけ'): X.put(sfx, at(k, cue, off, pre), tick(0.045))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.04)); X.put(sfx, off, pad(d, 220, 0.02)); X.put(sfx, off + 4.0, chime(0.03)); X.put(sfx, off + 8.0, chime(0.03))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/lbt_main_nohorse.mp4', '900k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    X.put(sfx, 0.0, OPEN())
    for s in m['S']: X.put(sfx, s - 0.1, whoosh(0.8, 0.045))
    for s in m['ticks']: X.put(sfx, s, tick(0.05))
    X.put(sfx, m['win'], chime(0.05, 660)); X.put(sfx, m['end'] + 0.1, chime(0.05))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/lbt_short_nohorse.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
