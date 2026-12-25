"""把几家的新图拼成玩家真正看到的一屏（480×270），顺便量数。只读各家的图，不改。
  python3 拼屏.py                 24 屏全拍，出总表
  python3 拼屏.py 08 上街西        只拍这几屏（编号或名字）
  python3 拼屏.py --看 330,400     随便一个位置：章鱼脚底在镇子坐标 (330,400)，存到 --out（不进 24 屏）
  python3 拼屏.py --对比          最新和上一套前后并排，存 对比.png
  python3 拼屏.py --存底          把最新存成上一套（只有 sand-定调一屏 用；平时拍只动「最新」，底不会被冲掉）
  镜头高度：开阔的地方（镇西、碎瓦坡往东的地面上）脚在屏幕 y 224，上街、下街、窑坡和地下 203。--看 时可以用 --脚 224 指定。
  前景：art/sand_town/前景/件.json 有就自动叠在最上面（格式看 fore()），比 45 暗的放宽到 32%，中间亮度的下限也放低；--没有前景 不叠；环境变量 前景=<别的 件.json> 换一份看。
  沙漠民居画好的几栋自动用上（逆光/沙漠房子/<id>/，没放进去的从 沙漠房子/成品/ 取）；--旧房子 全用旧的；--屋里 mian 去掉那一栋的前墙，配 --看 用。
  加 --旧房子换光：旧样子的房子也用它换过光的那半套（逆光/<房子>/、标杆_镇里/_层/、晾面、染布）。默认不用，房子要换成沙漠民居了，新房子出来后要改 old_house()。
    两种开法都不叠旧的影子层：那是左上来光画的，新地面有自己的影子。
  加 --标旧：还在用旧图的地方涂成红的，另存 标旧_*.png

新图放在 云/art/sand_town/逆光/ 就会自动用上，文件夹结构和 云/art/sand_town/ 一样：
  逆光/陶瓦镇/<块>/main.png   逆光/槐树下/cliff.png   逆光/标杆_碎瓦坡/main.png   逆光/小东西/<名>.png
  背景例外：背景/逆光/层.json 加图。图名、尺寸和旧的一样；尺寸不一样的不用，会提醒。
  逆光/陶瓦镇/<块>/平地.png、逆光/槐树下/平地.png：和 main 一样大，不透明的地方是能落影子的平地。没有就按 SHOTS 里写的深度估。
  同一个文件夹里还认两张（都和 main 一样大）：影.png = 房子和东西的影子，里面有的不会再压第二遍，没画进去的东西照样算影子；光柱.png = 叠亮。
  旧的影子层（_影、_沉、屋影、崖影……）是左上来光画的：同名的主图换新以后就不再叠；屋影那几张公共的，逆光/标杆_镇里/ 里有东西以后不再叠。
没有的用旧图顶着，总表和 数.json 里写明每屏还有多少是谁家的旧图。
叠的次序、速度、位置都用 sand-things 的 屏.py，它改了这里跟着变。"""
import sys, os, json, time; from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; TT = HERE.parent
sys.path[:0] = [str(TT / '定调一屏')]; import 定稿 as D
sys.path[:0] = [str(TT / '小东西')]; import 屏 as P
import numpy as np; from PIL import Image, ImageDraw, ImageFont
ST = P.ROOT / '云/art/sand_town'; NEW = ST / '逆光'; BG = ST / '背景/逆光'; OUT = ST / '把关'; AR = P.AR
# 编号 名字 (章鱼脚底 x, 大概的 y) 光 影子能铺多深（走的线往下多少像素是平地，0 = 只有脚下一小片）
SHOTS = [('01', '飞船', (-1525, 405), '露天', 40), ('02', '装车台', (-1180, 404), '露天', 14), ('03', '车马店', (-800, 407), '露天', 18), ('04', '桥西头', (-540, 401), '露天', 16),
         ('05', '桥上', (-220, 396), '露天', 0), ('06', '下街西_缸婆', (90, 401), '露天', 14), ('07', '面铺', (330, 400), '露天', 14), ('08', '大槐树', (510, 399), '露天', 14),
         ('09', '拉坯铺', (770, 398), '露天', 14), ('10', '瓦匠家和泥场', (1080, 399), '露天', 14), ('11', '通铺', (1470, 398), '露天', 14), ('12', '窑坡脚', (1740, 393), '露天', 10),
         ('13', '窑坡半中间', (2200, 236), '露天', 0), ('14', '碎瓦坡', (2790, 240), '露天', 0), ('15', '土坑上的桥', (3330, 398), '露天', 0), ('16', '瓜地', (3850, 407), '露天', 16),
         ('17', '上街西', (60, 180), '露天', 0), ('18', '上街小楼和银行', (438, 180), '露天', 0), ('19', '上街粮仓和鸽子房', (990, 180), '露天', 0), ('20', '晒场', (1200, 10), '露天', 8),
         ('21', '河沟底', (-260, 552), '露天', 10), ('22', '水洞', (600, 506), '地下', 0), ('23', '旧土洞', (2300, 619), '地下', 0), ('24', '土坑底', (3500, 743), '露天', 8)]
