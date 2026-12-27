"""暗渠的前景普查和看图，照 看镇上.py 那套。格号：上00～18 = 上层那条路、下00～18 = 水边那条路（都是 x = 880 + 240×号），中0～2 = 中层三个台。
  python3 -W ignore -B 看暗渠.py 普查 [新] 起 止        起止是总号 0～41（上 0～18、下 19～37、中 38～40）
  python3 -W ignore -B 看暗渠.py 看 图.png noon 新|旧 格…     放大看几格，格写 上03 / 下12 / x,y
  python3 -W ignore -B 看暗渠.py 走                     她一路走过去每一件挡多少
待画的在 art/sand_town/前景/暗渠新/位置.json。"""
import sys, json; from pathlib import Path; 令 = sys.argv[1:]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.argv = ['x']
import 看镇上 as K; import numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as ND
夹 = K.夹 = H.parents[2] / 'art/sand_town/前景/暗渠新'; 源 = K.__dict__
上 = [(880, -1540), (4120, -1540), (4540, -1454), (4840, -1540), (5200, -1540)]; 下 = [(880, -1150), (4480, -1150), (4840, -1192), (5200, -1201)]
格 = {f'{n}{i:02}': (880 + 240 * i, round(float(np.interp(880 + 240 * i, *zip(*线))))) for n, 线 in (('上', 上), ('下', 下)) for i in range(19)} | {'中0': (2400, -1308), '中1': (2800, -1320), '中2': (3240, -1331)}; 名 = list(格)
def 屏(n, 时段='noon', 新=False, 镜=None): return K.屏(格[n] if n in 格 else tuple(map(int, n.split(','))), 时段, 新, 镜)
def 换路径():      # 看镇上.摆 里写的是 镇上新，这里换成暗渠新
    import inspect; s = inspect.getsource(K.摆).replace('镇上新', '暗渠新'); s += "\n    新的 = {q['pic']: 'res://planets/../art/sand_town/前景/暗渠新/' + K['换'][名(q)] for q in J['wide'] if 名(q) in K.get('换', {}) and not q.get('eve')}; [q.update({k: 新的[q[k]] for k in ('pic', 'with') if q.get(k) in 新的}) for q in J['wide']]\n"; exec(s, K.__dict__)
换路径()
if __name__ == '__main__' and 令[0] == '普查':
    新 = '新' in 令; a, b = [int(k) for k in 令 if k.isdigit()]; 出 = 夹 / '看'; 出.mkdir(parents=True, exist_ok=True); f = 出 / f"普查_{'改后' if 新 else '改前'}"; o = Image.open(f'{f}.png') if a else Image.new('RGB', (6 * 324, 7 * 202), (30, 26, 22)); 表 = json.loads(Path(f'{f}.json').read_text()) if a else {}; d = ImageDraw.Draw(o)
    for i in range(a, min(b, len(名))):
        n = 名[i]; r = 屏(n, 新=新); m, q = K.量(r); 表[n] = q | dict(脚=list(r['脚']), 镜=list(r['镜']), 亮=round(float(np.array(r['全'].convert('L'))[~m].mean()), 1), 前亮=round(float(np.array(r['全'].convert('L'))[m].mean()), 1) if m.any() else 0)
        p = np.full((270, 480, 3), (196, 180, 158), np.uint8); 人 = r['人']; p[人] = (214, 96, 70); p[m] = r['只'][m][:, :3]; p[人 & ~ND.binary_erosion(人) & m] = (255, 60, 60); x, y = i % 6 * 324, i // 6 * 202; o.paste(Image.fromarray(p).resize((320, 180), Image.BOX), (x, y + 18)); d.rectangle((x, y, x + 323, y + 17), fill=(30, 26, 22)); d.text((x + 3, y + 2), f"{n}  占{q['占']:.0%} 平{q['平']:.0%} 高{q['高']} 挡{q['挡人']:.0%}", font=K.字(12), fill='white'); r['全'].save(出 / f"_{'新' if 新 else '旧'}_{n}.png"); print(n, 表[n]['脚'], {k: round(v, 2) if isinstance(v, float) else v for k, v in 表[n].items() if k not in ('脚', '镜')})
    o.save(f'{f}.png'); Path(f'{f}.json').write_text(json.dumps(表, ensure_ascii=False))
if __name__ == '__main__' and 令[0] == '看':
    ns = 令[4:]; W = Image.new('RGB', (1926, -(-len(ns) // 2) * 556)); d = ImageDraw.Draw(W)
    for k, n in enumerate(ns): r = 屏(n, 令[2], 令[3] == '新'); m, q = K.量(r); W.paste(r['全'].resize((960, 540), 0), (k % 2 * 966, k // 2 * 556 + 16)); d.text((k % 2 * 966, k // 2 * 556 + 1), f"{n} 镜{r['镜']} 占{q['占']:.0%} 平{q['平']:.0%} 高{q['高']} 挡{q['挡人']:.0%}", font=K.字(12), fill='white')
    W.save(令[1])
if __name__ == '__main__' and 令[0] == '走':
    J = json.loads((夹 / '位置.json').read_text())['件']; 旧 = [q for q in json.loads((H.parents[3] / '云/planets/data/maps/sand_jing.json').read_text())['wide'] if q['pic'].split('/')[-1] in ('风蚀石.png', '倒罐.png', '兽骨.png') and not q.get('eve')]; 人 = 屏('下04')['人']; xs = np.where(人)[1]; X0 = xs.min(); 人 = 人[:, X0:xs.max() + 1]
    for q in J + 旧:
        p = 夹 / q['图'] if '图' in q else H.parents[3] / '云/planets' / q['pic'].removeprefix('res://planets/'); m = np.array(Image.open(p).convert('RGBA'))[..., 3] > 0; b = []; 线 = 上 if q['part'] == '暗上' else 下; 高 = -1308 if q.get('图') == '菌木.png' else None
        for cx in range(q['ref'] - 600, q['ref'] + 600, 2):
            V = (高 or np.interp(cx + 200, *zip(*线))) - 203; x, y = round(q['at'][0] - cx - (cx - q['ref']) * (q['speed'] - 1)), round(q['at'][1] - V); o = np.zeros((270, 480), bool); xa, ya, xb, yb = max(x, 0), max(y, 0), min(x + m.shape[1], 480), min(y + m.shape[0], 270)
            if xa < xb and ya < yb: o[ya:yb, xa:xb] = m[ya - y:yb - y, xa - x:xb - x]
            b.append((o[:, X0:X0 + 人.shape[1]] & 人).sum() / 人.sum())
        print(f"{p.stem}  最多挡 {max(b):.0%}  过三成 {2 * sum(v > .3 for v in b)} 格  过半 {2 * sum(v > .5 for v in b)} 格 = {2 * sum(v > .5 for v in b) / 150:.2f} 秒")
