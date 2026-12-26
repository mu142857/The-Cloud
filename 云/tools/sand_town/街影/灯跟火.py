"""灯火和它照出来的光对齐：屋里的墙、窗玻璃、窗外的光，都等那盏灯的火苗着了才亮。在 cloud_steam 下 python3 -B ../云/tools/sand_town/街影/灯跟火.py [写到哪个夹]
不写夹 = 直接改 data/sun/taowa.json 和 art/newlook/lamps/件.json；写了就在那个夹里照同样的路径放一份。什么时候跑：屋里的灯.py、sun_bake.py 之后，换过窗也要。跑几遍都一样。
写四样：taowa.json「屋」每间的 补 = 每盏灯没着的时候日光补几成；点 = 每盏晚灯天黑到几成点上（照最近那朵火苗）；亮窗 = [窗心 x, y, 几成开始亮, 有没有另画的亮窗]；件.json 里分四步亮的窗，下午停在 0.36 时要是正好卡在半路，整组提前（连屋里那盏一起）。"""
import json, re, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy import ndimage as nd
午后 = json.loads(Path('data/day.json').read_text())['光']['afternoon']['几成']; 出 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.'); 甲, 乙 = 'data/sun/taowa.json', 'art/newlook/lamps/件.json'
本 = json.loads(Path(甲).read_text()); 件 = json.loads(Path(乙).read_text()); 火 = [q for q in 件 if q.get('时') == '晚' and q['图'] in ('火苗', '灶火', '圆灯')]
def 近(q, x, y): return np.hypot(q['在'][0] + 4 - x, q['在'][1] + 7 - y)
窗组 = {}
for q in 件:
    if q['图'].startswith('窗_'): 窗组.setdefault(q['图'].split('_')[1], []).append(q)
for 名, 组 in 窗组.items():
    头, 尾 = min(q['晚'] for q in 组), max(q['晚'] for q in 组)
    if not 头 <= 午后 < 尾: continue
    差 = round(尾 - 午后 + .004, 3); 房 = 组[0].get('房'); 动 = [q for q in 件 if q['图'].split('_')[-2:-1] == [名] and q['图'][0] == '窗']
    if 房: ox, oy = 本['屋'][房]['在']; W, H = Image.open(f"art/newlook/areas/{房.split('/')[0]}/houses/{房.split('/')[1]}/前墙.png").size; 动 += [q for q in 件 if q.get('时') == '晚' and q['图'][0] != '窗' and abs(q['晚'] - 头) < .001 and ox <= q['在'][0] < ox + W and oy <= q['在'][1] < oy + H]
    for q in 动: q['晚'] = round(q['晚'] - 差, 3)
    print(名, '提前', 差, '：', len(动), '件')
for q in 件:                                               # 光和它那朵火一起来
    if q['图'] in ('光', '光_贴地') and q.get('时') == '晚':
        k = min(火, key=lambda v: abs(v['在'][0] - q['在'][0] - 13) + abs(v['在'][1] - q['在'][1] - 11))
        if abs(k['晚'] - q['晚']) > .001: print('光跟火对齐', q['在'], q['晚'], '→', k['晚']); q['晚'] = k['晚']
