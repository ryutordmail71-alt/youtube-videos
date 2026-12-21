# vs対決の見せ場を Blender の3Dで作る（作例：ワシの急降下、2026-12-21）

- `eagle_dive_scene.py`：Blender（`pip install --break-system-packages bpy`）で 5秒（150フレーム、1280×720、EEVEE・8サンプル）を描く。
  ワシの道すじ（ため→急降下→つかむ→飛び去る）、ためる光・光の尾・しぶき（当たったあと0.25倍のスロー）・水面の衝撃の輪・カメラの回り込み（見せ場だけ）。
  使い方：`python3 eagle_dive_scene.py <出力フォルダ> all`（数フレームだけなら `10,45,72` のように番号）。1フレーム約8秒＝5秒で約20分。
- `eagle_dive_comp.py`：描いたフレームを 1920×1080 に広げ、光のにじみ・周辺減光・2頭の馬（2D）・字幕・数字のドン・小さく丸い効果音を重ねる。
- 3Dモデル：Quaternius「Animal Pack Vol.2」「Animals Pack」（CC0、骨と動き入り）。シェルから取れる：
  `curl -fsSL -A "Mozilla/5.0" -o p.zip "https://opengameart.org/sites/default/files/Animal%20Pack%20Vol.2%20by%20%40Quaternius.zip"`
  （中身：Cat・Dog・Eagle・Piranha・Wolf。もう一つの `Animals%20Pack%20by%20Quaternius.zip` は Bird・Chick・Fish・Red Fox・Whale）
  クレジット：「3Dモデル：Quaternius（CC0）」。
- わかっている直すところ：水面の四角いムラ（映り込みの設定）、しぶきが白い玉に見える（水滴の形）。
- **ヒグマ・トラ・ゴリラ・サメなどの使える質の無料モデルはまだない**（oosawak/cc0-monsters の Tiger・White Bear・Gorilla は色なし・形が粗く使えない）。
