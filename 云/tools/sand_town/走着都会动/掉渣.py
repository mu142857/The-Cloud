"""走过去会掉渣的地方（sand-touch，12-25）。python3 -B 掉渣.py 写 云/art/sand_town/走着都会动/grit.json，scripts/grit.gd 读；另外给 看掉渣.py 用，算法两边一样，改一边要改另一边。坐标 = 镇坐标。
四种：渠沿 = 走着走着蹭下一两粒，掉进水里打出小圈（哪儿有水照 wet.gd 的水面，全暗渠都管）
     台阶 = 碎砖台阶，踩一脚滚下去一两粒，一级一级跳；漏 = 木台阶，沙从踏板前沿漏下去；沙堆 = 走过去，沙子顺着面往下滑一小股；蹭土 = 头碰着树根，根上的土掉下来；抖 = 蹭着水草，水珠往两边溅；漏水 = 断了的管子口上隔七八秒掉一滴，不用人碰；滴 = 凉沟的木台阶常年湿着，踩一脚，踏板底下掉两三滴水
顶 = 画出来的每一列最上头那一行，从正用着的图里量的。大图重画过就再跑一遍。"""
import json, sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np; from PIL import Image
C = Path(__file__).resolve().parents[4]; S = C / 'cloud_steam'; O = C / '云/art/sand_town/走着都会动'; sys.path.insert(0, str(S / 'tools')); import fresh
AT = {b['id']: b['at'] for b in json.loads((S / 'data/maps/sand_lg.json').read_text())['blocks'] + fresh.blocks(True)}; 读 = lambda p: np.array(Image.open(p).convert('RGBA'))
def 顶(b, 线, 上=9, 下=9):
    """线 = 走线（块坐标）。从线往上 9 格起往下找：第一格实的、上头那格是空的；后头有石头、柱子挡着，就找比上头亮得最多的那一行（踏板的亮边）。最后一列一列看：单独跳出去的照旁边的"""
    A = 读(S / f'art/newlook/areas/{b}/main.png').astype(int); 亮 = A[..., :3].sum(-1); a = A[..., 3] > 0; xs, ys = zip(*线); o = []
    for x in range(int(xs[0]), int(xs[-1]) + 1):
        y = float(np.interp(x, xs, ys)); 候 = [v for v in range(int(y) - 上, int(y) + 下) if a[v, x] and not a[v - 1, x]]; o.append(min(候, key=lambda v: abs(v - y)) if 候 else max(range(int(y) - 上, int(y) + 下), key=lambda v: 亮[v, x] - 亮[v - 1, x]))
    o = [int(np.median(o[max(i - 2, 0):i + 3])) for i in range(len(o))]
    return AT[b][0] + int(xs[0]), [int(v) + AT[b][1] for v in o]
def 台(名, b, 线, 色, 种='台阶'): x0, t = 顶(b, 线); return dict(kind=种, name=名, x0=x0, tops=t, ink=色)
砖 = ['f2bd94', 'c07858', '6a3226']; 陶 = ['c98a68', '9a5c44', '5a3026']; 水 = ['f4fff6', 'a9d9c4', '4f8f7e']; 木沙 = ['ffe2b8', 'e6bd8c', 'c0905f']
def 堆(名, b, prop, 右):
    p = next(p for p in fresh.walk(b, True)['props'] if p['id'] == prop); a = 读(S / f"art/newlook/areas/{b}/props/{p.get('file', prop)}.png"); m = a[..., 3] > 0; x, y = AT[b][0] + p['at'][0], AT[b][1] + p['at'][1]
    t = [int(np.flatnonzero(m[:, i])[0]) for i in range(右)]; return dict(kind='沙堆', name=名, x0=x, tops=[y + v for v in t] , foot=y + a.shape[0], ink=['ffe6c0', 'e0a578', '9a5636'])