多 = 0
for 名, h in 本['屋'].items():
    h.pop('点', 0); h.pop('亮窗', 0); ox, oy = h['在']; 灯 = h.get('晚灯', [])
    本屋 = [q for q in 火 if any(近(q, ox + e[0], oy + e[1]) < 6 for e in 灯)]
    if 灯: assert 本屋 and len(灯) <= 4, 名; h['点'] = [round(min(本屋, key=lambda q: 近(q, ox + e[0], oy + e[1]))['晚'], 3) for e in 灯]
    a = np.array(Image.open(f"art/sun/taowa_屋_{名.replace('/', '_')}.png").convert('RGB'))[..., 0]; a = a[:len(a) // 2]; lb, n = nd.label(nd.binary_dilation(a > 0, iterations=2)); 列 = []
    画 = [q for q in 件 if q['图'].startswith('窗_') and q['图'].endswith('_1') and q.get('房') == 名]
    for i in range(1, n + 1):
        m = (lb == i) & (a > 0); ys, xs = np.nonzero(m); x, y = xs.mean() - 30, ys.mean() - 30
        if m.sum() < 6: continue
        起 = .25 + .6 * float(np.median(a[m])) / 255; 挂 = [q for q in 画 if abs(q['在'][0] - ox + Image.open(f"art/newlook/lamps/{q['图']}.png").width / q['格'] / 2 - x) < 8 and abs(q['在'][1] - oy + 8 - y) < 12]
        if 挂: 起 = 挂[0]['晚']
        elif 本屋: 起 = max(起, min(本屋, key=lambda q: 近(q, ox + x, oy + y))['晚'])
        列.append([round(float(x), 1), round(float(y), 1), round(起, 3), int(bool(挂))]); 多 += bool(挂)
    assert len(列) <= 6 and all(q[2] <= .88 for q in 列), 名
    if 列: h['亮窗'] = 列
    print(名, h.get('点'), 列)
print('另画了亮窗的', 多, '扇，要等于', sum(1 for g in 窗组.values() if g[0].get('房')))
# 补：灯没着的时候那层橙光没了，早上、下午会暗。窗外的日光补几成，补到和原来一样亮（sun.gd 的 _owed、屋里三段.py 的 欠() 照着算）
sys.path[:0] = ['tools', str(Path(__file__).parent)]; import 屋里三段 as 三段
三段.T, 三段.灯件 = 本['屋'], 件; 亮 = lambda v: float((v.astype(float) @ [.299, .587, .114])[v.any(-1)].mean())
for 名, h in 本['屋'].items():
    h.pop('补', 0); 点 = h.pop('点', None)
    if not 点: continue
    原 = {t: 亮(三段.屋(名, t)) for t in ('morning', 'afternoon')}; 份 = []                 # 没有「点」= 改以前的样子
    for i in range(len(点)): h['点'] = [2. if j == i else -1. for j in range(len(点))]; 份.append(max(原['afternoon'] - 亮(三段.屋(名, 'afternoon')), 0) + .01)
    h['点'] = 点; h['补'] = [0.] * len(点)
    for t, 归 in (('afternoon', [i for i, p in enumerate(点) if p >= 午后]), ('morning', [i for i, p in enumerate(点) if p < 午后])):
        if not 归: continue
        总 = sum(份[i] for i in 归); 数 = 0.
        def 差(b):
            for i in 归: h['补'][i] = b * 份[i] / 总
            return 亮(三段.屋(名, t)) - 原[t]
        底 = 差(0.); 数, 步 = (0., .2) if 底 < -.05 else (0., 0.)
        for _ in range(4 if 步 else 0): 新 = 差(数 + 步); 旧 = 差(数); 数 = max(数 - 旧 * 步 / (新 - 旧), 0.) if abs(新 - 旧) > 1e-6 else 数; 步 = .03
        差(数)
    h['补'] = [round(v, 3) for v in h['补']]; h['点'] = h.pop('点'); print(名, 三段.名[名], '补', h['补'], '比原来差', {t: round(亮(三段.屋(名, t)) - 原[t], 1) for t in 原})
字 = Path(甲).read_text()                                   # 只动该动的行，别的一个字不碰
for 名, h in 本['屋'].items():
    行 = f'  "{名}": ' + json.dumps(h, ensure_ascii=False); 字, c = re.subn(r'(?m)^  "' + re.escape(名) + r'": \{"图".*?\}(?=,?$)', lambda m: 行, 字); assert c == 1, 名
本['午后'] = 午后; 行 = f' "午后": {午后},\n'; 字 = re.sub(r'(?m)^ "午后": .*\n', '', 字); 字 = '{\n' + 行 + 字[字.index('\n') + 1:]
assert json.loads(字) == 本
文 = '[\n' + ',\n'.join(json.dumps(q, ensure_ascii=False) for q in 件) + '\n]'
for p, t in ((甲, 字), (乙, 文)): q = 出 / p; q.parent.mkdir(parents=True, exist_ok=True); q.write_text(t + ('\n' if Path(p).read_text().endswith('\n') else ''))
import 错开; 错开.数(出)                                      # 同一屏里同一秒亮的窗再错开两秒左右
