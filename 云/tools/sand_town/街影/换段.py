"""她站在外面时天光从一段走到下一段：从头到尾八格，逐像素算每一块走到几成。不开 Godot。在 cloud_steam 下 python3 -B 换段.py 名字 镜头x 镜头y 从 到 她站的x [新|旧] → 云/art/sand_town/换时段/名字_从_到[_旧].png 和 .npz（给 换段看.py）
天光整个照 K = 三次缓动(走了几成时间)（air.gd、sun.gd）。旧 = 改之前：街影、炉火照时间匀着走，早上的灶火亮光、直烟到走完也不退。摊子、人是走完了又出了镜头才换，所以八格里都是头一段的"""
import sys, json, types; from pathlib import Path; import numpy as np; from PIL import Image
sys.path[:0] = [str(Path(__file__).parent), 'tools']; import 人影 as Y
书 = json.loads(Path('data/day.json').read_text()); 空 = json.loads(Path('data/air_new.json').read_text())['时段']; 日 = json.loads(Path('data/sun.json').read_text())['时段']
def 混(a, b, k): return [混(p, q, k) for p, q in zip(a, b)] if isinstance(a, (list, tuple)) else a if isinstance(a, str) else a + (b - a) * k
def 行(段):
    """这一段每个数，都写全"""
    o = 书['光'][段]; n = o['几成']; r = {'几成': n, '日低': o.get('日低', n), '日低集': o.get('日低集', n), '天': o.get('天', [1, 1, 1])}
    for t in (日, 空):
        for k in t['noon']: r[k] = o.get(k, 混(t['noon'][k], t['evening'][k], n))
    return r
缓 = lambda t: t * t * (3 - 2 * t)
def 开(x, y):
    源 = Path('tools/town_map.py').read_text()
    def 换(a, b):
        nonlocal 源; assert 源.count(a) >= 1, a; 源 = 源.replace(a, b)
    换('LIGHT = json.loads((ROOT / "data/day.json").read_text())["光"][PART if SHOT else "evening"]', 'LIGHT = 给'); 换('TINT = bool(SHOT) and PART != "noon"', 'TINT = True')
    换('or PART not in w.get("when", [PART]) or', 'or 露(w) <= 0 or'); 换('        if "sunny" in w and SHOT:', '        if 露(w) < 1: t.putalpha(t.getchannel("A").point(lambda v, k=露(w): round(v * k)))\n        if "sunny" in w and SHOT:')
    换('            if PART == "morning" and w.get("layer") == "烟":', '            if 直 > 0 and w.get("layer") == "烟":'); 换('e = next(v for n, v in', 'e = 直 * next(v for n, v in')
    换('        if not q["加"]: put(im, c, *at); continue', '        if when == "早" and 早亮 < 1 and (q["加"] or q["图"].startswith("窗_")): c = Image.blend(Image.new("RGBA", c.size), c, 早亮) if q["加"] else (c.putalpha(c.getchannel("A").point(lambda v: round(v * 早亮))), c)[1]\n        if not q["加"]: put(im, c, *at); continue')
    return 源
def 一格(源, x, y, 从, 到, t, 新, 她):
    K = 缓(t); a, b = 行(从), 行(到); 给 = {k: 混(a[k], b[k], K) for k in a}; 走 = K if 新 else t; 早 = float(从 == 'morning') * ((1 - K) if 新 else 1)
    def 露(w):
        if 'when' not in w: return 1
        p, q = 从 in w['when'], 到 in w['when']
        if '/街影/' not in w['pic'] and '/火/' not in w['pic'] or 新 and '面摊' in w['pic']: return int(p)
        o = 1 if p and q else 走 if q else 1 - 走 if p else 0; return min(o * (1 if '_晚' in w['pic'] else 1.5), 1) if 新 else min(o * 2, 1) if '/街影/' in w['pic'] else o
    for n in ('town_map', 'fresh', 'crowd_spots', 'swing', 'hang_rest', 'hang_sim', 'hang_town'): sys.modules.pop(n, None)
    sys.argv = ['town_map.py', '屏', str(x), str(y), '--newlook', '--时段', 从]; T = types.ModuleType('town_map'); T.__file__ = str(Path('tools/town_map.py').resolve()); T.给, T.露, T.直, T.早亮 = 给, 露, 早, 早; sys.modules['town_map'] = T; exec(compile(源, T.__file__, 'exec'), T.__dict__); Y.T = T
    全 = T.B; T.B = [b for b in 全 if b['x'] < x + 900 and b['x'] + b['w']['size'][0] > x - 420]; T.X0, T.Y0, T.W, T.H = x - 200, y - 200, 880, 670; T.person = lambda s: (Image.new('RGBA', (1, 1)), 0, 0); T.crowd = lambda *a: None; 原 = T.world
    def 小(t_, u, v):                                                          # 只染镜头里那一块，快
        q = max(0, T.X0 - u - 8), max(0, T.Y0 - v - 8), min(t_.width, T.X0 + T.W - u + 8), min(t_.height, T.Y0 + T.H - v + 8)
        if q[2] <= q[0] or q[3] <= q[1]: return t_
        r = Image.new('RGBA', t_.size); r.paste(原(t_.crop(q), u + q[0], v + q[1]), q[:2]); return r
    T.world = 小; o = np.array(T.whole(False).crop((200, 200, 680, 470)).convert('RGB')).astype(float); T.B = 全; Y.DAY['_换'] = 给; 旧边 = Y.M.边; Y.M.边 = lambda 段: {k: np.array(给[k], float) for k in ('亮边', '侧边')}
    o = Y.画(o, (x, y), '_换', [('主角', 她, 1, 'idle')], True); Y.M.边 = 旧边; return np.clip(o, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    名, x, y, 从, 到, 她 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6]); 新 = '旧' not in sys.argv[7:]; 夹 = sys.argv[-1]
    源 = 开(x, y); F = np.stack([一格(源, x, y, 从, 到, i / 7, 新, 她) for i in range(8)]); 出 = Path('../云/art/sand_town/换时段'); 尾 = f'{名}_{从}_{到}' + ('' if 新 else '_旧'); np.savez_compressed(Path(夹) / f'{尾}.npz', F=F)
    W = Image.new('RGB', (4 * 484 - 4, 2 * 274 - 4), (12, 8, 8)); [W.paste(Image.fromarray(f), (i % 4 * 484, i // 4 * 274)) for i, f in enumerate(F)]; W.save(出 / f'{尾}.png')
