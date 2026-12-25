"""屋里的前景普查和看图：每间屋一屏，她在屋里、镜头照 town.gd 的 lean() 往屋子正中收，屋外照 indoor.gd 压暗。直接拍 cloud_steam 现在的图。
  python3 -W ignore -B 看屋里.py 普查 [新] 起 止            三十一间，凉了的窑拍三处，一共 33 屏
  python3 -W ignore -B 看屋里.py 看 图.png noon|evening|morning 新|旧 屋…     屋写名字（缸婆家）、名字@门（站在门口）
新的前景在 art/sand_town/前景/屋里新/位置.json：图、屋、at（镇坐标，她站在屋子正中时的左上角）、speed。画在压暗那层的上头。"""
import sys, json, os; from pathlib import Path; 令 = sys.argv[1:]; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / '把关'), str(H.parents[3] / 'cloud_steam/tools')]; sys.argv = ['x']; sys.dont_write_bytecode = True
import numpy as np; from PIL import Image, ImageDraw, ImageFont; import 打磨 as D, 打磨_屋里 as W, fresh; from scipy import ndimage as ND
游 = H.parents[3] / 'cloud_steam'; 夹 = H.parents[2] / 'art/sand_town/前景/屋里新'; 字 = lambda n: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)
源 = Path(W.__file__).read_text(); 源 = 源[源.index('def 拍('):源.index("if __name__ == '__main__'")]
for a, b in (("def 拍(号, 换=None, 人=False, 章鱼=True):", "def 拍(q, 换=None, 人=False, 章鱼=True, 段='noon'):"), ("    q = next(q for q in json.loads(J.read_text())['镜头'] if q['号'] == 号); ", "    "), ("'--newlook', '--进屋']", "'--newlook', '--进屋', '--时段', 段]"), ("I.open(f).convert('RGBA'); r =", "_读(f); r =")): assert a in 源, a; 源 = 源.replace(a, b)
def _读(f):
    for k in range(8):
        try: return Image.open(f).convert('RGBA')
        except Exception:      # 别的会话正在重写这张：等一下再读
            import time; time.sleep(1.5)
    return Image.open(f).convert('RGBA')
W._读 = _读; exec(源, W.__dict__); V, P, G = D.book(); 位 = {b['id']: b['at'] for b in fresh.blocks(True)}; 屋 = {}
for b in fresh.blocks(True):
    if '@' in b['id']: continue
    for h in fresh.walk(b['id'], True).get('houses', []):
        ox, oy = b['at']; r = h['rooms']; 框 = [min(q[0] for q in r) + ox, min(q[1] for q in r) + oy, max(q[2] for q in r) + ox, max(q[3] for q in r) + oy]; 门 = [[x + ox, y + oy] for x, y in h.get('doors', [[h.get('enter', 0), r[0][3]]])]; 名 = {'gang': {'sand_qu_s2': '大缸茶铺'}.get(b['id'], h['name'])}.get(h['id'], h['name'])
        屋[名] = dict(块=b['id'], 栋=h['id'], 框=框, 门=门, 里=bool(h.get('inner')), at=[h['at'][0] + ox, h['at'][1] + oy], 梯=[[p['points'][0][0] + ox, min(q[1] for q in p['points']) + oy, max(q[1] for q in p['points']) + oy] for p in fresh.walk(b['id'], True)['paths'] if p['kind'] == 'ladder' and p.get('house') == h['id']])
站 = []
for n in 屋: 站 += [n + '@0.15', n + '@0.5', n + '@0.85'] if n == '凉了的窑' else [n]
暗 = {'noon': (.27, .2, .155), 'morning': (.27, .2, .155), 'evening': (.34, .255, .2)}; 绿 = {'noon': (.19, .24, .16), 'morning': (.19, .24, .16), 'evening': (.32, .28, .16)}; 软 = {'淘渠人家': .55, '泉眼洞': .6, '凉了的窑': .8}
import 连着走 as L; from types import SimpleNamespace as _N
def _她(x, y):
    a, u, v = L.人(None, {'脚': (x, y)}, P); return a, round(u), round(v)
