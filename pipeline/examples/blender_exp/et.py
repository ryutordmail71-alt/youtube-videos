# お試し：Blender の実験シーンを丸窓に入れた合体型ショート（象の歯磨き粉）
import sys, json, random, math
sys.path.insert(0, '/home/claude/et')
from eng import *
import sd_horse
TAG = 'et'; Z, K = 3, 13
CLIP = '/home/claude/exp/frames/f%04d.png'   # Blender で描いた 96 枚（24fps・4秒）

lines = [
    dict(emo='smug', spk=K, say='このフラスコ、数秒で泡の山になる。', sub='このフラスコ\n数秒で泡の山になる', v='end', cap='数秒で\n泡の山', react='surprise', gap=0.1),
    dict(emo='surprise', spk=Z, say='え、ただのジュースでしょ！？', sub='え、ただの\nジュースでしょ！？', v='calm'),
    dict(emo='normal', spk=K, say='中身は、濃いかさんかすいそ。', sub='中身は\n濃い過酸化水素', v='liquid', cap='過酸化水素', react='surprise'),
    dict(emo='think', spk=Z, say='かさんか…ニンジンにかけたら育つ？', sub='かさんか…\nニンジンにかけたら育つ？', v='carrot'),
    dict(emo='normal', spk=K, say='育たない。', sub='育たない。', v='carrot_stop', gap=0.25),
    dict(emo='surprise', spk=Z, say='じゃあ泡は、ただの石けん！ボク天才！', sub='じゃあ泡は ただの石けん！\nボク天才！', v='calm2'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', v='flash', gap=0.15),
    dict(emo='normal', spk=K, say='薬を入れた瞬間、酸素が一気に出る。', sub='薬を入れた瞬間\n酸素が一気に出る', v='erupt', cap='酸素が\n一気に', capdelay=1.2, react='surprise'),
    dict(emo='normal', spk=K, say='泡をふくらませてるのは、その酸素。', sub='泡をふくらませてるのは\nその酸素', v='pile', cap='泡の中身は\n酸素'),
    dict(emo='scared', spk=Z, say='フラスコ、埋まってる…', sub='フラスコ、埋まってる…', v='pile2'),
    dict(emo='think', spk=Z, say='で、何秒で泡の山だっけ？', sub='で、何秒で\n泡の山だっけ？', v='end', gap=0.05),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] + L.get('capdelay', 0.2) for L in lines if 'cap' in L] + [L['t0'] for L in lines if L['v'] == 'flash'])
mix(TAG, total, '/home/claude/bgm/Investigations.mp3', f'/tmp/{TAG}_mix.m4a')

GREEN = (140, 240, 122); BLUE = (170, 205, 255); RED = (255, 70, 70)
horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
CX, CY, R = 540, 660, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)

_clip = {}
def clip(i, zoom=1.0, cy=0.5):
    """Blender の i 枚目を丸窓の大きさの正方形に切り出す"""
    i = max(0, min(95, int(i)))
    key = (i, round(zoom, 3), cy)
    if key in _clip: return _clip[key]
    im = Image.open(CLIP % i).convert('RGB')          # 720×1280
    s = int(720 / zoom); x0 = (720 - s) // 2
    y_mid = 330 + 360 + (cy - 0.5) * 300
    y0 = int(max(0, min(1280 - s, y_mid - s / 2)))
    out = im.crop((x0, y0, x0 + s, y0 + s)).resize((2 * R, 2 * R), Image.BILINEAR)
    if len(_clip) > 300: _clip.clear()
    _clip[key] = out
    return out

bgbase = Image.new('RGB', (W, H), (16, 18, 28))
def background(t, L):
    fr = bgbase.copy(); d = ImageDraw.Draw(fr, 'RGBA')
    col = (90, 140, 255, 16) if L['spk'] == K else (140, 240, 122, 14)
    off = (t * 40) % 160
    for i in range(-4, 20):
        x = i * 160 + off
        d.polygon([(x, 0), (x + 70, 0), (x + 70 - 600, H), (x - 600, H)], fill=col)
    return fr

def carrot(d, x, y, s, rot=0):
    pts = [(-0.18, -0.5), (0.18, -0.5), (0, 0.55)]
    ca, sa_ = math.cos(rot), math.sin(rot)
    P = [(x + (px * ca - py * sa_) * s, y + (px * sa_ + py * ca) * s) for px, py in pts]
    d.polygon(P, fill=(255, 140, 40), outline=(190, 90, 20))
    for k in (-1, 0, 1):
        lx, ly = x + (k * 0.12 * ca + 0.62 * sa_) * s, y + (k * 0.12 * sa_ - 0.62 * ca) * s
        d.line((x + 0.5 * sa_ * s, y - 0.5 * ca * s, lx, ly), fill=(60, 170, 60), width=max(2, int(s * 0.07)))
random.seed(4)
carrots = [(random.uniform(-330, 330), random.uniform(-330, 330), random.uniform(0, 6.28), random.uniform(50, 90)) for _ in range(40)]

