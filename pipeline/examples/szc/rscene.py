import sys, zscn as M, prnd as R
k = sys.argv[1]; pre, off, Tt = M.SC[k]; f0 = int(round(off * 30)); f1 = int(round((off + Tt) * 30))
p = R.writer(f'/home/claude/szc/scene_{k}.mp4', 1920, 1080)
for i in range(f0, f1): p.stdin.write(M.frame(i / 30).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print(f0, f1)