def 落(x, l, t, r, b, h, k):      # 脚底：屋子范围里最低的那条路（窑里的地是斜的）
    if k == '门': return round(h['门'][0][1])
    Y = [p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for L in P for p, q in zip(L, L[1:]) if p[0] != q[0] and min(p[0], q[0]) <= x <= max(p[0], q[0])]; Y = [v for v in Y if t + 20 < v <= b + 6]; return round(max(Y)) if Y else round(b)
def 站位(n):
    名, _, k = n.partition('@'); h = 屋[名]; 楼 = k == '楼'; k = .5 if 楼 else k; l, t, r, b = h['框']; x = h['门'][0][0] if k == '门' else l + (r - l) * float(k or .5); x = round(min(max(x, l + 14), r - 14)); y = 落(x, l, t, r, b, h, k) - 68 * 楼
    cx, cy = D.cam(V, G, x, y); cx = x - 200 if not h['里'] else cx; 正 = (l + r) / 2 - 240
    if r - l < 480: cx = round(cx + (正 - cx) * .55); 正 = 正 if r - l < 480 else cx
    return h, x, y, cx, cy, 正
def 屏(n, 段='noon', 新=False, 全亮=False):
    h, x, y, cx, cy, 正 = 站位(n); 名 = n.split('@')[0]; q = {'镜头': (cx, cy), '脚': (x, y), '屋': f"{h['块']}/{h['栋']}"}; im, 谁, 名们 = W.拍(q, 人=True, 章鱼=False, 段=段); a = np.array(im).astype(float); 底 = 游 / f"art/newlook/areas/{h['块']}/houses/{h['栋']}"
    室 = 底 / '室内.png'; 室 = 室 if 室.exists() else Path(str(室).replace('art/newlook/', 'art/')); 里 = np.zeros((270, 480), bool); m = np.array(_读(室))[..., 3] > 127
    def 贴(o, m, x0, y0): xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + m.shape[1], 480), min(y0 + m.shape[0], 270); o[ya:yb, xa:xb] = m[ya - y0:yb - y0, xa - x0:xb - x0] if xa < xb and ya < yb else 0; return o
    贴(里, m, round(h['at'][0] - cx), round(h['at'][1] - cy)); 前 = np.isin(谁, [i for i, (p, *_) in enumerate(名们) if '/jing/前/' in p]); 人 = np.isin(谁, [i for i, (p, *_) in enumerate(名们) if p == '?']) & 里
    if h['里']:      # 凉沟四间：前墙是屋里的一圈框，画在她前面
        f = np.array(_读(底 / '前墙.png' if (底 / '前墙.png').exists() else 室)); 框图 = 贴(np.zeros((270, 480, 4), np.uint8), f, round(h['at'][0] - cx), round(h['at'][1] - cy)); 框 = 框图[..., 3] > 127; a[框] = 框图[框][:, :3]; 前 |= 框
    暗色 = np.array((绿 if h['里'] else 暗)[段]); 暗色 = 1 - (1 - 暗色) * 软.get(名, 1.)
    if not 全亮: a[~里] *= 暗色
    她图, u, v = _她(x, y); 层 = 贴(np.zeros((270, 480, 4), np.uint8), 她图, round(u - cx), round(v - cy)); 她 = 层[..., 3] > 127; 露 = 她 & ~前 if h['里'] else 她; a[露] = 层[露][:, :3] * .93      # 屋里她也跟着暗一点
    旧前 = 前.copy(); 新前 = np.zeros((270, 480), bool)
    if 新 and (夹 / '位置.json').exists():
        for k in json.loads((夹 / '位置.json').read_text())['件']:
            if k['屋'] != 名: continue
            f = 夹 / k['图']; f = f.with_name(f.stem + '_傍晚.png') if 段 == 'evening' and f.with_name(f.stem + '_傍晚.png').exists() else f; g = np.array(_读(f)); g[..., :3] = (g[..., :3] * np.array(k.get('晚色', [1, 1, 1]) if 段 == 'evening' else [1, 1, 1])).astype(np.uint8); 层 = 贴(np.zeros((270, 480, 4), np.uint8), g, round(k['at'][0] - cx - (cx - 正) * (k.get('speed', 1.) - 1)), round(k['at'][1] - cy)); mm = 层[..., 3] > 127; a[mm] = 层[mm][:, :3]; 新前 |= mm
    return dict(全=Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 里=里, 前=旧前, 新=新前, 她=她, 人=人, 门=[[p[0] - cx, p[1] - cy] for p in h['门']], 梯=[[p[0] - cx, p[1] - cy, p[2] - cy] for p in h['梯']], 镜=(cx, cy), 脚=(x, y), 名=n)
