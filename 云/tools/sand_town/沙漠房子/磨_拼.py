"""打磨用：和 把关/打磨.py 拍的一模一样，只是能把几张图换成还没接进游戏的新图，也能说出每个像素是哪张图画的。cloud_steam 一个文件都不改。
  拼(号, 换=None) → (图, 谁, 名)    号 = 镜头.json 里的编号；换(路径, RGBA 数组) → 新数组，或 None = 不画，原样返回 = 不换
  谁 = 每个像素最上面那张图在 名 里的第几个，-1 = 天或没人画
  python 磨_拼.py 层 镇07 …          列出每屏每张图占多少、多花、多亮"""
import sys, os, json, types; sys.dont_write_bytecode = True
from pathlib import Path; import numpy as np; from PIL import Image as I
云 = Path(__file__).resolve().parents[3]; 游 = 云.parent / 'cloud_steam'; 镜 = {q['号']: q for q in json.loads((云 / 'docs/砂岩星球/打磨/镜头.json').read_text())['镜头']}
移 = {}      # 换上的图裁完以后左上角挪了多少：{路径结尾: (dx, dy)}
def 拼(号, 换=None, 章鱼=True, 进屋=False):
    q = 镜[号]; (cx, cy), (fx, fy) = q['镜头'], q['脚']; 旧 = sys.argv, list(sys.path); sys.argv = ['town_map.py', '屏', str(cx), str(cy), '/dev/null', '--newlook'] + ['--进屋'] * 进屋; sys.path.insert(0, str(游 / 'tools'))
    try:
        m = types.ModuleType('镇图'); m.__file__ = str(游 / 'tools/town_map.py'); exec(compile(Path(m.__file__).read_text(), m.__file__, 'exec'), m.__dict__)
        谁 = np.full((270, 480), -1); 名 = []; 来 = {}; 存 = {}; ox, oy = cx - m.X0, cy - m.Y0; 开 = I.open; 贴 = m.put
        class 图库:
            def __getattr__(s, n): return getattr(I, n)
            def open(s, f, *a):
                p = str(f)
                if p in 存: t = 存[p]
                else:
                    t = 开(f).convert('RGBA')
                    if 换:
                        r = 换(os.path.relpath(p, 游), np.array(t)); t = I.new('RGBA', t.size) if r is None else I.fromarray(r)
                    存[p] = t
                t = t.copy(); t.来 = os.path.relpath(p, 游); c0 = t.convert; k0 = t.crop
                def conv(*a, **k): r = c0(*a, **k); r.来 = t.来; 套(r); return r
                def 套(r):
                    c1 = r.crop
                    def crop(*a, **k): z = c1(*a, **k); z.来 = r.来; return z
                    r.crop = crop
                t.convert = conv; 套(t); return t
        m.Image = 图库()
        def put(im, t, x, y, add=False):
            p = getattr(t, '来', '?'); d = next((v for k, v in 移.items() if p.endswith(k)), (0, 0)); x, y = x + d[0], y + d[1]; 贴(im, t, x, y, add); x, y = int(x) - ox, int(y) - oy
            if add or x >= 480 or y >= 270 or x + t.width <= 0 or y + t.height <= 0 or im.width == 480: return
            a = np.asarray(t.getchannel('A'))[max(0, -y):270 - y, max(0, -x):480 - x] > 127; v = 谁[max(0, y):max(0, y) + a.shape[0], max(0, x):max(0, x) + a.shape[1]]; v[a] = len(名); 名.append((p, x, y))
        m.put = put; im = m.whole(进屋).crop((ox, oy, ox + 480, oy + 270))
        if 章鱼:
            o = json.loads((游 / 'art/octo/octo.json').read_text()); w, h = o['frame']; s = I.open(游 / 'art/octo/octo.png').convert('RGBA').crop((0, 0, w, h)); x, y = fx - cx - o['anchor'][0], fy - cy - o['anchor'][1]; im.alpha_composite(s, (x, y))
        return im.convert('RGB'), 谁, 名
    finally: sys.argv, sys.path[:] = 旧[0], 旧[1]
def 量(im):
    """和 ../主次.py 一样算：(闹 %, 静 %)"""
    a = np.asarray(im.convert('L')).astype(float); g = np.hypot(np.diff(a, axis=1)[:-1], np.diff(a, axis=0)[:, :-1]) > 28
    s = [g[y:y + 30, x:x + 30].mean() for y in range(0, 270, 30) for x in range(0, 480, 30)]; return round(np.mean([v > .1 for v in s]) * 100), round(np.mean([v < .03 for v in s]) * 100)
if __name__ == '__main__' and sys.argv[1:2] == ['层']:
    for n in sys.argv[2:]:
        im, 谁, 名 = 拼(n, 章鱼=False); a = np.asarray(im.convert('L')).astype(float); g = np.pad(np.hypot(np.diff(a, axis=1)[:-1], np.diff(a, axis=0)[:, :-1]) > 28, ((0, 1), (0, 1))); print('==', n, 镜[n]['镜头'], 量(im))
        for i, (p, x, y) in enumerate(名):
            z = 谁 == i
            if z.sum() > 250: print(f'  占{z.mean() * 100:5.1f}%  边{g[z].mean() * 100:4.0f}%  亮{np.percentile(a[z], 5):4.0f}-{np.percentile(a[z], 95):3.0f}  {p}  {x},{y}')
