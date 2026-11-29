#!/usr/bin/env python3
"""同じチャンネルの中で「伸びた動画」と「伸びなかった動画」を比べる（チャンネルの大きさの差を消すため）。

使い方:
  python3 pipeline/ytcompare.py <チャンネルID> [<チャンネルID> ...]
出力（カレント）:
  ytcompare.json … 動画ごとのデータ（チャンネル内の中央値に対する倍率 rel）
  ytcompare_report.md … 伸びた（rel≥2.5）と伸びなかった（rel≤0.5）のタイトルの特徴の比較
  sheets/<チャンネル>_long.jpg / _short.jpg … 伸びた順に並べたサムネの一覧（目で比べる用）
公開から7日未満の動画は、まだ伸びている途中なので除く。
"""
import json, re, sys, time, io, os, statistics, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import ytmarket as y

def parse_tab(h, kind):
    d = y.initial_data(h); out = []
    if kind == 'shorts':
        for s in y.find(d, 'shortsLockupViewModel'):
            t = s.get('accessibilityText', '')
            m = re.match(r'(.*), ([\d.,]+(?:万|億)?)\s*回視聴', t)
            vid = s.get('onTap', {}).get('innertubeCommand', {}).get('reelWatchEndpoint', {}).get('videoId')
            if m and vid: out.append(dict(id=vid, title=m.group(1), views=y.num(m.group(2)), days=None, sec=30, kind='short'))
    else:
        for l in y.find(d, 'lockupViewModel'):
            s = json.dumps(l, ensure_ascii=False)
            c = re.findall(r'"content": "([^"]{1,200})"', s)
            if not c: continue
            views = next((y.num(x) for x in c[1:4] if re.fullmatch(r'[\d.,]+(万|億)?(\s*回視聴)?', x)), None)
            days = next((y.days_ago(x) for x in c[1:5] if re.search(r'前$', x)), None)
            dur = re.search(r'"text": "(\d+:\d\d(?::\d\d)?)"', s)
            out.append(dict(id=l.get('contentId'), title=c[0], views=views, days=days, sec=y.secs(dur.group(1)) if dur else None, kind='long'))
    return [v for v in out if v['views']]

FEATS = [
    ('数字が入っている', r'\d|[一二三四五六七八九十百千万億兆]+(匹|人|体|倍|秒|分|年|個|頭|m|km)'),
    ('大きな数字（100以上・万・億）', r'\d{3,}|\d+万|\d+億|兆|百万|千万'),
    ('vs・対決', r'vs|VS|ＶＳ|対決|どっちが|戦ったら|勝つ'),
    ('疑問形（？）', r'[?？]'),
    ('もしも・仮定', r'もし|たら[?？、]|だったら|したら'),
    ('ランキング・〇選', r'ランキング|TOP|\d+選'),
    ('【】で始まる', r'^【'),
    ('感情・煽りの言葉', r'ヤバ|やば|衝撃|まさか|ありえない|怖すぎ|驚愕|閲覧注意|地獄|最悪|絶望'),
    ('結果を言い切る（〜だった・〜した結果）', r'結果|だった|判明|正体'),
    ('「実は」「本当は」', r'実は|本当は|本当に'),
    ('人や動物が主語', r'人間|人類|ゴリラ|ゾウ|クマ|熊|ライオン|サメ|犬|猫|虫|アリ|生物|動物'),
]

def feat(title):
    return {name: bool(re.search(rx, title, re.I)) for name, rx in FEATS}

