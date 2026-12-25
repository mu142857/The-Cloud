"""数一遍砂岩星球现在还有多少旧的人形，写成 art/characters/_新设计/正式/旧人形清单.md。只读 cloud_steam 的数据。换掉几个以后重跑一次就更新。"""
import json, sys; sys.dont_write_bytecode = True; from pathlib import Path
云 = Path(__file__).resolve().parents[2]; 游 = 云.parent / 'cloud_steam'; W = json.loads((游 / 'data/world.json').read_text())['planets']['sand']; C = json.loads((游 / 'data/maps/sand_ji.json').read_text())
AT = {b['id']: b['at'] for b in json.loads((游 / 'data/maps/sand.json').read_text())['blocks']}; SHOT = json.loads((云 / 'docs/砂岩星球/打磨/镜头.json').read_text())['镜头']
T = {'morning': '早', 'noon': '午', 'afternoon': '下午', 'evening': '傍晚'}; P = list(T); 新 = {'sand_counter', 'sand_zhengyi', 'sand_jiaoshu', 'sand_kid'}; 兽 = {'sand_niu', 'sand_goose'}
place = lambda a: '陶瓦镇' if a in ('sand_huaishu', 'sand_zhenxi', 'sand_yaopo', 'sand_tukeng') else '赶集路' if a in ('sand_ganji', 'sand_lan_dong') else '暗渠' if a.startswith('sand_qu') else '集市'
干 = dict(haul='拉绳子提水', roll='躺在屋脊上打滚', scoop='捞面', eat='吃面', hitch='背着一筐罐子，往上颠一颠', count='数碎片', shoo='坐着轰人', toss='抛陶片玩', splash='泼水', feed='扔草喂牛', crack='坐着甩鞭子', peer='探头看，挠头', ponder='写信，停笔想', shout='吆喝', suspense='说书，卖关子', drum='敲鼓', badmouth='牵着牛讲价', stash='往怀里藏东西', snatch='伸手摸东西', startle='打瞌睡，惊醒', shake='抖布', spray='给菜洒水', dredge='淘泥', tug='拉绳', brave='逞能往水边凑', pour='倒茶', pulse='把脉')
房 = {'mian': '面铺', 'pi': '拉坯铺', 'che': '车马店', 'peng': '坯棚', 'liang': '粮水铺', 'yao': '药铺', 'xin': '写信的屋', 'tang': '糖铺', 'cha': '茶馆', 'gu': '敲鼓的家', 'bie': '老瘪的棚', 'tao': '淘渠人家', 'gang': '大缸茶铺'}
块 = {'sand_huaishu': '槐树下', 'sand_zhenxi': '镇西', 'sand_yaopo': '窑坡', 'sand_tukeng': '土坑'}
def near(a, x, y):
    X, Y = AT[a][0]+x, AT[a][1]+y; q = min((q for q in SHOT if q['镜头'][0] <= X <= q['镜头'][0]+480 and q['镜头'][1] <= Y <= q['镜头'][1]+270), key=lambda q: (abs(q['脚'][1]-Y) > 25, '屋' in q, abs(q['镜头'][0]+240-X)), default=None); return f"({round(X)}, {round(Y)})" + (f" {q['号']}" if q else '')
def spot(s):
    d = 干.get(s.get('act')) or {'lie': '躺着睡', 'sit': '坐着', 'wait': '坐着等'}.get(s.get('base'), '站着'); h = s.get('house'); w = ''.join(T[k]+'、' for k in s['when'])[:-1]
    return f"{w}：{near(s['area'], s['at'], s['y'])}，{(房[h]+'里') if h else '外面'}，{d}"
