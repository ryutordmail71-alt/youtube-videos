"""P3型のサムネの作例（12/14 0時「マリアナ海溝の底に行った人」）。ユーザー決定 2026-12-13。
上の行＝pro.spaced（少し細い太字・字間あり）、決めの一言＝pro.deep_red（深紅・光なし・うすい立体）、条件＝pro.sub_note。"""
import sys; sys.path.insert(0, '/home/claude/youtube-videos/pipeline/thumbs'); import pro
import numpy as np
from PIL import Image
exec(open('/home/claude/youtube-videos/pipeline/examples/shk/thumb.py').read().split('def make')[0])  # 背景の写真と丸窓
pro.W, pro.H = 1920, 1080
cv = pro.background(P + 'okeanos2.jpg', blur=26, dark=0.6, tint=(0, 20, 60), tint_a=0.6)
D = int(1080 * 0.8); pt = porthole(D); pcx, pcy = int(1920 * 0.71), 540
pro.light(cv, pcx, pcy, int(D * 0.8), (40, 140, 255), 120); pro.place(cv, pt, pcx, pcy, h=pt.height)
g = np.zeros((1080, 1920, 4), np.uint8); a = np.clip(1 - np.arange(1920) / 1150, 0, 1) ** 1.2 * 210; g[..., 3] = a[None, :].astype(np.uint8)
cv.alpha_composite(Image.fromarray(g, 'RGBA'))
pro.spaced(cv, 92, 290, '海の底に', 140)
pro.spaced(cv, 92, 455, '行けた人', 140)
pro.deep_red(cv, (70, 890), '3人', 430)
pro.sub_note(cv, 96, 1000, '2012年まで')
cv = pro.vignette(cv, 0.5); cv = pro.grain(cv, 3)
pro.save(cv, '/home/claude/p3_example.jpg')
