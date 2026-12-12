import json
P=json.load(open('/home/claude/grp/main_plan.json')); D=json.load(open('/home/claude/grp/dur.json'))
sc={k:(off,Tt,pre) for k,off,Tt,pre in P['scenes']}
it=[]
for k,say,text in (('r2','つよっ！','強っ！'),('g1','はかってないの！？','測ってないの！？'),('res','にんげんすごっ！','人間すごっ！')):
    off,Tt,pre=sc[k]; it.append({'t':round(off+pre+D[k]+0.3,2),'say':say,'text':text})
so,st,_=sc['sting']; eo,et,_=sc['end']
json.dump({'mode':'resident','rpos':'right','bitrate':'1100k','items':it,'hide':[[0,so+st+0.2],[eo,eo+et+1]]},open('/home/claude/grp/reactions.json','w'),ensure_ascii=False)
print(it)
