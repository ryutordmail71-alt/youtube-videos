import json,lib_clip as LC
j=json.load(open('/tmp/claude-0/jp_times.json')); import sys; sys.argv=['x','n']; import jpmain as M
CH=[(0,'世界で日本にしかいない動物')]
for L,t in zip(M.S,j['t0']):
    if L.get('ch'): CH.append((t+2.5,L['ch']))
toc='\n'.join(f'{int(t//60)}:{int(t%60):02d} {c}' for t,c in CH)
W=[]
def w(k,s):
    if LC.have(k): W.append('・'+s)
w('serowv','ニホンカモシカ：Nesnad／Wikimedia Commons「Japanese serow Capricornis crispus 20160710.webm」（CC BY-SA 4.0）')
w('tanukiv','タヌキ（東武動物公園）：Nesnad／Wikimedia Commons「Nyctereutes procyonoides viverrinus - Tobu Zoo - 2012.ogv」（CC BY-SA 3.0）')
w('musasabi','ムササビ（高尾山）：ContributorQ／Wikimedia Commons「Japan- Hachioji Takaosan, Musasabi 2014.webm」（CC BY-SA 4.0）')
w('kuinav','ヤンバルクイナ：Atsuko Yamaguchi／Wikimedia Commons「Yambaru Kuina (Gallirallus okinawae) in Okinawa.ogv」（CC BY 3.0）')
w('catv','イリオモテヤマネコ：skyline350GTS／Wikimedia Commons「Japan, Iriomote-jima - Iriomote cat 2014.webm」（CC BY 3.0）')
w('newtv','アカハライモリ：Nesnad／Wikimedia Commons「Cynops pyrrhogaster - Saitama - in captiviy - 2026 9 6.webm」（CC BY-SA 4.0）')
CR='''▼ クレジット
映像：Adobe Stock
'''+'\n'.join(W)+'''
（切り取り・明るさなどを調整）
写真：iNaturalist（CC BY 4.0）Hawk T.／Katharine Khamhaengwong／Marco Mussita／Christoph Moning／Kristof Zyskowski／Raymond Fedrick／Ken-ichi Ueda／Nick Tobler／Takaaki Hattori、ほか CC0 の写真（切り取り・動きを追加）
（観察番号：390488307, 310149548, 103352213, 38061414, 386444438, 372983358, 295734850, 344166972, 343619046, 67298940）
地図：Natural Earth（パブリックドメイン）
音声：VOICEVOX:ずんだもん（ちゃるめら）、VOICEVOX:青山龍星（博士）
BGM：Investigations by Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
'''
cat='・環境省 西表野生生物保護センター（イリオモテヤマネコ 約100頭）\n' if LC.have('catv') else ''
main=f'''雪をかぶったサル、裏山のタヌキ、夜の森のムササビ――見慣れたあの動物、世界で日本にしかいないかも？ 外国人が驚く日本の動物を、ちゃるめらと博士が次々に紹介します。最後に出てくる「陸の哺乳類99種のうち39種」と「同じ島国のイギリスは0種」という数字は、だれかに言いたくなるはず。

📌 いちばんの「へぇ」：日本の陸の哺乳類は99種のうち39種（約4割）が日本だけ。同じ島国のイギリス本土は、0種。

💬 きみが見たことあるのは、どれ？

▼ 目次
{toc}

※種の数は、環境省の資料にある集計時点の数字です。分類の見直しで変わることがあります。
※タヌキは、日本のものを大陸と同じ種とする見方と、日本だけの別の種とする見方があります。
※ムササビの160mは最長の記録で、ふだんの距離ではありません。
※野生動物にえさをあげたり、近づいたりしないでください。

▼ 出典・資料
・環境省「日本の哺乳類相の特徴」（陸生哺乳類99種・固有39種／イギリス本土48種・固有なし／氷期の影響） https://www.env.go.jp/earth/coop/coop/document/ttmnc_j/07-ttmncj-2.pdf
・環境省「日本の動物相」（両生類の約8割が固有） https://www.env.go.jp/content/900494420.pdf
・政府広報オンライン、青森県教育委員会（ニホンザル・生息の北限）
・環境イノベーション情報機構（ニホンジカは固有種ではない）
・Kim ほか 2015、Hong ほか 2018、米国哺乳類学会 Mammal Diversity Database（タヌキ）
・愛知県・京都府（ムササビ）、英語版 Wikipedia「Japanese giant flying squirrel」（160m）
・熊本県（ニホンカモシカ）
・環境省・兵庫県（オオサンショウウオ）、文部科学省 学校保健統計（身長の目安）
・環境省（アマミノクロウサギ、ヤンバルクイナ）、琉球新報（ヤマドゥイ）
{cat}
{CR}サムネイルの文字：Dela Gothic One（SIL Open Font License）

#日本の動物 #ニホンザル #タヌキ #雑学 #ちゃるめら'''
short=f'''サル、ムササビ、ヤンバルクイナ。この3匹のうち、世界で日本にしかいないのは……なんと全部！ しかも日本は、陸の哺乳類の約4割が日本だけ。同じ島国のイギリス本土は0種です。

💬 きみが見たことあるのは、どれ？

※種の数は、環境省の資料にある集計時点の数字です。
※ムササビの160mは最長の記録で、ふだんの距離ではありません。

▼ 出典
・環境省（陸生哺乳類99種・固有39種、イギリス本土は固有なし、ヤンバルクイナ）
・政府広報オンライン（ニホンザル）／愛知県（ムササビ）／英語版 Wikipedia（160m）

{CR}文字：M PLUS Rounded 1c（SIL Open Font License）

#日本の動物 #ニホンザル #ムササビ #ちゃるめら #shorts'''
open('desc_main.txt','w').write(main); open('desc_short.txt','w').write(short); print(len(main),len(short)); print(toc)
