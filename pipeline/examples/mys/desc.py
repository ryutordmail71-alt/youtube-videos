import json, mscn as M
P, total = M.plan()
NM = {'hook': '宇宙の95%は正体不明？', 'title': '順位の決め方', 'rh1': 'ここから先は大きな謎', 'rh2': 'TOP10', 'rh3': 'TOP5', 'quiz': '1位の予想', 'r1': '1位 暗黒エネルギー', 'cmp': 'トップ5をふりかえる', 'outro': 'いちばん答えを知りたい謎は？'}
ch = []
for k, fn, pre, off, Tt in P:
    if k in ('r1b', 'end'): continue
    nm = NM.get(k) or f"{M.SP[k]['no']}位 {M.SP[k]['name']}"
    ch.append(f'{int(off // 60)}:{int(off % 60):02d} {nm}')
cred = open('photo_credits.txt').read()
desc = f"""宇宙のうち、正体がわかっているのは、たった5%。遺跡・暗号・宇宙からの信号まで、今も解けていない謎を20個、20位から1位まで紹介します。それぞれ「わかっていること」と「まだわかっていないこと」を分けて説明します。

※実データをもとにした紹介です（順位は「謎の大きさ＝解けたら世界の見え方がどれだけ変わるか」をもとにした、このチャンネルの目安。数字は資料による目安・推定をふくみます）
※オウムアムア・高速電波バースト・暗黒エネルギーの画像は想像図です（画面に表示）

【目次】
""" + '\n'.join(ch) + f"""

星も地球もあなたの体も、わたしたちが知っている物質は、ぜんぶ合わせても宇宙のたった5%。残りの約95%（暗黒エネルギー約68%・暗黒物質約27%）は、正体がわかっていません。2024年には山形大学のチームがAIでナスカの地上絵を半年で303個も見つけたように、新しい道具で一気に謎が進むこともあります。20の中で、あなたがいちばん答えを知りたい謎は何位？番号でコメントしてね！

ヴォイニッチ手稿をくわしく紹介した回：「600年前の本、3万8000語なのに1語も読めない。ヴォイニッチ手稿には何が書いてある？」もどうぞ。

#未解決 #謎 #宇宙 #暗黒物質 #ナスカの地上絵 #雑学 #ランキング

【数字の出典】
・ローマの十二面体：Wikipedia（Roman dodecahedron）、Smithsonian Magazine（2024年1月 Norton Disney の発見）
・インダス文字：Omniglot、World History Encyclopedia
・ファイストスの円盤：Wikipedia（Phaistos Disc）
・ロンゴロンゴ：Wikipedia（Rongorongo）
・アンティキティラ島の機械：UCL（2021年3月の研究発表）
・遮光器土偶：Google Arts & Culture（東京国立博物館）、国立歴史民俗博物館（土偶の数は1万5000〜2万点の推定）
・益田岩船：橿原市の案内ほか（大きさは目安）
・コスタリカの石の球：UNESCO 世界遺産「ディキス地方の石球のある先コロンブス期首長制集落群」（2014年）、ギネス世界記録
・ヴォイニッチ手稿：Wikipedia（Voynich manuscript、放射性炭素年代 1404〜1438年）
・ヨーロッパウナギ：英国環境・食料・農村地域省（2022年 Scientific Reports の研究）、Tsukamoto ほか 2011（ニホンウナギの天然卵 2009年）
・オウムアムア・3I/ATLAS：NASA
・高速電波バースト：Wikipedia（Fast radio burst）、NASA
・ギョベクリ・テペ：TheCollector、ブリタニカ（年代は目安）
・ストーンヘンジ：Nature（2024年8月 祭壇石の産地）、English Heritage／東京〜広島の直線距離は約680km（目安）
・ナスカの地上絵：PNAS（2024年 Sakai ほか、山形大学）、ブリタニカ
・ワオ！シグナル：National Geographic、Méndez ほか（2024年 arXiv）
・生命のはじまり：NASA Astrobiology（約34億8000万年前の岩）
・反物質：CERN
・暗黒物質・暗黒エネルギー：NASA（Planck の観測による宇宙の中身 68.3%／26.8%／4.9%）、1998年の発見（2011年ノーベル物理学賞）

【写真】（Wikimedia Commons・NASA。CC BY-SA の写真は同じライセンスです）
{cred}

【音楽】"Investigations" Kevin MacLeod (incompetech.com) CC BY 4.0 http://creativecommons.org/licenses/by/4.0/
【効果音】プログラムで合成
【ナレーション】VOICEVOX：青山龍星
"""
open('mys_desc.txt', 'w').write(desc)
sd = """宇宙のうち、正体がわかっているのは何％？答えは、たった5%。星も地球もあなたの体も、ぜんぶ合わせて5%で、残りの約95%は暗黒物質と暗黒エネルギー。正体はだれにもわかっていません。今も解けない謎20選は本編で。

※実データをもとにした紹介です（数字は NASA：Planck の観測による）

#shorts #宇宙 #暗黒物質 #未解決 #謎 #雑学

【出典】NASA（暗黒エネルギー68.3%・暗黒物質26.8%・ふつうの物質4.9%）、National Geographic（Wow!シグナル 72秒）
【写真】NASA（GSFC_20171208_Archive_e001651、GSFC_20171208_Archive_e002174、as17-148-22727）、Wow! signal.png／David Novák／Public domain（Wikimedia Commons）、Approximate location of the Wow Signal／Haktarfone／CC BY-SA 3.0（Wikimedia Commons）、ほか本編の説明欄に全部
【音楽】"Investigations" Kevin MacLeod (incompetech.com) CC BY 4.0 http://creativecommons.org/licenses/by/4.0/
【ナレーション】VOICEVOX：青山龍星
"""
open('mys_short_desc.txt', 'w').write(sd)
print(desc[:1500]); print(len(desc))
