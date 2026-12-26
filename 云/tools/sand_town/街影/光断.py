"""光穿不穿实物：屋外、暗渠五道光的「断」和要盖的小图。在 cloud_steam 下跑：python3 -B ../云/tools/sand_town/街影/光断.py
只写 云/art/sand_town/光断/待审/ 和 断.json，不碰工程。后面加 写 = 把「断」加进这个工程的 data/sun/taowa.json（只加不盖，跑几遍都一样），不出图。断.json 里：块 = 往 taowa.json 每块「光柱」里加的「断」；屋 = 往「屋」里加的「断」；件 = 要装的小图"""
import json, re, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
OUT = Path(__file__).resolve().parents[3] / 'art/sand_town/光断'; 待 = OUT / '待审'; 待.mkdir(parents=True, exist_ok=True); L = np.array([.3, .59, .11])
开 = lambda p: np.array(Image.open(p).convert('RGBA'))
def 桶影():
    """井里吊着的那只桶：影子只占桶那么宽（1067～1080），边上一两格半暗，左右边随着往下歪一点，不是尺子切的。外头的窄条一格都不碰"""
    歪 = (0, 1, 0, 1, 2, 1, 1, 2, 1); y = [-1257 + round(142 * i / 8) for i in range(9)]
    圈 = lambda 缩: [[1067 + 缩 + w, q] for w, q in zip(歪, y)] + [[1080 - 缩 - w2, q] for w2, q in zip((1, 0, 0, 1, 0, 1, 0, 0, 1), y[::-1])]
    return [[圈(0), .5], [圈(2), .3]]
块 = {
 'sand_huaishu': {0: [[[[889, 484], [892, 480], [905, 477], [905, 490], [914, 491], [915, 507], [940, 507], [940, 470], [905, 470], [893, 474], [889, 480]], 0]]},      # 土墩和它后头
 'sand_qu_x1': {0: 桶影()},                          # 井里吊着的那只桶。只断桶那么宽，两边漏下来的窄条照原来的亮
 'sand_qu_x2': {0: [[[[2446, -1165], [2476, -1165], [2476, -1110], [2446, -1110]], 0]], 1: [[[[2446, -1165], [2476, -1165], [2476, -1110], [2446, -1110]], 0]]},      # 菜圃后排的花盆
 'sand_qu_x4': {0: [[[[4803, -1292], [4680, -1292], [4680, -1180], [4803 + round(112 * k), -1180]], m] for k, m in ((.36, .1), (.46, .5), (.56, .65), (.66, .8))]},                          # 台阶尖底下
}
屋 = {'sand_huaishu/gang': [[66, 103, 127, 1]], 'sand_huaishu/shu': [[110, 138, 228, 1]], 'sand_huaishu/pi': [[192, 225, 117, 1], [203, 242, 166, -.5], [201, 228, 183, 1]],
 'sand_ji_s4/liang2': [[65, 82, 49, 6], [57, 73, 57, 6], [73, 96, 57, 7], [55, 91, 73, 6]], 'sand_ji_x4/cha': [[92, 119, 77, 1]], 'sand_qu_s3/xie': [[109, 133, 114, 1]], 'sand_ji_x2/xin': [[30, 75, 108, 1]]}
窖照人 = ([8192, 1100, 8192, 1190, 8, 32, 0.9], [8191, 1100, 8183, 1190, 8, 16, 0.9])      # 水窖照在人身上的那条：跟画一样往左下斜，瓜挡掉的那半不照。前 = 原来的
件 = []
def 存(名, a, 在, over, 装进, 说):
    ys, xs = np.nonzero(a[..., 3]); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; Image.fromarray(a[y0:y1, x0:x1].astype(np.uint8)).save(待 / (名 + '.png'))
    件.append({'名': 名, 'at': [int(在[0] + x0), int(在[1] + y0)], 'size': [int(x1 - x0), int(y1 - y0)], 'over': over, '装进': 装进, '说': 说})
def 槐地():
    """土墩后头那截地：亮块在墩子左脚收住。右边不亮的地翻过来铺，收口用原来左头的碎边翻过来，压到不亮的那几档"""
    m = 开('art/newlook/areas/sand_huaishu/main.png'); AT = json.loads(Path('data/maps/sand.json').read_text())['blocks']; ax, ay = next(b['at'] for b in AT if b['id'] == 'sand_huaishu')
    y0, y1, x0, x1 = 505, 524, 890, 940; g = m[y0 - ay:y1 - ay]; o = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); 尾 = 940; 暗 = np.array([88, 48, 36])
    for x in range(x0, x1):
        for y in range(y1 - y0):
            c = g[y, x - ax]; 边 = x0 + 4 + round(1.8 * np.sin(y * .62 + .4) + .8 * np.sin(y * 1.3 + 1))
            if not c[3] or x < 边 or c[:3] @ L < 62: continue
            s = g[y, 尾 + (尾 - x) - ax]; k = max(0., 1 - (x - 边) / 9.)      # 越靠近亮块越像碎边
            d = s[:3] if s[:3] @ L < 95 else 暗; 碎 = g[y, 861 - (x - 边) - ax, :3] if x - 边 < 24 else d; 碎 = 碎 if 碎 @ L < 118 else np.array([150, 92, 66]) if k > .55 else np.array([112, 62, 46]) if k > 0 else d
            o[y, x - x0] = [*(碎 if x - 边 < 14 else d), 255]
    存('地_槐树下西_墩后', o, (x0, y0), ['main', 2], '新/地_槐树下西_墩后.png', '土墩后头的地不亮了；早中晚都盖着，压在 新/晚/地_huaishu_huaishu.png 上头')
