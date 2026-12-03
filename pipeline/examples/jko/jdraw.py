"""時空のおっさん：描画部品（作業着の男のシルエット＝うわさの姿のイメージ、人が消える重ね、携帯の画面）"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, PALE, GOLD, RED, GREY, ICE, alpha_text, ease, fade

ORANGE = (214, 104, 34)
def oji(im, x, yb, h, t, a=0.9, phone=False, blur=2.2, glow=True, lit=0.11):
    """作業着の男（逆光のシルエット。顔は描かない）。x=足もとの中心, yb=足もとのy, h=身長px"""
    if a <= 0.01 or h < 6: return im
    W, H = im.size; L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    sway = math.sin(t * 1.3) * h * 0.004; x = x + sway
    u = h / 100.0   # 1u = 身長の1%
    dark = tuple(int(c * 0.10 + 8) for c in (40, 40, 48))
    suit = tuple(int(ORANGE[i] * lit + dark[i] * (1 - lit)) for i in range(3))
    A = int(255 * a)
    def cap(p, q, r0, r1, col):
        n = 14
        for k in range(n + 1):
            v = k / n; px = p[0] + (q[0] - p[0]) * v; py = p[1] + (q[1] - p[1]) * v; r = (r0 + (r1 - r0) * v) * u
            d.ellipse((px - r, py - r, px + r, py + r), fill=col + (A,))
    sb = (235, 240, 225)
    # 足（作業ズボン）・くつ
    for sd in (-1, 1):
        hip = (x + sd * 6.5 * u, yb - 47 * u); knee = (x + sd * 7.5 * u, yb - 25 * u); ank = (x + sd * 7.5 * u, yb - 5 * u)
        cap(hip, knee, 6.2, 5.2, suit); cap(knee, ank, 5.2, 4.4, suit)
        d.rectangle((knee[0] - 5.2 * u, yb - 19 * u, knee[0] + 5.2 * u, yb - 17 * u), fill=sb + (int(A * 0.9),))
        d.rounded_rectangle((ank[0] - 5 * u + sd * 1 * u, yb - 4.5 * u, ank[0] + 5 * u + sd * 2 * u, yb), int(2 * u), fill=dark + (A,))
    # 胴（つなぎの作業着）
    d.polygon([(x - 15 * u, yb - 79 * u), (x - 9 * u, yb - 83.5 * u), (x + 9 * u, yb - 83.5 * u), (x + 15 * u, yb - 79 * u), (x + 12.5 * u, yb - 46 * u), (x - 12.5 * u, yb - 46 * u)], fill=suit + (A,))
    cap((x - 12 * u, yb - 79 * u), (x - 12 * u, yb - 79 * u), 4, 4, suit); cap((x + 12 * u, yb - 79 * u), (x + 12 * u, yb - 79 * u), 4, 4, suit)
    d.rectangle((x - 14 * u, yb - 66 * u, x + 14 * u, yb - 63.8 * u), fill=sb + (int(A * 0.9),))
    # うで
    cap((x - 13 * u, yb - 78 * u), (x - 17 * u, yb - 63 * u), 3.8, 3.4, suit); cap((x - 17 * u, yb - 63 * u), (x - 16 * u, yb - 49 * u), 3.4, 3.0, suit)
    if phone:   # 右手を耳に（携帯電話）
        cap((x + 13 * u, yb - 78 * u), (x + 18 * u, yb - 69 * u), 3.8, 3.4, suit); cap((x + 18 * u, yb - 69 * u), (x + 7.5 * u, yb - 86 * u), 3.4, 3.0, suit)
        d.rounded_rectangle((x + 4 * u, yb - 93 * u, x + 8 * u, yb - 85 * u), int(1 * u), fill=(30, 30, 34, A))
        k = 0.5 + 0.5 * math.sin(t * 6)
        d.rounded_rectangle((x + 4.5 * u, yb - 92 * u, x + 7.5 * u, yb - 87 * u), int(0.8 * u), fill=(140, 220, 170, int(A * (0.4 + 0.5 * k))))
    else:
        cap((x + 13 * u, yb - 78 * u), (x + 17 * u, yb - 63 * u), 3.8, 3.4, suit); cap((x + 17 * u, yb - 63 * u), (x + 16 * u, yb - 49 * u), 3.4, 3.0, suit)
    # 首・頭（顔は描かない。影になっている）
    d.rectangle((x - 3 * u, yb - 87 * u, x + 3 * u, yb - 82 * u), fill=dark + (A,))
    d.ellipse((x - 5.8 * u, yb - 96.5 * u, x + 5.8 * u, yb - 84.5 * u), fill=dark + (A,))
    # ヘルメット
    hc = (120, 120, 116)
    d.chord((x - 7 * u, yb - 101 * u, x + 7 * u, yb - 87 * u), 180, 360, fill=hc + (A,))
    d.rounded_rectangle((x - 8.5 * u, yb - 94.6 * u, x + 8.5 * u, yb - 93 * u), int(0.8 * u), fill=hc + (A,))
    # 足もとの影
    d.ellipse((x - 22 * u, yb - 2 * u, x + 26 * u, yb + 3 * u), fill=(0, 0, 0, int(A * 0.45)))
    if blur: L = L.filter(ImageFilter.GaussianBlur(blur * max(0.6, h / 400)))
    if glow:   # 背中から少し光が回る（縁の光）
        G = L.getchannel('A').filter(ImageFilter.GaussianBlur(max(3, h * 0.03)))
        GL = Image.new('RGBA', (W, H), (255, 190, 120, 0)); GL.putalpha(G.point(lambda v: int(v * 0.30)))
        im.alpha_composite(GL) if im.mode == 'RGBA' else None
        if im.mode != 'RGBA':
            base = im.convert('RGBA'); base.alpha_composite(GL); im.paste(base.convert(im.mode))
    if im.mode == 'RGBA': im.alpha_composite(L)
    else:
        base = im.convert('RGBA'); base.alpha_composite(L); im.paste(base.convert(im.mode))
    return im

def phone(im, cx, cy, s, t, a=1.0, text='NOBODY'):
    """二つ折りの携帯電話の画面（着信のイメージ）"""
    d = ImageDraw.Draw(im, 'RGBA'); w = 2.2 * s; h = 3.2 * s; A = int(255 * a)
    d.rounded_rectangle((cx - w / 2 - 30, cy - h / 2 - 40, cx + w / 2 + 30, cy + h / 2 + 40), 40, fill=(40, 42, 50, A), outline=(120, 125, 140, A), width=4)
    k = 0.55 + 0.45 * math.sin(t * 7)
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=(int(30 + 50 * k), int(60 + 90 * k), int(50 + 70 * k), A))
    alpha_text(im, (cx, cy - h * 0.22), '着信', Fb(int(s * 0.5)), PALE, a, sw=0)
    alpha_text(im, (cx, cy + h * 0.1), text, R.BE(int(s * 0.95)), (255, 255, 255), a, sw=0)
