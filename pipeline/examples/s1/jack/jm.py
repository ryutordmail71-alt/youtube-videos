import sys, wave
sys.path.insert(0, '/home/claude/youtube-videos/pipeline')
import sting as ST
import eng
from jk import *
eng.W, eng.H = 1920, 1080
import hz; hz.W, hz.H = 1920, 1080
W, H = 1920, 1080
TAG = 'jkm'
NG = dict(grade=False, fog=False)
lines = [
    # --- フック
    dict(emo='smug', spk=K, say='屋根から屋根へ、跳ぶ怪人がいた。', sub='屋根から屋根へ\n跳ぶ怪人がいた', img='jack_crop2.jpg', **NG, yr=1837, hold=True, cap='屋根から\n屋根へ跳ぶ', speed=1.15),
    dict(spk=K, say='67年間、一度も捕まらなかった。', sub='67年間\n一度も捕まらなかった', img='jack_crop2.jpg', **NG, yr=1904, cap='67年\n捕まらない', react='surprise'),
    dict(emo='surprise', spk=Z, say='え、67年！？おじいちゃんになるじゃん！', sub='え、67年！？\nおじいちゃんになるじゃん！', img='jack_crop2.jpg', **NG, yr=1904, hold=True),
    dict(spk=K, say='名前は、バネ足ジャック。', sub='名前は\nバネ足ジャック', img='pd1.jpg', **NG, focus=(0.5, 0.3), cap='バネ足\nジャック'),
    dict(spk=K, say='正体は人間？それとも、怪物？', sub='正体は人間？\nそれとも、怪物？', img='pd1.jpg', **NG, focus=(0.5, 0.3), cap='人間？\n怪物？'),
    dict(emo='smug', spk=K, say='3秒で決めて。', sub='3秒で決めて', img='jack_crop2.jpg', grade=True, fx='count', gap=3.1),
    dict(emo='think', spk=Z, say='人間でしょ。…たぶん。', sub='人間でしょ。\n…たぶん', img='jack_crop2.jpg', grade=True),
    dict(emo='smug', spk=K, say='答えは、最後に言うね。', sub='答えは\n最後に言うね', img='jack_crop2.jpg', grade=True, sting=True, gap=ST.DUR + 0.35),
    # --- あなた目線
    dict(spk=K, say='あなたは、1837年のロンドンにいる。', sub='あなたは\n1837年のロンドンにいる', img='clap.jpg', yr=1837, hold=True, ch='うわさ① とんでもなく跳ぶ'),
    dict(spk=K, say='夜の野原を、一人で歩いてる。', sub='夜の野原を\n一人で歩いてる', img='clap2.jpg', yr=1837, hold=True),
    dict(emo='scared', spk=Z, say='やだ、もう帰りたい…', sub='やだ、もう帰りたい…', img='clap2.jpg', yr=1837, hold=True),
    dict(spk=K, say='すると、目の前に影が降ってくる。', sub='すると、目の前に\n影が降ってくる', img='chim.jpg', fx='stand', roof=0.47, fh=0.28, yr=1837, hold=True),
    dict(spk=K, say='2.7メートルの壁を、ひと跳びで越えたという。', sub='2.7mの壁を\nひと跳びで越えたという', img='chim.jpg', fx='jump', roof=0.47, fh=0.28, cap='2.7mを\nひと跳び', react='surprise', yr=1837, hold=True),
    dict(emo='think', spk=Z, say='2.7メートルって、どのくらい？', sub='2.7mって\nどのくらい？', img='chim.jpg', fx='stand', roof=0.47, fh=0.28, yr=1837, hold=True),
    dict(spk=K, say='あなたの部屋の天井より、高い。', sub='あなたの部屋の\n天井より、高い', img='chim.jpg', fx='bars', yr=1837, hold=True, fog=False),
    dict(emo='surprise', spk=Z, say='天井ごえ！？', sub='天井ごえ！？', img='chim.jpg', fx='bars', yr=1837, hold=True, fog=False),
    # --- 見た目
    dict(spk=K, say='見た目のうわさも、すごい。', sub='見た目のうわさも\nすごい', img='jack_crop2.jpg', **NG, ch='うわさ② 見た目'),
    dict(spk=K, say='目は、赤い火の玉みたい。', sub='目は\n赤い火の玉みたい', img='moon.jpg', fx='eyes', capdy=175, cap='赤い\n火の玉の目'),
    dict(spk=K, say='口から、青白い炎をはいた。', sub='口から\n青白い炎を吐いた', img='moon2.jpg', fx='flame', capdy=190, cap='青白い炎'),
    dict(spk=K, say='指には、金属のツメ。', sub='指には\n金属のツメ', img='jack_crop2.jpg', **NG, cap='金属の\nツメ'),
    dict(emo='scared', spk=Z, say='盛りすぎでしょ…', sub='盛りすぎでしょ…', img='jack_crop2.jpg', **NG),
    dict(emo='smug', spk=K, say='でも本当にやばいのは、このあと。', sub='でも本当にやばいのは\nこのあと', img='moon.jpg'),
    # --- 市長
    dict(spk=K, say='1838年、ロンドン市長が動いた。', sub='1838年\nロンドン市長が動いた', img='mh.jpg', yr=1838, cap='ロンドン市長が\n動いた', ch='うわさ③ ロンドン市長まで'),
    dict(emo='think', spk=Z, say='市長が！？なんで？', sub='市長が！？\nなんで？', img='mh.jpg', yr=1838, hold=True),
    dict(spk=K, say='怪人についての手紙を、みんなの前で公表した。', sub='怪人についての手紙を\nみんなの前で公表した', img='mh.jpg', yr=1838, hold=True, cap='手紙を\n公表'),
    dict(spk=K, say='すると、目撃の手紙が、次々届いた。', sub='すると、目撃の手紙が\n次々届いた', img='mh.jpg', fx='letters', yr=1838, hold=True, react='surprise'),
    dict(spk=K, say='警察が探して、懸賞金まで出た。', sub='警察が探して\n懸賞金まで出た', img='mh.jpg', yr=1838, hold=True, cap='懸賞金'),
    dict(emo='think', spk=Z, say='それでも、捕まらないの？', sub='それでも\n捕まらないの？', img='mh.jpg', yr=1838, hold=True),
    dict(emo='smug', spk=K, say='うん。しかも、姿まで変わる。', sub='うん。しかも\n姿まで変わる', img='moon2.jpg', yr=1838, hold=True),
    dict(spk=K, say='海ぞいでは、クマみたいな姿。', sub='海沿いでは\nクマみたいな姿', img='moon2.jpg', fx='stand', roof=0.85, fh=0.40, yr=1838, hold=True, cap='クマみたいな\n姿'),
    dict(spk=K, say='塀の上を、四つ足で走ったという。', sub='塀の上を\n四つ足で走ったという', img='moon2.jpg', fx='jump', roof=0.85, fh=0.30, yr=1838, hold=True),
    dict(emo='scared', spk=Z, say='もう、人間じゃない…', sub='もう、人間じゃない…', img='moon2.jpg', yr=1838, hold=True),
    # --- 兵士
    dict(spk=K, say='そして1877年。軍の基地。', sub='そして1877年\n軍の基地', img='ald.jpg', yr=1877, cap='1877年\n軍の基地', ch='1877年 軍の基地で'),
    dict(spk=K, say='見張りの兵士の前に、あいつが出た。', sub='見張りの兵士の前に\nあいつが出た', img='ald.jpg', fx='stand', roof=0.40, fh=0.22, yr=1877, hold=True),
    dict(spk=K, say='兵士は、撃った。', sub='兵士は、撃った', img='ald.jpg', fx='shot', roof=0.40, fh=0.22, yr=1877, hold=True, cap='撃った'),
    dict(emo='think', spk=Z, say='さすがに、終わりでしょ。', sub='さすがに\n終わりでしょ', img='ald.jpg', fx='shot', roof=0.40, fh=0.22, yr=1877, hold=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', img='ald.jpg', fx='shot', roof=0.40, fh=0.22, flash=True, gap=0.2, yr=1877, hold=True),
    dict(spk=K, say='弾は効かず、闇へ消えたという。', sub='弾は効かず\n闇へ消えたという', img='ald.jpg', fx='vanish', roof=0.40, fh=0.22, cap='効かずに\n消えた', react='surprise', yr=1877, hold=True),
    dict(emo='surprise', spk=Z, say='えっ、なんで！？', sub='えっ、なんで！？', img='ald.jpg', yr=1877, hold=True),
    dict(spk=K, say='空砲だった、外れた、という説もある。', sub='空砲だった、外れた\nという説もある', img='ald.jpg', yr=1877, hold=True, cap='空砲？\n外れた？'),
    dict(spk=K, say='同じ年、リンカーンの町でも騒ぎに。', sub='同じ年\nリンカーンの町でも騒ぎに', img='npa.jpg', yr=1877, hold=True, ch='リンカーンの町で'),
    dict(spk=K, say='町の人が追いかけて、撃った。', sub='町の人が追いかけて\n撃った', img='npa2.jpg', fx='shot', roof=0.55, fh=0.25, yr=1877, hold=True),
    dict(emo='think', spk=Z, say='また、逃げた？', sub='また、逃げた？', img='npa2.jpg', fx='vanish', roof=0.55, fh=0.25, yr=1877, hold=True),
    dict(spk=K, say='うん。羊の毛皮を着てた、という話も。', sub='うん。羊の毛皮を\n着てた、という話も', img='npa2.jpg', yr=1877, hold=True, cap='羊の\n毛皮？'),
    # --- 最後
    dict(spk=K, say='最後のうわさは、1904年のリバプール。', sub='最後のうわさは\n1904年のリバプール', img='wh.jpg', yr=1904, cap='1904年\nリバプール', ch='リバプール、最後のうわさ'),
    dict(spk=K, say='その前には、教会の屋根を跳んだ話も。', sub='その前には\n教会の屋根を跳んだ話も', img='sfx1.jpg', fx='jump', roof=0.35, fh=0.22, yr=1904, hold=True),
    dict(emo='scared', spk=Z, say='67年、ずっと跳んでる…', sub='67年、ずっと跳んでる…', img='sfx3.jpg', yr=1904, hold=True),
    # --- 裏切り2：正義の味方
    dict(emo='smug', spk=K, say='ここで、意外な展開。', sub='ここで\n意外な展開', img='pd2.jpg', **NG, ch='怪人が正義の味方に'),
    dict(spk=K, say='怪人が、正義の味方になった。', sub='怪人が\n正義の味方になった', img='pd2.jpg', **NG, cap='正義の\n味方に', react='surprise'),
    dict(emo='surprise', spk=Z, say='え、どういうこと！？', sub='え、どういうこと！？', img='pd2.jpg', **NG),
    dict(spk=K, say='1ペニーの読み物で、人気者になったんだ。', sub='1ペニーの読み物で\n人気者になったんだ', img='pd1.jpg', **NG, focus=(0.5, 0.3)),
    dict(spk=K, say='悪役から、ヒーローへ。', sub='悪役から\nヒーローへ', img='pd1.jpg', **NG, focus=(0.5, 0.3), cap='スーパーヒーローの\n先がけ'),
    dict(emo='normal', spk=Z, say='出世してる…', sub='出世してる…', img='pd1.jpg', **NG, focus=(0.5, 0.3)),
    # --- 正体
    dict(spk=K, say='じゃあ、最初の答え。正体は？', sub='じゃあ、最初の答え\n正体は？', img='jack_crop2.jpg', grade=True, cap='正体は？', ch='正体は？'),
    dict(emo='think', spk=Z, say='人間、でしょ？', sub='人間、でしょ？', img='jack_crop2.jpg', grade=True),
    dict(emo='smug', spk=K, say='たぶん、人間。でも、一人じゃない。', sub='たぶん、人間。\nでも、一人じゃない', img='clap2.jpg', fx='many', roof=0.60, fh=0.30, capdy=-200, cap='一人じゃない', react='surprise'),
    dict(spk=K, say='悪ふざけする人や、真似する人が、次々出た。', sub='悪ふざけする人や\n真似する人が、次々出た', img='clap2.jpg', fx='many', roof=0.60, fh=0.30),
    dict(spk=K, say='うわさが、うわさを呼んだんだ。', sub='うわさが\nうわさを呼んだ', img='moon.jpg', cap='うわさが\nうわさを呼ぶ'),
    dict(emo='normal', spk=Z, say='だから、67年も…', sub='だから、67年も…', img='moon.jpg'),
    # --- いま
    dict(spk=K, say='いま、その場所は、ふつうの街や公園。', sub='いま、その場所は\n普通の街や公園', img='clap.jpg', **NG, ch='いま、その場所は'),
    dict(spk=K, say='跳ぶ怪人のうわさは、もう聞かない。', sub='跳ぶ怪人のうわさは\nもう聞かない', img='wh.jpg', **NG),
    dict(emo='think', spk=Z, say='夜のロンドンで、屋根、見上げる？', sub='夜のロンドンで\n屋根、見上げる？', img='chim.jpg', ch='あなたは見上げる？'),
    dict(spk=K, say='見上げるなら1、逃げるなら2で、コメントしてね。', sub='見上げるなら1\n逃げるなら2でコメント', img='chim.jpg', cap='見上げる＝1\n逃げる＝2'),
    dict(emo='normal', spk=Z, say='ほかの動画も、見てみてね！', sub='ほかの動画も\n見てみてね！', img='chim.jpg', endscreen=True, gap=0.1),
]
voice_total = build_voice(lines, TAG)
END0 = lines[-1]['t0']; total = END0 + 12.0
# 声を終了画面のぶんまで伸ばす
with wave.open(f'/tmp/{TAG}_voice.wav') as w_: sr = w_.getframerate(); a = np.frombuffer(w_.readframes(w_.getnframes()), np.int16)
a = np.concatenate([a, np.zeros(int((total + 1) * sr) - len(a), np.int16)])
with wave.open(f'/tmp/{TAG}_voice.wav', 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(a.tobytes())
L8 = [L for L in lines if L.get('sting')][0]; ST0 = L8['t1'] + 0.15
# 効果音：ポップ・カウント・合図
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
mix(TAG, total, '/home/claude/bgm/Volatile_Reaction_loop.wav', f'/tmp/{TAG}_mix.m4a')

horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((280, 280))
hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((280, 280))
CX, CY, R = 520, 545, 400
mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
bgc = Image.new('RGB', (W, H), (14, 15, 22)); bd = ImageDraw.Draw(bgc)
for i in range(H // 40 + 1):
    y = i * 40
    for j in range(-1, W // 120 + 1):
        x = j * 120 + (60 if i % 2 else 0)
        bd.rectangle((x + 3, y + 3, x + 117, y + 37), fill=(24, 22, 26))
_last_hook = {}

def scene(t, L):
    fr = bgc.copy()
    fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
    d = ImageDraw.Draw(fr)
    ring(d, CX, CY, R)
    hud_year(d, 1000, 50, 1880, 160, year_at(lines, t), 68)
    cap_draw(d, L, t, CX, CY + L.get('capdy', 0), 700, 130, L is lines[0])
    d.rectangle((990, 200, 1890, 206), fill=GREEN if L['spk'] == Z else (90, 140, 255))
    d = horses_and_sub(fr, lines, t, L, horse, hakase, 690, 1040, 1880 - hakase.width, 360, 92, 1005, 860, sx=1440)
    text_c(d, (CX, 1000), '※言い伝え・うわさの紹介です。立ち入り禁止区域には入らないでください', 22, fill=(150, 160, 170), stroke=0)
    text_c(d, (CX, 1032), '※影・手紙・炎などの絵はイメージ。高さ・年数は目安', 22, fill=(150, 160, 170), stroke=0)
    return fr

_es = {}
def endscreen(t):
    if 'bg' not in _es:
        b = night('chim.jpg', (W, H), 0).filter(ImageFilter.GaussianBlur(14))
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
    if ST0 <= t < ST0 + ST.DUR:
        if 'hook' not in _last_hook: _last_hook['hook'] = scene(ST0 - 0.05, L8)
        return ST.sting(t - ST0, _last_hook['hook'], W, H)
    L = cur_line(lines, t) or lines[0]
    return scene(t, L)

def fmt(t): t = int(t); return f'{t // 60}:{t % 60:02d}'
if __name__ == '__main__':
    chs = [('0:00', '67年捕まらなかった怪人')] + [(fmt(L['t0']), L['ch']) for L in lines if 'ch' in L]
    open('/home/claude/jack/chapters.txt', 'w').write('\n'.join(f'{a} {b}' for a, b in chs))
    print('total', total, 'sting', ST0); print(open('/home/claude/jack/chapters.txt').read())
    if len(sys.argv) > 1:
        args = sys.argv[1:]
        if args[0] == 'auto':
            args = [str(round(lines[5]['t1'] + 0.5, 2)), str(round(lines[14]['t0'] + 1.2, 2)), str(round(lines[17]['t0'] + 1, 2)), str(round(lines[18]['t0'] + 1, 2)), str(round(lines[25]['t0'] + 1.5, 2)), str(round(lines[55]['t0'] + 1.5, 2)), str(round(END0 + 3, 2)), str(round(ST0 + 0.8, 2))]
        for tt in args:
            frame(float(tt)).save(f'/tmp/jkm_{tt}.jpg')
    else:
        render(TAG, total, frame, '/home/claude/jack/main_gattai.mp4')
        print('ok')
