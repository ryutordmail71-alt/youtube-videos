#!/usr/bin/env python3
"""YouTube 全体（他チャンネル）の「いま伸びている動画」を集めて、型ごとに比べる。

使い方:
  python3 pipeline/ytmarket.py [検索語 ...]      # 省略時は DEFAULT_Q
出力:
  ytmarket.json（集めた動画すべて）と ytmarket_report.md（型ごとのまとめ）をカレントに保存

やり方:
  - YouTube の検索結果ページ（ログインなし）を「視聴回数順」×「今月／今年のアップロード」で取る。
  - 各動画のチャンネルページから登録者数を取り、「再生数 ÷ 登録者数」（＝チャンネルの大きさに対してどれだけ伸びたか）を出す。
  - タイトルから型（vs対決・ランキング・もしも・都市伝説…）を分け、型ごとに中央値を比べる。
  大きいチャンネルほど再生が多いのは当たり前なので、主に「再生数 ÷ 登録者数」と、登録者10万人未満のチャンネルの数字を見る。
"""
import json, re, sys, time, statistics, urllib.parse, urllib.request

DEFAULT_Q = ['雑学', '都市伝説', '怖い話', '心霊', '最強生物', 'どっちが強い', 'vs 戦ったら', 'もしも', 'ランキング 怖い',
             '深海', '宇宙 怖い', '人体 不思議', '危険生物', '動物 雑学', '検証 実験', '未解決 謎', '古代 謎', '絶滅',
             '世界一', '比較 大きさ', 'シミュレーション', 'お金 雑学', '歴史 雑学', '食べ物 雑学', '乗り物 世界一']
FILTERS = {'今月': 'CAMSBAgEEAE%3D', '今年': 'CAMSBAgFEAE%3D'}  # 視聴回数順 + アップロード日 + 動画
UA = {'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'ja-JP,ja;q=0.9'}

def get(url):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).read().decode('utf-8', 'ignore')
        except Exception as e:
            time.sleep(5 * (i + 1))
    return ''

def initial_data(h):
    m = re.search(r'var ytInitialData = (\{.*?\});</script>', h)
    return json.loads(m.group(1)) if m else {}

def find(o, key):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key: yield v
            else: yield from find(v, key)
    elif isinstance(o, list):
        for v in o: yield from find(v, key)

def num(s):
    s = (s or '').replace(',', '')
    m = re.search(r'([\d.]+)\s*(万|億|K|M)?', s)
    if not m: return None
    v = float(m.group(1)); u = m.group(2)
    return int(v * {'万': 1e4, '億': 1e8, 'K': 1e3, 'M': 1e6}.get(u, 1))

def days_ago(s):
    m = re.search(r'(\d+)\s*(秒|分|時間|日|週間|か月|ヶ月|年)', s or '')
    if not m: return None
    n = int(m.group(1)); u = m.group(2)
    return n * {'秒': 1/86400, '分': 1/1440, '時間': 1/24, '日': 1, '週間': 7, 'か月': 30, 'ヶ月': 30, '年': 365}[u]

def secs(s):
    p = [int(x) for x in (s or '0').split(':') if x.isdigit()]
    t = 0
    for x in p: t = t * 60 + x
    return t

FORMATS = [  # 上から順に最初に当たったもの
    ('vs対決', r'vs|ＶＳ|VS|対決|どっちが強い|戦ったら|勝つのは|何匹|何人いれば|何体'),
    ('ランキング', r'ランキング|TOP\s*\d|トップ\d|\d+選|ベスト\d'),
    ('もしも・仮定', r'もしも|もし|だったら|したら|なったら|すると'),
    ('都市伝説・心霊', r'都市伝説|心霊|怪談|怖い話|呪|幽霊|怪異|ネット怪談|洒落怖'),
    ('謎・未解決', r'謎|未解決|ミステリー|正体|説明できない'),
    ('検証・実験', r'検証|実験|試して|やってみた|本当に'),
    ('数字の問い', r'何秒|何分|何倍|何km|何年|何日|いくら|どのくらい|何回'),
    ('比較', r'比較|大きさ|比べ'),
]
def fmt(title):
    for name, rx in FORMATS:
        if re.search(rx, title, re.I): return name
    return 'その他（解説など）'