RANGE = dict(街里=dict(暗5=(12, 32), 中=(72, 130), 亮5=(150, 245), 暗占=(8, 22), 亮占=(0, 12), 彩中=(.055, .07), 彩95=(0, .10), 冷=(0, 1)),       # 背阴的街：背景露出来不到两成的屏。有漏光的那两处（x 190、1250）亮5 要 190 以上
             露天=dict(暗5=(15, 32), 中=(120, 200), 亮5=(245, 256), 暗占=(8, 20), 亮占=(18, 32), 彩中=(.055, .065), 彩95=(0, .10), 冷=(0, .5)),
             地下=dict(暗5=(10, 20), 中=(30, 50), 亮5=(230, 256), 暗占=(45, 60), 亮占=(6, 12), 彩中=(.06, .075), 彩95=(0, .10), 冷=(0, .05)))   # 定调说明 第 1 节
RANGE['地下'].update(中=(28, 55), 亮5=(80, 256), 暗占=(36, 75), 亮占=(0, 12), 彩中=(.055, .075))      # 看不见洞口的屏放宽了，见说明第 8 节；光斑和灯芯够不够亮要用眼看
RANGE['屋里'] = {**RANGE['街里'], '中': (65, 130), '暗占': (8, 28)}      # --屋里：房间那一块自己的数用 m['房间']
RANGE['实土'] = {**RANGE['街里'], '暗5': (10, 32), '中': (45, 130), '亮5': (125, 245), '暗占': (8, 40)}      # 窑坡脚、土坑底：一大块是实土
RANGE['上街满房'] = {**RANGE['露天'], '暗5': (15, 36), '中': (105, 200), '暗占': (6, 20), '亮占': (11, 32)}      # 上街、房子占到三成的屏，天露得少
def foot(x, y): return 224 if y > 300 and (x < -480 or 3060 < x) and y < 460 else 203      # 章鱼脚底在屏幕哪一行
# ------------------------------------------------------------------ 取图：先找新的
_p0 = P.pic
def _old_pic(p):                                       # 别的对话可能正写到一半，读坏了等一下再读
    for i in range(5):
        try: return _p0(p)
        except (OSError, SyntaxError): P._c.pop(p, None); time.sleep(.6)
    WARN.add(f'{p} 读不出来'); return None
KEY = {}; WARN = set()
def owner(p):
    s = str(p)
    if '/背景/' in s: return '背景'
    if '/octo' in s or '章鱼' in s: return '章鱼'
    if '/小东西/' in s or '/小物件/' in s or '/props/' in s or '_镇里/件/' in s: return '小东西'
    if '/houses/' in s or '/标杆_镇里/' in s: return '房子'
    return '地面' if '/areas/' in s or '陶瓦镇' in s or '槐树下' in s or '碎瓦坡' in s else '别的'
def news(p):
    """p 的新图可能在哪儿。"""
    p = Path(p)
    if ST in p.parents: r = p.relative_to(ST); return [] if r.parts[0] in ('逆光', '把关', '背景') else [NEW / r] + ([NEW / '标杆_碎瓦坡/main.png'] if str(r) == '陶瓦镇/sand_yaopo/main.png' else [])
    if AR not in p.parents: return []
    b, *t = p.relative_to(AR).parts; R = [NEW / '槐树下'] if b == 'sand_huaishu' else [NEW / '陶瓦镇' / b]
    if t[0] == 'houses': return [NEW / t[1] / t[2], ST / t[1] / t[2]]
    if t[0] == 'props': return [NEW / '小物件' / t[-1], R[0] / 'props' / t[-1], ST / '小物件' / t[-1]]
    X = {'sand_yaopo': 'main.png', 'sand_tukeng': 'main_土坑.png'}
    if t[0] == '平地.png': return []
    return [R[0] / t[0]] + ([NEW / '标杆_碎瓦坡' / X[b]] if b in X and t[0] == 'main.png' else [])