O = ['# 旧的人形还剩多少（12-25，`tools/beings/清单.py` 数的，换掉几个以后重跑就更新）', '', '坐标是「槐树下」那套（左上角 0, 0），后面跟着最近的打磨镜头；没跟编号的，那儿还没有定镜头。']; N = {}; tot = {}
for pl in ('陶瓦镇', '赶集路', '暗渠', '集市'):
    G = {}
    for s in W['residents']:
        if place(s['area']) == pl: G.setdefault((s['name'], s['who']), []).append(s)
    人 = {k: v for k, v in G.items() if k[1] not in 兽}; 旧 = {k: v for k, v in 人.items() if k[1] not in 新}
    pt = [s for s in W['patrols'] if place(s['area']) == pl]; of = [o for o in W['police']['officers'] if any(place(q['area']) == pl for q in o['posts'])]; N[pl] = (len(人), len(人)-len(旧), len(pt), len(of))
    O += ['', f'## {pl}', '']
    if not 人: O += ['有名字的一个都没有，也没有警察。路人是集市那条人流往西伸过来的一段：早上约 13 个，中午没有，下午约 6 个，傍晚约 13 个。']; continue
    O += ['| 谁 | 图 | 什么时候、在哪、干什么 |', '|---|---|---|']
    for (n, w), v in 人.items(): O.append(f"| {n}{'（新的已画好）' if w in 新 else ''} | `{w}` | " + '<br>'.join(spot(s) for s in v) + ' |')
    for s in pt: O.append(f"| {s['name']}（会抓人的） | `{s['who']}` | {''.join(T[k] for k in s['when'])}：{near(s['area'], s['at'], s['y'])}，{(房[s['house']]+'里，') if s.get('house') else ''}{'站岗' if s['kind'] == 'guard' else '打瞌睡，偶尔抬头'} |")
    for o in of: O.append(f"| {o['id']}（警察） | `{o['who']}` | " + '<br>'.join(f"{'、'.join(T[k] for k in q['when'])}：{near(q['area'], q['at'], q['y'])}，{ {'walk': '来回走', 'nap': '午睡', 'sit': '坐着查人', 'stand': '站着查人', 'busy': '低头忙'}[q['act']]}" for q in o['posts']) + ' |')
GAP = [0, 200, 96, 46, 30]; est = lambda f, p: 0 if not f['crowd'][p] else (f['b']-f['a'])/(GAP[f['crowd'][p]]*.95)
O += ['', '### 集市的路人和守摊的（`scripts/crowd.gd` 现排的，没有名字，共用 `sand_crowd_01`～`18` 这 18 张）', '', '| | 早 | 午 | 下午 | 傍晚 |', '|---|---|---|---|---|']
for f in C['flow']: O.append(f"| {f['id']}（x {AT[C['block']][0]+f['a']}～{AT[C['block']][0]+f['b']}，{f['way']}） | " + ' | '.join(str(round(est(f, p))) for p in P) + ' |')
路 = {p: sum(est(f, p) for f in C['flow']) for p in P}; 守 = {p: sum(p in k['when'] for k in C['keepers']) for p in P}
O += ['| **路人合计，约** | ' + ' | '.join(f'{路[p]:.0f}' for p in P) + ' |', '| **守摊的** | ' + ' | '.join(str(守[p]) for p in P) + ' |', '', f"路人的数是按路长和间隔算的，代码里随机排，会差几个。守摊的一共 {len(C['keepers'])} 个：" + '、'.join(k['shop'] for k in C['keepers']) + '。']
O += ['', '## 画在别处的人形，也别漏', '', '- **远景赶路的小人**：`cloud_steam/art/jing/远新/` 里 `赶路_牵驴`、`赶路_袍子`、`赶路_挑担`、`赶路_背筐`，8 像素高，走在集市远处的路上（`sand_jing.json` 的 `far_new.things`），看得出是人。远处的牛车上没有人。', '- **摊前的半身像**：只有卖罐子的一套（`art/steal/jar_seller/`），白天的摊主共用。换掉这三个摊主时半身像要跟着重画。', '- **谷底（canyon，不在镇上）**：数哥、瞌叔、大个，加上豆子、缸婆、驼叔共用这几张图。豆子和缸婆一换，那边也跟着换成新的。', '- 前景里的稻草人是稻草人，不算。凉沟的数据里没有居民。']
O[3:3] = ['', '| 地方 | 有名字的 | 其中新的已画好 | 会抓人的居民 | 警察 |', '|---|---|---|---|---|'] + [f'| {k} | {a} | {b} | {c} | {d} |' for k, (a, b, c, d) in N.items()] + [f"| **合计** | **{sum(v[0] for v in N.values())}** | **{sum(v[1] for v in N.values())}** | **{sum(v[2] for v in N.values())}** | **{sum(v[3] for v in N.values())}** |", '', f"另有集市的路人（最多的时候是{T[max(P, key=路.get)]}，约 {max(路.values()):.0f} 个，共用 18 张图）和守摊的 {len(C['keepers'])} 个（也用那 18 张）。牛和鹅不算人，没列。"]
(云 / 'art/characters/_新设计/正式/旧人形清单.md').write_text('\n'.join(O)+'\n'); print('\n'.join(O))
