import sys, wave
sys.path.insert(0, '/home/claude/dte')
import eng
from dk import *
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'dtm'
NG = dict(grade=False, fog=False)
HD = dict(img='car3.jpg', fx='hands', nowheel=True, hy=0.50, hx=0.45)
HB = dict(img='road.jpg', fx='hands', hy=0.72)
B32 = 'ビー、さん、に、いち、に'
lines = [
    # --- フック
    dict(emo='smug', spk=K, say='見えない手が、ハンドルをつかむ道がある。', sub='見えない手が\nハンドルをつかむ道', **HD, st=1, cap='見えない手', capdy=-250, react='surprise', yr=1921, hold=True, speed=1.15),
    dict(emo='surprise', spk=Z, say='え、運転中に！？むりむり！', sub='え、運転中に！？\n無理無理！', **HD, st=2, yr=1921, hold=True),
    dict(spk=K, say='しかも、毛むくじゃらの手。', sub='しかも\n毛むくじゃらの手', **HD, st=2, cap='毛むくじゃら', capdy=-250, yr=1921, hold=True),
    dict(spk=K, say='名前は、ヘアリー・ハンズ。毛むくじゃらの手、という意味。', sub='「ヘアリー・ハンズ」\n＝毛むくじゃらの手', img='houndtor.jpg', cap='ヘアリー\nハンズ', yr=1921, hold=True),
    dict(spk=K, say='正体は、幽霊？それとも、別の何か？', sub='正体は幽霊？\nそれとも別の何か？', img='houndtor.jpg', focus=(0.3, 0.5), cap='幽霊？\n別の何か？', yr=1921, hold=True),
    dict(emo='smug', spk=K, say='3秒で決めて。', sub='3秒で決めて', **HD, st=1, fx2='count', gap=3.1, yr=1921, hold=True),
    dict(emo='think', spk=Z, say='幽霊でしょ…手だけの。', sub='幽霊でしょ…\n手だけの', **HD, st=1, yr=1921, hold=True),
    dict(emo='smug', spk=K, say='答えは、最後に言うね。', sub='答えは\n最後に言うね', img='fogq.jpg', yr=1921, hold=True),
    dict(emo='surprise', spk=Z, say='ずるい！じゃあ、最後まで見る！', sub='ずるい！\n最後まで見る！', img='fogq.jpg', focus=(0.8, 0.5), yr=1921, hold=True),
    # --- 場所
    dict(spk=K, say='場所は、イギリスの南西。', sub='場所は\nイギリスの南西', fx='map', ch='どこにある道？', yr=1921, hold=True),
    dict(emo='think', spk=Z, say='イギリスって、ロンドンのあたり？', sub='イギリスって\nロンドンのあたり？', fx='map', yr=1921, hold=True),
    dict(spk=K, say='ロンドンから見て、ずっと西。', sub='ロンドンから見て\nずっと西', fx='map', yr=1921, hold=True),
    dict(spk=K, say='ダートムーアという、広い荒れ野。', sub='「ダートムーア」という\n広い荒れ野', img='moor.jpg', cap='ダートムーア', capdy=-260, yr=1921, hold=True),
    dict(spk=K, say='国立公園の広さは、約954平方キロ。', sub='国立公園の広さは\n約954km²', img='drive.jpg', cap='約954km²', yr=1921, hold=True),
    dict(spk=K, say='東京23区の、約1.5倍。', sub='東京23区の\n約1.5倍', img='drive.jpg', focus=(0.8, 0.5), cap='23区の\n約1.5倍', react='surprise', yr=1921, hold=True),
    dict(emo='surprise', spk=Z, say='それ全部、荒れ野！？', sub='それ全部、荒れ野！？', img='moor.jpg', focus=(0.2, 0.5), yr=1921, hold=True),
    dict(spk=K, say='いちばん高い所は、621メートル。', sub='いちばん高い所は\n621m', img='houndtor.jpg', cap='621m', yr=1921, hold=True),
    dict(emo='think', spk=Z, say='それって、東京タワーより高い？', sub='それって\n東京タワーより高い？', img='houndtor.jpg', focus=(0.4, 0.5), yr=1921, hold=True),
    dict(spk=K, say='東京タワー、およそ2つぶん。', sub='東京タワー\nおよそ2つ分', img='houndtor.jpg', focus=(0.6, 0.5), cap='東京タワー\n約2つ分', react='surprise', yr=1921, hold=True),
    dict(spk=K, say='霧がよく出て、岩がごろごろ。', sub='霧がよく出て\n岩がごろごろ', img='houndtor.jpg', focus=(0.8, 0.5), yr=1921, hold=True),
    dict(emo='scared', spk=Z, say='夜は、絶対まっくら…', sub='夜は\n絶対真っ暗…', img='fogq.jpg', yr=1921, hold=True),
    dict(spk=K, say='その中を通る道が、' + B32 + '。', sub='その中を通る道が\n「B3212」', img='road.jpg', cap='B3212', capdy=-260, yr=1921, hold=True),
    dict(spk=K, say='うわさの場所は、ポストブリッジという村の近く。', sub='場所は\nポストブリッジ村の近く', img='bridges.jpg', yr=1921, hold=True),
    dict(spk=K, say='石を積んだ、古い橋がある村。', sub='石を積んだ\n古い橋がある村', img='bridges.jpg', focus=(0.2, 0.6), yr=1921, hold=True),
    dict(emo='smug', spk=K, say='このあと、もっとやばい話が来る。', sub='このあと\nもっとやばい話が来る', img='fogq.jpg', yr=1921, hold=True),
    # --- うわさ1
    dict(spk=K, say='あなたは今、夜のこの道を、バイクで走っている。', sub='あなたは今　夜道を\nバイクで走っている', img='road.jpg', zoom=(1.0, 1.25), ch='うわさ① ハンドルをつかむ手', yr=1921, hold=True),
    dict(emo='scared', spk=Z, say='やめて、その設定…', sub='やめて、その設定…', img='road.jpg', zoom=(1.12, 1.25), yr=1921, hold=True),
    dict(spk=K, say='まわりに、家の明かりはない。', sub='まわりに\n家の明かりはない', img='moor.jpg', zoom=(1.0, 1.15), yr=1921, hold=True),
    dict(emo='scared', spk=Z, say='ライトだけが、たより…', sub='ライトだけが\n頼り…', img='road.jpg', zoom=(1.15, 1.3), yr=1921, hold=True),
    dict(spk=K, say='急に、ハンドルが重くなる。', sub='急に\nハンドルが重くなる', **HB, st=0, yr=1921, hold=True),
    dict(spk=K, say='大きな毛むくじゃらの手が、ハンドルをつかむ。', sub='毛むくじゃらの手が\nハンドルをつかむ', **HB, st=1, cap='手が\nつかむ', capdy=-250, react='surprise', yr=1921, hold=True),
    dict(emo='surprise', spk=Z, say='道の外に、引っぱられる！？', sub='道の外に\n引っぱられる！？', **HB, st=2, yr=1921, hold=True),
    dict(spk=K, say='うわさでは、手は乗り物を、道の外へ押し出したという。', sub='手は乗り物を\n道の外へ押し出した', **HB, st=2, yr=1921, hold=True),
    dict(spk=K, say='1921年、イギリスの新聞が、このうわさを書いた。', sub='1921年\n新聞がうわさを書いた', img='clapper.jpg', **NG, cap='1921年', capdy=-250, yr=1921, hold=True),
    dict(spk=K, say='見出しは、見えない手。', sub='見出しは\n「見えない手」', img='clapper.jpg', **NG, focus=(0.8, 0.5), cap='見えない手', yr=1921, hold=True),
    dict(spk=K, say='大きくて、毛むくじゃらの手、と書かれた。', sub='「大きくて\n毛むくじゃらの手」', **HD, st=1, yr=1921, hold=True),
    dict(emo='surprise', spk=Z, say='新聞に、のっちゃったの！？', sub='新聞に\n載っちゃったの！？', img='clapper.jpg', **NG, focus=(0.2, 0.5), yr=1921, hold=True),
    dict(spk=K, say='バイクだけじゃない。', sub='バイクだけじゃない', img='car1.jpg', yr=1921, hold=True),
    dict(spk=K, say='車やバスの運転手も、似た話をした。', sub='車やバスの運転手も\n似た話をした', img='car1.jpg', focus=(0.7, 0.5), cap='車・バスも', capdy=-250, yr=1921, hold=True),
    dict(emo='think', spk=Z, say='みんな、手を見たの？', sub='みんな\n手を見たの？', img='car1.jpg', focus=(0.3, 0.5), yr=1921, hold=True),
    dict(spk=K, say='ハンドルを取られた、と話す人が多かった。', sub='「ハンドルを取られた」\nと話す人が多い', **HD, st=2, yr=1921, hold=True),
    dict(emo='smug', spk=K, say='でも次は、乗り物に乗っていない人の話。', sub='次は　乗り物に\n乗っていない人の話', img='nearpb.jpg', yr=1921, hold=True),
    # --- うわさ2
    dict(spk=K, say='1924年ごろ。', sub='1924年ごろ', img='nearpb.jpg', fx='window', st=0, ch='うわさ② 窓をのぼる手', yr=1924, cap='1924年ごろ'),
    dict(spk=K, say='荒れ野で、キャンピングトレーラーに泊まっていた女の人。', sub='荒れ野のトレーラーに\n泊まっていた人', img='nearpb.jpg', fx='window', st=0, yr=1924, hold=True),
    dict(spk=K, say='夜中に、ふと目がさめた。', sub='夜中に\nふと目が覚めた', img='nearpb.jpg', fx='window', st=0, yr=1924, hold=True),
    dict(emo='scared', spk=Z, say='こわ…なにか、いる？', sub='怖…\n何か、いる？', img='nearpb.jpg', fx='window', st=0, yr=1924, hold=True),
    dict(spk=K, say='窓を、毛むくじゃらの手が、はいのぼっていた。', sub='毛むくじゃらの手が\n窓を這いのぼる', img='nearpb.jpg', fx='window', st=1, cap='窓をのぼる手', capdy=-270, react='surprise', yr=1924, hold=True),
    dict(emo='scared', spk=Z, say='…ひぇ。', sub='…ひぇ', img='nearpb.jpg', fx='window', st=1, yr=1924, hold=True),
    dict(spk=K, say='十字を切ると、手はすっと消えたという。', sub='十字を切ると\n手はすっと消えたという', img='nearpb.jpg', fx='window', st=2, yr=1924, hold=True),
    dict(emo='think', spk=Z, say='それ、夢じゃないの？', sub='それ\n夢じゃないの？', img='nearpb.jpg', fx='window', st=0, yr=1924, hold=True),
    dict(spk=K, say='金縛りの時の夢に、似ていると考える人もいる。', sub='金縛りの時の夢に\n似ているという説も', img='fogq.jpg', cap='金縛り？', yr=1924, hold=True),
    dict(spk=K, say='体が動かないまま、怖いものが見える夢。', sub='体が動かないまま\n怖いものが見える夢', img='fogq.jpg', focus=(0.8, 0.5), yr=1924, hold=True),
    dict(emo='scared', spk=Z, say='それはそれで、こわい…', sub='それはそれで\n怖い…', img='fogq.jpg', focus=(0.2, 0.5), yr=1924, hold=True),
    dict(emo='think', spk=Z, say='乗り物じゃないのに、出てくるの？', sub='乗り物じゃないのに\n出てくるの？', img='fogq.jpg', yr=1924, hold=True),
    dict(spk=K, say='そう。だから、うわさは強くなった。', sub='そう　だから\nうわさは強くなった', img='fogq.jpg', focus=(0.8, 0.5), yr=1924, hold=True),
    # --- 正体（裏切り1）
    dict(emo='think', spk=Z, say='じゃあ、やっぱり幽霊？', sub='じゃあ\nやっぱり幽霊？', img='houndtor.jpg', ch='正体は？', yr=1924, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='road.jpg', fx='curve', st=0, flash=True, gap=0.2, yr=1924, hold=True),
    dict(spk=K, say='その後、この道が調べられた。', sub='その後\nこの道が調べられた', img='road.jpg', fx='curve', st=1, yr=1924, hold=True),
    dict(spk=K, say='カーブに、危ない所があると言われた。', sub='カーブに危ない所が\nあると言われた', img='road.jpg', fx='curve', st=1, cap='危ないカーブ', capdy=-270, react='surprise', yr=1924, hold=True),
    dict(spk=K, say='道のかたむきで、ハンドルを取られやすい。', sub='道のかたむきで\nハンドルを取られやすい', img='road.jpg', fx='curve', st=2, yr=1924, hold=True),
    dict(emo='surprise', spk=Z, say='手じゃなくて、道のせい！？', sub='手じゃなくて\n道のせい！？', img='road.jpg', fx='curve', st=2, yr=1924, hold=True),
    dict(spk=K, say='道の形は、そのあと直されたとも言われる。', sub='道の形は そのあと\n直されたとも言われる', img='road.jpg', zoom=(1.1, 1.0), yr=1924, hold=True),
    dict(emo='normal', spk=Z, say='じゃあ、これで解決…', sub='じゃあ\nこれで解決…', img='road.jpg', zoom=(1.0, 1.05), yr=1924, hold=True),
    # --- 裏切り2
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='fogq.jpg', flash=True, gap=0.2, yr=1924, hold=True),
    dict(spk=K, say='うわさは、そのあとも消えなかった。', sub='うわさは\nそのあとも消えなかった', img='fogq.jpg', yr=1990, ch='100年消えないうわさ'),
    dict(spk=K, say='事故があるたびに、手のせいだと言われた。', sub='事故があるたびに\n手のせいだと言われた', **HB, st=2, yr=2000),
    dict(emo='think', spk=Z, say='なんでも、手のせいに…', sub='なんでも\n手のせいに…', **HB, st=1, yr=2000, hold=True),
    dict(spk=K, say='新聞が書くと、うわさは広がる。', sub='新聞が書くと\nうわさは広がる', img='clapper.jpg', **NG, cap='うわさは\n広がる', yr=2000, hold=True),
    dict(spk=K, say='本や短い映画になって、いまも語られている。', sub='本や短い映画になって\n今も語られている', img='houndtor.jpg', yr=2026, cap='今も\n語られる'),
    dict(emo='scared', spk=Z, say='100年たっても…', sub='100年たっても…', img='houndtor.jpg', focus=(0.8, 0.5), yr=2026, hold=True),
    dict(spk=K, say='最初の新聞から、もう100年以上。', sub='最初の新聞から\nもう100年以上', img='clapper.jpg', **NG, cap='100年以上', react='surprise', yr=2026, hold=True),
    # --- いま
    dict(spk=K, say='いま、その道は、ふつうの道。', sub='今、その道は\n普通の道', img='road.jpg', **NG, ch='いま、その場所は', yr=2026, hold=True),
    dict(spk=K, say='まわりの荒れ野には、牛や羊やポニー。', sub='まわりの荒れ野には\n牛や羊やポニー', img='drive.jpg', **NG, yr=2026, hold=True),
    dict(spk=K, say='あわせて、約5万頭。', sub='あわせて\n約5万頭', img='drive.jpg', **NG, focus=(0.8, 0.5), cap='約5万頭', react='surprise', yr=2026, hold=True),
    dict(emo='surprise', spk=Z, say='5万！？手より、動物に注意！', sub='5万！？\n手より動物に注意！', img='moor.jpg', **NG, yr=2026, hold=True),
    dict(spk=K, say='ポニーも、野生じゃない。みんな、農家の家畜。', sub='ポニーも野生じゃない\nみんな農家の家畜', img='moor.jpg', **NG, focus=(0.8, 0.5), cap='農家のポニー', capdy=-260, yr=2026, hold=True),
    dict(spk=K, say='夜は暗くて、動物も道に出てくる。', sub='夜は暗くて\n動物も道に出てくる', img='road.jpg', yr=2026, hold=True),
    dict(emo='surprise', spk=Z, say='暗い道に、ポニー！？', sub='暗い道に\nポニー！？', img='road.jpg', zoom=(1.0, 1.12), yr=2026, hold=True),
    dict(spk=K, say='だから、夜の荒れ野の道は、ゆっくり走ろう。', sub='夜の荒れ野の道は\nゆっくり走ろう', img='road.jpg', zoom=(1.05, 1.0), cap='夜は\nゆっくり', yr=2026, hold=True),
    dict(spk=K, say='まとめるね。うわさ1、ハンドルをつかむ手。', sub='まとめ　うわさ①\nハンドルをつかむ手', **HD, st=2, yr=2026, hold=True),
    dict(spk=K, say='うわさ2、窓をのぼる手。', sub='うわさ②\n窓をのぼる手', img='nearpb.jpg', fx='window', st=1, yr=2026, hold=True),
    dict(spk=K, say='調べると、危ないカーブ。', sub='調べると\n危ないカーブ', img='road.jpg', fx='curve', st=2, yr=2026, hold=True),
    # --- オチ
    dict(emo='smug', spk=K, say='答え。見えない手の正体は、たぶん、道と夜。', sub='答え　手の正体は\nたぶん、道と夜', **HD, st=1, cap='道と夜', capdy=-250, ch='答えと、あなたは走る？', yr=2026, hold=True),
    dict(spk=K, say='でも、本当のところは、だれにもわからない。', sub='でも本当のところは\n誰にもわからない', **HD, st=2, yr=2026, hold=True),
    dict(emo='surprise', spk=Z, say='へぇ〜って言った？', sub='へぇ〜って言った？', img='fogq.jpg', yr=2026, hold=True),
    dict(emo='think', spk=Z, say='夜の' + B32 + '、走ってみたい？', sub='夜のB3212\n走ってみたい？', img='road.jpg', yr=2026, hold=True),
    dict(spk=K, say='走るなら1、ぜったいいやなら2で、コメントしてね。', sub='走るなら1\n絶対いやなら2', img='road.jpg', cap='走る＝1\nいや＝2', yr=2026, hold=True),
    dict(spk=K, say='イギリスの怖い話なら、嵐の夜の黒い犬の回も見てね。', sub='イギリスの怖い話なら\n「黒い犬」の回も見てね', img='houndtor.jpg', yr=2026, hold=True),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', img='fogq.jpg', endscreen=True, gap=0.1, yr=2026, hold=True),
]
for L in lines:
    if L.get('fx2') == 'count': L['cnt'] = True
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'count':
    print(len(lines), sum(1 for L in lines if L['spk'] == Z)); sys.exit()