# 沙漠民居：逆光/沙漠房子/<id>/ 里有就用；还没放进去的先从 沙漠房子/成品/ 取。at 跟着新图换，接法照它的 接入说明.md
NH = {}; WHO = dict(缸婆=('gang', 'mian'), 街后=('gang', 'mian', 'pi'), 拉坯铺=('pi', 'yan'), 竹架=('yan', 'pu'), 通铺=('pu',), 龙窑=('yao',), 晒场=('peng',), 粮仓=('liang', 'tuo'), 鸽子房=('shu',), 车马店=('che',)); INN = None
for _d in (ST / '沙漠房子/成品', NEW / '沙漠房子'):
    for _f in _d.glob('*/说明.json') if '--旧房子' not in sys.argv else (): _q = json.loads(_f.read_text()); 'id' in _q and NH.__setitem__(_q['id'], (_f.parent, _q['at']))
BACK = next((d / '后排' for d in (NEW / '沙漠房子', ST / '沙漠房子/成品') if (d / '后排/叠顶.png').exists()), None) if NH else None
for _b in P.B.values():
    for _h in _b['w'].get('houses', []):
        if _h['id'] in NH: _h['at'] = [NH[_h['id']][1][0] - _b['x'], NH[_h['id']][1][1] - _b['y']]
    for _p in _b['w'].get('props', []):
        if 'pi' in NH and _p['id'] in ('屋顶晾坯架', '屋顶湿罐'): _p['at'] = [_p['at'][0], _p['at'][1] - 9]
OFF = {k for k, w in {'缸婆_墙': ('gang', 'mian'), '缸婆_沉': ('gang', 'mian'), '缸婆_影': ('gang',), '下街_沉': ('gang', 'mian', 'pi'), '叠顶_沉': ('gang', 'mian'), '屋影_面铺': ('mian',), '屋影_拉坯铺': ('pi',), '拉坯铺_墙': ('pi', 'yan'), '拉坯铺_影': ('pi', 'yan'), '拉坯铺_沉': ('pi', 'yan'), '通铺_墙': ('pu',), '通铺_沉': ('pu',), '龙窑_影': ('yao',), '粮仓_墙_liang': ('liang',), '粮仓_墙_tuo': ('tuo',), '粮仓_影': ('liang', 'tuo'), '粮仓_影_liang': ('liang',), '粮仓_影_tuo': ('tuo',), '鸽子房_影': ('shu',), '车马店_墙': ('che',), '车马店_影': ('che',)}.items() if all(i in NH for i in w)}   # 贴着旧墙画的，新房子不要
_mk = {}; SHIFT = {}; DOVE = {'鸽子_屋脊一': (267, 6, 'piao'), '鸽子_屋脊二': (593, 36, 'bank')}      # 屋脊两只鸽子的新落脚点（镇子坐标）
ALSO = lambda n: next((d / n for d in (NEW / '沙漠房子', ST / '沙漠房子/成品') if (d / n).exists()), None) if NH else None      # 不是房子的两样：晒场染布/、崖上罐架/
def cloths(p):
    """晒场那排新染布合成一张，顶在旧的染布1 的位置上画，再挪到它自己的地方。"""
    f = ALSO('晒场染布/件.json'); J = json.loads(f.read_text()); o = json.loads((P.TN / '件.json').read_text())['染布1']; x, y = min(q['x'] for q in J.values()), min(q['y'] for q in J.values())
    c = Image.new('RGBA', (max(q['x'] + q['w'] for q in J.values()) - x, max(q['y'] + q['h'] for q in J.values()) - y))
    for n, q in J.items(): t = _old_pic(f.parent / f'{n}.png').crop((0, 0, q['w'], q['h'])); c.alpha_composite(t, (q['x'] - x, q['y'] - y))
    SHIFT[id(c)] = (x - o['x'], y - o['y']); return c
