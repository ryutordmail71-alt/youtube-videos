# 実写の動物ショート（お手本 2026-12-21、ユーザー評価「そうだよ！こういうのだよ！」）
- dogshort.py：犬は顔の「半分」で気持ちがわかる（28.8秒・1080×1920）。
- 映像：Adobe Stock の無料素材（実写。isGenTech=true の AI 生成は除外）。動画ファイルはリポジトリに入れていない。
  Adobe コネクタで `asset_search`（entityScope StockAsset、filters.contentType Video、pricing free）→ `asset_license_and_download_stock` で取り直す。
  使った3本：ピンクの背景でカメラを見上げるラブラドールの子犬（puppy）／公園でおもちゃをくわえて走る犬（dog）／ソファで飼い主になでられるゴールデン（sofa）。
  取ったら `V=` のフォルダに puppy.mov・dog.mov・sofa.mov で置く。
- 型：上＝実写（幅いっぱい・高さ1340）、下＝2頭の掛け合いと字幕。0秒の結論 → 実験を図で → ハズレのリーチ →「と思うじゃん？」→ 当たり2回 → ボケ → ループ。左上に研究と映像の出典。
- 事実：Müller ほか 2015 Current Biology（犬11頭、顔の半分の写真で7〜8割正解）、Kujala ほか 2020 Sci Rep（脳波、0.13〜0.17秒）。
- 仕上げの音：`loudnorm=I=-14:TP=-2.5` → `alimiter`（-14.4 LUFS、ピーク -2.4）。
