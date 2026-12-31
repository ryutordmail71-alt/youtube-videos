# 底なし沼にはまったら、もがくな（N4・2026-12-31 15:00 ショート）。土台：tanpin11/eng11.py
import sys, os, re; sys.path.insert(0, '/home/claude/tan'); sys.path.insert(0, '/home/claude')
import eng11
from eng11 import *
import numpy as np, cv2
O = '/home/claude/numa/out/'; os.makedirs(O, exist_ok=True)
_base = eng11.shot
# 緑の背景の「手」の映像を、流砂の写真の上に重ねる（handk@秒）
HC = None
def shot(s, lt):
    m = re.match(r'handk@([\d.]+)$', s)
    if not m: return _base(s, lt)
    bg = _base('qs:.62,.62,1.25,.8', lt)
    a = clip('/home/claude/v/hand.mov', float(m[1]) + lt, .62, .5, 1.0)   # 横長を縦に切る
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    k = cv2.inRange(hsv, (35, 80, 60), (85, 255, 255)).astype(np.float32) / 255
    k = cv2.GaussianBlur(k, (0, 0), 1.5)[..., None]
    a2 = a.astype(np.float32); g = a2[..., 1]; a2[..., 1] = np.minimum(g, np.maximum(a2[..., 0], a2[..., 2]))  # 緑のにじみを消す
    return (bg * k + a2 * (1 - k)).astype(np.uint8)
eng11.shot = shot
def H(z,k,bg,zs=None,ks=None): return [(Z,z,zs or z,bg+'~',dict(horse=1)),(K,k,ks or k,bg+'~',dict(horse=1,hold=1,gap=.15))]
G=(60,200,90); R=(255,62,62)
AD = '※写真・映像はイメージ：Adobe Stock'
TITLE = ('底なし沼にはまったら', 'もがくな')
S = [
 (K, '底なし沼にはまったら、もがくな。', '', 'qs:.6,.6,1.05'),
 (Z, '足を、引っこ抜く！', '足を\n引っこ抜く！', 'qs:.58,.75,1.6'),
 (K, 'ハズレ。抜く力は、車を持ち上げるほど。', '足を抜く力は', ('boots@4:.5,.6,1.5','jack@4:.42,.55,1',.75), dict(big=[('車を持ち上げるほど', 1.25, 820, 130, R)], pay=1.25)),
 (Z, 'じゃあ、引っぱってもらう！', 'じゃあ\n引っぱってもらう！', 'handk@2.2'),
 (K, 'それもハズレ。体を、痛める。', '強く引くと\n体を痛める', 'handk@6'),
 (K, 'じゃあ、どうする？', 'じゃあ\nどうする？', 'fog@1', dict(count=1)),
 (K, '正解は、足を、ゆっくり揺らす。', '足を', 'flow@.6:.5,.7,1.15', dict(big=[('ゆっくり揺らす', .95, 820, 150, G)], pay=.95, hit=1, gap=.12)),
 (K, 'すき間に水が入って、砂がゆるむ。', 'すき間に水が入って\n砂がゆるむ', 'flow@2.4:.5,.75,1.25'),
 (K, '人の体は、沼に浮く。沈むのは、腰まで。', '人の体は沼に浮く\n沈むのは', 'mud:.5,.5,1.1', dict(big=[('腰まで', 1.9, 820, 250, G)], pay=1.9)),
 (K, '怖いのは、海辺の、満ち潮。', '本当に怖いのは\n海辺の満ち潮', 'shore@6:.45,.5,1.1'),
 (K, '出られなければ、海は、いちいちハチ。陸は、いちいちキュウ。', '出られなければ', 'feet@2:.5,.55,1.2', dict(big=[('海118・陸119', .9, 820, 150, R)], gap=.15)),
] + H('ボク、4本足だから、沈まない！', '4本とも、はまります。', 'fog@6', ks='4本とも\nはまります', zs='4本足だから\n沈まない！') + [
 (K, 'あなたなら、もがく？それとも、揺らす？', 'あなたなら\nもがく？揺らす？', 'flow@4:.5,.7,1.15', dict(end='コメントで教えて')),
]
if __name__ == '__main__':
    run(lines(S), scene, over, 'numa', O, BGM['v'], '', ['資料：Khaldoun ほか Nature 437:635（2005）・米国土地管理局', AD], cover, title=TITLE)
