import json
S=json.load(open('/tmp/bal_main.json')); ch=[]
for L in S:
    if L.get('ch'):
        t=0 if not ch else int(L['s0']+2.5); ch.append(f"{t//60}:{t%60:02d} {L['ch']}")
cr='''▼ クレジット
3DCG：自作（計算をもとにしたイメージ）
音声：VOICEVOX:ずんだもん（ちゃるめら）、VOICEVOX:青山龍星（博士）
BGM：Investigations by Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
文字：M PLUS Rounded 1c（SIL Open Font License）'''
warn='''※計算をもとにした3DCGのイメージです。かご・ひもの重さは入れていません。
※風船で人や動物を飛ばすのは、とても危険です。まねしないでください。'''
src='''▼ 出典・計算
・28cm（11インチ）のゴム風船1個で持てる重さ 約10g、浮いている時間 18〜24時間、ヘリウム 約0.014m³：Qualatex Helium Chart
・ちゃるめら 500kg ÷ 10g ＝ 50,000個（500kgは仮定）'''
main=f'''お祭りの風船、何個つけたら馬は空を飛べる？ 10個→1,000個→…と増やして、本当にその数の風船を3Dで出してみました。やっと飛べたちゃるめら。でも、空の上でニンジンを1本食べたら…？

📌 いちばんの「へぇ」：風船1個で持てるのは、たった10g（1円玉10枚ぶん）。だから、体重1kgにつき100個いる。

💬 あなたなら、何を、何個の風船で飛ばす？

▼ 目次
'''+'\n'.join(ch)+f'''

{warn}
※「1個10秒でふくらませる」「ニンジン1本200g」「ボンベ1本7m³」は仮定です。

{src}
・5万個×10秒＝約5.8日／18時間で6,480個／8人なら約17時間半／ヘリウム 約700m³＝7m³のボンベ約100本
・かたまりの大きさ 直径約12m（風船のすき間も入れた目安）
・家を飛ばした実験（2011年・直径2.4mの風船300個・約3,000m）：Guinness World Records https://www.guinnessworldrecords.com/world-records/largest-object-lifted-by-helium-balloons ／ National Geographic、NPR、Phys.org

{cr}
サムネイルの文字：Dela Gothic One（SIL Open Font License）

#風船 #雑学 #実験 #馬 #ちゃるめら'''
short=f'''風船1個で持てるのは、1円玉10枚ぶん（約10g）。じゃあ、500kgのちゃるめらを飛ばすには何個いる？ 答えは5万個。4階建てのビルくらいのかたまりになります。でも、ぴったりの数だと、ニンジン1本で…？

💬 あなたなら、何を、何個で飛ばす？（1kg＝100個）

{warn}

{src}

{cr}

#風船 #雑学 #実験 #馬 #ちゃるめら #shorts'''
open('fusen_description.txt','w').write('【本編タイトル】\n風船を何個つけたら、馬は空を飛べる？飛ぶまで増やしてみた【3Dで検証】\n\n【本編の説明欄】\n'+main+'\n\n【本編の固定コメント】\n1kgにつき風船100個。あなたなら、何を、何個で飛ばす？🎈\n\n==============================\n\n【ショートのタイトル】\nちゃるめらを飛ばすには、風船が何個いる？ #shorts\n\n【ショートの説明欄】\n'+short+'\n')
print('\n'.join(ch))
