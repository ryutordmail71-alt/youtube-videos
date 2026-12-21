import sys
sys.path.insert(0, '/home/claude/jb'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
from jbk import *
BGM = '/home/claude/bgm/Investigations.mp3'
TAG = 'jbs'
lines = [
    dict(emo='smug', spk=K, say='年末ジャンボ、全部買っても30億円の赤字。', sub='年末ジャンボ、全部買っても\n30億円の赤字', fx='mount', g=9, cap='30億円の\n赤字', speed=1.15, pay=True),
    dict(emo='surprise', spk=Z, say='1等、必ず当たるのに！？', sub='1等、必ず\n当たるのに！？', fx='title'),
    dict(spk=K, say='60億円で2000万枚。戻るのは約30億円。', sub='60億円で2000万枚\n戻るのは約30億円', fx='mount', g=9, anim=True, cap='約30億円', react='surprise', pay=True),
    dict(emo='think', spk=Z, say='でも、7億円の1等が、いちばん大きいでしょ？', sub='でも7億円の1等が\nいちばん大きいでしょ？', fx='grades', k=3, miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='grades', k=3, grow=False, flash=True, gap=0.15),
    dict(spk=K, say='300円の7等だけで、6億円。', sub='300円の7等だけで\n6億円', fx='grades', k=9, hl=[8], lv2=True),
    dict(spk=K, say='1万円以下の当たりで、18億円。', sub='1万円以下の当たりで\n18億円', fx='mount', g=9, smallfirst=True, cap='18億円', react='surprise', pay=True, big=True),
    dict(emo='scared', spk=Z, say='300円、つよ…', sub='300円、強…', fx='mount', g=9, smallfirst=True),
    dict(emo='think', spk=Z, say='…で、年末ジャンボ、全部買ったらいくら戻るの？', sub='…で、年末ジャンボ\n全部買ったらいくら戻るの？', fx='title', gap=0.05),
]
if __name__ == '__main__':
    total = build_voice(lines, TAG, gap=0.12)
    sfx_pop(TAG, [L['t0'] for L in lines if 'cap' in L or L.get('flash')])
    mix(TAG, total, BGM, f'/tmp/{TAG}_mix.m4a')
    horse = Image.open(HORSE).convert('RGBA'); horse.thumbnail((300, 300))
    hakase = Image.open('/home/claude/youtube-videos/assets/branding/horse_hakase.png').convert('RGBA'); hakase.thumbnail((300, 300))
    CX, CY, R = 540, 660, 400
    mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * R, 2 * R), fill=255)
    bgc = bg_grad((W, H), (20, 24, 44), (8, 10, 20))
    def frame(t):
        L = cur_line(lines, t) or lines[0]
        fr = bgc.copy()
        fr.paste(window_content(t, L, (2 * R, 2 * R)), (CX - R, CY - R), mask)
        d = ImageDraw.Draw(fr)
        ring(d, CX, CY, R)
        d.rounded_rectangle((90, 70, W - 90, 200), 28, fill=(8, 10, 14), outline=(90, 100, 130), width=4)
        text_c(d, (W // 2, 135), '年末ジャンボ、全部買うと？', 64, fill='white', stroke=0)
        low = L.get('fx') in ('grades',)
        cap_draw(d, L, t, CX, CY + (285 if low else 0), 640 if low else 720, 70 if low else 130, L is lines[0])
        d.rectangle((0, 1112, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
        d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1830, 860)
        text_c(d, (W // 2, 1100), '※年末ジャンボ2026（第1134回）公式発表で計算・買い方の紹介ではありません', 26, fill=(170, 175, 190), stroke=0)
        text_c(d, (W // 2, 1872), '※戻る額は1ユニット（2000万枚）の当せん金の合計です', 26, fill=(150, 160, 170), stroke=0)
        text_c(d, (W // 2, 1904), '※実データをもとにした、単純化した空想のシミュレーションです', 26, fill=(150, 160, 170), stroke=0)
        if L.get('fx') == 'stack3d': text_c(d, (W // 2, 310), '※3DCGのイメージ', 26, fill=(200, 200, 210), stroke=4)
        return fr
    import json
    json.dump([dict(t0=L['t0'], t1=L['t1'], pay=L.get('pay', False), miss=L.get('miss', False), lv2=L.get('lv2', False), big=L.get('big', False)) for L in lines], open('/home/claude/jb/js_times.json', 'w'))
    print('total', total, [round(L['t0'], 2) for L in lines])
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/claude-0/jbs_{tt}.jpg')
    else:
        render(TAG, total, frame, '/home/claude/jb/short_raw.mp4'); print('ok')
