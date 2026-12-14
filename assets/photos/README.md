# 先に集めておいた写真（Openverse 経由・自由ライセンス）
- `<slug>/*.jpg`：使ってよいと目で確認した写真（1280px以下）。`credits.json` のクレジットを説明欄に全部入れる。
- `note` が「イメージ」の写真は、画面にも小さく「イメージ」と出す。
- 候補の元画像（cand/）は git に入れない。

## どのネタの写真か
- polybius ＝ 都市伝説：ポリビアス
- bielefeld ＝ 都市伝説：ビーレフェルトは存在しない
- maboroshi-eki ＝ 都市伝説：東京の地下鉄の「幻の駅」
- skyfish ＝ 都市伝説：スカイフィッシュ
- black-eyed-kids ＝ 都市伝説：ブラックアイド・キッズ（2026-11-28 制作時に Wikimedia Commons の API から取得。Openverse は4時間待ちと言われて使えなかった。Commons の API 検索〔commons.wikimedia.org/w/api.php、generator=search＋imageinfo の iiurlwidth=1280〕と thumburl の取得はシェルから通った。429 が出たら数十秒あけて再試行。作業用のスクリプトは pipeline/examples/bek/commons.py・cget.py）
- skyfish の写真は Openverse が混雑で使えなかったため NASA（パブリックドメイン）から取った（2026-11-28）
- tokyo-chika ＝ 都市伝説：東京の地下に眠る秘密の通路（2026-11-29 制作時に Wikimedia Commons の API から取得。制作コードは pipeline/examples/tkc。コードは /home/claude/tkc にコピーして ph/ に写真を置く前提）
- shinkai-kyodai ＝ 深海の超巨大生物ランキング（2026-11-29 20時枠。Wikimedia Commons の API から取得。Commons の検索は通ったが、en.wikipedia.org の API は 429 が続き、`/api/rest_v1/page/html/<記事>` は間をあければ通った。制作コードは pipeline/examples/dsg。ダイオウクラゲは自由ライセンスの写真が見つからず、絵で代用）

