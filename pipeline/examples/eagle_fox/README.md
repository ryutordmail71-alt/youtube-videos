# ハクトウワシ vs アカギツネ（2026-12-23 15:00、vs対決・3Dの見せ場）
- scene.py：Blender（bpy）。Quaternius の Eagle（Animal Pack Vol.2）と Red Fox（Animals Pack）、CC0。草原を走る子ギツネ→ワシの急降下（光の尾・ためる光）→つかむ（光の輪）→キツネごと約6mへ持ち上げ→落下（土けむり）。1280×720・EEVEE 8サンプルで1枚約20秒（2コア・2本並列）。偶数フレーム75枚を描き minterpolate で 30fps（H_e3d＝7.3秒、H_e3s＝11.7秒のスロー）。
  - わかったこと：Eagle は `to_track_quat('Y','Z')` で飛ぶ向きに。体が縦長なので、つかんだ獲物は origin から約1.75m 下・カメラ側に置くと隠れない。光の輪は消えぎわに黒く見えるので途中で消す。
- eaglemain.py：本編（echo/echomain.py がもと、4分3秒）。3Dは E3OFF で区間ごとに開始位置を変えて使い回す。
- eagleshort.py：ショート（neko/nekoshort.py がもと・N3「結果が見える」・35秒）。
- thumbs.py：ネオン型3案（A＝キツネごと／空へ!?〔採用〕、B＝ワシvsキツネ／勝つのは？、C＝空中で／8秒）。cover.py＝縦カバー。
- 映像（Adobe Stock 無料・実写）：alaska 782349768（縦）・dive 486999482・shake 750607648（縦）・cubs 431700751・fox1 346708016・fox2 1516334476・rabbit 422411392。433511627・433514913 は黒背景のCGだったので使わない。
- 事実：NatGeo 2018-05-24・CBC As It Happens・PetaPixel 2018-05-23（高さ約20フィート・約8秒・キツネ無事）、ADW（キツネ3〜14kg・時速48km）、All About Birds（ワシ3〜6.3kg・翼開長204cm・ミサゴから横取り）。
