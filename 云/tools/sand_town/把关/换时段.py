"""天慢慢变的时候，一屏拼 6 步看。算法照游戏：颜色、太阳、天按 smoothstep 走（air.gd、sun.gd）；街影和炉火按直线，旧的退多少新的进多少（stream.gd 的 _turn_over）；
摊子和人出了镜头才换，所以站着不动从头到尾都是前一段的。位置、镜头借 傍晚走.py，那边的环境变量（JIA、HUAN、CHEN）也管用。凉沟不归它，用 lianggou_look.py --晚。
  python3 -B 换时段.py 拍 夹 从段 到段 从 到 [几步，默认 6]     夹里先要有 单.json。存 号_从段_到段_百分数.png。段 = morning noon afternoon evening
  python3 -B 换时段.py 拼 夹 从段 到段 从 到 出.png [列，默认 3] [x y 宽 高 放大]     一屏一组"""
import sys, json, os; sys.dont_write_bytecode = True; from pathlib import Path; A = sys.argv[1:]; sys.argv = sys.argv[:1]
import 傍晚走 as D; from PIL import Image, ImageDraw; L, M = D.L, D.M
直 = {'k': 0., '段': ('noon', 'evening'), '满': 'w.open * 2.0' in (M.R / 'scripts/stream.gd').read_text() or 'MAN' in os.environ}          # 这一张走到几成（0～1，时间）、从哪段到哪段；满 = 街影先进满再退，两张重着的地方不变淡（stream.gd 接好了就照新的，没接时环境变量 MAN=1 先看）
for 名, 表 in (('WANSE', D.晚色), ('HUAN', D.换), ('JIA', D.加件), ('CHEN', D.日沉)): 表.update(json.loads(os.environ.get(名, '{}')))
def 换行(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
码0, 存 = L.码, {}
def 码(t):
    if t.name != 'town_map.py': return 码0(t)
    if t not in 存:
        s = t.read_text()
        s = 换行(s, '["光"][PART if SHOT else "evening"]', '''["光"]; _a, _b = [LIGHT[p] for p in 变["段"]]; _k = 变["k"]; _s = _k * _k * (3 - 2 * _k)
def _mx(a, b, k): return [_mx(p, q, k) for p, q in zip(a, b)] if isinstance(a, list) else a + (b - a) * k if not isinstance(a, str) else a
_own = [{"日低": o["几成"], "日低集": o["几成"], "天": [1, 1, 1], **o} for o in (_a, _b)]; LIGHT = {n: _mx(_own[0][n], _own[1][n], _s) for n in ("几成", "日低", "日低集", "天")}''')
        s = 换行(s, '    return {k: LIGHT.get(k, m(t["noon"][k], t["evening"][k])) for k in t["noon"]}', '    return {k: _mx(*[o.get(k, _mx(t["noon"][k], t["evening"][k], o["几成"])) for o in _own], _s) for k in t["noon"]}')
        s = 换行(s, 'TINT = bool(SHOT) and PART != "noon"', 'TINT = bool(SHOT) and (PART != "noon" or _k > 0)')
        s = 换行(s, 'or PART not in w.get("when", [PART]) or', 'or _open(w) <= 0 or')
        s = 换行(s, '        if "eve" in (over or w) and not TINT: continue\n', '        if "eve" in (over or w) and not TINT: continue\n        if _open(w) < 1: t.putalpha(t.getchannel("A").point(lambda v: round(v * _open(w))))\n')
        s = 换行(s, 'def wides(im, slots, open_):', '''def _open(w):
    if "when" not in w: return 1
    if not any(n in w["pic"] for n in ("/街影/", "/火/")): return float(PART in w["when"])
    v = (变["段"][0] in w["when"]) * (1 - _k) + (变["段"][1] in w["when"]) * _k; return min(v * 2, 1) if 变["满"] and "/街影/" in w["pic"] else v
def wides(im, slots, open_):''')
        s = 换行(s, 'for w in J["wide"] if J else []:', 'for w in JIA(J["wide"]) if J else []:')
        if D.日沉: s = 换行(s, 'q["下移"] * LOW', f'(q["下移"] + min(at({D.日沉!r}.get(how, [[0, 0]])), 50 + r0((y - 181) * .06))) * LOW'); s = 换行(s, 'S["傍晚下移"] * LOW', f'r0((S["傍晚下移"] + min(at({D.日沉!r}.get(how, [[0, 0]])), 50 + r0((y - 181) * .06))) * LOW)')
        存[t] = compile(s, str(t), 'exec')
    return 存[t]
L.码 = 码; 执0 = L.exec
def 执(c, d): d['变'] = 直; 执0(c, d)
L.exec = 执; 人0 = L.人
def 人(m, q, P):
    a, u, v = 人0(m, q, P)
    if 'dim' in m.__dict__ and m.TINT and q.get('时段') != 'evening': import numpy as np; a = np.array(m.dim(Image.fromarray(a), m.WORLD))      # 主角的变色：连着走.py 只管了傍晚
    return a, u, v
L.人 = 人
if __name__ == '__main__':
    做, 夹, 甲, 乙, 从, 到, *A = A; 夹 = Path(夹).resolve(); 批 = json.loads((夹 / '单.json').read_text())[int(从):int(到)]; 名 = lambda q, i, n: 夹 / f"{q['号']}_{甲}_{乙}_{round(i / (n - 1) * 100)}.png"
    if 做 == '拍':
        V, P, G = M.book(); n = int(A[0]) if A else 6; 直['段'] = (甲, 乙)
        for q in 批:
            for i in range(n): 直['k'] = i / (n - 1); L.拍({**q, '时段': 甲}, str(名(q, i, n)), P)
    if 做 == '拼':
        出 = A[0]; 列 = int(A[1]) if len(A) > 1 else 3; x, y, w, h, z = map(int, A[2:7]) if len(A) > 6 else (0, 0, 480, 270, 1); 行 = -(-6 // 列); W = Image.new('RGB', (列 * (w * z + 4), 行 * len(批) * (h * z + 4)))
        for j, q in enumerate(批):
            for i in range(6): a = Image.open(名(q, i, 6)).convert('RGB').crop((x, y, x + w, y + h)).resize((w * z, h * z), 0); ImageDraw.Draw(a).text((3, 2), f"{q['号']} {i * 20}%", fill=(0, 255, 0)); W.paste(a, (i % 列 * (w * z + 4), (j * 行 + i // 列) * (h * z + 4)))
        W.save(出)
