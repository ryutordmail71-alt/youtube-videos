import sys, wave
sys.path.insert(0, '/home/claude/hyo')
import eng
from hk import *
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'hym'
JP = ('jp', 137.5, 38.0, 22); NORTH = ('jp', 141.6, 43.6, 9); TSUG = ('jp', 140.8, 41.5, 4.2)
SEAJ = ('jp', 135.0, 37.5, 15); SETO = ('seto', 133.1, 34.1, 4.6); KANTO = ('kanto', 139.85, 35.42, 1.45)
LJP = [(142.8, 43.6, '北海道'), (140.4, 39.3, '本州'), (131.3, 33.0, '九州'), (134.6, 39.8, '日本海'), (131.6, 42.4, '大陸')]
LSETO = [(133.0, 34.3, '瀬戸内海'), (133.4, 33.55, '四国'), (133.6, 34.95, '本州'), (131.0, 33.3, '九州')]
LKANTO = [(139.86, 35.53, '東京湾'), (139.45, 35.15, '相模湾'), (139.62, 35.78, '東京'), (140.25, 35.25, '房総半島')]
RIVER = [(139.98, 35.75), (139.93, 35.6), (139.85, 35.47), (139.77, 35.32), (139.72, 35.18), (139.62, 35.02)]
NAU = dict(img='naumann.jpg')
lines = [
    # --- フック
    dict(emo='smug', spk=K, say='瀬戸内海の海の底から、ゾウの骨が出てくる。', sub='瀬戸内海の海の底から\nゾウの骨が出てくる', **NAU, cap='海の底から\nゾウの骨', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、海にゾウ！？およいでたの！？', sub='え、海にゾウ！？\n泳いでたの！？', map=SETO, k=0, labels=LSETO),
    dict(spk=K, say='正体は、ナウマンゾウ。昔、にほんにいたゾウ。', sub='正体はナウマンゾウ\n昔、日本にいたゾウ', **NAU, focus=(0.3, 0.5), cap='ナウマンゾウ', capdy=250),
    dict(spk=K, say='ある島のまわりの海底だけで、牙や骨が75点。', sub='ある島のまわりだけで\n牙や骨が75点', map=SETO, k=0, labels=LSETO, cap='牙や骨\n75点', react='surprise'),
    dict(emo='think', spk=Z, say='なんで、海の底に…？', sub='なんで\n海の底に…？', **NAU, focus=(0.7, 0.5)),
    dict(spk=K, say='じゃあ問題。そのころ、海は今より何メートル低かった？', sub='じゃあ問題　そのころ海は\n今より何m低かった？', map=JP, k=0, labels=LJP, q=True, cap='海は何m\n低かった？'),
    dict(spk=K, say='10メートル？50メートル？120メートル？', sub='10m？ 50m？\n120m？', map=JP, k=0, labels=LJP, q=True, cap='10m？50m？\n120m？'),
    dict(emo='smug', spk=K, say='3秒で決めて。', sub='3秒で決めて', map=JP, k=0, labels=LJP, q=True, fx='count', gap=3.1),
    dict(emo='think', spk=Z, say='うーん…50メートル！', sub='うーん…\n50m！', map=JP, k=0, labels=LJP, q=True),
    dict(emo='smug', spk=K, say='答えは、地図で見せる。', sub='答えは、地図で見せる', map=JP, k=0, labels=LJP, q=True),
    # --- 2万年前へ
    dict(spk=K, say='いまから約2万年前。いちばん寒かったころ。', sub='今から約2万年前\nいちばん寒かったころ', img='snow.jpg', fx='snow', ch='約2万年前、いちばん寒いころ', cap='約2万年前'),
    dict(spk=K, say='あなたは、この時代のにほんに立っている。', sub='あなたは今\nこの時代の日本にいる', img='snow.jpg', fx='snow', focus=(0.3, 0.5)),
    dict(emo='scared', spk=Z, say='さむそう…', sub='寒そう…', img='snow.jpg', fx='snow', focus=(0.7, 0.5)),
    dict(spk=K, say='海の水が氷になって、陸にたまった。', sub='海の水が氷になって\n陸にたまった', img='snow.jpg', fx='snow', focus=(0.5, 0.2)),
    dict(spk=K, say='だから、海が減った。見てて。', sub='だから海が減った\n見てて', map=JP, k=0, labels=LJP),
    dict(spk=K, say='海面が、どんどん下がっていく。', sub='海面が\nどんどん下がっていく', map=JP, k=(0, 1), labels=LJP, gap=0.6),
    dict(spk=K, say='答えは、約120メートル。', sub='答えは\n約120m', map=JP, k=1, labels=LJP, cap='約120m', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='120！？50って言ったのに！倍以上！', sub='120！？ 50って\n言ったのに！倍以上！', map=JP, k=1, labels=LJP),
    dict(spk=K, say='40階だてのビルくらいの高さ。', sub='40階建ての\nビルくらいの高さ', map=JP, k=1, labels=LJP, fx='bars', bars=[('予想', 50, '50m', (120, 130, 150)), ('2万年前', 120, '約120m', (255, 150, 90))]),
    dict(emo='surprise', spk=Z, say='ビル1本ぶん、海が消えた！？', sub='ビル1本ぶん\n海が消えた！？', map=JP, k=1, labels=LJP, coast=True),
    dict(spk=K, say='白い線が、今の海岸。茶色が、新しくできた陸。', sub='白い線が今の海岸\n茶色が新しくできた陸', map=JP, k=1, labels=LJP),
    # --- 瀬戸内海
    dict(spk=K, say='まず、瀬戸内海。', sub='まず、瀬戸内海', img='seto.jpg', ch='瀬戸内海は歩けた', kS=1),
    dict(spk=K, say='平均の深さは、たった38メートル。', sub='平均の深さは\nたった38m', img='seto2.jpg', cap='平均38m'),
    dict(emo='think', spk=Z, say='120メートル下がったら…？', sub='120m下がったら…？', map=SETO, k=0, labels=LSETO),
    dict(spk=K, say='まるごと、陸になる。', sub='まるごと\n陸になる', map=SETO, k=(0, 1), labels=LSETO, cap='まるごと陸', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='歩いて、四国に行ける！', sub='歩いて\n四国に行ける！', map=SETO, k=1, labels=LSETO),
    dict(spk=K, say='そこを、ナウマンゾウが歩いていた。', sub='そこを\nナウマンゾウが歩いていた', map=SETO, k=1, labels=LSETO[1:], bubbles=[(133.0, 34.25, 'naumann.jpg', 'ナウマンゾウ')]),
    dict(spk=K, say='海が戻ると、骨は海の底に残った。', sub='海が戻ると\n骨は海の底に残った', map=SETO, k=(1, 0), labels=LSETO[1:], bubbles=[(133.0, 34.25, 'naumann.jpg', 'ナウマンゾウ')]),
    dict(emo='surprise', spk=Z, say='だから、海の底からゾウ！', sub='だから\n海の底からゾウ！', **NAU),
    dict(emo='smug', spk=K, say='でも、もっと驚く場所がある。', sub='でも\nもっと驚く場所がある', img='tokyobay2.jpg', kS=1),
    # --- 東京湾
    dict(spk=K, say='東京湾。ここは、どうなってたと思う？', sub='東京湾 ここは\nどうなってたと思う？', map=KANTO, k=0, labels=LKANTO, ch='東京湾は何だった？', cap='東京湾は？'),
    dict(spk=K, say='森？砂漠？それとも、川？', sub='森？砂漠？\nそれとも川？', map=KANTO, k=0, labels=LKANTO, cap='森？砂漠？\n川？'),
    dict(emo='think', spk=Z, say='うーん、森！', sub='うーん、森！', map=KANTO, k=0, labels=LKANTO),
    dict(spk=K, say='答えは、大きな川。', sub='答えは\n大きな川', map=KANTO, k=(0, 1), labels=LKANTO[1:], river=RIVER, cap='大きな川', capdy=-250, react='surprise'),
    dict(spk=K, say='多摩川や荒川が、ひとつになって流れていた。', sub='多摩川や荒川が\nひとつになって流れていた', map=KANTO, k=1, labels=LKANTO[1:], river=RIVER),
    dict(spk=K, say='名前は、古東京川。', sub='名前は\n「古東京川」', map=KANTO, k=1, labels=LKANTO[1:] + [(139.62, 35.38, '古東京川', 50, (150, 210, 255))], river=RIVER, cap='古東京川', capdy=250),
    dict(emo='surprise', spk=Z, say='東京湾が、川！？', sub='東京湾が、川！？', img='tokyobay.jpg', focus=(0.3, 0.5)),
    dict(spk=K, say='海に出るのは、相模湾のあたり。', sub='海に出るのは\n相模湾のあたり', map=KANTO, k=1, labels=LKANTO[1:], river=RIVER, glow=RIVER[-2:]),
    dict(emo='normal', spk=Z, say='東京湾、歩いて渡れたんだ…', sub='東京湾\n歩いて渡れたんだ…', img='tokyobay.jpg', focus=(0.7, 0.5)),
    dict(emo='smug', spk=K, say='このあと、北海道でもっと驚くことが起きる。', sub='このあと北海道で\nもっと驚くことが起きる', map=JP, k=1, labels=LJP),
    # --- 津軽海峡
    dict(emo='think', spk=Z, say='じゃあにほんって、全部大陸とつながってた？', sub='じゃあ日本って全部\n大陸とつながってた？', map=JP, k=1, labels=LJP, ch='北海道まで歩ける？'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', map=JP, k=1, labels=LJP, flash=True, gap=0.2),
    dict(spk=K, say='北海道は、樺太を通って大陸とつながった。', sub='北海道は 樺太を通って\n大陸とつながった', map=NORTH, map2=('jp', 141.6, 44.3, 9.5), k=1, labels=[(142.8, 43.4, '北海道'), (142.6, 47.4, '樺太')]),
    dict(spk=K, say='でも、北海道と本州のあいだ。津軽海峡は、120メートルより深い。', sub='北海道と本州の間\n津軽海峡は120mより深い', map=TSUG, k=0, labels=[(141.0, 42.4, '北海道'), (140.9, 40.6, '本州')], glow=hmap.TSUGARU, cap='津軽海峡\n120mより深い', capdy=-250),
    dict(emo='think', spk=Z, say='120メートル下がっても…', sub='120m下がっても…', map=TSUG, k=(0, 1), labels=[(141.0, 42.4, '北海道'), (140.9, 40.6, '本州')]),
    dict(spk=K, say='まだ、海が残った。', sub='まだ\n海が残った', map=TSUG, k=1, labels=[(141.0, 42.4, '北海道'), (140.9, 40.6, '本州')], glow=hmap.TSUGARU, cap='海が残った', capdy=-250, react='surprise'),
    dict(emo='surprise', spk=Z, say='歩いて渡れない！', sub='歩いて渡れない！', map=TSUG, k=1, labels=[(141.0, 42.4, '北海道'), (140.9, 40.6, '本州')], glow=hmap.TSUGARU),
    dict(spk=K, say='だから今も、北海道にはヒグマ。', sub='だから今も\n北海道にはヒグマ', img='higuma.jpg', focus=(0.4, 0.3), cap='ヒグマ', capdy=250),
    dict(spk=K, say='本州には、ツキノワグマ。', sub='本州には\nツキノワグマ', img='tsuki.jpg', focus=(0.6, 0.5), cap='ツキノワグマ', capdy=250),
    dict(emo='surprise', spk=Z, say='海1本で、クマが分かれた！？', sub='海1本で\nクマが分かれた！？', map=TSUG, k=1, glow=hmap.TSUGARU, bubbles=[(141.4, 42.5, 'higuma.jpg', 'ヒグマ'), (141.0, 40.4, 'tsuki.jpg', 'ツキノワグマ')]),
    dict(spk=K, say='この海の線を、ブラキストン線という。', sub='この海の線を\n「ブラキストン線」という', map=TSUG, k=1, glow=hmap.TSUGARU, bubbles=[(141.4, 42.5, 'higuma.jpg', 'ヒグマ'), (141.0, 40.4, 'tsuki.jpg', 'ツキノワグマ')], cap='ブラキストン線', capdy=-280),
    dict(spk=K, say='九州の先にも、細い海が残ったと考えられている。', sub='九州の先にも\n細い海が残ったらしい', map=('jp', 129.6, 34.0, 7), k=1, labels=[(130.9, 32.8, '九州'), (127.9, 36.0, '朝鮮半島')], glow=hmap.TSUSHIMA[:6]),
    dict(emo='think', spk=Z, say='じゃあクマは、どこから来たの？', sub='じゃあクマは\nどこから来たの？', map=JP, k=1, labels=LJP),
    dict(spk=K, say='ヒグマは、樺太のほうから北海道へ。', sub='ヒグマは\n樺太のほうから北海道へ', map=NORTH, k=1, labels=[(142.6, 47.2, '樺太')], bubbles=[(142.8, 43.4, 'higuma.jpg', 'ヒグマ')]),
    dict(spk=K, say='ツキノワグマは、ずっと昔に、朝鮮半島のほうから来たと考えられている。', sub='ツキノワグマはずっと昔\n朝鮮半島のほうから', map=('jp', 131.5, 35.5, 10), k=1, labels=[(127.9, 37.0, '朝鮮半島')], bubbles=[(133.5, 35.0, 'tsuki.jpg', 'ツキノワグマ')]),
    dict(emo='surprise', spk=Z, say='入口がちがうから、住む場所も分かれた！', sub='入口が違うから\n住む場所も分かれた！', map=TSUG, k=1, glow=hmap.TSUGARU, bubbles=[(141.4, 42.5, 'higuma.jpg', 'ヒグマ'), (141.0, 40.4, 'tsuki.jpg', 'ツキノワグマ')]),
    dict(emo='smug', spk=K, say='でも、いちばんふしぎなのは、日本海。', sub='でも いちばん\n不思議なのは日本海', map=SEAJ, k=1, labels=[(135.5, 39.5, '日本海')]),
    # --- 雪
    dict(emo='think', spk=Z, say='寒いなら、にほん海側は雪だらけ？', sub='寒いなら\n日本海側は雪だらけ？', img='snow.jpg', fx='snow', ch='寒いのに雪が少ない？'),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='snow2.jpg', focus=(0.7, 0.5), fx='snow', flash=True, gap=0.2),
    dict(spk=K, say='にほん海に、あたたかい海の流れが入れなくなった。', sub='日本海に あたたかい\n海の流れが入れなくなった', map=('jp', 131.0, 35.0, 12), k=1, labels=[(134.0, 38.0, '日本海'), (130.9, 32.7, '九州')], arrow=[(127.6, 31.2), (129.3, 33.9)]),
    dict(spk=K, say='その流れの名前は、対馬暖流。', sub='その流れの名前は\n「対馬暖流」', map=('jp', 131.0, 35.0, 12), k=1, labels=[(134.0, 38.0, '日本海'), (130.9, 32.7, '九州')], arrow=[(127.6, 31.2), (129.3, 33.9)], cap='対馬暖流', capdy=-260),
    dict(spk=K, say='福井の沖の、海の温度は、約5度。', sub='福井の沖の 海の温度は\n約5℃', map=SEAJ, k=1, labels=[(135.6, 36.9, '福井沖', 46), (135.5, 39.5, '日本海')], fx='bars', bars=[('2万年前', 5, '約5℃', (110, 170, 255)), ('今', 18, '約18℃', (255, 150, 90))], react='surprise'),
    dict(spk=K, say='今は、約18度。', sub='今は\n約18℃', map=SEAJ, k=1, fx='bars', bars=[('2万年前', 5, '約5℃', (110, 170, 255)), ('今', 18, '約18℃', (255, 150, 90))]),
    dict(emo='scared', spk=Z, say='つめたっ！', sub='冷たっ！', map=SEAJ, k=1, fx='bars', bars=[('2万年前', 5, '約5℃', (110, 170, 255)), ('今', 18, '約18℃', (255, 150, 90))]),
    dict(spk=K, say='今のオホーツク海くらいの冷たさ。', sub='今のオホーツク海\nくらいの冷たさ', map=SEAJ, k=1, labels=[(135.5, 39.5, '日本海')]),
    dict(spk=K, say='海から水蒸気が出にくくて、雪は少なかった。', sub='海から水蒸気が出にくくて\n雪は少なかった', img='snow.jpg', fx='snow', few=True, cap='雪は少なめ', capdy=250),
    dict(emo='surprise', spk=Z, say='寒いのに、雪が少ない！？', sub='寒いのに\n雪が少ない！？', img='snow.jpg', fx='snow', few=True, focus=(0.3, 0.5)),
    dict(emo='think', spk=Z, say='日本海って、ほかの海とつながってたの？', sub='日本海って ほかの海と\nつながってたの？', map=SEAJ, k=1, labels=[(135.5, 39.5, '日本海')], ch='閉じこめられた日本海'),
    dict(spk=K, say='出口は、細い海峡だけになった。', sub='出口は\n細い海峡だけになった', map=JP, k=1, labels=LJP, glow=hmap.TSUSHIMA[:6]),
    dict(spk=K, say='日本海は、ほとんど閉じた海になった。', sub='日本海は\nほとんど閉じた海になった', map=JP, k=1, labels=LJP, glow=hmap.TSUGARU),
    dict(emo='surprise', spk=Z, say='でっかい湖みたい！', sub='でっかい湖みたい！', map=SEAJ, k=1, labels=[(135.5, 39.5, '日本海')]),
    dict(spk=K, say='表面は、塩の少ない水におおわれた。', sub='表面は\n塩の少ない水に覆われた', map=SEAJ, k=1, fx='layers', stage=1),
    dict(spk=K, say='その水がふたになって、底まで混ざらない。', sub='その水がふたになって\n底まで混ざらない', map=SEAJ, k=1, fx='layers', stage=2),
    dict(spk=K, say='そして、海の底では、酸素がなくなった。', sub='そして海の底では\n酸素がなくなった', map=SEAJ, k=1, fx='layers', stage=3, cap='底は\n酸素なし', capdy=-280, react='surprise'),
    dict(emo='scared', spk=Z, say='こわ…息ができない海…', sub='怖…\n息ができない海…', map=SEAJ, k=1, fx='layers', stage=4),
    # --- 海が戻る
    dict(spk=K, say='やがて、氷がとけはじめた。', sub='やがて\n氷が溶けはじめた', map=JP, k=1, labels=LJP, ch='そして海が戻った', era='約2万年前'),
    dict(spk=K, say='約1万年前。瀬戸内海に、海が入ってきた。', sub='約1万年前\n瀬戸内海に海が入ってきた', map=SETO, k=(1, 0.35), labels=LSETO, era='約1万年前'),
    dict(spk=K, say='約6000年前。海は、ほぼ今の高さに。', sub='約6000年前\n海はほぼ今の高さに', map=JP, k=(0.35, 0), labels=LJP, era='約6000年前'),
    dict(emo='think', spk=Z, say='じゃあ、ゾウは？', sub='じゃあ、ゾウは？', **NAU, kS=0),
    dict(spk=K, say='ナウマンゾウは、約1万5000年前ごろまでに、いなくなった。', sub='約1万5000年前ごろ\nまでにいなくなった', **NAU, focus=(0.3, 0.5)),
    dict(emo='scared', spk=Z, say='骨だけ、海の底に…', sub='骨だけ、海の底に…', map=SETO, k=0, labels=LSETO),
    # --- オチ
    dict(emo='smug', spk=K, say='瀬戸内海の底は、2万年前、ゾウが歩く陸だった。', sub='瀬戸内海の底は 2万年前\nゾウが歩く陸だった', map=SETO, k=1, labels=LSETO[1:], bubbles=[(133.0, 34.25, 'naumann.jpg', 'ナウマンゾウ')], ch='2万年前に行けるなら？'),
    dict(emo='surprise', spk=Z, say='へぇ〜って言った？', sub='へぇ〜って言った？', map=SETO, k=1, labels=LSETO[1:]),
    dict(spk=K, say='2万年前のにほん、行ってみたい？', sub='2万年前の日本\n行ってみたい？', map=JP, k=1, labels=LJP),
    dict(spk=K, say='行きたいなら1、こわいなら2で、コメントしてね。', sub='行きたいなら1\n怖いなら2でコメント', map=JP, k=1, labels=LJP, cap='行きたい＝1\n怖い＝2'),
    dict(spk=K, say='北海道のヒグマが気になったら、ヒグマとトラの対決も見てね。', sub='ヒグマが気になったら\nヒグマvsトラも見てね', img='higuma.jpg', focus=(0.4, 0.3)),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', img='higuma.jpg', endscreen=True, gap=0.1),
]
for L in lines:
    if L['spk'] == Z and 'speed' not in L: L['speed'] = 1.15
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'count':
    print(len(lines), sum(1 for L in lines if L['spk'] == Z)); sys.exit()
voice_total = build_voice(lines, TAG)
END0 = lines[-1]['t0']; total = END0 + 12.0
with wave.open(f'/tmp/{TAG}_voice.wav') as w_: sr = w_.getframerate(); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16)
a = np.concatenate([a, np.zeros(max(0, int((total + 1) * sr) - len(a)), np.int16)])
with wave.open(f'/tmp/{TAG}_voice.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(a.tobytes())
sr = 48000; buf = np.zeros(int((total + 1) * sr), np.float32)
def put(t, s): i = int(t * sr); buf[i:i + len(s)] += s[:len(buf) - i]
x = np.arange(int(0.25 * sr)) / sr
pop = (np.sin(2 * np.pi * 587.3 * x) * np.exp(-x * 18) * np.minimum(1, x / 0.004) * 0.10).astype(np.float32)
x2 = np.arange(int(0.12 * sr)) / sr
tick = (np.sin(2 * np.pi * 784 * x2) * np.exp(-x2 * 30) * np.minimum(1, x2 / 0.004) * 0.08).astype(np.float32)
for L in lines:
    if 'cap' in L or L.get('flash'): put(L['t0'], pop)
    if L.get('fx') == 'count':
        for kk in range(3): put(L['t1'] + kk, tick)
aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
mix(TAG, total, '/home/claude/bgm/Investigations_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (10, 22, 34)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(16, 30, 44))

def scene(t, L):
    k = sea_level(lines, t)
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 1000, 30, 1880, 210, k, 70, L.get('q'))
    era = None
    for M in lines:
        if M['t0'] > t: break
        if 'era' in M: era = M['era']
        if 'map' in M and 'era' not in M or 'kS' in M: era = None
    if era:
        d.rectangle((1010, 158, 1380, 205), fill=(6, 10, 18)); text_c(d, (1000 + 880 * 0.3, 30 + 180 * 0.76), era, 43, fill=(190, 200, 215), stroke=0)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 238, 1890, 244), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 700, 1040, 1880 - hakase.width, 380, 88, 1010, 860, sx=1440)
    text_c(d, (CX, 1003), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(170, 175, 180), stroke=0)
    text_c(d, (CX, 1035), '※海面・水温は目安。地図は水深200mより浅い海を陸として描いたイメージ（Natural Earth）', 20, fill=(150, 155, 160), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        im, P = hmap.view('jp', 1, 137.5, 38.0, 22, W)
        b = im.crop((0, (W - H) // 2, W, (W - H) // 2 + H)).filter(ImageFilter.GaussianBlur(14))
        _es['bg'] = Image.blend(b, Image.new('RGB', (W, H), (0, 0, 0)), 0.55)
    fr = _es['bg'].copy(); d = ImageDraw.Draw(fr)
    x0, y0, x1, y1 = 130, 297, 994, 783
    d.rounded_rectangle((x0, y0, x1, y1), 16, outline=(230, 230, 235), width=6)
    text_c(d, ((x0 + x1) // 2, y0 - 60), '次に見るならコレ ▶', 60, fill='white', stroke=6)
    cx, cy, r = 1450, 540, 140
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(230, 230, 235), width=6)
    text_c(d, (cx, cy + r + 60), 'チャンネル登録', 56, fill=(255, 110, 110), stroke=6)
    lt = t - END0
    for img, bx, flip, who in ((horse, 1180, 1, Z), (hakase, 1600, -1, K)):
        im = img.resize((img.width * 2 // 3, img.height * 2 // 3))
        dy = -abs(math.sin(t * 14)) * 16 if (who == Z and lt < lines[-1]['t1'] - END0) else -math.sin(t * 2 + flip) * 4
        fr.paste(im, (bx, int(1060 - im.height + dy)), im)
    return fr

def frame(t):
    if t >= END0: return endscreen(t)
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t + 2.5); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', '瀬戸内海の海の底からゾウの骨')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/hyo/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    print('total', total); print(open('/home/claude/hyo/chapters.txt').read())
    if len(sys.argv) > 1:
        args = sys.argv[1:]
        if args[0] == 'auto':
            args = [str(round(L['t0'] + 1.0, 2)) for L in lines[::2]] + [str(round(END0 + 3, 2))]
        for tt in args:
            frame(float(tt)).save(f'/tmp/hym_{tt}.jpg')
        print(args)
    else:
        render(TAG, total, frame, '/home/claude/hyo/main.mp4')
        print('ok')