def 堆():
    """x4 台阶尖左边那半堆碎石：太阳那道线左边的压成没晒着的"""
    m = 开('art/newlook/areas/sand_qu_x4/cliff.png'); ax, ay = next(b['at'] for b in json.loads(Path('data/maps/sand.json').read_text())['blocks'] if b['id'] == 'sand_qu_x4')
    x0, y0, w, h = 4770, -1288, 70, 52; g = m[y0 - ay:y0 - ay + h, x0 - ax:x0 - ax + w].astype(float); Y, X = np.mgrid[:h, :w]; 线 = lambda k: 4803 + k * (Y + y0 + 1292) + 1.6 * np.sin(Y * .9) + 1.2 * np.sin(Y * .37 + 1); 亮 = g[..., :3] @ L; 黄 = (g[..., 0] > 185) & (g[..., 0] - g[..., 2] > 70)
    几 = np.select([X + x0 < 线(.40), X + x0 < 线(.52), X + x0 < 线(.64)], [1, .6, .3], 0.); on = (几 > 0) & 黄 & (g[..., 3] > 0); o = np.zeros((h, w, 4)); 级 = np.clip((亮 - 130) / 70, 0, 1); 级 = np.floor(级 * 3 + .5) / 3; 低, 高 = np.array([152, 76, 46.]), np.array([186, 102, 58.])
    o[on, :3] = (g[..., :3] + (低 + (高 - 低) * 级[..., None] - g[..., :3]) * 几[..., None])[on]; o[on, 3] = 255; 存('堆_x4_尖下', o, (x0, y0), ['cliff', 1], '新/渠/堆_x4_尖下.png', '台阶尖底下那半堆碎石不再晒着')
