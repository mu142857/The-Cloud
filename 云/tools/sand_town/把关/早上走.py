"""早上整颗星球走一遍，和中午比。位置、镜头、拍法全借 傍晚走.py（那边不改）。
  python3 -B 早上走.py 拍 夹 从 到 [中午]    夹里要先有 傍晚走.py 单 写的 单.json。早上存 号.png，中午存 号_午.png。环境变量 ZAO = json：早上的光临时换几个数试（day.json 的「光.morning」）
  python3 -B 早上走.py 拼 夹 从 到 出.png [列]    每屏上面中午、下面早上"""
import sys, json, os; sys.dont_write_bytecode = True; from pathlib import Path; A = sys.argv[1:]; sys.argv = sys.argv[:1]
import 傍晚走 as D; from PIL import Image, ImageDraw; L, M = D.L, D.M; 做, 夹, 从, 到 = A[0], Path(A[1]).resolve(), int(A[2]), int(A[3]); 午 = '中午' in A; 旧 = '旧' in A; 批 = json.loads((夹 / '单.json').read_text())[从:到]; 试 = json.loads(os.environ.get('ZAO', '{}'))
码0 = L.码; 存 = {}
影 = """
if J and PART == "morning":      # 早上那套街影直接拿 云/ 里的。先后和游戏一样：排在别的街影、大篷漏下来的斜光后面，压在它们上头（stream.gd 照单子的次序叠）
    _q = [w | {"pic": "res://planets/../" + w["pic"]} for w in json.loads((ROOT.parent / "art/sand_town/街影/影.json").read_text()) if w["layer"] == "街影_早上"]
    _w = [w | ({"when": [v for v in w["when"] if v != "morning"]} if w["layer"] == "街影_白天" else {}) for w in J["wide"] if w["layer"] != "街影_早上"]
    _i = max((i for i, w in enumerate(_w) if w["layer"].startswith("街影_")), default=-1) + 1; J["wide"] = _w[:_i] + _q + _w[_i:]
"""
def 码(t):
    if t.name != 'town_map.py' or 旧: return 码0(t)
    if t not in 存:
        s = t.read_text(); g = '["光"][PART if SHOT else "evening"]'; assert s.count(g) == 1; s = s.replace(g, g + f'; LIGHT.update({试!r}) if PART == "morning" else None'); h = ' and NAME == "陶瓦镇" else None\n'; assert s.count(h) == 1; 存[t] = compile(s.replace(h, h + 影), str(t), 'exec')
    return 存[t]
L.码 = 码
破晓 = ({**json.loads((M.R / 'data/day.json').read_text())['光']['morning'], **试}).get('凉沟', [1, 1, 1])
人0 = L.人
def 人(m, q, P):
    a, u, v = 人0(m, q, P)
    if q.get('时段') == 'morning' and 'dim' in m.__dict__: import numpy as np; a = np.array(m.dim(Image.fromarray(a), m.WORLD))          # 主角早上也要变色，连着走.py 只管了傍晚
    return a, u, v
L.人 = 人
if 做 == '拍':
    V, P, G = M.book()
    for q in 批:
        f = 夹 / f"{q['号']}{'_午' if 午 else ''}.png"
        q['多'] = ([] if 午 else ['--晚', .12]) if q['号'][0] == '沟' else []
        try:
            L.拍({**q, '时段': 'noon' if 午 else 'morning'}, str(f), P)
            if q['号'][0] == '沟' and not 午 and not 旧: Image.merge('RGB', [v.point(lambda e, k=k: round(e * k)) for v, k in zip(Image.open(f).convert('RGB').split(), 破晓)]).save(f)      # lianggou.gd 换成凉沟自己的颜色以后，air.gd 再整个乘一遍早上的
        except (OSError, KeyError) as e: print('没拍成', q['号'], repr(e)[:200])
if 做 == '拼':
    列 = int(A[5]) if len(A) > 5 else 4; W = Image.new('RGB', (列 * 484, -(-len(批) // 列) * 548)); d = ImageDraw.Draw(W)
    for k, q in enumerate(批):
        for j, 尾 in enumerate(('_午', '')):
            f = 夹 / f"{q['号']}{尾}.png"; x, y = k % 列 * 484, k // 列 * 548 + j * 272
            if f.exists(): W.paste(Image.open(f).convert('RGB'), (x, y))
        d.text((x + 4, k // 列 * 548 + 2), f"{k + 从} {q['号']} cam {q['镜头'][0]},{q['镜头'][1]}", fill=(0, 120, 0))
    W.save(A[4])
