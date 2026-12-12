import json, sys, os
import numpy as np
sys.path.insert(0, '/home/claude/gva'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import mixlib as X
import pcont as C
import sting as ST
SR = X.SR; G = '/home/claude/sjk'; mode = sys.argv[1]
rng = np.random.default_rng(7)
def tone(f, L, g, dec=3.0, att=0.004):
    n = int(L * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / att) * np.minimum(1, (L - t) / 0.05) * g).astype(np.float32)
def chime(g=0.05, f=880):
    y = tone(f, 2.0, g, 2.4); y[:int(1.6 * SR)] += tone(f * 1.5, 1.6, g * 0.35, 3.0); return y
def whoosh(L=0.9, g=0.05):
    n = int(L * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n).astype(np.float32); y = X.lp(y, 12) - X.lp(y, 60)
    return (y * np.sin(np.pi * t / L) ** 2 * g * 3).astype(np.float32)
def tick(g=0.03, f=1600):
    n = int(0.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * g).astype(np.float32)
def OPEN(): return tone(523.25, 1.6, 0.022, 3.5)
def pop(g=0.04):   # 銃の音のかわり：短く丸い音（110Hz以上、声より小さく）
    y = tone(220, 0.35, g, 12.0, 0.002); y[:int(0.2 * SR)] += tone(660, 0.2, g * 0.4, 20.0, 0.002); return y
def thud(g=0.04):
    y = tone(165, 0.6, g, 7.0, 0.01); y[:int(0.4 * SR)] += tone(247, 0.4, g * 0.5, 9.0, 0.01); return y
BGM = '/home/claude/bgm/Investigations.mp3'
def sting_snd():
    s = ST.sound(); return np.interp(np.arange(int(len(s) * SR / 48000)) * 48000 / SR, np.arange(len(s)), s).astype(np.float32)
def text(key, i): return C.S[key][i][1]
if mode == 'main':
    if not os.path.exists(f'{G}/main_video.mp4'): X.concat([f'{G}/main_video0.mp4', f'{G}/main_video1.mp4'], f'{G}/main_video.mp4')
    P = json.load(open(f'{G}/main_plan.json')); T = P['total']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    RE = []
    for k, off, Tt, L in P['scenes']:
        if k == 'sting': X.put(sfx, off, sting_snd()); continue
        if k == 'hook': X.put(sfx, 0.0, OPEN())
        elif k != 'end': X.put(sfx, off, whoosh(0.9, 0.035))
        for who, t, d, i in L:
            if who == 'A':
                X.put(voice, off + t, X.rd(f'{G}/voice/{k}_{i}.wav'))
                s = text(k, i)
                if k != 'end' and i > 0: X.put(sfx, off + t - 0.02, tick(0.025))
                if ('撃った' in s or '撃っても' in s): X.put(sfx, off + t + d + 0.05, pop(0.045))
                if s.startswith('うわさ') and k.startswith('leg'): X.put(sfx, off + t, chime(0.03))
                if '六十七年' in s or '効かな' in s or '正義の味方' in s or '寿命' in s: X.put(sfx, off + t + d + 0.05, chime(0.028, 660))
            else:
                ln = C.S[k][i]; RE.append(dict(t=round(off + t, 2), say=ln[1], text=ln[2]))
        if k == 'end': X.put(sfx, off + 0.1, chime(0.03)); X.put(sfx, off + 4.0, chime(0.022)); X.put(sfx, off + 8.0, chime(0.022))
    json.dump(dict(mode='resident', rpos='right', items=RE, hide=[[round(T - 12.0, 2), round(T + 1, 2)]]), open(f'{G}/reactions.json', 'w'), ensure_ascii=False, indent=0)
    X.finish(f'{G}/main_video.mp4', voice, sfx, T, BGM, f'{G}/sjk_main0.mp4', '1100k', bgm_gain=0.16)
else:
    m = json.load(open(f'{G}/s_meta.json')); T = m['dur']; n = int(T * SR) + SR; voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    RE = []; X.put(sfx, 0.0, OPEN())
    for who, t, d, i in m['lines']:
        if who == 'A':
            X.put(voice, t, X.rd(f'{G}/voice/short_{i}.wav')); s = text('short', i)
            if '撃っても' in s: X.put(sfx, t + 0.55, pop(0.045))
            if '六十七年' in s: X.put(sfx, t + d + 0.02, chime(0.035, 784))
            if i > 0: X.put(sfx, t - 0.1, whoosh(0.6, 0.03))
        else:
            ln = C.S['short'][i]; RE.append(dict(t=round(t, 2), say=ln[1], text=ln[2]))
    X.put(sfx, T - 2.2, chime(0.035))
    json.dump(dict(mode='resident', rpos='right', items=RE, hide=[[round(T - 2.3, 2), round(T + 1, 2)]]), open(f'{G}/reactions_s.json', 'w'), ensure_ascii=False, indent=0)
    X.finish(f'{G}/s_video.mp4', voice, sfx, T, BGM, f'{G}/sjk_short0.mp4', '2500k', maxrate='4000k', bgm_gain=0.16)
print('mixed', mode)