def 窖():
    """水窖那束光：原来 窖光.png 把照亮的两串瓜连光一起画死了，瓜在底下晃也看不见。拆成三张，从下往上：窖光（瓜后头只剩墙和光）、窖光_瓜影（左边那串挡掉的，跟着瓜晃，晚半拍）、窖瓜_亮（照亮的两串，和 窖拱_动 里那两串同一套数、同一个位置）"""
    开图 = lambda n: Image.open('art/jing/新/渠/' + n).convert('RGBA'); W = {w['pic'].split('/')[-1]: w for w in json.loads(Path('data/maps/sand_jing.json').read_text())['wide']}
    a = np.array(开图('窖光.png')).astype(int); x0, y0 = W['窖光.png']['at']; H, w = a.shape[:2]; Y, X = np.mgrid[:H, :w]; Y, X = Y + y0, X + x0
    k = 开('art/newlook/areas/sand_ji_x3/main.png'); ax, ay = next(b['at'] for b in json.loads(Path('data/maps/sand.json').read_text())['blocks'] if b['id'] == 'sand_ji_x3'); 墙 = Image.fromarray(k[y0 - ay:y0 - ay + H, x0 - ax:x0 - ax + w])
    def 叠(底, im, at): t = Image.new('RGBA', 底.size); t.paste(im, (at[0] - x0, at[1] - y0)); o = 底.copy(); o.alpha_composite(t); return o
    墙 = 叠(墙, 开图('窖拱.png'), W['窖拱.png']['at']); 挂 = W['窖拱_动.png']; 张 = 开图('窖拱_动.png'); 静 = Image.new('RGBA', tuple(挂['size'])); 亮 = np.zeros((*张.size[::-1], 4), np.uint8); 零 = 挂['hang']['bits'][:2]
    for b in 挂['hang']['bits']: c = b['cell']; 静.alpha_composite(张.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])), tuple(b['at']))
    有瓜 = np.array(叠(墙, 静, 挂['at'])).astype(int); 墙 = np.array(墙).astype(int); 瓜 = (有瓜 != 墙).any(-1) & (a[..., 3] > 0); 光 = a[..., :3] - 有瓜[..., :3]; 原 = np.array(张)      # 光是加上去的：减掉墙和瓜就是光
    b1 = a.copy(); b1[瓜, :3] = (墙[..., :3] + 光)[瓜]; Image.fromarray(np.clip(b1, 0, 255).astype(np.uint8)).save(待 / '窖光.png'); 件.append({'名': '窖光', 'at': [x0, y0], 'size': [w, H], 'over': ['main', 1], '装进': '新/渠/窖光.png', '说': '换掉原来那张，位置大小不变。只是把画死在上头的两串瓜换成瓜后头的墙，光没动'})
    斜 = -10 / 88; 起 = X - 斜 * (Y - 1165); 顶 = np.where(X > 8182, 1158, 1160); 影 = (Y >= 顶) & (起 > 8168.5) & (起 < 8187 + .8 * np.sin(Y * .8)) & (a[..., 3] > 0); 边 = 影 & ((起 > 8185.4) | (Y < 顶 + 2)); 留 = np.where(边, .6, .28)[..., None]
    o = np.zeros((H, w, 4)); o[..., :3] = np.round(b1[..., :3] * 留 + 墙[..., :3] * (1 - 留)); o[影, 3] = 255; o[~影] = 0; 存('窖光_瓜影', o, (x0, y0), ['main', 1], '新/渠/窖光_瓜影.png', '左边那串瓜的影子。紧跟在 窖光.png 后头')
    e = 件[-1]; 左 = 零[0]; 宽 = 3; gx, gy = 挂['at'][0] + 左['at'][0], 挂['at'][1] + 左['at'][1]; w1, h1 = e['size']; 差 = (gx + 左['cell'][2] / 2 - e['at'][0] - w1 / 2) / 95      # 风从左往右走，先把两件中心差的那点补平，再晚半拍
    e['sheet'] = [w1, h1]; e['hang'] = {'period': 挂['hang']['period'], 'bits': [{'kind': '摆', 'at': [宽, 0], 'hold': gy - e['at'][1], 'long': 左['long'], 'most': 左['most'], 'late': round(左['late'] + 差 + .5, 2), 'cell': [0, 0, w1, h1]}]}; e['at'] = [e['at'][0] - 宽, e['at'][1]]; e['size'] = [w1 + 宽 * 2, h1]
    for b in 零:                                                                    # 照亮的瓜：每一格自己的颜色加上那儿的光
        cx, cy, cw, ch = b['cell']
        for v in range(ch):
            for u in range(cw):
                if 原[cy + v, cx + u, 3]:
                    p, q = 挂['at'][0] + b['at'][0] + u - x0, 挂['at'][1] + b['at'][1] + v - y0; 里 = 0 <= p < w and 0 <= q < H and a[q, p, 3]; 亮[cy + v, cx + u] = [*(np.clip(a[q, p, :3], 0, 255) if 里 else 原[cy + v, cx + u, :3]), 255]
    r, d = max(b['cell'][0] + b['cell'][2] for b in 零), max(b['cell'][1] + b['cell'][3] for b in 零); Image.fromarray(亮[:d, :r]).save(待 / '窖瓜_亮.png')
    件.append({'名': '窖瓜_亮', 'at': 挂['at'], 'size': 挂['size'], 'over': ['main', 1], '装进': '新/渠/窖瓜_亮.png', '说': '照亮的两串瓜，紧跟在 窖光_瓜影.png 后头。hang 照抄 窖拱_动 的头两条，窖拱_动 的数改了这里跟着改', 'sheet': [r, d], 'hang': {'period': 挂['hang']['period'], 'bits': 零}})
缝 = ((3066, 3), (3073, 6), (3084, 4))                                               # 坡口那根木头上烂穿的三道：左边从哪儿起、多宽
def 坡口():
    """坡脚口子上横着一整根木头，光却从木头底下冒出来。木头烂穿了三道斜口，天光从口子里下去；木头还是那根，顶上一样高"""
    m = 开('art/newlook/areas/sand_yaopo/main.png').astype(float); ax, ay = next(b['at'] for b in json.loads(Path('data/maps/sand.json').read_text())['blocks'] if b['id'] == 'sand_yaopo'); x0, y0, w, h = 3060, 397, 34, 10; g = m[y0 - ay:y0 - ay + h, x0 - ax:x0 - ax + w]; o = np.zeros((h, w, 4)); 光 = np.array([[255, 226, 178.], [250, 204, 148], [244, 184, 122]])
    for n, (l, 宽) in enumerate(缝):
        for y in range(h):
            斜 = .45 * (y - 3); 左 = l - x0 + 斜 + .7 * np.sin(y * 1.9 + n * 2); 右 = 左 + 宽 * (.55 if y < 5 else 1.) + .8 * np.sin(y * 1.3 + n)
            for x in range(w):
                if not g[y, x, 3]: continue
                if 左 <= x < 右: o[y, x] = [*光[0 if y < 5 else 1 if y < 7 else 2], 255]
                elif 右 <= x < 右 + 1: o[y, x] = [*(np.minimum(g[y, x, :3] * 1.55 + 12, 255)), 255]      # 口子朝着光的那边亮一线
                elif 左 - 1 <= x < 左: o[y, x] = [*(g[y, x, :3] * .6), 255]
    存('坡口_木头口子', o, (x0, y0), ['main', 1], '新/坡口_木头口子.png', '坡脚口子上那根木头烂穿三道，光有地方下来')
    晚 = o.copy(); 不亮 = ~((o[..., 3] > 0) & (o[..., 0] > 240)); 晚[..., :3] = np.round(晚[..., :3] * [1., .70, .46]); 晚[不亮] = 0; 存('坡口_木头口子_晚', 晚, (x0, y0), ['main', 2], '新/晚/坡口_木头口子.png', '只在傍晚：口子里的天光变橙，eve = true'); 件[-1]['eve'] = True
