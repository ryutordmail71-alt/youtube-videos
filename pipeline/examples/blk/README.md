# 猫と目が合ったら、じっと見る？（#166、2026-12-29 00:00枠。本編3分42秒（オープニング込み）・ショート35秒 E8-N1）
- 研究：Humphrey ほか Sci Rep 2020（実験1：21匹・14の家・飼い主が約1m前で／実験2：8つの家の18匹・初めて会う人・手に近づく）、保護猫：Humphrey ほか Animals 2020。
- 本編：cat head.py fx.py mid.py body.py tail.py > blk.py → build → seg 2並列（約4分）→ 結合 → opening.py → alimiter 0.82（-14.1 LUFS・ピーク -1.4）。fx.py に3段の図（steps）を追加。
- ショート：blkS.py（short_base・title つき）。※ short_base の clip() に .mov を渡すと位置ずれ（シーク不正確）があったので、mjpeg の p/*.mkv を渡した。BGM の Investigations_loop.wav は setup 後に無かったので CLAUDE.md の手順で作った。
- Adobe Stock 映像：blink2 1873856774・blink 678103127・stare 521315142・stern 2071323970・purr 849266217・hand 1562763789・eye 644408098・calico 2018331037・pet 805981006・cage 802873474（白い子猫）・hug 332552909（未使用）。
- 同じ題材の日本語の動画（ytmarket 12/28）：「猫に『ゆっくり瞬きされる人』には共通点」1.9万回（登録10.1万）など少ない。近い題材「猫があなたをお母さんだと思っている7つのサイン」17.2万回・登録282人（×609）。analytics/market/2026-12-28_blink_ytmarket.md
