"""镜头表（docs/砂岩星球/打磨/镜头.json）没站过的地方：能走的线（台阶、楼台也算，梯子和凉沟不算）每 60 格站一次，镜头和已有的差得远才拍，拍完给 整面土.py 量。
漏拍.py 输出夹 [漏62 …]      不写编号就全拍，约八十屏、三分钟，放后台跑；拍不了的会说"""
import sys, json; from pathlib import Path
sys.dont_write_bytecode = True; 参 = sys.argv[1:]; sys.argv = ['x']; H = Path(__file__).resolve().parents[1] / '把关'; sys.path.insert(0, str(H)); import 打磨 as M
V, _, G = M.book(); G = dict(G); G.setdefault('veil', {'rect': [0, -9e9, 0, 0], 'free': [-9e9, -9e9]})          # 凉沟的镜头数据改过，这里只拍沟以外的
J = json.loads(M.J.read_text()); J = J if isinstance(J, list) else next(v for v in J.values() if isinstance(v, list)); 有 = [q['镜头'] for q in J if '屋' not in q]; 漏 = []
for b in M.fresh.blocks(True):
    if 'lg' in b['id']: continue
    for p in M.fresh.walk(b['id'], True)['paths']:
        if p['kind'] == 'ladder': continue
        for (x0, y0), (x1, y1) in zip(p['points'], p['points'][1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) // 60))
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n + b['at'][0]), round(y0 + (y1 - y0) * i / n + b['at'][1]); c = M.cam(V, G, x, y)
                if not any(abs(c[0] - e[0]) < 200 and abs(c[1] - e[1]) < 80 for e in 有 + [o['镜头'] for o in 漏]): 漏.append(dict(号=f"漏{len(漏) + 1:02d}_{b['id'][5:]}_{x}_{y}", 脚=[x, y], 镜头=c))
out = 参[0]; Path(out).mkdir(parents=True, exist_ok=True); print('漏', len(漏), '屏')
for q in 漏:
    if 参[1:] and q['号'].split('_')[0] not in 参[1:]: continue
    try: M.shoot(q, out)
    except Exception as e: print('拍不了', q['号'], type(e).__name__)
