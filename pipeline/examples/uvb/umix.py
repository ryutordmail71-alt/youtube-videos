import json, sys, os
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/uvb')
import mixlib as X
import pcont as C
SR = X.SR; G = '/home/claude/uvb'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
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
def buzz1(g=0.011):
    """ブザーのイメージ音：澄んだ1.2秒の音（うなりやノイズなし）"""
    L = 1.2; n = int(L * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / 0.06) * np.minimum(1, (L - t) / 0.12)
    return ((np.sin(2 * np.pi * 330 * t) + 0.25 * np.sin(2 * np.pi * 660 * t)) * env * g).astype(np.float32)
def buzzes(buf, g0, g1, g=0.011):
    k = int(np.ceil(g0 / 2.4))
    while k * 2.4 < g1 - 0.3: X.put(buf, k * 2.4, buzz1(g)); k += 1
BGM = '/home/claude/bgm/Investigations.mp3'
if mode == 'main':
    if not os.path.exists(f'{G}/main_video.mp4'): X.concat([f'{G}/main_video0.mp4', f'{G}/main_video1.mp4'], f'{G}/main_video.mp4')
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    CUE = {'hook': ('だれが', 'ときどき', 'ネットでは', 'うわさと'), 'where': ('周波数', '短い波', 'いまは、インター', '放送が始まった', '電波の出どころ', '二〇一〇年', 'いまは、モスクワ'),
           'leg1': ('もし国が', 'でも', 'それでも', 'いまでは'), 'leg2': ('千九百九十七年', 'たとえば', '呼び出し', 'ひとつの単語', 'この単語は', '何を伝えて'),
           'leg3': ('ブザーの音の', '二千一年', 'そこから', 'そして二〇一〇年'), 'count': ('一時間', '一日', 'それを', 'ざっと'),
           'now': ('二千十一年', 'いちばん有力', 'ブザーは、この', '声の言葉', '二〇二四年', 'それでも'), 'outro': ('何を', 'あなたは', '聞けるなら', 'むりなら')}
    for k, off, d, pre in P['scenes']:
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook': X.put(sfx, 0.0, OPEN()); buzzes(sfx, 0.3, at(k, 'だれが', off, pre))
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.045))
        if k in ('leg1', 'leg2', 'leg3'): X.put(sfx, off + 0.05, chime(0.04))
        if k == 'leg1': a = at(k, 'ブザーは、その', off, pre); buzzes(sfx, a, a + 2.5)
        if k == 'count': buzzes(sfx, off + 0.3, off + d - 0.5, 0.009); X.put(sfx, at(k, 'ざっと', off, pre) + 2.4, chime(0.045, 784))
        if k == 'now': a = at(k, 'それでも', off, pre) + 0.8; buzzes(sfx, a, off + d)
        for cue in CUE.get(k, ()): X.put(sfx, at(k, cue, off, pre), tick(0.04))
        if k == 'outro': X.put(sfx, at(k, 'あなたは', off, pre), chime(0.035))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.04)); X.put(sfx, off + 4.0, chime(0.03)); X.put(sfx, off + 8.0, chime(0.03))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/uvb_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S1B, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN()); buzzes(sfx, 0.6, S1)
    for s in (S1, S1B, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.045))
    X.put(sfx, S1 + 0.3, chime(0.045, 784)); X.put(sfx, END0 + 0.1, chime(0.05)); X.put(sfx, TH, tick(0.05))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/uvb_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
