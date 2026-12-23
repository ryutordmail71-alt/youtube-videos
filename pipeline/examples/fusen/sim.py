# 大小2つの風船をつないだときの空気の移動（単純化：理想ゴムの薄い球、P∝1/λ-1/λ^7、空気は縮まない）
import numpy as np, json
def P(l): return 1/l-1/l**7
def run(l1=1.8,l2=2.6,n=150,open_at=36):
    V=l1**3+l2**3; ls=[];x=l1; k=0.2
    for f in range(n):
        if f>=open_at:
            for _ in range(40):
                y=(V-x**3)**(1/3); dv=-k*(P(x)-P(y))/40; x=max(1.0,(x**3+dv)**(1/3))
        y=(V-x**3)**(1/3); ls.append((x,y))
    return ls
if __name__=='__main__':
    ls=run(); json.dump(ls,open('/home/claude/fusen/sim.json','w'))
    print(ls[0],ls[60],ls[100],ls[-1]); l=np.linspace(1,4,3001); print('peak',l[np.argmax(P(l))], 7**(1/6))