地方 = [台('塌井西坡', 'sand_qu_s4', [(100, 424), (160, 466), (300, 506)], 砖), 台('塌井东坡', 'sand_qu_s4', [(300, 506), (440, 466), (500, 424)], 砖),
       台('土坑西坡', 'sand_tukeng', [(256, 412), (314, 520)], 砖), 台('土坑东坡', 'sand_tukeng', [(430, 524), (490, 412)], 砖),
       台('东坡木台阶', 'sand_ji_x4', [(520, 528), (860, 273)], 木沙, '漏'), 堆('坑底的红泥', 'sand_tukeng', '坑底的红泥', 22),
       dict(kind='蹭土', name='黑道的细根一', x0=5638, x1=5662, y=-1558, foot=-1528, ink=['7a5a36', '5a3f26', '46301c']), dict(kind='蹭土', name='黑道的细根二', x0=5745, x1=5769, y=-1542, foot=-1515, ink=['7a5a36', '5a3f26', '46301c']),
       台('窖水路坡', 'sand_qu_x2', [(560, 402), (760, 260)], 陶), 台('窖水路的碎石', 'sand_qu_x2', [(20, 420), (90, 417)], 陶),
       台('姥姥家西梯', 'sand_lg_yao', [(180, 860), (330, 720)], 水, '滴'), dict(kind='抖', name='水草堆', x0=6690, x1=6718, y=-1428, foot=-1415, ink=水),
       dict(kind='漏水', name='街底下的断水管', x0=421, x1=422, y=432, foot=509, ink=['f0d8c4', 'b08c7c', '6e4a44']),
       dict(kind='掉灰', name='东崖二台的台沿', x0=7886, x1=7898, y=-2884, foot=-2700, ink=['7e5a32', '5a402c', '463020']),      # 石台底下隔几秒掉一小撮，不用人碰
       dict(kind='掉灰', name='东坡底下缺了的砖', x0=9522, x1=9552, y=928, foot=967, ink=['a8755c', '8a5a48', '6b4032']),      # 台阶侧面砖塌了一角，隔几秒掉一小撮
       dict(kind='掉灰', name='东坡中台斜木板底下', x0=9566, x1=9592, y=694, foot=728, ink=['a8835c', '6b4a34', '4a3226']),      # 早上这一带没人
       dict(kind='飘', name='岩缝那线光', x0=6769, x1=6740, to=dict(morning=6698, noon=6740, afternoon=6713, evening=6672), y=-823, foot=-793, ink=['a8905c', '8a7444'])]      # 一线光里慢慢飘的灰，从 (x0, y) 到 (x1, foot)；to = 四个时段各落在哪一列
# 暗渠漏沙的坡脚：踩出印、带起一小股沙、沙沙响，underfoot.gd 读；hiss = 落沙声从哪儿来、多近最响、多远听不见，grit.gd 放
漏沙 = [dict(name='暗渠漏沙', x0=3585, x1=3680, y=-1172, kind='沙', ink='b8764e', lit=.3, hiss=dict(x=3633, y=-1190, near=30, far=230, db=-21))]
def 盘影():
    """旧铜盘的盘面一行一行从第几格到第几格（照 最不像壁纸/第二轮.py 的 铜盘() 那个斜椭圆，只要里头，盘沿不算）。她走过去，影子只落在这里头"""
    h, w = 62, 47; Y, X = np.mgrid[0:h, 0:w]; c, d = np.cos(-.32), np.sin(-.32); a, b = X - 21, Y - 19; m = np.hypot((a * c + b * d) / 13.5, (-a * d + b * c) / 19.5) < np.where(b > 0, .81, .74); ys = np.flatnonzero(m.any(1))
    return dict(name='旧铜盘', at=[1986, -1191 + int(ys[0])], wide=w, rows=[[int(np.flatnonzero(m[y])[0]), int(np.flatnonzero(m[y])[-1]) + 1] for y in ys], over=['cliff', 2], foot=61 - int(ys[0]), aside=36, high=.93, tilt=.2)
if __name__ == '__main__':
    O.mkdir(parents=True, exist_ok=True); (O / 'grit.json').write_text(json.dumps({'_comment': '云/tools/sand_town/走着都会动/掉渣.py 写的，别手改。scripts/grit.gd 读', 'edge': ['b89a76', '8d7458', '54402f'], 'spots': 地方, 'sand': 漏沙, 'shades': [盘影()]}, ensure_ascii=False)); 
    for d in 地方: t = d.get('tops', []); print(d['kind'], d['name'], d['x0'], len(t), '级' if t else '', sum(a != b for a, b in zip(t, t[1:])), '最大一跳', max([abs(a - b) for a, b in zip(t, t[1:])] or [0]))
