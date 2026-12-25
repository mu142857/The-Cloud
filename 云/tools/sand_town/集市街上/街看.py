"""集市街上那一层，从西口走到东头，一屏一屏拼（借 赶集路整段/看.py）。
  python3 -B 街看.py 拍 noon|evening 从第几屏 到第几屏 夹子      python3 -B 街看.py 拼 夹子 时段 输出.png
拍街(x, 段, 换=函数)：换(清单) 在画之前改 sand_jing.json 的 wide 清单（只在内存里），待审的图就这样叠进去看"""
import sys; from pathlib import Path; A = sys.argv[1:]; sys.argv = ['x']; sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / '赶集路整段'))
import 看 as K; from PIL import Image, ImageDraw; import numpy as np, json
T_ = K.W.R / 'tools/town_map.py'; 字 = T_.read_text(); 原码 = compile(字, str(T_), 'exec')
_L = [(5420, 410), (5860, 400), (6300, 375), (6760, 315), (7220, 297), (7600, 283), (8040, 268), (8480, 284), (8920, 300), (9400, 318), (9860, 386), (10320, 403), (10720, 408)]
def 脚(x): return float(np.interp(x, *zip(*_L)))
站 = [(x, 脚(x)) for x in range(5520, 10801, 160)]
def 拍街(x, 段='noon', 换=None, y=None, **k):
    if 换:
        J = json.loads((K.W.R / 'data/maps/sand_jing.json').read_text())['wide']; 换(J); K.W._码[T_] = compile(字 + '\nJ["wide"][:] = __import__("json").loads(' + repr(json.dumps(J, ensure_ascii=False)) + ')\n', str(T_), 'exec')
    try: return K.拍(x, y or 脚(x), 段, **k)
    finally: K.W._码[T_] = 原码
def 拼(图, 字_, 列=5):
    o = Image.new('RGB', (列 * 484, -(-len(图) // 列) * 288), (30, 24, 20)); d = ImageDraw.Draw(o)
    for i, (a, t) in enumerate(zip(图, 字_)): o.paste(a, (i % 列 * 484, i // 列 * 288 + 14)); d.text((i % 列 * 484 + 4, i // 列 * 288 + 1), t, fill=(255, 220, 150))
    return o
if __name__ == '__main__' and A[0] == '拍':
    for i in range(int(A[2]), min(int(A[3]), len(站))):
        try: 拍街(站[i][0], A[1]).save(f'{A[4]}/{A[1]}_{i:02d}.png')
        except AssertionError as e: print('没站住', i, 站[i], e)
if __name__ == '__main__' and A[0] == '拼':
    L = [i for i in range(len(站)) if Path(f'{A[1]}/{A[2]}_{i:02d}.png').exists()]; 拼([Image.open(f'{A[1]}/{A[2]}_{i:02d}.png') for i in L], [f'{i + 1}   {站[i][0]},{K.M.snap(K.P, *站[i])}' for i in L]).save(A[3])
