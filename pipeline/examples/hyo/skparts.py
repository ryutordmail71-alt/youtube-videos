def fx_count(d, w, h, t, L):
    if t >= L['t1']:
        n = 3 - int(t - L['t1'])
        if n >= 1:
            k = (t - L['t1']) % 1
            d.text((w / 2, h / 2), str(n), font=font(int(h * 0.45 * (1.15 - 0.15 * ease(k * 3)))), fill=(255, 255, 255, 255), stroke_width=14, stroke_fill=(0, 0, 0, 255), anchor='mm')

def ring(d, CX, CY, R):
    for w_, col in [(40, (60, 72, 86)), (12, (140, 160, 180))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(170, 185, 200))

def cap_draw(d, L, t, cx, cy, maxw, maxsz, first):
    if 'cap' not in L: return
    s = pop_scale(t, L['t0'] + (0.0 if first else 0.2)) or (1 if first else 0)
    if not s: return
    ls = L['cap'].split('\n')
    sz = min(maxsz, int(maxw / max(len(x) for x in ls)))
    for j, ln in enumerate(ls):
        text_c(d, (cx, cy + (j - (len(ls) - 1) / 2) * (sz + 22)), ln, max(2, int(sz * s)), fill=(255, 70, 70) if j == len(ls) - 1 else 'white', stroke=max(8, sz // 10))

def horses_and_sub(fr, lines, t, L, horse, hakase, hy, zx, kx, sub_y, sub_sz, label_y, sub_w, sx=None):
    talking = L['t0'] <= t <= L['t1']; lt = t - L['t0']
    for who, img, bx, flip in ((Z, horse, zx, 1), (K, hakase, kx, -1)):
        if L['spk'] == who:
            emo = L.get('emo', 'normal') if lt < L['t1'] - L['t0'] + 0.4 else 'idle'
        else:
            emo = ('react_' + L['react']) if L.get('react') and 0.3 < lt < 1.6 else 'idle'
        draw_horse(fr, img, bx, hy, emo, lt, t, talking and L['spk'] == who, flip, who == K)
    d = ImageDraw.Draw(fr)
    d.text((zx + horse.width // 2, label_y), 'ちゃるめら', font=font(int(sub_sz * 0.46)), fill=GREEN, anchor='mm')
    d.text((kx + hakase.width // 2, label_y), '博士', font=font(int(sub_sz * 0.52)), fill=BLUE, anchor='mm')
    col = GREEN if L['spk'] == Z else BLUE
    sub = L['sub'].split('\n'); a = ease((t - L['t0']) / 0.12)
    sz = min(sub_sz, int(sub_w / max(len(x) for x in sub)))
    for j, ln in enumerate(sub):
        text_c(d, (sx or fr.width // 2, int(sub_y + j * sz * 1.3 + (1 - a) * 20)), ln, sz, fill=col, stroke=max(6, sz // 8))
    return d
