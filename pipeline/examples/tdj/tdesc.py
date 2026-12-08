import json, tscn as M
P, total = M.plan()
NM = {'hook': '身長約2m40cm？ 1位は地図にない駅', 'title': '順位の決め方', 'rh1': 'ここから怖くなる', 'rh2': 'TOP10', 'rh3': 'TOP5', 'quiz': '1位の予想', 'r1': '1位 きさらぎ駅', 'cmp': 'トップ5をふりかえる', 'outro': 'いちばん怖かったのは？'}
ch = []
for k, fn, pre, off, Tt in P:
    if k in ('r1b', 'end'): continue
    nm = NM.get(k) or f"{M.SP[k]['no']}位 {M.SP[k]['name']}"
    ch.append(f'{int(off // 60)}:{int(off % 60):02d} {nm}')
m = json.load(open('ph/meta.json'))
used = set()
for k, sp in M.SP.items(): used |= set(sp['ph'])
used |= {'tun1.jpg', 'yak2.jpg', 'ymn2.jpg', 'ksr1.jpg', 'ksr2.jpg', 'hss1.jpg', 'yag1.jpg'}
cred = []
for n in sorted(used):
    d = m[n]; a = (d['artist'] or '作者不明').strip()
    if a.lower().startswith(('anonymous', 'unknown')): a = '作者不明'
    t = d['title'].rsplit('.', 1)[0] if d['title'].lower().endswith(('.jpg', '.jpeg', '.png')) else d['title']
    src = 'Flickr' if 'flickr' in d['page'] else 'Commons'
    cred.append(f"・{t[:48]}／{a[:28]}／{d['lic']}／{src}")
cred = '\n'.join(cred)
open('photo_credits.txt', 'w').write(cred)
FIX = """固定コメント：身長「八尺」は約2m40cm。家のドアより40cmも高いんです。20の中で、あなたがいちばん怖かったのは何位？番号で教えてね！"""
desc = f"""ネットや学校、昔の言い伝えで語りつがれてきた日本の都市伝説を20個、20位から1位まで紹介します。身長「八尺」（約2m40cm）の八尺様、田んぼのくねくね、中身のない怪談「牛の首」、そして1位は地図のどこにもない「きさらぎ駅」。それぞれ、うわさの中身と、今わかっていること（いまの場所のようす・広まりかた）を分けて紹介します。

※言い伝え・うわさをもとにした紹介です。実在の場所の立ち入り禁止区域には入らないでください
※順位は「怖さ」と「どれだけ広まったか」をもとにした、このチャンネルの目安です
※写真の多くは雰囲気を伝えるイメージです（画面に「イメージ」と表示）。うわさの場所そのものではありません

【目次】
""" + '\n'.join(ch) + f"""

身長「八尺」は、1尺＝約30.3cm×8で約2m40cm。家のドア（約2m）より約40cmも高いんです。20の中で、あなたがいちばん怖かったのは何位？番号でコメントしてね！

くわしく紹介した回：「田んぼの向こうで揺れる白いもの『くねくね』、見てはいけない理由は？」「時空のおっさん、何者？」もどうぞ。

#都市伝説 #怖い話 #きさらぎ駅 #八尺様 #くねくね #ランキング #雑学

【参考にした資料】
・nippon.com「日本の都市伝説」（2019年）https://www.nippon.com/en/japan-topics/g00789/
・ANA「善寳寺（人面魚）」https://www.ana.co.jp/ja/jp/japan-travel-planner/yamagata/0000029.html
・乗りものニュース（2026年1月）https://trafficnews.jp/post/623497
・鉄道チャンネル（2022年11月）https://tetsudo-ch.com/12519676.html
・天保7年（1836年）の件のかわら版、『遠野物語』（1910年）
・ほかの話は各地・ネットで語られてきた言い伝え・うわさ（年代は目安）。1尺＝約30.3cm、大人の男性の平均身長 約171cm・ドア 約2m は目安

【写真】タイトル／作者／ライセンス／Wikimedia Commons・Flickr（多くはイメージ。CC BY-SA の写真は同じライセンス）
{cred}
■駅名標「きさらぎ」・身長くらべ・すき間の図・書きこみの画面：自作の絵（イメージ。実在の駅や人物ではありません）

【音楽】"Investigations" Kevin MacLeod (incompetech.com) CC BY 4.0 http://creativecommons.org/licenses/by/4.0/
【効果音】プログラムで合成
【ナレーション】VOICEVOX：青山龍星
"""
open('tdj_desc.txt', 'w').write(desc)
sd = """八尺様の身長「八尺」は何m？答えは約2m40cm（1尺＝約30.3cm×8）。家のドアより約40cmも高いんです。でも1位は、地図のどこにもない駅の話。日本の都市伝説20選は本編で。

※言い伝え・うわさをもとにした紹介です。実在の場所の立ち入り禁止区域には入らないでください

#shorts #都市伝説 #八尺様 #怖い話 #きさらぎ駅 #雑学

【写真】"ribbon" by davedehetre（CC BY 2.0）https://www.flickr.com/photos/22433418@N04/4880371507（イメージ）、"Field of Gold" by rumpleteaser（CC BY 2.0）https://www.flickr.com/photos/45958245@N00/6045033001（イメージ）、""" + ', '.join(f"\"{m[n]['title']}\" by {m[n]['artist']}（{m[n]['lic']}）{m[n]['page']}（イメージ）" for n in ('ksr1.jpg', 'knk1.jpg', 'yag1.jpg', 'kdn1.jpg', 'jgy1.jpg', 'gif1.jpg', 'zas1.jpg')) + """、ほか本編の説明欄に全部
■駅名標・身長くらべの図：自作の絵（イメージ）
【音楽】"Investigations" Kevin MacLeod (incompetech.com) CC BY 4.0 http://creativecommons.org/licenses/by/4.0/
【ナレーション】VOICEVOX：青山龍星
"""
open('tdj_short_desc.txt', 'w').write(sd)
print(desc[:1800]); print(len(desc), len(sd))
