"""前景有没有淡到一半停住的（作者看着就是个半透明的鬼影）：沿能走的路（步道、板子、台阶、梯子）每 20 格算一次镜头，列出这时在画面里、露几成又不是 0 也不是 1 的前景。leave 的是整件挪出画面，不淡，加 --挪 才列。
  python3 -B tools/fade_check.py [--挪]      几秒钟"""
import sys,json; from pathlib import Path; from collections import defaultdict
R=Path(__file__).resolve().parents[1]; H=R/'../云/tools/sand_town/把关'; sys.path[:0]=[str(R/'tools'),str(H)]; MOVE='--挪' in sys.argv; sys.argv=['x']; sys.dont_write_bytecode=True
import 连着走 as L, fresh
V,P,G=L.M.book()
s=lambda a,b,v:(lambda t:t*t*(3-2*t))(min(1,max(0,(v-a)/(b-a))))
W=[w for w in json.load(open(R/'data/maps/sand_jing.json'))['wide'] if 'fade_y' in w and 'with' not in w and w.get('look')!='old']
pts=set()
for b in fresh.blocks(True):
    for l in fresh.walk(b['id'],True)['paths']:
        q=[(x+b['at'][0],y+b['at'][1]) for x,y in l['points']]
        for a,c in zip(q,q[1:]):
            k=max(1,int(max(abs(a[0]-c[0]),abs(a[1]-c[1]))//20)+1)
            for i in range(k+1): pts.add((round(a[0]+(c[0]-a[0])*i/k),round(a[1]+(c[1]-a[1])*i/k),l['kind']))
out=defaultdict(list); n=0
for x,y,kind in pts:
    X,Y=L.镜(V,G,x,y); n+=1
    for w in W:
        f=w['fade_y']; a=s(f[0],f[1],Y)*(1-s(f[2],f[3],Y))
        if not .02<a<.98: continue
        sx=w['at'][0]-w['ref']-(X-w['ref'])*w['speed']; sy=w['at'][1]-Y
        if sx+w['size'][0]>0 and sx<480 and (w.get('flat',[0,0])!=[False,False] or sy<270 and sy+w['size'][1]>0): out[Path(w['pic']).stem,'leave' in w].append((X,Y,round(a,2),kind))
out = {k: v for k, v in out.items() if MOVE or not k[1]}
print(n, '个落脚处；', '没有停在半透明上的' if not any(not k[1] for k in out) else '有停在半透明上的')
for (k, lv), v in sorted(out.items(), key=lambda q: q[0][1]):
    v = sorted(set(v)); print('  挪' if lv else '  淡', k, [w['fade_y'] for w in W if Path(w['pic']).stem == k], len(v), '处（镜头 x、y、露几成、在什么上）', v[:4])
