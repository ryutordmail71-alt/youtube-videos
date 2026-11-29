"""アルゴリズム目線の「需要」さがし（ユーザー指示 2026-11-29）
YouTube の検索候補（実際にみんなが打っている言葉）と、Google トレンド（日本の急上昇）から、ネタの候補を集めて点数をつける。
使い方：python3 demand.py [種の言葉 ...]   → demand_report.md を書き出す
点数の考え方：
- YouTube の検索候補に「早い順位で」「いろいろな言い方で」何度も出てくる言葉ほど、検索されている＝需要がある。
- Google トレンドの急上昇は「いまの話題」。チャンネルの型（実データ・都市伝説・もしも）で扱えて、実在の事件・人物・災害の被害でないものだけ使う。
- 点数が高くても、ルール（CLAUDE.md：グロなし・実在の事件や人物なし・巨人なし・危険な手順なし）に合わないものは使わない。
"""
import json, re, subprocess, sys, time, urllib.parse, collections, xml.etree.ElementTree as ET
SEEDS = sys.argv[1:] or ['都市伝説', '怖い話', '心霊', 'もしも', 'もしも地球', '雑学', '世界一', '深海', '宇宙 怖い', 'UMA', 'ランキング 怖い', '実験してみた', 'vs どっちが強い']
KANA = list('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわ')
def fetch(url):
    time.sleep(0.4)
    return subprocess.run(['curl', '-s', '-m', '15', url], capture_output=True, text=True).stdout
def suggest(q):
    r = fetch('https://suggestqueries.google.com/complete/search?' + urllib.parse.urlencode({'client': 'firefox', 'ds': 'yt', 'hl': 'ja', 'gl': 'JP', 'q': q}))
    try: return json.loads(r)[1]
    except Exception: return []
score = collections.Counter(); seen_in = collections.defaultdict(set)
for seed in SEEDS:
    for ext in [''] + [' ' + k for k in KANA]:
        for rank, s in enumerate(suggest(seed + ext)):
            s = s.strip()
            if s == seed: continue
            score[s] += (10 - min(rank, 9)); seen_in[s].add(seed)
    print('done', seed, flush=True)
trend = []
try:
    x = ET.fromstring(fetch('https://trends.google.com/trending/rss?geo=JP'))
    ns = {'ht': 'https://trends.google.com/trending/rss'}
    for it in x.iter('item'):
        trend.append((it.findtext('title'), it.findtext('ht:approx_traffic', namespaces=ns) or ''))
except Exception as e: print('trend fail', e)
# 種の言葉ごとに上位を出す
out = ['# 需要レポート（YouTube 検索候補＋Google トレンド）', f'作成：{time.strftime("%Y-%m-%d %H:%M")}', '',
       '点数＝YouTube の検索候補に出た回数と順位（高いほど検索されている）。人の名前・事件・ゲーム実況・番組名などは、ネタにするときに除く。', '']
for seed in SEEDS:
    items = [(s, score[s]) for s in score if seed in seen_in[s]]
    items.sort(key=lambda a: -a[1])
    out.append(f'## 「{seed}」でよく検索されている言葉'); out += [f'- {s}（{v}）' for s, v in items[:25]]; out.append('')
out.append('## 日本の急上昇（Google トレンド・いまの話題）'); out += [f'- {t}（{a}）' for t, a in trend[:20]]
open('demand_report.md', 'w').write('\n'.join(out)); print('wrote demand_report.md')
