import sys, json; sys.argv=['x','main']; import mscn as M, prnd as R
P, total = M.plan(); k, fn, pre, off, Tt = [p for p in P if p[0]=='leg2'][0]
a, b = int(round(off*30)), int(round((off+Tt)*30)); json.dump([a,b], open('/home/claude/moon/seg.json','w'))
w = R.writer('/home/claude/moon/seg.mp4', M.W, M.H)
for i in range(a, b): gt=i/30; w.stdin.write(fn(gt-off, Tt, gt, pre).convert('RGB').tobytes())
w.stdin.close(); w.wait(); print('seg', a, b)
