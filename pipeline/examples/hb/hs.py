import sys
sys.path.insert(0, '/home/claude/hb'); sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
from hbk import *
BGM = '/home/claude/bgm/Investigations.mp3'
TAG = 'hbs'
lines = [
    dict(emo='smug', spk=K, say='全力で走る馬は、1分でせんはっぴゃくリットル吸う。', sub='全力で走る馬は\n1分で1800L吸う', fx='meter', val=1800, nonum=True, cap='1分で\n1800L', speed=1.15, pay=True),
    dict(emo='surprise', spk=Z, say='え、ボク、そんなに吸ってるの！？', sub='え、ボク\nそんなに吸ってるの！？', fx='photo', img='p3.jpg', puff=(0.25, 0.30), focus=(0.55, 0.5)),
    dict(spk=K, say='しかも馬は、口で息ができない。鼻だけで、だ。', sub='しかも馬は口で息ができない\n鼻だけで、だ', fx='diagram', k=3, cap='鼻だけ', react='surprise', pay=True),
    dict(emo='think', spk=Z, say='じゃあ、人間の2倍くらい？', sub='じゃあ\n人間の2倍くらい？', fx='bars', k=1, miss=True),
    dict(emo='smug', spk=K, say='と思うじゃん？', sub='…と思うじゃん？', fx='bars', k=1, flash=True, gap=0.15),
    dict(spk=K, say='人の全力は、約百リットル。馬は、じゅうハチばい以上。', sub='人の全力は約100L\n馬は18倍以上', fx='bars', k=2, cap='18倍以上', react='surprise', pay=True, lv2=True),
    dict(emo='think', spk=Z, say='せんはっぴゃくリットルって、ニンジン何本分？', sub='1800Lって\nニンジン何本分？', fx='carrot'),
    dict(emo='smug', spk=K, say='数えなくていい。', sub='数えなくていい', fx='carrot_fall'),
    dict(emo='think', spk=Z, say='…で、全力の馬って、1分で何リットル吸うの？', sub='…で、全力の馬って\n1分で何L吸うの？', fx='photo', img='p4.jpg', puff=(0.12, 0.33), gap=0.05),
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
        text_c(d, (W // 2, 135), '全力の馬、1分で何L吸う？', 64, fill='white', stroke=0)
        low = L.get('fx') in ('diagram',)
        if L.get('fx') == 'bars': cap_draw(d, L, t, CX - 150, CY - 120, 380, 90, False)
        else: cap_draw(d, L, t, CX, CY + (290 if low else 0), 640 if low else 720, 80 if low else 130, L is lines[0])
        d.rectangle((0, 1112, W, 1118), fill=GREEN if L['spk'] == Z else (90, 140, 255))
        d = horses_and_sub(fr, lines, t, L, horse, hakase, 1500, 60, W - 60 - hakase.width, 1230, 74, 1830, 860)
        text_c(d, (W // 2, 1100), '※数字は馬・人の呼吸の研究（論文）の目安です', 26, fill=(170, 175, 190), stroke=0)
        text_c(d, (W // 2, 1904), '※実データをもとにした、単純化した空想のシミュレーションです', 26, fill=(150, 160, 170), stroke=0)
        if L.get('fx') == 'diagram': text_c(d, (W // 2, 1872), '※断面はわかりやすくした図です', 26, fill=(150, 160, 170), stroke=0)
        return fr
    import json
    json.dump(hooks_from(lines, [540, 660, 400], {"x": 76, "y": 470}, {"hype": True, "speed": 1.12}), open('/home/claude/hb/hooks_s.json', 'w'))
    print('total', total, [round(L['t0'], 2) for L in lines])
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]: frame(float(tt)).save(f'/tmp/claude-0/hbs_{tt}.jpg')
    else:
        render(TAG, total, frame, '/home/claude/hb/short_raw.mp4'); print('ok')
