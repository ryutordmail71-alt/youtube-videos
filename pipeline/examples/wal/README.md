# 人類が初めて舟で運んだ動物はワラビー？（2026-12-26 00:00、#154）
- walmain.py：本編（本体3分44秒＋終了画面12秒＋オープニング3秒）。jpn/jpmain.py をもとに、head.py＋body.py（台本 S）＋mid.py＋maps.py（地図＝フォルダタ島と「約100km」の矢印、fx='grid' を年表に流用）＋tail.py を cat でつないで作る。`build` → `seg 0 118 a.mp4` と `seg 118 999 b.mp4` を2並列（各3分ほど）→ つなぐ → opening.py prepend → 音量は最後に volume=+2.3dB・alimiter=0.84（-14.1 LUFS）。jpn の finish の -2.4dB のままだと -16.4 LUFS になった。
- wals.py：ショート（dk/dkshort.py がもと、38秒、E8-N2「感情が先」：眠そうなワラビーの顔 →「何のため？」→ 6秒で「生きた冷蔵庫」→ 100km・10km → 最古の記録 →「旅の仲間」説 → 無人島の問い）。
- 素材（Adobe Stock 無料・実写）：wal1 731835124（寝そべるワラビー）・wal2 2073193811（岩場のワラビー）・quokka 776502420・kang1 244169231・kang2 643213580・kang3 503987202・sea1 386831980・sea2 489855897・storm 611768790・papua 911350758・raja 1777147903・dig 587640489・fire 302451343・fridge 219157584・boar 404549665・possum 317231108（boat 142368501 は現代のヨットが映るので使わなかった）。/home/claude/wal/v/<名前>.mov → p/<名前>.mkv（mjpeg）。写真は iNaturalist API（CC0・CC BY）で ph/L_<名前>.jpg。
- 地図：Natural Earth 50m（GitHub の nvkelso/natural-earth-vector から取れた）。
- 確かめたこと：Science 2026-12-03（Kaharudin ほか）、Science News・Live Science・Smithsonian・ANU（フォルダタ島・エリヴァヴァン岩陰・1m四方・骨900片以上・2種・約100km・泳いだ記録約10km・これまでの記録はクスクス約2万年前／沖縄のイノシシ2〜2.4万年前・17〜19世紀に島から消えた・食料説と仲間説）。東京大学（日本列島に人が来たのは約3万8000年前、2019年の丸木舟で台湾→与那国島200km超・45時間）。ワラビーの体重は出典が古いので使わなかった。
- 似たショートが12月に5本以上（173〜1,436回）あったので、ショートは「理由（生きた冷蔵庫）」を主役にした。