_wc = window_content
def window_content2(t, L, size):
    im = _wc(t, L, size)
    if L.get('cnt'):
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); fx_count(ImageDraw.Draw(ov), size[0], size[1], t, L)
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    return im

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
    if L.get('cnt'):
        for kk in range(3): put(L['t1'] + kk, tick)
aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 535, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = bg_moor(W, H)

def scene(t, L):
    fr = bgc.copy()
    fr.paste(window_content2(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud_year(d, 1000, 50, 1880, 160, year_at(lines, t), 68)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 200, 1890, 206), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 690, 1040, 1880 - hakase.width, 360, 92, 1005, 860, sx=1440)
    text_c(d, (CX, 995), '※言い伝え・うわさをもとにした紹介です。実在の場所の立ち入り禁止区域には入らないでください', 21, fill=(150, 160, 170), stroke=0)
    text_c(d, (CX, 1027), '※手・窓・道の図はイメージ。写真は現地や似た場所（色を加工）。数値は目安', 21, fill=(150, 160, 170), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        b = night('fogq.jpg', (W, H), 0).filter(ImageFilter.GaussianBlur(14))
        _es['bg'] = Image.blend(b, Image.new('RGB', (W, H), (0, 0, 0)), 0.45)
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

def fmt(t): t = int(t + 3); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', 'ハンドルをつかむ見えない手')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/dte/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    print('total', total); print(open('/home/claude/dte/chapters.txt').read())
    if len(sys.argv) > 1:
        args = sys.argv[1:]
        if args[0] == 'auto':
            args = [str(round(L['t0'] + 1.0, 2)) for L in lines[::3]] + [str(round(END0 + 3, 2))]
        for tt in args:
            frame(float(tt)).save(f'/tmp/dtm_{tt}.jpg')
        print(args)
    else:
        render(TAG, total, frame, '/home/claude/dte/main_body.mp4')
        print('ok')
