import json,sys
sys.path.insert(0,'/home/claude/nzo')
from nzlines import S
j=json.load(open('/home/claude/nzo/w/times.json'))
OP=3.0
CH=[(0,'あくびの理由、知ってる？')]
for L,t in zip(S,j['t0']):
    if L.get('ch'):
        name=(f"{L['rk']}位 {L['ch']}" if 'rk' in L else L['ch'])
        CH.append((t-0.35+OP,name))
toc='\n'.join(f'{int(t//60)}:{int(t%60):02d} {c}' for t,c in CH)
TITLE='【科学で説明できない謎20選】あくび・指紋・眠り…1位はまだ世界の誰も答えを知らない'
SRC='''【数字の出典】
・しゃっくり：UCL（2019年11月の研究発表、Clinical Neurophysiology。新生児13人）
・指紋：Warman・Ennos（2009年、Journal of Experimental Biology）／Live Science
・あくびが犬にうつる：Joly-Mascheroni ほか（2008年、Biology Letters。29頭中21頭）／National Geographic
・ネコのゴロゴロ：Herbst ほか（2023年、Current Biology。20〜30Hz）／ウィーン大学の発表
・犬のトイレの向き：Hart ほか（2013年、Frontiers in Zoology。70頭・フン1893回）
・左利き：Papadatou-Pastou ほか（2020年、Psychological Bulletin。10.6%）／セント・アンドルーズ大学の発表
・シマウマのしま：Caro ほか（2019年、PLOS ONE）／カリフォルニア大学デービス校・ScienceDaily
・キリンの首：アメリカ自然史博物館（2022年、Discokeryx の研究紹介）
・オオカバマダラ：米国農務省 森林局（最長約3000マイル＝約4800km）
・お湯と水：Chemistry World（2016年の研究への反論）／Quanta Magazine
・氷が滑る理由：Quanta Magazine（2025年12月）
・球電：Physics World（2014年1月。2012年に中国・青海省で観測）
・雷のはじまり：Quanta Magazine（2026年5月。雷雨の数は NASA）
・血液型：Ségurel ほか（2012年、PNAS）／Science News
・ネズミの笑い：National Geographic（2016年、Science の研究）
・全身麻酔：Scientific American
・夢：JSTOR Daily
・睡眠：UCLA Health（人生の約3分の1）／Nath ほか（2017年、Current Biology。サカサクラゲ）
・寿命：Nature（2016年。Dong ほか「上限は約115歳」、確認された最高齢122歳）
・意識：Live Science・Scientific American'''
CR='''▼ クレジット
映像：Adobe Stock（球電の場面はふつうの雷の映像、クラゲの場面は別の種類のクラゲの映像で、どちらもイメージです）
音声：VOICEVOX:ずんだもん（ちゃるめら）、VOICEVOX:青山龍星（博士）
BGM：Investigations by Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
サムネイルの文字：Dela Gothic One（SIL Open Font License）'''
PIN='20個の謎のうち、答えが決まったものはまだ1つもありません。あくびの理由すら、はっきりしていないんです。あなたがいちばん答えを知りたい謎は何位？番号でコメントしてね！'
TAGS='#科学 #謎 #雑学 #未解明 #あくび #ちゃるめら'
main=f'''あくびはなぜ出る？指紋は何のため？人はなぜ眠る？――毎日のことなのに、科学でもまだ答えが出ていない謎を、ちゃるめらと博士が20位から1位まで紹介します。1位は、世界の誰もまだ答えを知りません。

📌 いちばんの「へぇ」：人のあくびを見た犬29頭のうち、21頭があくびをした。でも、なぜうつるのかはまだ決着していない。

💬 あなたがいちばん答えを知りたい謎は何位？

▼ 目次
{toc}

※実データをもとにした紹介です。順位は「身近さ」と「謎の大きさ」をもとにした、このチャンネルの目安です。
※「わかっていない」は、動画を作った時点で研究者のあいだで答えが決まっていない、という意味です。新しい研究で変わることがあります。
※全身麻酔の安全な使い方は、長い研究と経験で決まっています。ここで紹介したのは、しくみの奥の「まだわかっていない部分」です。

{TAGS}

{SRC}

{CR}
'''
short=f'''人のあくびを見せたら、犬はどうなる？ 2008年の実験では、29頭のうち21頭があくびをしました。口を開けるだけのまねでは、0頭。でも、なぜうつるのかはまだ決着していません。科学で説明できない謎20選は、本編で。

💬 きみの犬は、あくびうつる？

#あくび #犬 #雑学 #shorts

【出典】Joly-Mascheroni ほか（2008年、Biology Letters）／National Geographic
※実データをもとにした紹介です

▼ クレジット
映像：Adobe Stock
音声：VOICEVOX:ずんだもん（ちゃるめら）、VOICEVOX:青山龍星（博士）
BGM：Investigations by Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
'''
open('/home/claude/nzo/desc_main.txt','w').write(main); open('/home/claude/nzo/desc_short.txt','w').write(short)
open('/home/claude/nzo/meta.json','w').write(json.dumps(dict(title=TITLE,short_title='人のあくびを見せた犬29頭、うつったのは何頭？ #shorts',pin=PIN,
 titles=[TITLE,'あくびの理由、まだ不明！？科学で説明できない謎20選｜指紋・眠り・雷…1位は誰も知らない','科学でも解けない謎20選、1位は「意識」？毎日起きているのに答えが出ない不思議ランキング'],
 tags=['科学で説明できない','謎','未解明','雑学','あくび','指紋','睡眠','意識','ランキング','ちゃるめら']),ensure_ascii=False,indent=1))
print(toc); print(len(main))
