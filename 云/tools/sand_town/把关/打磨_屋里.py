"""打磨用：屋里的一批固定镜头，一间一屏（凉了的窑太长，三屏）。镜头在 docs/砂岩星球/打磨/镜头_屋里.json，定死了，只许往后加。
  python3 -B 打磨_屋里.py 输出文件夹 [编号…]      不写编号就全拍，约一分半
  python3 -B 打磨_屋里.py --定                    按下面的 站 重算 json（只在加镜头时用，已有的编号不许动）
和 打磨.py 同一套镜头、同一份游戏里的图；不同的只有：只有她进的那一栋前墙没了，别的房子照旧关着门。晌午的样子：晌午屋里的图原样画，不乘颜色（sun_room.gdshader）。
屋里的居民还是旧的，默认不画，加 --人 才画。
别的脚本也能用：拍(号, 换) → (图, 谁, 名)，换(路径, RGBA 数组) 能把一张图换成还没接的新图，返回 None = 不画"""
import sys, os, json, types; sys.dont_write_bytecode = True
from pathlib import Path; import numpy as np; from PIL import Image as I
云 = Path(__file__).resolve().parents[3]; 游 = 云.parent / 'cloud_steam'; J = 云 / 'docs/砂岩星球/打磨/镜头_屋里.json'
# 编号 名 块/房子 [章鱼脚底离房间左边几成, 大概的 y（块里的坐标）]
站 = [('屋01', '缸婆家', 'sand_huaishu/gang', .62, 400), ('屋02', '面铺', 'sand_huaishu/mian', .45, 400), ('屋03', '拉坯铺', 'sand_huaishu/pi', .5, 400), ('屋04', '瓦匠家', 'sand_huaishu/yan', .45, 400),
      ('屋05', '漂姐家', 'sand_huaishu/piao', .4, 180), ('屋06', '银行', 'sand_huaishu/bank', .7, 180), ('屋07', '粮水铺', 'sand_huaishu/liang', .55, 180), ('屋08', '驼叔家', 'sand_huaishu/tuo', .4, 180), ('屋09', '赶鸟人家', 'sand_huaishu/shu', .4, 180),
      ('屋10', '车马店', 'sand_zhenxi/che', .5, 407), ('屋11', '通铺', 'sand_yaopo/pu', .5, 668), ('屋12', '坯棚', 'sand_yaopo/peng', .45, 280),
      ('屋13', '凉了的窑·下头', 'sand_yaopo/yao', .15, 620), ('屋14', '凉了的窑·中间', 'sand_yaopo/yao', .5, 530), ('屋15', '凉了的窑·上头', 'sand_yaopo/yao', .85, 450),
      ('屋16', '大缸茶铺', 'sand_qu_s2/gang', .4, 424), ('屋17', '歇脚屋', 'sand_qu_s3/xie', .5, 424), ('屋18', '淘渠人家', 'sand_qu_x2/tao', .45, 260)]


def 定():
    sys.path.insert(0, str(Path(__file__).parent)); import 打磨 as d; import fresh
    V, P, G = d.book(); at = {b['id']: b['at'] for b in fresh.blocks(True)}; S = []
    for n, name, h, k, y in 站:
        b, i = h.split('/'); r = next(q for q in fresh.walk(b, True)['houses'] if q['id'] == i)['rooms'][0]; x = round(at[b][0] + r[0] + (r[2] - r[0]) * k); y = d.snap(P, x, at[b][1] + y)
        S.append({'号': n, '名': name, '屋': h, '脚': [x, y], '镜头': d.cam(V, G, x, y)})
    J.write_text('{"_说明": "屋里的固定镜头，每一轮都拍这一批，定死了，只许往后加。脚 = 章鱼脚底，镜头 = 屏幕左上角，都是槐树下的坐标；屋 = 她进的那一栋，只有它的前墙没了。拍法见 tools/sand_town/把关/打磨_屋里.py",\n"镜头": [\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in S) + '\n]}\n')
    for s in S: print(s)


