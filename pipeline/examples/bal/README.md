# 風船で馬を飛ばす（2026-12-26 19:00、本編2分59秒・ショート42秒）
- 全編を自作の軽い3D描画（r.c）で作った回。5万個の風船も1枚1〜2秒（CPU 1コア）。Blender は使わない。
- 準備：/home/claude/bal にコピー → `gcc -O3 -march=native -ffast-math -fPIC -shared -o r.so r.c -lm`、VOICEVOX を起動、リポジトリを /home/claude/yvq と /home/claude/youtube-videos から見えるようにする。
- `python3 show.py short|main build`（声・音）→ `sheet 0 17`（静止画）→ `bash run.sh`（本番。ショート約9分・本編約45分）→ thumb.py・desc.py。
- 台本は script.py（1行＝セリフ・場面・風船の数）。場面：fly/horse/one/item/sky/fall/land/pump/tank/house/you/end。
- opening.py prepend は約1100kbps に落ちて細かい風船がつぶれるので、最初の3.7秒だけ使い、残りは元の本編（1.2秒〜）をつないで crf 19 で書き出した。
