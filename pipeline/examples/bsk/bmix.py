import json, sys, os
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/bsk'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import mixlib as X
import pcont as C
import sting as ST
SR = X.SR; G = '/home/claude/bsk'; mode = sys.argv[1]; D = json.load(open(f'{G}/dur.json'))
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
def thud(g=0.05):
    """岩が止まる音：短く丸い低めの音（110Hz以上）"""
    y = tone(165, 0.6, g, 7.0, 0.01); y[:int(0.4 * SR)] += tone(247, 0.4, g * 0.5, 9.0, 0.01); return y
def toss(g=0.03): return tone(988, 0.25, g, 14.0)
BGM = '/home/claude/bgm/Investigations.mp3'
def sting_snd():
    s = ST.sound(); return np.interp(np.arange(int(len(s) * SR / 48000)) * 48000 / SR, np.arange(len(s)), s).astype(np.float32)
if mode == 'main':
    if not os.path.exists(f'{G}/main_video.mp4'): X.concat([f'{G}/main_video0.mp4', f'{G}/main_video1.mp4'], f'{G}/main_video.mp4')
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    def at(k, sub, off, pre): s_ = C.NAR[k]; return off + pre + D[k] * s_.index(sub) / len(s_)
    CUE = {'hook': ('嵐の日', 'それは', 'イギリスで'), 'where': ('首都', '平らな', '名前の', '悪魔'),
           'leg1': ('ブラック', 'その大きさ', '子牛', '馬ほど', '目は', '話によっては、目'), 'leg2': ('夜の道', 'その年', 'ところが', 'こわい犬'),
           'leg3': ('千五百', 'ブライスバラ', '塔の先', 'そして、犬', '人々は', '同じ日', '当時'), 'now': ('ブライスバラの', '北の扉', 'ただ', 'となり町', 'そして毎年'),
           'ana': ('その目は', 'これが', 'そしていまも'), 'outro': ('訪れる', 'にげるなら', 'ついていく')}
    for k, off, d, pre in P['scenes']:
        if k == 'sting': X.put(sfx, off, sting_snd()); continue
        X.put(voice, off + pre, X.rd(f'{G}/voice/{k}.wav'))
        if k == 'hook': X.put(sfx, 0.0, OPEN())
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.04))
        if k in ('leg1', 'leg2', 'leg3'): X.put(sfx, off + 0.05, chime(0.035))
        if k in ('where', 'leg1', 'leg2', 'leg3', 'now', 'ana'): X.put(sfx, off + pre + D[k] + 0.25, chime(0.022, 660))
        if k == 'hook': X.put(sfx, at(k, '嵐の日', off, pre) + 0.4, thud(0.04))
        if k == 'leg3':
            X.put(sfx, at(k, '千五百', off, pre) + 1.5, thud(0.04)); X.put(sfx, at(k, 'ブライスバラ', off, pre) + 0.6, thud(0.035))
        if k == 'rh': X.put(sfx, off + pre + D[k] + 0.1, chime(0.03, 660))
        for cue in CUE.get(k, ()): X.put(sfx, at(k, cue, off, pre), tick(0.035))
        if k == 'outro': X.put(sfx, at(k, 'あなたは', off, pre), chime(0.03))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.035)); X.put(sfx, off + 4.0, chime(0.025)); X.put(sfx, off + 8.0, chime(0.025))
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/bsk_main.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for t, key in m['cues']: X.put(voice, t, X.rd(f'{G}/voice/{key}.wav'))
    S1, S1B, S3, END0, TC, TH = m['S']
    X.put(sfx, 0.0, OPEN())
    for s in (S1, S1B, S3, END0): X.put(sfx, s - 0.1, whoosh(0.8, 0.04))
    X.put(sfx, S1 + 0.3, chime(0.045, 784)); X.put(sfx, S1B + 0.6, thud(0.04)); X.put(sfx, END0 + 0.1, chime(0.045)); X.put(sfx, TH, tick(0.05))
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/bsk_short.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
