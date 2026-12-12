import sys, wave
sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import sting as ST
import eng
from ak import *
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'akm'
HUM = dict(img='humid.jpg')
lines = [
    # --- フック
    dict(emo='smug', spk=K, say='湿度100パーセントなら、たった31度で、体は限界。', sub='湿度100%なら\nたった31℃で限界', img='humid.jpg', T=31, RH=100, cool=0, hold=True, cap='31℃で\n限界', speed=1.15, react='surprise'),
    dict(emo='surprise', spk=Z, say='え、31度！？普通の夏じゃん！', sub='え、31℃！？\n普通の夏じゃん！', img='humid.jpg', T=31, RH=100, cool=0, hold=True),
    dict(spk=K, say='じゃあ問題。カラカラの空気なら、何度まで耐えられる？', sub='じゃあ問題\nカラカラの空気なら何℃まで？', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True, cap='カラカラなら\n何℃まで？'),
    dict(spk=K, say='40度？50度？60度？', sub='40℃？50℃？60℃？', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True, cap='40℃？50℃？\n60℃？'),
    dict(emo='smug', spk=K, say='3秒で決めて。', sub='3秒で決めて', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True, fx='count', gap=3.1),
    dict(emo='think', spk=Z, say='60度は無理でしょ。…40度！', sub='60℃は無理でしょ\n…40℃！', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True),
    dict(emo='smug', spk=K, say='答えは、このあと。', sub='答えは、このあと', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True, sting=True, gap=ST.DUR + 0.35),
    # --- 30℃
    dict(spk=K, say='あなたは、真夏の東京にいる。', sub='あなたは\n真夏の東京にいる', img='ginza.jpg', T=30, RH=60, cool=0.75, hold=True, ch='30℃ 汗が体を冷やす'),
    dict(emo='normal', spk=Z, say='あつっ…もう汗出てきた。', sub='暑っ…\nもう汗出てきた', img='ginza.jpg', T=30, RH=60, cool=0.75, hold=True),
    dict(spk=K, say='気温30度。体は、汗で冷やす。', sub='気温30℃\n体は汗で冷やす', img='ginza.jpg', fx='drops', T=30, RH=60, cool=0.75, hold=True),
    dict(emo='think', spk=Z, say='汗って、そんなに効くの？', sub='汗って\nそんなに効くの？', img='ginza.jpg', fx='drops', T=30, RH=60, cool=0.75, hold=True),
    dict(spk=K, say='汗1リットルが乾くと、約580キロカロリーの熱が逃げる。', sub='汗1リットルが乾くと\n約580kcalの熱が逃げる', img='mist.jpg', fx='evap', T=30, RH=60, cool=0.75, hold=True, cap='汗1Lで\n約580kcal', react='surprise'),
    dict(spk=K, say='ご飯、約2杯半ぶんの熱だよ。', sub='ご飯 約2杯半ぶんの\n熱だよ', img='mist.jpg', fx='bowls', T=30, RH=60, cool=0.75, hold=True),
    dict(emo='surprise', spk=Z, say='汗、すごっ！', sub='汗、すごっ！', img='mist.jpg', fx='evap', T=30, RH=60, cool=0.75, hold=True),
    dict(emo='smug', spk=K, say='でも大事なのは、乾くこと。', sub='でも大事なのは\n乾くこと', img='mist.jpg', T=30, RH=60, cool=0.75, hold=True, cap='乾くこと'),
    dict(spk=K, say='たれて落ちた汗は、体を冷やさない。', sub='垂れて落ちた汗は\n体を冷やさない', img='ginza.jpg', fx='drip', T=30, RH=60, cool=0.75, hold=True),
    dict(emo='think', spk=Z, say='え、もったいない…', sub='え、もったいない…', img='ginza.jpg', fx='drip', T=30, RH=60, cool=0.75, hold=True),
    # --- 35℃
    dict(spk=K, say='35度。猛暑日。', sub='35℃\n猛暑日', img='shibuya.jpg', T=35, RH=50, cool=0.5, cap='猛暑日', ch='35℃ 空気が敵になる'),
    dict(spk=K, say='肌の温度は、だいたい35度。', sub='肌の温度は\nだいたい35℃', img='shibuya.jpg', T=35, RH=50, cool=0.5, hold=True, cap='肌＝約35℃'),
    dict(spk=K, say='空気のほうが熱いと、空気から熱が入ってくる。', sub='空気のほうが熱いと\n空気から熱が入ってくる', img='shibuya.jpg', fx='in', T=37, RH=45, cool=0.4, cap='空気から\n熱が入る'),
    dict(emo='scared', spk=Z, say='え、空気が敵になるの…', sub='え、空気が\n敵になるの…', img='haze_rail.jpg', fx='in', T=37, RH=45, cool=0.4, hold=True),
    dict(spk=K, say='冷やせるのは、汗が乾くことだけ。', sub='冷やせるのは\n汗が乾くことだけ', img='haze_rail.jpg', fx='evap', T=37, RH=45, cool=0.4, hold=True, cap='汗だけが\n頼り'),
    dict(emo='think', spk=Z, say='じゃあ、汗が乾かないと？', sub='じゃあ\n汗が乾かないと？', img='haze_rail.jpg', T=37, RH=45, cool=0.4, hold=True),
    dict(spk=K, say='湿気が多いと、汗は乾きにくい。', sub='湿気が多いと\n汗は乾きにくい', img='humid.jpg', T=34, RH=70, cool=0.3),
    dict(emo='think', spk=Z, say='洗濯物が、乾かない日みたいな？', sub='洗濯物が\n乾かない日みたいな？', img='humid.jpg', T=34, RH=70, cool=0.3, hold=True),
    dict(spk=K, say='そう。空気が、もう水でいっぱいなんだ。', sub='そう。空気が\nもう水でいっぱいなんだ', img='humid.jpg', fx='drip', T=34, RH=85, cool=0.15, cap='空気が\n水でいっぱい'),
    dict(emo='scared', spk=Z, say='汗、ベタベタのまま…', sub='汗、ベタベタのまま…', img='humid.jpg', fx='drip', T=34, RH=85, cool=0.15, hold=True),
    dict(emo='smug', spk=K, say='それを、本当に確かめた人たちがいる。', sub='それを、本当に\n確かめた人たちがいる', img='shimmer.jpg', T=37, RH=45, cool=0.4, hold=True),
    # --- 実験
    dict(spk=K, say='アメリカの大学の、実験。', sub='アメリカの大学の\n実験', img=None, fx='chamber', T=36, RH=30, cool=0.6, hold=True, ch='実験：体が限界になる湿度'),
    dict(spk=K, say='18歳から34歳の、健康な24人。', sub='18〜34歳の\n健康な24人', img=None, fx='chamber', T=36, RH=30, cool=0.6, hold=True, cap='健康な24人'),
    dict(emo='surprise', spk=Z, say='24人も！？', sub='24人も！？', img=None, fx='chamber', T=36, RH=30, cool=0.6, hold=True),
    dict(spk=K, say='軽くペダルをこぎながら、部屋の湿気を上げていく。', sub='軽くペダルをこぎながら\n部屋の湿気を上げていく', img=None, fx='chamber', T=36, RH=50, cool=0.35),
    dict(spk=K, say='体温が上がり続けたら、そこが限界。', sub='体温が上がり続けたら\nそこが限界', img=None, fx='chamber', T=36, RH=55, cool=0.25, cap='体温が止まらない\n＝限界'),
    dict(emo='think', spk=Z, say='36度なら、湿度100パーセントまでいけるでしょ。', sub='36℃なら\n100%までいけるでしょ', img=None, fx='chamber', T=36, RH=55, cool=0.25, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img=None, fx='chamber', T=36, RH=55, cool=0.25, hold=True, flash=True, gap=0.2),
    dict(spk=K, say='36度では、湿度66パーセントで限界。', sub='36℃では\n湿度66%で限界', img=None, fx='chamber', T=36, RH=66, cool=0, cap='36℃・湿度66%\nで限界', react='surprise'),
    dict(emo='surprise', spk=Z, say='え、66パーセント！？けっこう普通…', sub='え、66%！？\nけっこう普通…', img=None, fx='chamber', T=36, RH=66, cool=0, hold=True),
    dict(spk=K, say='40度なら、湿度50パーセントで限界。', sub='40℃なら\n湿度50%で限界', img=None, fx='limits', T=40, RH=50, cool=0, hold=True),
    dict(spk=K, say='そして湿度100パーセントなら、約31度。', sub='そして湿度100%なら\n約31℃', img=None, fx='limits', T=31, RH=100, cool=0, hold=True),
    dict(emo='scared', spk=Z, say='最初の31度って、それか…', sub='最初の31℃って\nそれか…', **HUM, T=31, RH=100, cool=0, hold=True),
    dict(spk=K, say='昔の説では、限界はもっと上だった。', sub='昔の説では\n限界はもっと上だった', **HUM, T=31, RH=100, cool=0, hold=True),
    dict(spk=K, say='湿度100パーセントなら35度、50パーセントなら46度。', sub='湿度100%なら35℃\n50%なら46℃', **HUM, T=35, RH=100, cool=0, hold=True, cap='昔の説\n35℃・46℃'),
    dict(spk=K, say='本物の人で測ったら、ずっと低かった。', sub='本物の人で測ったら\nずっと低かった', **HUM, T=31, RH=100, cool=0, hold=True, cap='ずっと\n低かった', react='surprise'),
    # --- 乾いた空気
    dict(spk=K, say='じゃあ、最初の問題。カラカラの空気なら？', sub='じゃあ、最初の問題\nカラカラの空気なら？', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True, ch='カラカラの空気なら何℃まで？'),
    dict(emo='think', spk=Z, say='40度って言った！', sub='40℃って言った！', img='dv_thermo.jpg', Tq=True, RH=13, cool=0.5, hold=True),
    dict(spk=K, say='答えは、約50度。', sub='答えは、約50℃', img='dv_thermo.jpg', T=50.6, RH=13, cool=0, hold=True, cap='約50℃', react='surprise'),
    dict(emo='surprise', spk=Z, say='50度！？40度より上！？', sub='50℃！？\n40℃より上！？', img='dv_thermo.jpg', T=50.6, RH=13, cool=0, hold=True),
    dict(spk=K, say='湿度29パーセントなら、44度で限界。', sub='湿度29%なら\n44℃で限界', img=None, fx='limits2', T=44, RH=29, cool=0, hold=True),
    dict(spk=K, say='20パーセントなら、約47度。', sub='20%なら\n約47℃', img=None, fx='limits2', T=47, RH=20, cool=0, hold=True),
    dict(spk=K, say='13パーセントで、約50度。', sub='13%で\n約50℃', img=None, fx='limits2', T=50.6, RH=13, cool=0, hold=True),
    dict(emo='surprise', spk=Z, say='乾くほど、上までいける！', sub='乾くほど\n上までいける！', img=None, fx='limits2', T=50.6, RH=13, cool=0, hold=True),
    dict(spk=K, say='カラカラだと、汗がどんどん乾く。', sub='カラカラだと\n汗がどんどん乾く', img='haze_road.jpg', fx='evap', T=50.6, RH=13, cool=0, hold=True),
    dict(spk=K, say='だから、50度近くまで、体温を保てた。', sub='だから50℃近くまで\n体温を保てた', img='haze_road.jpg', T=50.6, RH=13, cool=0, hold=True),
    dict(emo='normal', spk=Z, say='乾いてると、強いんだ。', sub='乾いてると\n強いんだ', img='haze_road.jpg', T=50.6, RH=13, cool=0, hold=True),
    # --- 60℃とサウナ
    dict(emo='think', spk=Z, say='じゃあ、60度は？', sub='じゃあ、60℃は？', img='haze_road.jpg', T=60, RH=13, cool=0, ch='60℃とサウナ'),
    dict(spk=K, say='地球の気温の記録でも、60度には届いてない。', sub='地球の気温の記録でも\n60℃には届いてない', img='dv_thermo.jpg', T=60, RH=13, cool=0, hold=True, cap='記録でも\n60℃未満'),
    dict(emo='surprise', spk=Z, say='えっ、そうなの？', sub='えっ、そうなの？', img='dv_thermo.jpg', T=60, RH=13, cool=0, hold=True),
    dict(spk=K, say='でも、サウナは80度から100度。', sub='でも、サウナは\n80〜100℃', img='sauna1.jpg', T=90, RH=15, cool=0.1, cap='80〜100℃'),
    dict(emo='surprise', spk=Z, say='60度より、ずっと上！', sub='60℃より\nずっと上！', img='sauna1.jpg', T=90, RH=15, cool=0.1, hold=True),
    dict(spk=K, say='湿度は、10から20パーセント。カラカラ。', sub='湿度は10〜20%\nカラカラ', img='sauna2.jpg', T=90, RH=15, cool=0.1, hold=True),
    dict(emo='think', spk=Z, say='じゃあ、サウナならずっといられる？', sub='じゃあ、サウナなら\nずっといられる？', img='sauna2.jpg', T=90, RH=15, cool=0.1, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='sauna2.jpg', T=90, RH=15, cool=0.1, hold=True, flash=True, gap=0.2),
    dict(spk=K, say='入るのは、5分から20分が目安。', sub='入るのは\n5〜20分が目安', img='sauna2.jpg', T=90, RH=15, cool=0.05, cap='5〜20分'),
    dict(spk=K, say='10分で、心拍は1分79回から、121回に。', sub='10分で、心拍は\n1分79回から121回に', img='sauna1.jpg', T=90, RH=15, cool=0.05, hold=True, cap='心拍\n79→121回', react='surprise'),
    dict(spk=K, say='体の中の温度も、37.4度から37.8度に。', sub='体の中の温度も\n37.4℃から37.8℃に', img='sauna1.jpg', T=90, RH=15, cool=0.05, hold=True, cap='体温\n＋0.4℃'),
    dict(emo='scared', spk=Z, say='10分で、そんなに…', sub='10分で、そんなに…', img='sauna1.jpg', T=90, RH=15, cool=0.05, hold=True),
    dict(spk=K, say='石に水をかけて湿気が増えると、体温はもっと上がる。', sub='湿気が増えると\n体温はもっと上がる', img='sauna_stove.jpg', fx='steam', T=90, RH=30, cool=0),
    dict(emo='surprise', spk=Z, say='また湿気！', sub='また湿気！', img='sauna_stove.jpg', fx='steam', T=90, RH=30, cool=0, hold=True),
    # --- 日本
    dict(spk=K, say='日本の記録は、41.8度。', sub='日本の記録は\n41.8℃', img='haze_rail.jpg', T=41.8, RH=None, cool=0.2, hold=True, cap='41.8℃', ch='日本の記録と暑さ指数'),
    dict(spk=K, say='2025年の8月、群馬県の伊勢崎。', sub='2025年8月\n群馬県の伊勢崎', img='haze_rail.jpg', T=41.8, RH=None, cool=0.2, hold=True),
    dict(spk=K, say='その6日前にも、兵庫県で、41.2度の記録が出てた。', sub='その6日前にも\n兵庫県で41.2℃の記録', img='haze_rail.jpg', T=41.2, RH=None, cool=0.2, hold=True, cap='6日で\n記録更新'),
    dict(emo='surprise', spk=Z, say='記録、すぐ塗り替わるじゃん！', sub='記録、すぐ\n塗り替わるじゃん！', img='haze_rail.jpg', T=41.2, RH=None, cool=0.2, hold=True),
    dict(emo='scared', spk=Z, say='実験の限界と、近い…', sub='実験の限界と\n近い…', img='haze_rail.jpg', T=41.8, RH=None, cool=0.2, hold=True),
    dict(spk=K, say='だから天気予報には、暑さ指数がある。', sub='だから天気予報には\n「暑さ指数」がある', img='tokyost.jpg', T=35, RH=55, cool=0.35, hold=True),
    dict(spk=K, say='気温に、湿気と日差しを入れた数字。', sub='気温に\n湿気と日差しを入れた数字', img='tokyost.jpg', T=35, RH=55, cool=0.35, hold=True, cap='気温＋湿気\n＋日差し'),
    dict(spk=K, say='さんじゅういち以上は、危険。', sub='31以上は「危険」', img='tokyost.jpg', T=35, RH=55, cool=0.35, hold=True, cap='31以上＝危険'),
    dict(emo='normal', spk=Z, say='天気予報、見とこ…', sub='天気予報、見とこ…', img='tokyost.jpg', T=35, RH=55, cool=0.35, hold=True),
    dict(spk=K, say='それに実験は、若くて健康な人。', sub='それに実験は\n若くて健康な人', img='shibuya.jpg', T=35, RH=55, cool=0.35, hold=True),
    dict(spk=K, say='お年寄りや子どもは、もっと早く危なくなる。', sub='お年寄りや子どもは\nもっと早く危なくなる', img='shibuya.jpg', T=35, RH=55, cool=0.2, hold=True, cap='もっと早く\n危ない'),
    # --- どう守る
    dict(emo='think', spk=Z, say='じゃあ、どうすればいいの？', sub='じゃあ\nどうすればいいの？', img='mist.jpg', T=35, RH=55, cool=0.35, hold=True, ch='どう守る？'),
    dict(spk=K, say='暑さ指数を、毎日見る。', sub='暑さ指数を\n毎日見る', img='mist.jpg', T=35, RH=55, cool=0.35, hold=True, cap='暑さ指数'),
    dict(spk=K, say='エアコンで、湿気ごと下げる。', sub='エアコンで\n湿気ごと下げる', img='mist.jpg', T=28, RH=50, cool=0.8, cap='湿気ごと\n下げる'),
    dict(spk=K, say='汗で出た水は、こまめに飲む。', sub='汗で出た水は\nこまめに飲む', img='mist.jpg', T=28, RH=50, cool=0.8, hold=True),
    dict(emo='smug', spk=K, say='暑さの正体は、温度より、汗が乾くか。', sub='暑さの正体は\n温度より「汗が乾くか」', **HUM, T=31, RH=100, cool=0, hold=True, cap='汗が\n乾くか'),
    dict(emo='surprise', spk=Z, say='へぇ〜って言った？', sub='へぇ〜って言った？', **HUM, T=31, RH=100, cool=0, hold=True),
    dict(spk=K, say='カラカラの50度と、ジメジメの35度。あなたは、どっちがいや？', sub='カラカラの50℃と\nジメジメの35℃', img='haze_road.jpg', T=50, RH=13, cool=0.1, hold=True, ch='あなたはどっち？'),
    dict(spk=K, say='カラカラなら1、ジメジメなら2で、コメントしてね。', sub='カラカラなら1\nジメジメなら2でコメント', img='humid.jpg', T=35, RH=75, cool=0, hold=True, cap='カラカラ＝1\nジメジメ＝2'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', img='humid.jpg', T=35, RH=75, cool=0, hold=True, endscreen=True, gap=0.1),
]
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'count':
    print(len(lines), sum(1 for L in lines if L['spk'] == Z)); sys.exit()
voice_total = build_voice(lines, TAG)
END0 = lines[-1]['t0']; total = END0 + 12.0
with wave.open(f'/tmp/{TAG}_voice.wav') as w_: sr = w_.getframerate(); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16)
a = np.concatenate([a, np.zeros(max(0, int((total + 1) * sr) - len(a)), np.int16)])
with wave.open(f'/tmp/{TAG}_voice.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(a.tobytes())
L8 = [L for L in lines if L.get('sting')][0]; ST0 = L8['t1'] + 0.15
sr = 48000; buf = np.zeros(int((total + 1) * sr), np.float32)
def put(t, s): i = int(t * sr); buf[i:i + len(s)] += s[:len(buf) - i]
x = np.arange(int(0.25 * sr)) / sr
pop = (np.sin(2 * np.pi * 587.3 * x) * np.exp(-x * 18) * np.minimum(1, x / 0.004) * 0.10).astype(np.float32)
x2 = np.arange(int(0.12 * sr)) / sr
tick = (np.sin(2 * np.pi * 784 * x2) * np.exp(-x2 * 30) * np.minimum(1, x2 / 0.004) * 0.08).astype(np.float32)
for L in lines:
    if 'cap' in L or L.get('flash'): put(L['t0'], pop)
    if L.get('fx') == 'count':
        for k in range(3): put(L['t1'] + k, tick)
put(ST0, ST.sound())
aa = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
with wave.open(f'/tmp/{TAG}_sfx.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(aa.tobytes())
mix(TAG, total, '/home/claude/bgm/Inspired_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (30, 20, 16)); bd = ImageDraw.Draw(bgc)
for i in range(H // 60 + 1):
    for j in range(W // 60 + 1):
        bd.rectangle((j * 60 + 3, i * 60 + 3, j * 60 + 57, i * 60 + 57), fill=(40, 28, 22))
_last_hook = {}

def scene(t, L):
    Tn = state_at(lines, t, 'T', 30); RH = state_at(lines, t, 'RH', 50); cool = state_at(lines, t, 'cool', 0.5)
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R), Tn, RH), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud(d, 1000, 30, 1880, 210, Tn, RH, cool, L.get('Tq'), 66, L.get('T'))
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 238, 1890, 244), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 700, 1040, 1880 - hakase.width, 380, 88, 1010, 860, sx=1440)
    text_c(d, (CX, 1003), '※実データをもとにした、単純化した空想のシミュレーションです', 22, fill=(170, 175, 180), stroke=0)
    text_c(d, (CX, 1035), '※限界の値は若く健康な人の実験（軽い運動）。メーター・実験室の絵はイメージ。数値は目安', 20, fill=(150, 155, 160), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        b = photo(PJ + 'humid.jpg', (W, H), 0).filter(ImageFilter.GaussianBlur(14))
        _es['bg'] = Image.blend(b, Image.new('RGB', (W, H), (0, 0, 0)), 0.5)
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
    if ST0 <= t < ST0 + ST.DUR:
        if 'hook' not in _last_hook: _last_hook['hook'] = scene(ST0 - 0.05, L8)
        return ST.sting(t - ST0, _last_hook['hook'], W, H)
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', '湿度100%なら31℃で限界？')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/atsu/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    print('total', total, 'sting', ST0); print(open('/home/claude/atsu/chapters.txt').read())
    if len(sys.argv) > 1:
        args = sys.argv[1:]
        if args[0] == 'auto':
            idx = [0, 4, 11, 24, 27, 33, 37, 40, 47, 48, 61, 63, 69, 71, 84]
            args = [str(round(lines[i]['t0'] + 1.0 if i != 4 else lines[4]['t1'] + 0.5, 2)) for i in idx] + [str(round(END0 + 3, 2)), str(round(ST0 + 0.8, 2))]
        for tt in args:
            frame(float(tt)).save(f'/tmp/akm_{tt}.jpg')
        print(args)
    else:
        render(TAG, total, frame, '/home/claude/atsu/main.mp4')
        print('ok')
