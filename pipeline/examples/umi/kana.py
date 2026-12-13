import json, urllib.request, urllib.parse, sys
from lines import lines
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for i, L in enumerate(lines):
    q = json.loads(op.open(urllib.request.Request(f'http://127.0.0.1:50021/audio_query?text={urllib.parse.quote(L["say"])}&speaker={L["spk"]}', method='POST')).read())
    print(i, L['say'], '→', q['kana'])
