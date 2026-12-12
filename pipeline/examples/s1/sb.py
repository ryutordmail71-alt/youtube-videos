from eng import *
TAG = 'sb'
Z, K = 3, 13
lines = [
    dict(spk=K, say='トラは、クマを食べる。', v='open', speed=1.05, gap=0.2),
    dict(spk=K, say='理由は3つ。', v='three'),
    dict(spk=K, say='1つ目。ロシアの森の記録で、トラの獲物の45回に1回がクマ。', v='r1'),
    dict(spk=K, say='2つ目。とびかかるジャンプは、5から7メートル。', v='r2'),
    dict(spk=K, say='3つ目。体重の差は、思ったほど大きくない。', v='r3'),
    dict(spk=Z, say='えぐ…', v='r3', gap=0.15),
    dict(spk=K, say='でもクマも、トラの獲物を横取りする。つまり…', v='end', gap=0.05),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if L['v'] in ('open', 'three', 'r1', 'r2', 'r3') and L['spk'] == K])
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction.mp3', f'/tmp/{TAG}_mix.m4a')
RED = (235, 40, 40)

def dark(im, a=0.45): return Image.blend(im, Image.new('RGB', im.size, 'black'), a)

def frame(t):
    L = cur_line(lines, t) or lines[0]; lt = t - L['t0']; v = L['v']
    if v in ('open', 'three'):
        fr = Image.new('RGB', (W, H))
        fr.paste(dark(photo('higuma-vs-tora/t1.jpg', (W, H // 2), t, dur=4, focus=(0.5, 0.3)), 0.25), (0, 0))
        fr.paste(dark(photo('higuma-vs-tora/b1.jpg', (W, H // 2), t, dur=4, focus=(0.45, 0.35)), 0.25), (0, H // 2))
        d = ImageDraw.Draw(fr)
        if v == 'open':
            s = pop_scale(t, 0.0, 0.15) or 1
            text_c(d, (W // 2, 760), 'トラは', int(170 * s), stroke=14)
            text_c(d, (W // 2, 960), 'クマを', int(190 * s), fill=RED, stroke=14, sc='white')
            text_c(d, (W // 2, 1160), '食べる。', int(170 * s), stroke=14)
        else:
            s = pop_scale(t, L['t0'])
            text_c(d, (W // 2, 860), '理由は', 150, stroke=14)
            if s: text_c(d, (W // 2, 1070), '3つ', int(260 * s), fill=RED, stroke=16, sc='white')
        return fr
    if v == 'end':
        fr = dark(photo('higuma-vs-tora/b2.jpg', (W, H), lt, zoom=(1.0, 1.2), dur=3, focus=(0.35, 0.4)), 0.35)
        d = ImageDraw.Draw(fr)
        text_c(d, (W // 2, 820), 'でも クマも', 120, stroke=12)
        text_c(d, (W // 2, 1000), 'トラの獲物を', 120, stroke=12)
        s = pop_scale(t, L['t0'] + 0.6)
        if s: text_c(d, (W // 2, 1200), '横取り', int(200 * s), fill=RED, stroke=14, sc='white')
        return fr
    num = {'r1': '①', 'r2': '②', 'r3': '③'}[v]
    bg = {'r1': 't3', 'r2': 't4', 'r3': 'b1'}[v]
    fr = dark(photo(f'higuma-vs-tora/{bg}.jpg', (W, H), lt, zoom=(1.08, 1.0) if v == 'r2' else (1.0, 1.15), dur=3, focus=(0.45, 0.45)), 0.5)
    d = ImageDraw.Draw(fr)
    # progress dots
    for i, k in enumerate(['r1', 'r2', 'r3']):
        on = ['r1', 'r2', 'r3'].index(v) >= i
        d.ellipse((W // 2 - 150 + i * 120, 330, W // 2 - 90 + i * 120, 390), fill=RED if on else (90, 90, 90), outline='white', width=4)
    s = pop_scale(t, L['t0'])
    if s: text_c(d, (W // 2, 560), num, int(200 * s), fill='white', stroke=12, sc=RED)
    if v == 'r1':
        text_c(d, (W // 2, 820), 'トラの獲物', 110, stroke=12)
        s2 = pop_scale(t, L['t0'] + 1.6)
        if s2: text_c(d, (W // 2, 1040), '45回に1回', int(170 * s2), fill=RED, stroke=14, sc='white')
        if s2: text_c(d, (W // 2, 1240), 'がクマ', int(130 * s2), stroke=12)
        text_c(d, (W // 2, 1480), '※ロシア・シホテアリニの森 22年の記録', 40, stroke=6)
    elif v == 'r2':
        text_c(d, (W // 2, 800), 'とびかかる距離', 100, stroke=12)
        x = ease(lt / 1.2)
        # arc
        pts = [(140 + (800) * u / 40, 1250 - math.sin(math.pi * u / 40) * 260) for u in range(int(40 * x) + 1)]
        if len(pts) > 1: d.line(pts, fill='white', width=12)
        if x > 0: d.ellipse((pts[-1][0] - 22, pts[-1][1] - 22, pts[-1][0] + 22, pts[-1][1] + 22), fill=RED)
        if x >= 1: text_c(d, (W // 2, 1420), '5〜7m', 190, fill=RED, stroke=14, sc='white')
    else:
        text_c(d, (W // 2, 790), '体重の差は 小さい', 96, stroke=12)
        for j, (nm, lo, hi, col) in enumerate([('ヒグマ', 150, 400, (140, 90, 50)), ('トラ', 180, 306, (230, 130, 30))]):
            y = 980 + j * 230; x = ease((lt - j * 0.2) / 0.8)
            text_c(d, (170, y + 50), nm, 66, stroke=8)
            x0 = 290; full = 700
            d.rounded_rectangle((x0, y, x0 + int(full * hi / 400 * x), y + 100), 20, fill=col, outline='white', width=4)
            if x > 0.9: text_c(d, (x0 + int(full * hi / 400) - 10, y + 50), f'{lo}〜{hi}kg', 52, stroke=7, anchor='rm')
        text_c(d, (W // 2, 1470), '※オスの目安', 40, stroke=6)
        if L['spk'] == Z:
            hb = Image.open(HORSE).convert('RGBA'); hb.thumbnail((260, 260))
            fr.paste(hb, (W - 320, 1500), hb); d = ImageDraw.Draw(fr)
            d.rounded_rectangle((W - 620, 1530, W - 340, 1640), 30, fill='white')
            d.text((W - 480, 1585), 'えぐ…', font=font(64), fill=(40, 140, 40), anchor='mm')
    return fr

render(TAG, total, frame, '/home/claude/samp/S1-B_ketsuron.mp4')
print('ok', total)
