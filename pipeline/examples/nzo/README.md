# 科学で説明できない謎20選（2026-12-26 20:00 長尺、#151）
- nzlines.py：台本（185行・ランク rk・見出し ch・答え pay・リーチ reach/miss・ニンジンの天丼 carrot/carrot_drop）。nzmain.py：本編（右上に20→1の進み具合「あと○位」、へぇカウンター、順位の大きな見出し）。build→seg 2並列（約10分）→ opening.py prepend。
- nzshort.py：ショート（人のあくび→犬のあくび、E8-N3、30秒）。jpn/jpshort.py がもと。
- 素材は Adobe Stock 無料の実写 36本（prep.sh で mjpeg に変換）。縦の素材（犬のあくび・メキシコのチョウの森）は横の本編では帯で切り取る（cy で位置合わせ）。
- 気づいたこと：①TTS 185行は約3〜4分。②opening.py prepend を別の ffmpeg とつなげて pkill すると親ごと止まるので、prepend は単独で走らせる（出力は 1100k なので再エンコード不要）。③仕上がりが -16 LUFS 前後になったので、最後に volume=+1.7dB と alimiter（limit=0.87, level=disabled）で -14.6 にした。④vidIQ はクレジット0で使えなかった。