def 量(r):
    m = r['前'] | r['新']; 里 = r['里']; a = np.array(r['全']).astype(int); g = a.sum(2); 平 = (ND.maximum_filter(g, 13) - ND.minimum_filter(g, 13) < 30) & (ND.minimum_filter(m.astype(int), 13) > 0); 平 = ND.binary_dilation(平, np.ones((13, 13))) & m
    门挡 = max([float(m[max(0, round(y) - 40):max(1, round(y)), max(0, round(x) - 9):round(x) + 9].mean()) if 0 < x < 480 and 0 < y else 0 for x, y in r['门']] + [0]); 梯挡 = max([float(m[max(0, round(t)):max(1, min(270, round(b))), max(0, round(x) - 5):round(x) + 5].mean()) if 0 < x < 480 and b > 0 and t < 270 else 0 for x, t, b in r['梯']] + [0]); 比 = lambda s: float((m & s).sum() / max(1, s.sum()))
    return dict(占=float(m.mean()), 屋里占=float((m & 里).sum() / max(1, 里.sum())), 平=float(平.sum() / max(1, m.sum())), 她=比(r['她']), 主人=比(r['人']), 门=门挡 if m.any() else 0, 梯=梯挡 if m.any() else 0, 屋=float(里.mean()))
if __name__ == '__main__' and 令[0] == '普查':
    新 = '新' in 令; a, b = [int(k) for k in 令 if k.isdigit()]; 出 = 夹 / '看'; 出.mkdir(parents=True, exist_ok=True); f = 出 / f"普查_{'改后' if 新 else '改前'}"; 表 = json.loads(Path(f'{f}.json').read_text()) if a else {}; o = Image.open(f'{f}.png') if a else Image.new('RGB', (4 * 484, 9 * 290), (24, 20, 18)); d = ImageDraw.Draw(o)
    for i in range(a, min(b, len(站))):
        r = 屏(站[i], 新=新); q = 量(r); 表[站[i]] = q; x, y = i % 4 * 484, i // 4 * 290; o.paste(r['全'], (x, y + 18)); d.rectangle((x, y, x + 483, y + 17), fill=(24, 20, 18)); d.text((x + 3, y + 2), f"{i} {站[i]}  占{q['占']:.0%} 平{q['平']:.0%} 她{q['她']:.0%} 主人{q['主人']:.0%} 门{q['门']:.0%} 梯{q['梯']:.0%}", font=字(13), fill='white')
        for px, py in r['门']: d.rectangle((x + px - 2, y + 18 + py, x + px + 2, y + 18 + py + 3), fill=(255, 220, 60))
        print(i, 站[i], {k: round(v, 2) for k, v in q.items()}, '人' if r['人'].any() else '')
    o.save(f'{f}.png'); Path(f'{f}.json').write_text(json.dumps(表, ensure_ascii=False))
if __name__ == '__main__' and 令[0] == '看':
    ns = 令[4:]; o = Image.new('RGB', (1926, -(-len(ns) // 2) * 558), (24, 20, 18)); d = ImageDraw.Draw(o)
    for k, n in enumerate(ns): r = 屏(n, 令[2], 令[3] == '新'); q = 量(r); o.paste(r['全'].resize((960, 540), 0), (k % 2 * 966, k // 2 * 558 + 18)); d.text((k % 2 * 966 + 3, k // 2 * 558 + 2), f"{n} 镜{r['镜']} 占{q['占']:.0%} 平{q['平']:.0%} 她{q['她']:.0%} 主人{q['主人']:.0%} 门{[round(p[0]) for p in r['门']]} 梯{[round(p[0]) for p in r['梯']]}", font=字(13), fill='white')
    o.save(令[1])
