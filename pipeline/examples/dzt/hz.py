from eng import *
def overlay(fr, draw_fn):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(ov))
    fr.paste(ov, (0, 0), ov)

def draw_horse(fr, img, bx, by, emo, lt, t, talking, flip, is_k):
    dx = dy = 0; rot = 0; sx = sy = 1.0; tint = None
    if emo == 'idle':
        dy = -math.sin(t * 2 + (1 if is_k else 0)) * 4
    elif emo == 'normal':
        dy = -abs(math.sin(t * 14)) * 22 if talking else 0; rot = math.sin(t * 9) * 4 * flip if talking else 0
    elif emo in ('surprise', 'react_surprise'):
        big = 1.0 if emo == 'surprise' else 0.5
        if lt < 0.08:            # 溜め（つぶれる）
            k = lt / 0.08; sx, sy = 1 + 0.10 * big * k, 1 - 0.12 * big * k
        elif lt < 0.30:          # 跳ねる（のびる）
            k = (lt - 0.08) / 0.22; dy = -95 * big * math.sin(math.pi * k); sx, sy = 1 - 0.08 * big, 1 + 0.12 * big
        elif lt < 0.42:          # 着地（つぶれる）
            k = (lt - 0.30) / 0.12; sx, sy = 1 + 0.08 * big * (1 - k), 1 - 0.08 * big * (1 - k)
        else:                    # 余韻のふるえ
            dx = math.sin(lt * 55) * 7 * big * max(0, 1 - (lt - 0.42) / 0.6)
    elif emo == 'scared':
        dx = math.sin(t * 70) * 5; sx = sy = 0.95; dy = 8; tint = None  # 2026-12-21: 馬の色は変えない（CLAUDE.md の固定ルール）
    elif emo == 'smug':
        rot = math.sin(t * 5) * 4 * flip; dy = -abs(math.sin(t * 6)) * 10 if talking else 0
    elif emo == 'think':
        rot = 12 * flip * ease(lt / 0.35); dy = -abs(math.sin(t * 9)) * 8 if talking else 0
    im = img.resize((max(1, int(img.width * sx)), max(1, int(img.height * sy))), Image.BICUBIC) if (sx, sy) != (1.0, 1.0) else img
    if tint:
        col = Image.new('RGBA', im.size, tint); col.putalpha(Image.eval(im.getchannel('A'), lambda v: v * tint[3] // 255))
        im = Image.alpha_composite(im, col)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    x = int(bx + dx - (im.width - img.width) / 2); y = int(by + dy - (im.height - img.height))
    x = max(10, min(W - 10 - im.width, x))
    cx, cy = x + im.width // 2, y + im.height // 2
    if emo in ('surprise', 'react_surprise') and lt < 0.7:
        def ring(d):
            k = lt / 0.7; r = 120 + 160 * ease(k); a = int(150 * (1 - k))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, a), width=max(2, int(10 * (1 - k))))
            if emo == 'surprise':
                for i in range(10):          # 細い動きの線（白・半透明）
                    ang = i * 2 * math.pi / 10 + 0.3
                    r0, r1 = 150 + 60 * k, 190 + 90 * k
                    d.line((cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)), fill=(255, 255, 255, a), width=3)
        overlay(fr, ring)
    if emo == 'scared':
        def cold(d):
            for i in range(3):
                yy = y + 20 + ((t * 90 + i * 40) % 120)
                d.line((x + 30 + i * 22, yy, x + 30 + i * 22, yy + 40), fill=(170, 200, 255, 120), width=3)
        overlay(fr, cold)
    fr.paste(im, (x, y), im)
    if emo == 'smug' and is_k:
        ph = (t * 0.9) % 1.6
        if ph < 0.5:   # 眼鏡に光がすっと走る
            k = ph / 0.5
            def glint(d):
                for (gx, gy) in ((54, 133), (168, 96)):
                    px = x + im.width - (img.width - gx) if flip < 0 else x + gx
                    py = y + gy; o = -24 + 48 * k
                    d.line((px + o - 10, py - 18, px + o + 10, py + 18), fill=(255, 255, 255, int(200 * math.sin(math.pi * k))), width=6)
            overlay(fr, glint)
    if emo == 'think':
        n = min(3, int(lt / 0.25) + 1)
        def dots(d):
            bxx = cx + 150 * flip; byy = y + 20
            d.rounded_rectangle((bxx - 70, byy - 34, bxx + 70, byy + 34), 34, fill=(255, 255, 255, 230))
            for i in range(n):
                d.ellipse((bxx - 42 + i * 34, byy - 8, bxx - 26 + i * 34, byy + 8), fill=(60, 70, 80, 255))
        overlay(fr, dots)