- 2026-11-30：Commons（429）と Openverse（6時間待ち）が使えなかったときは、iNaturalist の API（api.inaturalist.org、CC BY / CC0 / CC BY-SA の写真）がシェルから使えた。`pipeline/examples/tvb/inat.py`（生き物の写真。森などの風景は、その土地の木の観察写真で代用）。クレジットは観察ページのURLと撮影者名。
- kumamushi-genkai ＝ クマムシ vs 人間 5つの限界テスト（2026-12-01 04時枠）。クマムシ・コケは iNaturalist（meta.json）、南極・宇宙は NASA（ファイル名が nasa_id）。制作コードは pipeline/examples/tkm（/home/claude/tkm にコピーして ph/ に写真を置く前提。mixlib は /home/claude/gva）
- nihon-kiken-seibutsu ＝ 【長尺】日本の危険生物20選（2026-12-05 20時枠）。iNaturalist（meta.json・credits.txt）。hf/hfly/hnest は same-vs-suzumebachi、hb1/hb2 は higuma-vs-tora、sh2 は Commons（Sharkcrew）。制作コードは pipeline/examples/kgs（/home/claude/kgs にコピーして ph/ に写真を置く前提）。注意：写真の blur を毎フレーム変えると prnd.photo のキャッシュがふくらんで強制終了される（固定値にする）
- juryoku-2bai ＝ 重力が2倍の地球で、最初に限界がくるのは？（2026-12-06 00時枠）。Openverse は6時間待ちで途中から使えず、ほかの回の写真（jintai-fushigi・ari-uchu-ookisa・shimei-tehai・dino-impact-24h）と NASA を使った。制作コードは pipeline/examples/grv（/home/claude/grv にコピーして ph/ に写真を置く前提）
- chikyu-calendar ＝ 地球46億年を1年にすると、人類が現れるのは大みそかの何時？（2026-12-06 04時枠）。Openverse（約4時間待ち）・Commons（429）が使えず、NASA images（credits.json の source）と過去回の写真（juryoku-2bai・ari-uchu-ookisa・saikyo-ranking・shinkai-kyodai）を使った。制作コードは pipeline/examples/kal（/home/claude/kal にコピーして ph/ に写真を置く前提。mixlib は /home/claude/gva、endscreen は ddraw.py）
- mikaiketsu-nazo-20 ＝ 【長尺】未解決の謎20選（2026-12-07 20時枠）。Wikimedia Commons の API（generator=search）から取得（429 なし）。宇宙は NASA（meta.json の nasa）。voy1/voy2 は voynich-shuko と同じ。制作コードは pipeline/examples/mys（/home/claude/mys にコピーして ph/ に写真を置く前提。mixlib は /home/claude/gva、endscreen は ddraw.py）
- toshidensetsu-20 ＝ 【長尺】日本の都市伝説20選（2026-12-08 20時枠）。Wikimedia Commons の API（generator=search）から取得（429 なし）。meta.json に作者・ライセンス・ページ・イメージかどうか。knk1/knk2/hss1/hss2 は kunekune、jik1 は black-eyed-kids、jik2 は jikuu-ossan と同じ。制作コードは pipeline/examples/tdj（/home/claude/tdj にコピーして ph/ に写真を置く前提。mixlib は /home/claude/gva、endscreen は ddraw.py）。注意：Commons の「Japanese room」系の検索には春画が混じることがあるので、必ず目で見て除く。mixlib の1回の loudnorm だと -16 LUFS 前後になるので、仕上げに音声だけ volume=+1.6dB・alimiter(level=false) で -14 前後に合わせた
- uvb-76 ＝ 心霊（マニアック）：UVB-76「ザ・ブザー」（2026-12-09 00時枠）。Openverse は検索6時間待ち・Commons 由来の thumb も 424 で使えず、Wikimedia Commons の API（generator=search＋thumburl）から取得（大きい画像の直接取得は 429）。meta.json に作者・ライセンス・ページ・イメージかどうか。spec1/spec2 は本物の受信記録（スペクトログラム）、sat はポヴァロヴォの衛星写真（米国防総省・PD）、journal は 2011年に見つかったとされる記録ノート（PD。人名が書いてあるので強くぼかして使う）。制作コードは pipeline/examples/uvb（/home/claude/uvb にコピーして ph/ に写真を置く前提。世界地図は Natural Earth の geojson を raw.githubusercontent.com/nvkelso/natural-earth-vector から /home/claude/dl/world.geojson に取得）
- zetsumetsu-kyodai ＝ 【長尺】絶滅した巨大生物20選（2026-12-11 20時枠）。Commons の API は UA に連絡先（URL・メール）を入れると通る。画像は upload.wikimedia.org の**標準の幅（1280px）**の thumb なら取れる（1600px など標準外の幅は 429 になりやすい）。Openverse の検索は数分待ちになるので、Openverse で探して upload.wikimedia.org の 1280px thumb を取る ov.py も併用。caps.json が画面のクレジット、credits.txt が説明欄用。w_*・jaw_t・teeth は megalodon-vs-whale、trex は dino-impact-24h と同じ。制作コードは pipeline/examples/ext（/home/claude/ext にコピーして ph/ に写真を置く前提）。馬の実況は reactions.json（常駐・5回）
- saikyo-tournament ＝ 【長尺】最強生物決定戦 陸の猛獣16頭トーナメント（2026-12-12 20時枠）。iNaturalist（meta.json・caps.json）。inat.py は TID（taxon_id）を環境変数で指定できる（名前検索だと別の生き物が出ることがある：Bison bison→サイガ、Gorilla gorilla→カニ、Canis lupus→イヌ。taxa API で id を確かめる）。tig1/tig3・hok1/hok2 は higuma-vs-tora、gor4/gor10 は akuryoku-vs-gorilla と同じ。制作コードは pipeline/examples/lbt（/home/claude/lbt にコピーして ph/ に写真を置く前提）。数字の出典は desc_main.txt
- baneashi-jack ＝ 心霊（マニアック）：スプリング・ヒール・ジャック（2026-12-13 00時枠）。Wikimedia Commons の API（pipeline/examples/sjk/csearch.py、UA に連絡先）。meta.json に作者・ライセンス・ページ・イメージかどうか。jack_crop2.jpg は1904年の表紙絵（PD）を切り抜いたもの（サムネ用、rembg でよく切れた）。制作コードは pipeline/examples/sjk（/home/claude/sjk にコピーして ph/ に写真を置く前提）。はじめての「2人の掛け合い」：pcont.py の台本を (話者, 文) で書き、Z の行は間をあけて uma_react（常駐）で馬＋ずんだもんの声を重ねる。注意：prnd.glow を全画面でぼかすと影がたくさんの場面で極端に遅い（局所だけぼかす版に直した）。kb は u を 0〜1 に収める（負だと落ちる）
- doubutsu-zatsugaku-30 ＝ 【長尺】聞くだけで賢くなる動物の雑学30選（2026-12-14 20時枠）。iNaturalist（meta.json・caps.json）。キリン・ゾウ・カバ・ホッキョクグマ・ヒグマは saikyo-tournament、ヒグマ b1〜b3 は higuma-vs-tora、ハチドリは saikyo-ranking、シロナガスクジラ w_* は megalodon-vs-whale の写真を使った。制作コードは pipeline/examples/dzt（/home/claude/dz にコピー、eng.py・hz.py は s1/jack から）。注意：inat.py を並行で動かすと cand/inat.json を上書きし合うので1つずつ動かす