def swap(p):
    """新房子要换、要拿掉的图。不归它管就返回 False。"""
    t = p.parts
    if 'houses' in t and t[-2] in NH:
        f = NH[t[-2]][0] / t[-1]; return None if INN == t[-2] and p.stem in ('前墙', '前景') or not f.exists() else (_old_pic(f), f)
    if INN and any(x.get('fades') == INN and p.name in (x['id'] + '.png', x['id'] + '_影.png') for b in P.B.values() for x in b['w'].get('props', [])): return None
    if p.stem.startswith('染布') and t[-2] == '件' and ALSO('晒场染布/件.json'):
        if p.stem != '染布1': return None
        if p not in _mk: _mk[p] = cloths(p)
        return _mk[p], ALSO('晒场染布/件.json')
    if p.stem in DOVE and DOVE[p.stem][2] in NH:
        if p not in _mk: fx, fy, _ = DOVE[p.stem]; o = json.loads((P.TN / '件.json').read_text())[p.stem]; c = next((_old_pic(q) for q in news(p) if fresh(q)), None) or _old_pic(p); c = c.copy(); SHIFT[id(c)] = (fx - o['w'] // 2 - o['x'], fy - o['h'] - o['y']); _mk[p] = c
        KEY[id(_mk[p])] = ('小东西', True, p); return _mk[p], p
    if t[-2] != '_层' or '标杆_镇里' not in t: return False
    if p.stem in ('粮仓_墙', '鸽子房_墙') and ALSO(f'上街的墙/{p.stem}.png'): return _old_pic(ALSO(f'上街的墙/{p.stem}.png')), ALSO(f'上街的墙/{p.stem}.png')
    if p.stem == '龙窑_后' and ALSO('崖上罐架/龙窑_后.png'): return _old_pic(ALSO('崖上罐架/龙窑_后.png')), ALSO('崖上罐架/龙窑_后.png')
    if p.stem in OFF: return None
    if p.stem == '叠顶' and BACK: return _old_pic(BACK / '叠顶.png'), BACK / '叠顶.png'
    if 'pi' in NH and p.stem in ('拉坯铺_墙', '拉坯铺_影', '拉坯铺_沉'):          # 只留言言家那半
        if p not in _mk: o, y = _p0(p), p.with_name(p.stem + '_yan.png'); a, b = P.at(p), P.at(y); c = Image.new('RGBA', o.size); c.paste(_p0(y), (b[0] - a[0], b[1] - a[1])); _mk[p] = c
        return None if stale(p) else (_mk[p], p)
    return False
HOUSES = {q.name for q in AR.glob('*/houses/*')}; OLDH = '--旧房子换光' in sys.argv; SKIP = set()
def old_house(q):
    """旧样子房子的换光图。房子要换成沙漠民居，这批只铺了一半，默认不用，免得新旧混着。"""
    if NEW not in q.parents: return False
    t = q.relative_to(NEW).parts
    if t[-1] in ('后一.png', '后二.png'): return False      # 桥西头的坡，sand-land 重画的
    if t[0] == '标杆_镇里' and t[1] == '_层' and all(i in NH for i in WHO.get(t[-1][:-4].split('_')[0], ('没',))): return False
    return t[0] in HOUSES or t[0] == '标杆_镇里' and (t[1] == '_层' or t[-1].startswith('晾面') and 'mian' not in NH or t[-1].startswith('染布'))
def fresh(q):
    if not (NEW in q.parents or BG in q.parents) or not q.exists(): return False
    if OLDH or not old_house(q): return True
    SKIP.add(str(q.relative_to(NEW))); return False
_blank = {}
def stale(p):
    """旧光画的影子层，主图已经换成逆光了，就不该再叠。"""
    s = p.stem
    if not any(k in s for k in ('影', '_沉')): return False
    if s.endswith(('_影', '_沉')) and any(fresh(q) for q in news(p.with_name(s[:-2] + p.suffix))): return True
    return (NEW / '标杆_镇里').exists() and '标杆_镇里' in str(p) and '/件/' not in str(p)
def pic(p):
    p = Path(p); w = swap(p)
    if w is None: return None
    if w: KEY[id(w[0])] = ('房子', '沙漠房子' in str(w[1]), w[1]); return w[0]
    im, src, new = _old_pic(p), p, ST in p.parents and fresh(p)
    if im is not None and stale(p) and not any(fresh(q) for q in news(p)): t = _blank.setdefault(im.size, Image.new('RGBA', im.size)); KEY[id(t)] = ('别的', True, ''); return t
    for q in news(p):
        if not fresh(q): continue
        t = _old_pic(q)
        if im is not None and t.size != im.size: WARN.add(f'{q} 尺寸 {t.size}，旧的是 {im.size}，没用'); continue
        im, src, new = t, q, True; break
    if im is not None: KEY[id(im)] = (owner(p), new, src)
    return im
# ------------------------------------------------------------------ 叠图时记下每个像素是谁家的
class S: im = None; ids = None; names = []; objs = []; mode = '露天'; deep = 0; py = 0; cx = cy = 0; sun = 283
def mark(t, x, y, key):
    if key not in S.names: S.names.append(key)
    a = np.array(t)[..., 3] > 127; x, y = int(x), int(y); h, w = a.shape; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, 480), min(y + h, 270)
    if x1 <= x0 or y1 <= y0: return
    c = a[y0 - y:y1 - y, x0 - x:x1 - x]; S.ids[y0:y1, x0:x1][c] = S.names.index(key) + 1
    if key[0] in ('房子', '小东西') and '_影' not in str(key[2]) and h < 260 and w < 420: m = np.zeros((270, 480), bool); m[y0:y1, x0:x1] = c; S.objs.append((m, y + h, x + w / 2))
