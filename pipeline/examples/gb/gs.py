import sys
sys.path.insert(0, '/home/claude/gb'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
from gbk import *
BGM = '/home/claude/bgm/bgm_loop.wav'
TAG = 'gbs'
lines = [
    dict(emo='smug', spk=K, say='百万円で千回賭けたら、どれも減る。', sub='100万円で1000回賭けたら\nどれも減る', fx='shrink', cap='どれも\n減る。', speed=1.15, pay=True),
    dict(emo='surprise', spk=Z, say='宝くじは、一発あるでしょ！', sub='宝くじは\n一発あるでしょ！', fx='race', lanes=[3], u=(0, 1)),
    dict(spk=K, say='宝くじは、約46万円。', sub='宝くじは\n約46万円', fx='race', lanes=[3], u=(1, 1), cap='約46万円', react='surprise', pay=True),
    dict(emo='think', spk=Z, say='じゃあ、パチンコは負けにくい？', sub='じゃあ\nパチンコは負けにくい？', fx='race', lanes=[0, 1, 2, 3], u=(0, 1), miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='race', lanes=[0, 1, 2, 3], u=(1, 1), hl=2, flash=True, gap=0.15),
    dict(spk=K, say='目安で約85万円。15万円消える。', sub='目安で約85万円\n15万円消える', fx='race', lanes=[0, 1, 2, 3], u=(1, 1), hl=2, cap='−15万円'),
    dict(emo='think', spk=Z, say='15万円って、ニンジン何本分？', sub='15万円って\nニンジン何本分？', fx='carrot', cv=15),
    dict(emo='smug', spk=K, say='数えなくていい。', sub='数えなくていい', fx='carrot_fall', cv=15),
    dict(spk=K, say='しかも、続けて一万回やると…', sub='しかも\n続けて1万回やると…', fx='repeat', rd=1.6, lv2=True),
    dict(spk=K, say='宝くじは、約400円。', sub='宝くじは\n約400円', fx='repeat', anim=False, hl=3, cap='約400円', react='surprise', pay=True, big=True),
    dict(emo='scared', spk=Z, say='…で、百万円で千回賭けたら、何が残るの？', sub='…で、100万円で1000回\n賭けたら、何が残るの？', fx='stack3d', spd=1.3, gap=0.05),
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
        text_c(d, (W // 2, 135), '100万円で1000回賭けたら？', 64, fill='white', stroke=0)
        low = L.get('fx') in ('race', 'repeat')
        cap_draw(d, L, t, CX, CY + (285 if low else 0), 640 if low else 720, 70 if low else 130, L is lines[0])
        d.rectangle((0, 1112, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
        d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1830, 860)
        text_c(d, (W // 2, 1100), '※競馬・ボートは20歳未満不可（パチンコは18歳未満不可）。必勝法の紹介ではありません', 26, fill=(170, 175, 190), stroke=0)
        text_c(d, (W // 2, 1872), '※払戻率の公開データをもとにした平均の目安（パチンコは公式の数字なし）', 26, fill=(150, 160, 170), stroke=0)
        text_c(d, (W // 2, 1904), '※実データをもとにした、単純化した空想のシミュレーションです', 26, fill=(150, 160, 170), stroke=0)
        if L.get('fx') == 'stack3d': text_c(d, (W // 2, 310), '※3DCGのイメージ', 26, fill=(200, 200, 210), stroke=4)
        return fr
    import json
    json.dump([dict(t0=L['t0'], t1=L['t1'], pay=L.get('pay', False), miss=L.get('miss', False), lv2=L.get('lv2', False), big=L.get('big', False)) for L in lines], open('/home/claude/gb/gs_times.json', 'w'))
    print('total', total, [round(L['t0'], 2) for L in lines])
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/gbs_{tt}.jpg')
    else:
        render(TAG, total, frame, '/home/claude/gb/short_raw.mp4'); print('ok')
