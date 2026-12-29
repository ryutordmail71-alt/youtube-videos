# 宇宙から帰ると歩けない？半年で骨は何%へる？（#171、2026-12-30 00:00枠。本編3分20秒（オープニング込み）・ショート32.5秒 E8-N3）
- aku（犬のあくび）の土台を流用：cat base.py mid.py fx2.py body.py tailpart.py > sp.py → `python3 sp.py build` → `seg 0 99`／`seg 99 198` を2並列 → concat＋/tmp/claude-0/sp_mix.m4a → opening.py（make→prepend）→ alimiter 0.78（-14.0 LUFS・ピーク -1.7）。
- fx2.py：骨の中（スポンジ状）の図 bone（after=True で半年後・12%の線を消して細く。イメージ）、比べる棒 cmp（rv=True まで宇宙の行は「？」）、17人 ppl、まっすぐ歩くテスト walk。
- ショート：spS.py（short_base・title つき）→ volume +1.4dB・alimiter 0.85（-14.0 LUFS）。
- 資料：NASA Risk of Spaceflight-Induced Bone Changes（平均1か月1〜1.5%・身長最大3%）、Bone and Mineral Evaluation and Analysis（腰・背骨で1か月最大1〜2% vs 高齢 1年0.5〜1%）、ISS Benefits for Humanity（半年でおよそ6〜10%）、Life After Microgravity 2025（目を閉じてまっすぐ歩くのはほぼ無理・最初の2日ふらふら）、Gabel ほか Sci Rep 2022（17人中9人が1年後も脛骨 Tt.BMD 戻りきらず）。
- Adobe Stock 映像：iss 682489076・earth 266228990・night 334947506・rocket 489569848・float 393821626・suit 546845304・skel 980940772・xray 812482901・icy 1181258372・tread 507719731・press 594813575・rehab 430538027（dexa 498059387・anat 508067090 は未使用）。/home/claude/sp/p/<名前>.mkv（30fps に変換）。