def put(im, t, x, y):
    if im.size == (480, 270) and t is not None:
        S.im = im; X, Y = int(x) + SHIFT.get(id(t), (0, 0))[0], int(y) + SHIFT.get(id(t), (0, 0))[1]
        if X < 480 and Y < 270 and X + t.width > 0 and Y + t.height > 0:
            l, u = max(0, -X), max(0, -Y); c = t.crop((l, u, min(t.width, l + 480), min(t.height, u + 270))); im.alpha_composite(c, (X + l, Y + u)); mark(c, X + l, Y + u, KEY.get(id(t), ('别的', False, '')))
def backdrop(im, cx, cy):
    """sand-far 的新背景（背景/逆光）。没有就用它上一套。"""
    S.cx, S.cy, S.im = cx, cy, im; f = BG / '层.json'
    if not f.exists(): return _bd(im, cx, cy)
    for q in json.loads(f.read_text())['层']:
        t = _old_pic(BG / f"{q['名']}.png"); x, y = q['x'] - round((cx + 2060) * q['速'][0]), q['y'] - round((cy - 181) * q['速'][1])
        if t is None: WARN.add(f"背景/逆光 少一张 {q['名']}"); continue
        KEY[id(t)] = ('背景', True, BG / f"{q['名']}.png")
        pieces(im, q, cx, cy, True)
        if not q.get('叠亮'): put(im, t, x, y); pieces(im, q, cx, cy); continue
        A = np.array(im); T = np.zeros_like(A); C = Image.fromarray(T); C.paste(t, (x, y)); T = np.array(C); m = T[..., 3] > 0; A[m, :3] = np.minimum(255, A[m, :3].astype(int) + T[m, :3]); im.paste(Image.fromarray(A)); pieces(im, q, cx, cy)
    t = _old_pic(ST / '地面_新/瓜地东头_接长.png')        # 瓜地再往东是赶集路，还没重画，先拿这张顶着，免得一刀切断
    if t is not None: KEY[id(t)] = ('地面', True, ST / '地面_新/瓜地东头_接长.png'); put(im, t, 4040 - cx, 380 - cy)
def flatland():
    """sand-land 给的平地遮罩拼成一屏；一块都没给就是 None。"""
    G = np.zeros((270, 480), bool); any_ = False
    for b in P.B.values():
        t = _old_pic(NEW / ('槐树下' if b['id'] == 'sand_huaishu' else '陶瓦镇/' + b['id']) / '平地.png')
        if t is None: continue
        any_ = True; C = Image.new('RGBA', (480, 270)); C.paste(t, (b['x'] - S.cx, b['y'] - S.cy)); G |= np.array(C)[..., 3] > 127
    return G if any_ else None
def extra(n):
    """sand-land 每块可以多给的一层（影、光柱），拼成一屏；都没有就是 None。"""
    C = None
    for b in P.B.values():
        t = _old_pic(NEW / ('槐树下' if b['id'] == 'sand_huaishu' else '陶瓦镇/' + b['id']) / f'{n}.png')
        if t is not None: C = C or Image.new('RGBA', (480, 270)); C.paste(t, (b['x'] - S.cx, b['y'] - S.cy), t)
    return C
def pieces(im, q, cx, cy, back=False):
    """背景里会动的：牛车、窑烟、风筝，按 件.json 停在第一格。"""
    f, r = BG / '件.json', BG / '路.json'
    J = json.loads(f.read_text()) if f.exists() else {}
    for j in J.get('件', []) + J.get('件_跟着淡', []):
        if j['层'].replace('后', '') != q['名']: continue
        a = 2 * np.pi * j['绕']['起点'] if '绕' in j else 0
        if ('绕' in j and np.sin(a) < 0) != back: continue
        t = _old_pic(BG / f"{j['名']}.png"); v = j.get('速', q['速']); n = j.get('开始帧', 0) % j['帧数']
        if t is None: continue
        t = t.crop((n * j['帧宽'], 0, (n + 1) * j['帧宽'], j['帧高'])); t = t.transpose(Image.FLIP_LEFT_RIGHT) if j.get('翻') or '绕' in j and np.sin(a) > 0 else t
        if '例x' in j: x = j['例x'] + j.get('差x', 0); y = round(float(np.interp(j['例x'] + 26, *zip(*json.loads(r.read_text())['桥路' if j.get('走') == '桥路' else '路'])))) + 1 - j['帧高']
        elif '绕' in j: x, y = round(j['绕']['心'][0] + j['绕']['半径'][0] * np.cos(a)) - 3, round(j['绕']['心'][1] + j['绕']['半径'][1] * np.sin(a)) - 2
        elif 'x' in j: x, y = j['x'], j['y']
        else: WARN.add(f"背景 件.json 里的 {j['名']} 不知道放哪"); continue
        KEY[id(t)] = ('背景', True, ''); KEEP.append(t); put(im, t, x - round((cx + 2060) * v[0]), y - round((cy - 181) * v[1]))