def 坡丝():
    """木头没烂的那几截底下，光先暗一小截，往下散开又合成一片"""
    实 = [(3060, 3066), (3069, 3073), (3079, 3084), (3088, 3098)]; o = []
    for a, b in 实:
        for 长, 缩, 剩 in ((26, 2.2, .72), (13, 1.1, .62)): o.append([[[a, 405], [b, 405], [round(b + 长 * .47 - 缩), 405 + 长], [round(a + 长 * .47 + 缩), 405 + 长]], 剩])
    return {0: o}
块['sand_yaopo'] = 坡丝()
def 桌():
    """缸婆的桌子照着光那张：桌面底下的横档和左腿画着亮，光断在桌面上了，底下换成没照着的"""
    p = 'art/newlook/areas/sand_huaishu/props/缸婆的桌子'; a, b = 开(p + '_光.png'), 开(p + '.png'); a[9:] = b[9:]; Image.fromarray(a).save(待 / '缸婆的桌子_光.png'); 件.append({'名': '缸婆的桌子_光', 'at': None, 'size': [a.shape[1], a.shape[0]], 'over': None, '装进': 'art/newlook/areas/sand_huaishu/props/缸婆的桌子_光.png', '说': '换掉同名那张，大小不变'})
def 写():
    表 = Path('data/sun/taowa.json'); t = 表.read_text(); 前 = json.loads(t)
    def 去(j): j = json.loads(json.dumps(j)); [q.pop('断', 0) for b in j['块'].values() for q in b.get('光柱', [])]; [q.pop('断', 0) for q in j['屋'].values()]; j['井光'] = [窖照人[1] if q == 窖照人[0] else q for q in j['井光']]; return j
    行 = t.split('\n')
    for i, l in enumerate(行):
        if ', "断": ' in l or '"断": ' in l: 行[i] = re.sub(r', "断": \[\[\[\[.*?\], [\d.]+\]\](?=\})', '', re.sub(r'(": \{)"断": \[\[[^{}]*?\]\], ', r'\1', l))
    t = '\n'.join(行)
    for b, d in 块.items():
        for k, v in d.items():
            q = 前['块'][b]['光柱'][k]; 找 = re.compile(r'(\{"图": "' + re.escape(q['图']) + r'", "在": \[' + ', '.join(map(str, q['在'])) + r'\][^{}]*?)(\})'); 起 = t.index('"光柱": [', re.search(r'"' + b + r'": \{', t).start()); assert 找.search(t, 起), (b, k); t = t[:起] + 找.sub(lambda m: m[1] + ', "断": ' + json.dumps(v) + m[2], t[起:], count=1)
    for n, v in 屋.items():
        找 = re.compile(r'("' + n + r'": \{)'); 段 = t.index('"屋": {'); assert len(找.findall(t, 段)) == 1, n; t = t[:段] + 找.sub(lambda m: m[1] + '"断": ' + json.dumps(v) + ', ', t[段:])
    t = t.replace(json.dumps(窖照人[0]), json.dumps(窖照人[1])); assert t.count(json.dumps(窖照人[1])) == 1
    后 = json.loads(t); assert 去(前) == 去(后); assert all(后['屋'][n]['断'] == v for n, v in 屋.items()) and all(json.loads(json.dumps(v)) == 后['块'][b]['光柱'][k]['断'] for b, d in 块.items() for k, v in d.items())
    表.write_text(t); print('断：屋外', sum(map(len, 块.values())), '处，屋里', len(屋), '间')
if __name__ == '__main__':
    if '写' in sys.argv: 写()
    else: 槐地(); 堆(); 窖(); 坡口(); 桌(); (OUT / '断.json').write_text(json.dumps({'块': 块, '屋': 屋, '件': 件}, ensure_ascii=False, indent=1)); print([(q['名'], q['at'], q['size']) for q in 件])