def sheet(vs, path):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 18)
    W, H = (320, 180) if vs and vs[0]['kind'] == 'long' else (180, 320)
    cols = 6; rows = (len(vs) + cols - 1) // cols
    img = Image.new('RGB', (cols * W, rows * (H + 50)), (20, 20, 20)); dr = ImageDraw.Draw(img)
    for i, v in enumerate(vs):
        x, yy = (i % cols) * W, (i // cols) * (H + 50)
        try:
            url = 'https://i.ytimg.com/vi/%s/%s' % (v['id'], 'hqdefault.jpg' if v['kind'] == 'long' else 'frame0.jpg')
            th = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=15).read())).convert('RGB')
            th = th.resize((W, int(th.height * W / th.width)))
            if th.height > H: th = th.crop((0, (th.height - H) // 2, W, (th.height - H) // 2 + H))
            img.paste(th, (x, yy))
        except Exception: pass
        col = (90, 230, 120) if v['rel'] >= 2.5 else (240, 90, 90) if v['rel'] <= 0.5 else (200, 200, 200)
        dr.text((x + 4, yy + H + 2), '×%.1f  %s回' % (v['rel'], f"{v['views']:,}"), fill=col, font=font)
        dr.text((x + 4, yy + H + 24), v['title'][:16], fill=(220, 220, 220), font=font)
    img.save(path, quality=85)

if __name__ == '__main__':
    allv = []; os.makedirs('sheets', exist_ok=True)
    for cid in sys.argv[1:]:
        base = 'https://www.youtube.com/channel/' + cid
        top = y.get(base); nm = re.search(r'<meta property="og:title" content="([^"]+)"', top)
        name = nm.group(1) if nm else cid
        subs = y.subs_for([cid])[cid]
        for kind, tab in [('long', '/videos'), ('shorts', '/shorts')]:
            vs = parse_tab(y.get(base + tab), kind)
            vs = [v for v in vs if v['days'] is None or v['days'] >= 7]
            if kind == 'shorts' and len(vs) > 3: vs = vs[3:]  # ショートは日付が取れないので、新しい3本を除く
            if len(vs) < 8: continue
            m = statistics.median(v['views'] for v in vs)
            for v in vs:
                v.update(channel=name, cid=cid, subs=subs, rel=v['views'] / m, med=m, **{'f_' + k: b for k, b in feat(v['title']).items()})
            vs.sort(key=lambda v: -v['rel'])
            sheet(vs[:12] + vs[-12:] if len(vs) > 24 else vs, 'sheets/%s_%s.jpg' % (re.sub(r'\W', '', name)[:20] or cid, kind))
            allv += vs
            print(name, kind, len(vs), 'median', int(m), file=sys.stderr)
            time.sleep(1.5)
    json.dump(allv, open('ytcompare.json', 'w'), ensure_ascii=False, indent=1)
    L = ['# 伸びた動画 vs 伸びなかった動画（同じチャンネルの中で比べる）', '',
         '倍率＝その動画の再生 ÷ 同じチャンネルの中央値。伸びた＝2.5倍以上、伸びなかった＝0.5倍以下。', '',
         'チャンネル：' + '・'.join(sorted({v['channel'] for v in allv})), '']
    for kind in ['long', 'short']:
        vs = [v for v in allv if v['kind'] == kind]
        hit = [v for v in vs if v['rel'] >= 2.5]; flop = [v for v in vs if v['rel'] <= 0.5]
        if not hit or not flop: continue
        L += ['## %s（伸びた %d本／伸びなかった %d本）' % ('長い動画' if kind == 'long' else 'ショート', len(hit), len(flop)), '',
              '| 特徴 | 伸びた動画で | 伸びなかった動画で | 差 |', '|---|---|---|---|']
        rows = []
        for name, _ in FEATS:
            a = sum(v['f_' + name] for v in hit) / len(hit); b = sum(v['f_' + name] for v in flop) / len(flop)
            rows.append((a - b, '| %s | %d%% | %d%% | %+d |' % (name, a * 100, b * 100, (a - b) * 100)))
        L += [r for _, r in sorted(rows, reverse=True)]
        ta = statistics.median(len(v['title']) for v in hit); tb = statistics.median(len(v['title']) for v in flop)
        L.append('| タイトルの長さ（中央値） | %d字 | %d字 | |' % (ta, tb))
        if kind == 'long':
            sa = statistics.median(v['sec'] or 0 for v in hit); sb = statistics.median(v['sec'] or 0 for v in flop)
            L.append('| 動画の長さ（中央値） | %d分%02d秒 | %d分%02d秒 | |' % (sa // 60, sa % 60, sb // 60, sb % 60))
        L += ['', '### 伸びたタイトルの例', ''] + ['- ×%.1f %s（%s）' % (v['rel'], v['title'], v['channel']) for v in sorted(hit, key=lambda v: -v['rel'])[:25]]
        L += ['', '### 伸びなかったタイトルの例', ''] + ['- ×%.2f %s（%s）' % (v['rel'], v['title'], v['channel']) for v in sorted(flop, key=lambda v: v['rel'])[:25]]
        L.append('')
    open('ytcompare_report.md', 'w').write('\n'.join(L) + '\n')
    print('done', len(allv), file=sys.stderr)