def 拍(号, 换=None, 人=False, 章鱼=True):
    q = next(q for q in json.loads(J.read_text())['镜头'] if q['号'] == 号); (cx, cy), (fx, fy) = q['镜头'], q['脚']; 块, 栋 = q['屋'].split('/')
    旧 = sys.argv, list(sys.path); sys.argv = ['town_map.py', '屏', str(cx), str(cy), '/dev/null', '--newlook', '--进屋']; sys.path.insert(0, str(游 / 'tools'))
    try:
        s = (游 / 'tools/town_map.py').read_text()
        for a, b in (('for h in b["w"].get("houses", []): pic(', 'for h in b["w"].get("houses", []): (part in ("前墙", "前景") and (b["id"], h["id"]) == 开着) or pic('),
                     ('if not open_: houses("前墙")', 'houses("前墙")'), ('if not open_: houses("前景")', 'houses("前景")'),
                     ('(open_ and p.get("fades"))', '(b["id"], p.get("fades")) == 开着'), ('not (open_ and s.get("fades"))', '(s["area"], s.get("fades")) != 开着'), ('open_ and "fades" in w', 'w.get("fades", "").split("/")[-1] == 开着[1] and (w["fades"].split("/")[0] in 开着)')):
            if a not in s: sys.exit(f'town_map.py 改过了，找不到：{a}')
            s = s.replace(a, b)
        m = types.ModuleType('镇图'); m.__file__ = str(游 / 'tools/town_map.py'); m.开着 = (块, 栋); exec(compile(s, m.__file__, 'exec'), m.__dict__)
        if not 人: m.person = lambda s: (I.new('RGBA', (1, 1)), 0, 0)
        谁 = np.full((270, 480), -1); 名 = []; 存 = {}; ox, oy = cx - m.X0, cy - m.Y0; 贴 = m.put
        class 图库:
            def __getattr__(s, n): return getattr(I, n)
            def open(s, f, *a):
                p = os.path.relpath(str(f), 游)
                if p not in 存:
                    t = I.open(f).convert('RGBA'); r = 换(p, np.array(t)) if 换 else 0
                    存[p] = t if isinstance(r, int) else I.new('RGBA', t.size) if r is None else I.fromarray(r)
                t = 存[p].copy()
                def 套(t):
                    c, k = t.convert, t.crop; t.来 = p; t.convert = lambda *a, **b: 套(c(*a, **b)); t.crop = lambda *a, **b: 套(k(*a, **b)); return t
                return 套(t)
        def put(im, t, x, y, add=False):
            贴(im, t, x, y, add); x, y = int(x) - ox, int(y) - oy
            if add or x >= 480 or y >= 270 or x + t.width <= 0 or y + t.height <= 0 or im.width == 480: return
            a = np.asarray(t.getchannel('A'))[max(0, -y):270 - y, max(0, -x):480 - x] > 127; v = 谁[max(0, y):max(0, y) + a.shape[0], max(0, x):max(0, x) + a.shape[1]]; v[a] = len(名); 名.append((getattr(t, '来', '?'), x, y))
        m.Image = 图库(); m.put = put; im = m.whole(True).crop((ox, oy, ox + 480, oy + 270))
        if 章鱼:
            o = json.loads((游 / 'art/octo/octo.json').read_text()); w, h = o['frame']; im.alpha_composite(I.open(游 / 'art/octo/octo.png').convert('RGBA').crop((0, 0, w, h)), (fx - cx - o['anchor'][0], fy - cy - o['anchor'][1]))
        return im.convert('RGB'), 谁, 名
    finally: sys.argv, sys.path[:] = 旧[0], 旧[1]


if __name__ == '__main__':
    if '--定' in sys.argv: sys.exit(定())
    人 = '--人' in sys.argv; out, *要 = [a for a in sys.argv[1:] if a != '--人']; Path(out).mkdir(parents=True, exist_ok=True)
    for q in json.loads(J.read_text())['镜头']:
        if not 要 or q['号'] in 要: 拍(q['号'], 人=人)[0].save(f"{out}/{q['号']}.png")