def window(t, L):
    lt = t - L['t0']; v = L['v']; dur = L['t1'] - L['t0'] + 0.3
    if v == 'end':   return clip(95, 1.0 + 0.04 * lt)
    if v == 'calm':  return clip(int(lt * 24) % 24, 1.0)                        # 液の中を気泡が上がる
    if v == 'calm2': return clip(int(lt * 24) % 24, 1.15, 0.62)
    if v == 'liquid': return clip(int(lt * 24) % 24, 1.0 + 0.5 * ease(lt / 0.6), 0.75)
    if v in ('carrot', 'carrot_stop'):
        img = Image.blend(clip(10, 1.3, 0.7), Image.new('RGB', (2 * R, 2 * R), (20, 25, 40)), 0.45)
        d = ImageDraw.Draw(img)
        if v == 'carrot':
            n = min(len(carrots), int(lt * 18))
            for (cx, cy, rot, s) in carrots[:n]: carrot(d, R + cx, R + cy, s, rot + t)
        else:
            for (cx, cy, rot, s) in carrots:
                carrot(d, R + cx, R + cy + 900 * max(0, lt - 0.1) ** 2, s, rot)
        return img
    if v == 'flash':
        return Image.blend(clip(24), Image.new('RGB', (2 * R, 2 * R), 'white'), max(0, 0.7 - lt * 2.5))
    if v == 'erupt': return clip(24 + 50 * min(1, lt / dur))                    # 1.0〜3.1秒ぶん
    if v == 'pile':  return clip(74 + 16 * min(1, lt / dur))
    if v == 'pile2': return clip(90 + 5 * min(1, lt / dur), 1.0 + 0.08 * lt)
    return clip(0)

def cap_at(t):
    for i, L in enumerate(lines):
        if 'cap' in L:
            st = 0 if i == 0 else L['t0'] + L.get('capdelay', 0.2)
            nxt = lines[i + 1]['t0'] if i + 1 < len(lines) else total
            if st <= t < nxt: return L, st
    return None, 0

def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = background(t, L)
    fr.paste(window(t, L), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    for w_, col in [(40, (95, 100, 108)), (12, (160, 166, 175))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    d.rounded_rectangle((120, 60, W - 120, 190), 30, fill=(8, 10, 16), outline=(90, 100, 120), width=4)
    text_c(d, (W // 2, 125), '泡の山、何秒でできる？', 62, fill='white', stroke=0)
    C, st = cap_at(t)
    if C:
        s = pop_scale(t, st, 0.22) or 0
        if s:
            ls = C['cap'].split('\n')
            for j, ln in enumerate(ls):
                sz = min(150, int(700 / max(len(x) for x in ls)))
                text_c(d, (CX, CY - 150 + (j - (len(ls) - 1) / 2) * (sz + 25)), ln, int(sz * s), fill=RED if j == len(ls) - 1 else 'white', stroke=14)
    d.rectangle((0, 1110, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    talking = L['t0'] <= t <= L['t1']; lt = t - L['t0']
    for who, img, bx, flip in ((Z, horse, 60, 1), (K, hakase, W - 60 - hakase.width, -1)):
        if L['spk'] == who: emo = L.get('emo', 'normal') if talking or lt < L['t1'] - L['t0'] + 0.4 else 'idle'
        else: emo = ('react_' + L['react']) if L.get('react') and 0.3 < lt < 1.6 else 'idle'
        sd_horse.draw_horse(fr, img, bx, 1500, emo, lt, t, talking and L['spk'] == who, flip, who == K)
    d = ImageDraw.Draw(fr)
    d.text((200, 1850), 'ちゃるめら', font=font(36), fill=GREEN, anchor='mm')
    d.text((W - 200, 1850), '博士', font=font(38), fill=BLUE, anchor='mm')
    col = GREEN if L['spk'] == Z else BLUE
    sub = L['sub'].split('\n'); a = ease((t - L['t0']) / 0.12)
    for j, ln in enumerate(sub):
        sz = 74 if max(len(x) for x in sub) <= 13 else 60
        text_c(d, (W // 2, int(1230 + j * 96 + (1 - a) * 20)), ln, sz, fill=col, stroke=9)
    text_c(d, (W // 2, 1070), '※3DCGのイメージ。濃い過酸化水素は危険なので、まねしないでください', 26, fill=(150, 160, 170), stroke=0)
    return fr

p_h2o2 = lines[2]['t0'] + 0.2; p_o2 = lines[7]['t0'] + 1.2
hooks = {"window": [CX, CY, R], "meter": {"x": 76, "y": 470}, "hype": True, "speed": 1.12,
         "payoffs": [0.3, round(p_h2o2, 2), round(p_o2, 2)],
         "reach": [{"a": round(lines[1]['t0'], 2), "b": round(p_h2o2, 2)},
                   {"a": round(lines[5]['t0'], 2), "b": round(lines[6]['t0'] + 0.05, 2), "miss": True},
                   {"a": round(lines[6]['t1'] + 0.05, 2), "b": round(p_o2, 2), "level": 2}]}
json.dump(hooks, open('/home/claude/et/hooks.json', 'w'))
if len(sys.argv) > 1:
    for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/et_{tt}.jpg')
    print([round(L['t0'], 2) for L in lines], total, hooks)
else:
    render(TAG, total, frame, '/home/claude/et/et_base.mp4'); print('ok', total)