KEEP = []                                               # 裁出来的小图留着，免得 id 被别的图顶用
def shade(im):
    """影子：同一条路上的房子、东西和章鱼，用 定稿.py 的 cast() 铺在平地那一条上；平地太窄的只有脚下一片。只落在地面的像素上。"""
    X, Y = np.meshgrid(np.arange(480.), np.arange(270.)); wl = np.array([P.floor(S.cx + x, S.py) - S.cy for x in range(480)]); wl = np.where(np.abs(wl - (S.py - S.cy)) > 60, S.py - S.cy, wl); l = D.Lay(0); d = Y - wl[None]
    ox = round(S.px) - S.cx; o = np.array(OCT())[..., 3] > 127; M = np.zeros((270, 480), bool); y0 = int(round(S.py)) - S.cy - 60
    sub = o[max(0, -y0):, max(0, 48 - ox):]; h, w = min(sub.shape[0], 270 - max(y0, 0)), min(sub.shape[1], 480 - max(ox - 48, 0)); M[max(y0, 0):max(y0, 0) + h, max(ox - 48, 0):max(ox - 48, 0) + w] = sub[:h, :w]; a = np.zeros((270, 480))
    G = flatland(); H, B_ = extra('影'), extra('光柱')
    if H: im.alpha_composite(H)
    if B_: A = np.array(im); t = np.array(B_); m = t[..., 3] > 0; A[m, :3] = np.minimum(255, A[m, :3].astype(int) + t[m, :3]); im.paste(Image.fromarray(A))
    if (S.deep or G is not None and G.any()) and S.mode == '露天':
        a = D.cast(l, M, wl, ox, sx=S.sun)
        for m, foot, cx in S.objs:
            if abs(foot - wl[int(np.clip(cx, 0, 479))]) < 9: a = np.maximum(a, D.cast(l, m, wl, cx, sx=S.sun) * .8)
        if H: a = np.where(np.array(H)[..., 3] > 0, np.where(D.cast(l, M, wl, ox, sx=S.sun) > .03, a, 0), a)      # 影.png 已经盖住的地方不再压第二遍
        a = a * (G if G is not None and G.any() else np.clip((S.deep - d) / 9 + .5, 0, 1))
    flat = np.clip(1.6 - 1.6 * (((X - ox) / 33) ** 2 + ((d - 1) / 3.6) ** 2), 0, 1) * .85; a = np.maximum(a, flat) * (d > -1.5)
    lands = [i + 1 for i, k in enumerate(S.names) if k[0] == '地面']; a = a * np.isin(S.ids, lands); A = np.array(im); lab = D.rgb2lab(A[..., :3]); k = a > .03
    q = lab.copy(); q[..., 0] = .155 + np.clip(lab[..., 0] - .35, -.1, .5) * .22; q[..., 1] = lab[..., 1] * .5 + .018; q[..., 2] = lab[..., 2] * .4 + .004; aa = np.round(a * 5) / 5; lab = lab + (q - lab) * aa[..., None]; A[k, :3] = D.lab2rgb(lab)[k]; im.paste(Image.fromarray(A))
FG = Path(os.environ.get('前景', ST / '前景/件.json'))
def fore(im, cx, cy):
    """前景（sand-things）：件.json 写 {"件":[{"图","横","竖","镜头":[cx,cy],"屏":[x,y]}]}，意思是镜头在那儿时图的左上角在屏幕哪儿；远的写前面。返回挡住的遮罩和件名。"""
    M = np.zeros((270, 480), bool); N = []
    if '--没有前景' in sys.argv or not FG.exists(): return M, N
    for q in json.loads(FG.read_text())['件']:
        t = _old_pic(FG.parent / q['图'])
        if t is None: WARN.add(f"前景 少一张 {q['图']}"); continue
        v = q.get('横', 1.25); x, y = q['屏'][0] - round((cx - q['镜头'][0]) * v), q['屏'][1] - round((cy - q['镜头'][1]) * q.get('竖', v))
        if x >= 480 or y >= 270 or x + t.width <= 0 or y + t.height <= 0: continue
        L_ = Image.new('RGBA', (480, 270)); L_.paste(t, (x, y)); im.alpha_composite(L_); m = np.array(L_)[..., 3] > 0; M |= m
        if m.any(): N.append(Path(q['图']).stem)
    return M, N
