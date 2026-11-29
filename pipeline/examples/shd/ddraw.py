"""深海の超巨大生物：描画部品"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, ICE, CYAN, ctext, alpha_text, ease, fade
def card(im, x, y, w, h, no, txt, a, sub=None, col=GOLD):
    if a <= 0.01: return
    L = Image.new('RGBA', (int(w) + 40, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 22, fill=(8, 12, 22, 215), outline=col + (255,), width=4)
    d.ellipse((44, 20 + h / 2 - 40, 124, 20 + h / 2 + 40), fill=col + (255,)); d.text((84, 20 + h / 2), str(no), font=BE(72), fill=(20, 20, 20, 255), anchor='mm')
    if sub:
        d.text((156, 20 + h * 0.34), sub, font=Fb(int(h * 0.2)), fill=GREY + (255,), anchor='lm'); d.text((156, 20 + h * 0.68), txt, font=Mi(int(h * 0.32)), fill=PALE + (255,), anchor='lm')
    else: d.text((156, 20 + h / 2), txt, font=Mi(int(h * 0.34)), fill=PALE + (255,), anchor='lm')
    if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
    im.paste(L, (int(x - 20 + (1 - a) * 40), int(y - 20)), L)
# ---- 終了画面（最後の12秒）----
def endscreen(im, t, a=1.0):
    """左：16:9の枠（幅約45%）＋「次に見るならコレ ▶」、右：丸い枠（直径＝高さの25%）＋「チャンネル登録」"""
    W, H = im.size; d = ImageDraw.Draw(im, 'RGBA')
    fw = int(W * 0.45); fh = int(fw * 9 / 16); fx = int(W * 0.08); fy = int((H - fh) / 2)
    d.rounded_rectangle((fx - 4, fy - 4, fx + fw + 4, fy + fh + 4), 16, outline=GOLD + (int(255 * a),), width=6)
    d.rounded_rectangle((fx, fy, fx + fw, fy + fh), 12, fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (fx, fy - 60), '次に見るならコレ ▶', Mi(64), PALE, a, anchor='lm')
    r = int(H * 0.25 / 2); ccx = int(W * 0.76); ccy = int(H / 2)
    rr = r + 6 + 4 * math.sin(t * 2.5)
    d.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=GOLD + (int(255 * a),), width=6); d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (ccx, ccy + r + 70), 'チャンネル登録', Mi(60), PALE, a)
    alpha_text(im, (W / 2, H - 70), 'ご視聴ありがとうございました', Fb(34), GREY, a, sw=0)
