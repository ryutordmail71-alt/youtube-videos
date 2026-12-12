import sys,json,urllib.request,urllib.parse,importlib.util,re
src=open(sys.argv[1]).read()
says=re.findall(r"say='([^']*)'",src)
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for s in says:
    q=json.loads(op.open(urllib.request.Request('http://127.0.0.1:50021/audio_query?text='+urllib.parse.quote(s)+'&speaker=13',method='POST')).read())
    print(s,' → ',q['kana'])