_oct = {}
def OCT():
    if S.mode not in _oct:
        if S.mode == '露天': a = D.octo_lit()
        else: a = D.relight(D.OCT(), lambda L: np.where(L > .8, L * .9, L * .74), (.012, .002), .98)
        _oct[S.mode] = Image.fromarray(a)
    return _oct[S.mode]
def octo(k=0): shade(S.im); t = OCT(); KEY[id(t)] = ('章鱼', True, ''); return t, (48, 61)
_bd = P.backdrop; P.pic, P.put, P.backdrop, P.octo = pic, put, backdrop, octo
# ------------------------------------------------------------------ 拍、量
def shot(px, y, mode='露天', deep=0, folk=False, ft=None):
    S.ids = np.zeros((270, 480), int); S.names, S.objs, S.mode, S.deep = [], [], mode, deep; S.px, S.py = px, P.floor(px, y)
    cx = max(-2060, min(4140 - 480, round(px - 200))); cy = max(-270, min(510, round(S.py - (ft or foot(px, S.py))))); S.sun = 283 - .02 * (cx - 200); im = P.shot(px, S.py, new=P.newlist(), folk=folk, cam=(cx, cy)); im = im.convert('RGBA'); FM, FN = fore(im, cx, cy); a = np.array(im.convert('RGB')); n = 480 * 270; own = {}
    for i, k in enumerate(S.names): c = int((S.ids == i + 1).sum()); own.setdefault(k[0], [0, 0])[0 if k[1] else 1] += c
    old = {k: round(v[1] / n * 100) for k, v in own.items() if v[1] / n > .005}; sky = own.get('背景', [0, 0]); kind = '街里' if mode == '露天' and sum(sky) / n < .2 else mode; kind = '上街满房' if kind == '露天' and (80 < S.py < 280 and -250 < px < 1300 or -1050 < px < -600) and sum(own.get('房子', [0])) / n >= .3 else kind; kind = '实土' if kind == '街里' and sum(own.get('地面', [0])) / n >= .4 and (1600 < px < 2100 or px > 3300) else kind; kind = '屋里' if INN else kind; m = measure(a, kind, bool(FN)); INN and m.update(房间=room(a)); m['按哪套数量'] = kind + ('＋前景' if FN else ''); o_ = np.isin(S.ids, [i + 1 for i, k in enumerate(S.names) if k[0] == '章鱼']); FN and m.update(前景=dict(件=FN, 占屏=round(float(FM.mean() * 100), 1), 挡章鱼=round(float((FM & o_).sum() / max(o_.sum(), 1) * 100)))); m['漏底像素'] = int((S.ids == 0).sum())
    return a, m, dict(旧图占=old, 旧图占比=sum(old.values()), 旧文件=sorted({Path(k[2]).name for i, k in enumerate(S.names) if not k[1] and k[2] and (S.ids == i + 1).sum() > 300}))
def room(a):
    """屋里那一块自己的明暗：中 40～60，暗占 30～60，到230 至少 0.4。"""
    if INN not in NH: return None
    d, at = NH[INN]; ys, xs = np.where(np.array(_old_pic(d / '室内.png'))[..., 3] > 0); x, y = at[0] - S.cx, at[1] - S.cy; r = D.lum(a[max(ys.min() + y, 0):ys.max() + y + 1, max(xs.min() + x, 0):xs.max() + x + 1])
    return dict(中=round(float(np.median(r))), 暗占=round(float((r < 45).mean() * 100), 1), 到230=round(float((r >= 230).mean() * 100), 2)) if r.size else None
def measure(a, mode='露天', 前景=False):
    L = D.lum(a); p = np.percentile(L, [5, 50, 95]); lab = D.rgb2lab(a); C = np.hypot(lab[..., 1], lab[..., 2]); hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    m = dict(暗5=round(p[0]), 中=round(p[1]), 亮5=round(p[2]), 暗占=round(float((L < 45).mean() * 100), 1), 亮占=round(float((L > 220).mean() * 100), 1), 彩中=round(float(np.median(C)), 3), 彩95=round(float(np.percentile(C, 95)), 3), 冷=round(float(((hue > 110) & (hue < 330) & (C > .02)).mean() * 100), 1))
    m['不合'] = [k for k, (lo, hi) in {**RANGE[mode], **({'暗占': (RANGE[mode]['暗占'][0], max(32, RANGE[mode]['暗占'][1])), '中': ({'露天': 110, '上街满房': 95, '街里': 62}.get(mode, RANGE[mode]['中'][0]), RANGE[mode]['中'][1])} if 前景 else {})}.items() if not lo <= m[k] <= hi]; m['小图反差'] = round(float(np.array(Image.fromarray(a).convert('L').resize((160, 90), Image.BOX)).std())); return m
