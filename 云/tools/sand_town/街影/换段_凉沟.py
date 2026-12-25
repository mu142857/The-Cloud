"""凉沟里天光从一段走到下一段的八格，和 换段.py 一个看法。游戏里凉沟每样东西都照同一个 K 走（lianggou.gd 的 dusk()、air.gd 的 _tint），这里把那几个数混好交给 lianggou_look.py 画。
在 cloud_steam 下 python3 -B 换段_凉沟.py 名字 镜头x 镜头y 从 到 夹 [她脚x 脚y] [屋] → 云/art/sand_town/换时段/凉沟_名字_从_到.png，夹里存 .npz 给 换段看.py"""
import sys, json, types; from pathlib import Path; import numpy as np; from PIL import Image
sys.path[:0] = [str(Path(__file__).parent), 'tools']; 书 = json.loads(Path('data/day.json').read_text())['光']; LOOK = Path('tools/lianggou_look.py')
缓 = lambda t: t * t * (3 - 2 * t); 早图 = Path('../云/art/sand_town/街影/凉沟早上'); 块 = dict(cong='sand_lg_kou', jie='sand_lg_yao', lao='sand_lg_yao')
def 行(段): o = 书[段]; return {'几成': o['几成'], '日低集': o.get('日低集', o['几成']), '亮': o.get('亮', [1, 1, 1]), '凉沟': o.get('凉沟', [1, 1, 1])}
def 混(a, b, k): return [混(p, q, k) for p, q in zip(a, b)] if isinstance(a, list) else a + (b - a) * k
def 一格(x, y, 从, 到, t, 脚=None, 屋='', 秒=2.0):
    K = 缓(t); a, b = 行(从), 行(到); 给 = {k: 混(a[k], b[k], K) for k in a}; 源 = LOOK.read_text(); 原 = '_L = json.loads((ROOT / "data/day.json").read_text())["光"].get(PART, {})'; assert 源.count(原) == 1; 源 = 源.replace(原, '_L = 给')
    早 = ((从 == 'morning') * (1 - K) + (到 == 'morning') * K) if 屋 else 0
    sys.argv = ['lianggou_look.py', '-', str(x), str(y), '--时段', '混', '--秒', str(秒)] + (['--脚', *map(str, 脚)] if 脚 else []) + (['--屋', 屋] if 屋 else [])
    T = types.ModuleType('look'); T.__file__ = str(LOOK.resolve()); T.给 = 给; exec(compile(源, T.__file__, 'exec'), T.__dict__)
    if 早 > 0:                                                              # 屋里早上那张盖在 室内.png 上，露几成跟着天
        q = f'art/newlook/areas/{块[屋]}/houses/{屋}/室内.png'; 底 = Image.open(q).convert('RGBA'); 盖 = Image.open(早图 / f'屋_{屋}.png').convert('RGBA'); 真 = T.Image.open; T.Image = types.SimpleNamespace(**{k: getattr(Image, k) for k in ('new', 'fromarray', 'blend', 'composite', 'NEAREST')}, open=lambda p: Image.blend(底, 盖, 早) if str(p).endswith(q) else 真(p), Image=Image.Image)
    return np.array(T.shot())
def 出(名, x, y, 从, 到, 夹, 脚=None, 屋=''):
    F = np.stack([一格(x, y, 从, 到, i / 7, 脚, 屋) for i in range(8)]); 尾 = f'凉沟_{名}_{从}_{到}'; np.savez_compressed(Path(夹) / f'{尾}.npz', F=F)
    W = Image.new('RGB', (4 * 484 - 4, 2 * 274 - 4), (12, 8, 8)); [W.paste(Image.fromarray(f), (i % 4 * 484, i // 4 * 274)) for i, f in enumerate(F)]; W.save(f'../云/art/sand_town/换时段/{尾}.png'); return F
if __name__ == '__main__':
    A = sys.argv[1:]; 出(A[0], int(A[1]), int(A[2]), A[3], A[4], A[5], [float(v) for v in A[6:8]] if len(A) > 7 else None, A[8] if len(A) > 8 else '')