def collect(qs):
    vids = {}
    for q in qs:
        for fname, sp in FILTERS.items():
            h = get('https://www.youtube.com/results?search_query=' + urllib.parse.quote(q) + '&sp=' + sp)
            for v in find(initial_data(h), 'videoRenderer'):
                vid = v.get('videoId')
                if not vid or vid in vids: continue
                title = ''.join(r.get('text', '') for r in v.get('title', {}).get('runs', []))
                own = (v.get('ownerText') or {}).get('runs', [{}])[0]
                cid = own.get('navigationEndpoint', {}).get('browseEndpoint', {}).get('browseId')
                vids[vid] = dict(id=vid, q=q, window=fname, title=title, channel=own.get('text', ''), cid=cid,
                                 views=num((v.get('viewCountText') or {}).get('simpleText')),
                                 days=days_ago((v.get('publishedTimeText') or {}).get('simpleText')),
                                 sec=secs((v.get('lengthText') or {}).get('simpleText')))
            print(q, fname, len(vids), file=sys.stderr)
            time.sleep(1.5)
    return list(vids.values())

def subs_for(cids):
    out = {}
    for cid in cids:
        h = get('https://www.youtube.com/channel/' + cid)
        m = re.search(r'チャンネル登録者数\s*([\d.,]+\s*(?:万|億)?)人', h) or re.search(r'"([\d.,]+\s*(?:万|億|K|M)?)\s*(?:人|subscribers)', h)
        out[cid] = num(m.group(1)) if m else None
        time.sleep(1.2)
    return out

def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None

def report(vs):
    L = ['# YouTube 全体で伸びている動画の型（他チャンネルのデータ）', '',
         '検索：%s' % '・'.join(sorted({v['q'] for v in vs})), '',
         '「伸び率」＝再生数 ÷ 登録者数。1.0 なら登録者と同じ数だけ見られた。チャンネルの大きさの差をならして型を比べるための数字。', '']
    for label, cond in [('すべて', lambda v: True), ('登録者10万人未満のチャンネル', lambda v: v.get('subs') and v['subs'] < 1e5)]:
        for kind, kc in [('長い動画（1分超）', lambda v: v['sec'] > 60), ('ショート（1分以下）', lambda v: 0 < v['sec'] <= 60)]:
            sub = [v for v in vs if cond(v) and kc(v) and v['views']]
            if not sub: continue
            L += ['## %s・%s（%d本）' % (label, kind, len(sub)), '', '| 型 | 本数 | 再生の中央値 | 伸び率の中央値 | 1日あたり再生の中央値 |', '|---|---|---|---|---|']
            groups = {}
            for v in sub: groups.setdefault(v['fmt'], []).append(v)
            rows = sorted(groups.items(), key=lambda kv: -(med([x.get('ratio') for x in kv[1]]) or 0))
            for name, g in rows:
                r = med([x.get('ratio') for x in g]); pd = med([x['views'] / max(x['days'] or 1, 1) for x in g])
                L.append('| %s | %d | %s | %s | %s |' % (name, len(g), f"{int(med([x['views'] for x in g])):,}",
                         ('%.2f' % r) if r is not None else '-', f'{int(pd):,}'))
            L.append('')
    L += ['## 小さいチャンネル（10万人未満）で伸び率が高い動画 上位40', '', '| 伸び率 | 再生 | 登録者 | 型 | タイトル |', '|---|---|---|---|---|']
    top = sorted([v for v in vs if v.get('ratio') and v['subs'] < 1e5], key=lambda v: -v['ratio'])[:40]
    for v in top:
        L.append('| %.1f | %s | %s | %s | %s |' % (v['ratio'], f"{v['views']:,}", f"{v['subs']:,}", v['fmt'], v['title'].replace('|', '／')[:70]))
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    vs = collect(sys.argv[1:] or DEFAULT_Q)
    cids = sorted({v['cid'] for v in vs if v['cid']})
    print('channels', len(cids), file=sys.stderr)
    subs = subs_for(cids)
    for v in vs:
        v['fmt'] = fmt(v['title']); v['subs'] = subs.get(v['cid'])
        v['ratio'] = (v['views'] / v['subs']) if v['views'] and v['subs'] else None
    json.dump(vs, open('ytmarket.json', 'w'), ensure_ascii=False, indent=1)
    open('ytmarket_report.md', 'w').write(report(vs))
    print('done', len(vs), file=sys.stderr)