def red(a):
    o = a.copy(); old = [i + 1 for i, k in enumerate(S.names) if not k[1]]; z = np.isin(S.ids, old); o[z] = (o[z] * .45 + np.array([200, 30, 30]) * .55).astype(np.uint8); return o
FT = lambda s: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', s)
def sheet(R):
    """总表：每屏缩一半，下面写还差谁的新图、哪几个数不合。"""
    W = Image.new('RGB', (4 * 488 + 8, -(-len(SHOTS) // 4) * 324 + 8), (30, 22, 24)); d = ImageDraw.Draw(W)
    for i, (no, n, *_) in enumerate(SHOTS):
        f = OUT / '最新' / f'{no}_{n}.png'; x, y = 8 + i % 4 * 488, 8 + i // 4 * 324
        if not f.exists(): continue
        W.paste(Image.open(f), (x, y)); r = R.get(no, {}); old = r.get('旧图占', {}); d.text((x, y + 273), f"{no} {n}　{r.get('按哪套数量', '')}　反差 {r.get('小图反差', '')}", font=FT(16), fill=(240, 226, 206)); d.text((x, y + 294), ('旧图：' + ' '.join(f'{k}{v}%' for k, v in old.items()) if old else '全是新图') + '　　不合：' + (' '.join(r.get('不合', [])) or '无'), font=FT(14), fill=(236, 150, 120) if old else (170, 210, 160))
    W.save(OUT / '总表.png')
def pairs():
    W = Image.new('RGB', (2 * 976 + 24, -(-len(SHOTS) // 2) * 302 + 8), (30, 22, 24)); d = ImageDraw.Draw(W)
    for i, (no, n, *_) in enumerate(SHOTS):
        x, y = 8 + i % 2 * 984, 8 + i // 2 * 302; d.text((x, y + 272), f'{no} {n}　左：上一套　右：最新', font=FT(16), fill=(240, 226, 206))
        for k, q in enumerate(('上一套', '最新')):
            f = OUT / q / f'{no}_{n}.png'; f.exists() and W.paste(Image.open(f), (x + k * 486, y))
    W.save(OUT / '对比.png')
def main(A):
    if '--对比' in A: pairs(); return
    if '--存底' in A: import shutil; [shutil.copy2(f, OUT / '上一套' / f.name) for f in (OUT / '最新').glob('*.png')]; return
    red_ = '--标旧' in A; out = A[A.index('--out') + 1] if '--out' in A else str(OUT / '看一眼.png')
    if '--屋里' in A: global INN; INN = A[A.index('--屋里') + 1]
    if '--看' in A: x, y = (float(v) for v in A[A.index('--看') + 1].split(',')); a, m, o = shot(x, y, '地下' if '--地下' in A else '露天', 14, ft=int(A[A.index('--脚') + 1]) if '--脚' in A else None); Image.fromarray(red(a) if red_ else a).save(out); print(out, m, o); return
    pick = [a for a in A if not a.startswith('--')]; J = OUT / '数.json'; R = json.loads(J.read_text()) if J.exists() else {}
    for q in ('最新', '上一套'): (OUT / q).mkdir(parents=True, exist_ok=True)
    for no, n, (x, y), mode, deep in SHOTS:
        if pick and no not in pick and n not in pick: continue
        a, m, o = shot(x, y, mode, deep); f = OUT / '最新' / f'{no}_{n}.png'; same = f.exists() and np.array_equal(np.array(Image.open(f).convert('RGB')), a)
        if not same: Image.fromarray(a).save(f)
        if red_: Image.fromarray(red(a)).save(OUT / f'标旧_{no}_{n}.png')
        R[no] = dict(名=n, 镜头=[S.cx, S.cy], 光=mode, **m, **o); print(no, n, m['按哪套数量'], '没变' if same else '变了', '旧图', o['旧图占'], '不合', {k: m[k] for k in m['不合']}, '漏底' if m['漏底像素'] else '', m['漏底像素'] or '')
    J.write_text(json.dumps(R, ensure_ascii=False, indent=1)); sheet(R); [print('注意：', w) for w in sorted(WARN)]; SKIP and print(f'旧房子的换光图跳过了 {len(SKIP)} 张，想用加 --旧房子换光')
if __name__ == '__main__': main(sys.argv[1:])
