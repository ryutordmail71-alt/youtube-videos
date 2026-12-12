from eng import *
TAG = 'sa'
Z, K = 3, 13
lines = [
    dict(spk=Z, say='ヒグマとトラ、ガチでケンカしたら、どっちが勝つの？', sub='ヒグマとトラ、ガチで\nケンカしたら どっちが勝つの？', v='vs'),
    dict(spk=K, say='体重はヒグマが上。オスは最大400キロ。', sub='体重はヒグマが上。\nオスは最大400kg', v='bear', big='最大400kg'),
    dict(spk=Z, say='じゃあ、ヒグマの勝ちじゃん！', sub='じゃあ ヒグマの勝ちじゃん！', v='bear2'),
    dict(spk=K, say='と思うじゃん？', sub='…と思うじゃん？', v='flash', gap=0.25),
    dict(spk=K, say='ロシアの森の記録だと、トラの獲物の、45回に1回はクマ。', sub='ロシアの森の記録だと\nトラの獲物の45回に1回はクマ', v='tiger', big='45回に1回は\nクマ'),
    dict(spk=Z, say='トラ、クマ食べてるの！？', sub='トラ、クマ食べてるの！？', v='track'),
    dict(spk=K, say='でもクマも、トラの獲物を横取りする。', sub='でもクマも\nトラの獲物を横取りする', v='bear3', big='横取り'),
    dict(spk=Z, say='どっちも強すぎない？で、結局どっちが勝つの？', sub='どっちも強すぎない？\nで、結局どっちが勝つの？', v='vs'),
]
total = build_voice(lines, TAG)
sfx_pop(TAG, [L['t0'] for L in lines if 'big' in L] + [lines[3]['t0']])
mix(TAG, total, '/home/claude/bgm/Investigations.mp3', f'/tmp/{TAG}_mix.m4a')

TOPH = 1130
horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((330, 330))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((330, 330))
GREEN = (140, 240, 122)

def kbadge(scale):
    s = int(210 * scale); im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=(30, 60, 120), outline='white', width=max(3, s // 40))
    d.text((s / 2, s / 2), 'はかせ', font=font(max(10, int(s * 0.25))), fill='white', anchor='mm')
    return im

def top_visual(t, L):
    v = L['v']; lt = t - L['t0']
    if v == 'vs':
        im = Image.new('RGB', (W, TOPH))
        im.paste(photo('higuma-vs-tora/b1.jpg', (W // 2, TOPH), lt, dur=5, focus=(0.45, 0.4)), (0, 0))
        im.paste(photo('higuma-vs-tora/t1.jpg', (W // 2, TOPH), lt, dur=5, focus=(0.5, 0.3)), (W // 2, 0))
        d = ImageDraw.Draw(im); d.line((W // 2, 0, W // 2, TOPH), fill='white', width=8)
        s = pop_scale(t, L['t0'] + 0.1)
        if s: text_c(d, (W // 2, TOPH // 2), 'VS', int(200 * s), fill=(255, 60, 60), stroke=12)
        text_c(d, (W // 4, 90), 'ヒグマ', 80); text_c(d, (3 * W // 4, 90), 'トラ', 80)
        return im
    name = {'bear': 'b2', 'bear2': 'b2', 'bear3': 'b1', 'tiger': 't3', 'track': 'tr', 'flash': 't1'}[v]
    foc = {'tr': (0.5, 0.5), 't3': (0.4, 0.5), 'b2': (0.35, 0.4), 'b1': (0.45, 0.4), 't1': (0.5, 0.3)}[name]
    zz = (1.25, 1.0) if v == 'flash' else (1.0, 1.15)
    im = photo(f'higuma-vs-tora/{name}.jpg', (W, TOPH), lt, zoom=zz, dur=max(1, L['t1'] - L['t0']), focus=foc)
    if v == 'track' and lt < 0.4:
        dx = int(math.sin(lt * 60) * 14); im = im.transform(im.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
    if v == 'flash' and lt < 0.12: im = Image.blend(im, Image.new('RGB', im.size, 'white'), 0.7)
    d = ImageDraw.Draw(im)
    if 'big' in L:
        s = pop_scale(t, L['t0'] + 0.25)
        if s:
            for j, ln in enumerate(L['big'].split('\n')):
                n = len(L['big'].split('\n'))
                text_c(d, (W // 2, TOPH // 2 + (j - (n - 1) / 2) * 170), ln, int(150 * s), fill='white', stroke=14, sc=(200, 20, 20) if j == n - 1 else 'black')
    return im

def frame(t):
    L = cur_line(lines, t) or lines[0]
    fr = Image.new('RGB', (W, H), (14, 20, 30))
    fr.paste(top_visual(t, L), (0, 0))
    d = ImageDraw.Draw(fr)
    d.rectangle((0, TOPH, W, TOPH + 8), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    talking = L['t0'] <= t <= L['t1']
    # characters
    hb = abs(math.sin(t * 14)) * 28 if (talking and L['spk'] == Z) else math.sin(t * 2) * 4
    hr = horse.rotate(math.sin(t * 9) * 6 if (talking and L['spk'] == Z) else 0, resample=Image.BICUBIC, expand=True)
    fr.paste(hr, (60, int(1490 - hb)), hr)
    kbn = abs(math.sin(t * 13)) * 24 if (talking and L['spk'] == K) else math.sin(t * 2 + 1) * 4
    kr = hakase.rotate(-math.sin(t * 8) * 5 if (talking and L['spk'] == K) else 0, resample=Image.BICUBIC, expand=True)
    fr.paste(kr, (W - 60 - kr.width, int(1490 - kbn)), kr)
    d.text((215, 1855), 'ずんだもん', font=font(34), fill=GREEN, anchor='mm')
    d.text((W - 225, 1855), 'はかせ', font=font(34), fill=(160, 190, 255), anchor='mm')
    # subtitle
    col = GREEN if L['spk'] == Z else (170, 205, 255)
    sub = L['sub'].split('\n'); a = ease((t - L['t0']) / 0.12)
    for j, ln in enumerate(sub):
        sz = 74 if max(len(x) for x in sub) <= 13 else 62
        text_c(d, (W // 2, int(1270 + j * 96 + (1 - a) * 20)), ln, sz, fill=col, stroke=9)
    return fr

render(TAG, total, frame, '/home/claude/samp/S1-A_kakeai.mp4')
print('ok', total)
