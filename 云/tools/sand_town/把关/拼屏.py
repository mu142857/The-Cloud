"""把几家的新图拼成玩家真正看到的一屏（480×270），顺便量数。只读各家的图，不改。
  python3 拼屏.py                 24 屏全拍，出总表
  python3 拼屏.py 08 上街西        只拍这几屏（编号或名字）
  python3 拼屏.py --看 330,400     随便一个位置：章鱼脚底在镇子坐标 (330,400)，存到 --out（不进 24 屏）
  python3 拼屏.py --对比          最新和上一套前后并排，存 对比.png
  python3 拼屏.py --存底          把最新存成上一套（只有 sand-定调一屏 用；平时拍只动「最新」，底不会被冲掉）
  镜头高度：开阔的地方（镇西、碎瓦坡往东的地面上）脚在屏幕 y 224，上街、下街、窑坡和地下 203。--看 时可以用 --脚 224 指定。
  加 --标旧：还在用旧图的地方涂成红的，另存 标旧_*.png

新图放在 云/art/sand_town/逆光/ 就会自动用上，文件夹结构和 云/art/sand_town/ 一样：
  逆光/陶瓦镇/<块>/main.png   逆光/槐树下/cliff.png   逆光/<房子>/前墙.png   逆光/标杆_镇里/_层/后一.png   逆光/小东西/<名>.png
  背景例外：背景/逆光/层.json 加图。图名、尺寸和旧的一样；尺寸不一样的不用，会提醒。
  逆光/陶瓦镇/<块>/平地.png、逆光/槐树下/平地.png：和 main 一样大，不透明的地方是能落影子的平地。没有就按 SHOTS 里写的深度估。
  同一个文件夹里还认两张（都和 main 一样大）：影.png = 房子和东西的影子，放了就只再给章鱼算影子；光柱.png = 叠亮。
  旧的影子层（_影、_沉、屋影、崖影……）是左上来光画的：同名的主图换新以后就不再叠；屋影那几张公共的，逆光/标杆_镇里/ 里有东西以后不再叠。
没有的用旧图顶着，总表和 数.json 里写明每屏还有多少是谁家的旧图。
叠的次序、速度、位置都用 sand-things 的 屏.py，它改了这里跟着变。"""
import sys, json, time; from pathlib import Path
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
RANGE = dict(街里=dict(暗5=(15, 32), 中=(75, 130), 亮5=(150, 245), 暗占=(8, 22), 亮占=(0, 12), 彩中=(.055, .07), 彩95=(0, .10), 冷=(0, 1)),       # 背阴的街：背景露出来不到两成的屏。有漏光的那两处（x 190、1250）亮5 要 190 以上
             露天=dict(暗5=(15, 32), 中=(120, 200), 亮5=(245, 256), 暗占=(8, 20), 亮占=(18, 32), 彩中=(.055, .065), 彩95=(0, .10), 冷=(0, .5)),
             地下=dict(暗5=(10, 20), 中=(30, 50), 亮5=(230, 256), 暗占=(45, 60), 亮占=(6, 12), 彩中=(.06, .075), 彩95=(0, .10), 冷=(0, .05)))   # 定调说明 第 1 节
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
def fresh(q): return (NEW in q.parents or BG in q.parents) and q.exists()
_blank = {}
def stale(p):
    """旧光画的影子层，主图已经换成逆光了，就不该再叠。"""
    s = p.stem
    if not any(k in s for k in ('影', '_沉')): return False
    if s.endswith(('_影', '_沉')) and any(fresh(q) for q in news(p.with_name(s[:-2] + p.suffix))): return True
    return (NEW / '标杆_镇里').exists() and '标杆_镇里' in str(p) and '/件/' not in str(p)
def pic(p):
    p = Path(p); im, src, new = _old_pic(p), p, ST in p.parents and fresh(p)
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
        S.im = im; X, Y = int(x), int(y)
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
    for j in json.loads(f.read_text())['件'] if f.exists() else ():
        if j['层'].replace('后', '') != q['名']: continue
        a = 2 * np.pi * j['绕']['起点'] if '绕' in j else 0
        if ('绕' in j and np.sin(a) < 0) != back: continue
        t = _old_pic(BG / f"{j['名']}.png"); v = j.get('速', q['速']); n = j.get('开始帧', 0) % j['帧数']
        if t is None: continue
        t = t.crop((n * j['帧宽'], 0, (n + 1) * j['帧宽'], j['帧高'])); t = t.transpose(Image.FLIP_LEFT_RIGHT) if j.get('翻') or '绕' in j and np.sin(a) > 0 else t
        if '例x' in j: x = j['例x'] + j.get('差x', 0); y = round(float(np.interp(j['例x'] + 26, *zip(*json.loads(r.read_text())['路'])))) + 1 - j['帧高']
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
        for m, foot, cx in () if H else S.objs:
            if abs(foot - wl[int(np.clip(cx, 0, 479))]) < 9: a = np.maximum(a, D.cast(l, m, wl, cx, sx=S.sun) * .8)
        a = a * (G if G is not None and G.any() else np.clip((S.deep - d) / 9 + .5, 0, 1))
    flat = np.clip(1.6 - 1.6 * (((X - ox) / 33) ** 2 + ((d - 1) / 3.6) ** 2), 0, 1) * .85; a = np.maximum(a, flat) * (d > -1.5)
    lands = [i + 1 for i, k in enumerate(S.names) if k[0] == '地面']; a = a * np.isin(S.ids, lands); A = np.array(im); lab = D.rgb2lab(A[..., :3]); k = a > .03
    q = lab.copy(); q[..., 0] = .155 + np.clip(lab[..., 0] - .35, -.1, .5) * .22; q[..., 1] = lab[..., 1] * .5 + .018; q[..., 2] = lab[..., 2] * .4 + .004; aa = np.round(a * 5) / 5; lab = lab + (q - lab) * aa[..., None]; A[k, :3] = D.lab2rgb(lab)[k]; im.paste(Image.fromarray(A))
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
    cx = max(-2060, min(4140 - 480, round(px - 200))); cy = max(-270, min(510, round(S.py - (ft or foot(px, S.py))))); S.sun = 283 - .02 * (cx - 200); im = P.shot(px, S.py, new=P.newlist(), folk=folk, cam=(cx, cy)); a = np.array(im.convert('RGB')); n = 480 * 270; own = {}
    for i, k in enumerate(S.names): c = int((S.ids == i + 1).sum()); own.setdefault(k[0], [0, 0])[0 if k[1] else 1] += c
    old = {k: round(v[1] / n * 100) for k, v in own.items() if v[1] / n > .005}; sky = own.get('背景', [0, 0]); kind = '街里' if mode == '露天' and sum(sky) / n < .2 else mode; m = measure(a, kind); m['按哪套数量'] = kind; m['漏底像素'] = int((S.ids == 0).sum())
    return a, m, dict(旧图占=old, 旧图占比=sum(old.values()), 旧文件=sorted({Path(k[2]).name for i, k in enumerate(S.names) if not k[1] and k[2] and (S.ids == i + 1).sum() > 300}))
def measure(a, mode='露天'):
    L = D.lum(a); p = np.percentile(L, [5, 50, 95]); lab = D.rgb2lab(a); C = np.hypot(lab[..., 1], lab[..., 2]); hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    m = dict(暗5=round(p[0]), 中=round(p[1]), 亮5=round(p[2]), 暗占=round(float((L < 45).mean() * 100), 1), 亮占=round(float((L > 220).mean() * 100), 1), 彩中=round(float(np.median(C)), 3), 彩95=round(float(np.percentile(C, 95)), 3), 冷=round(float(((hue > 110) & (hue < 330) & (C > .02)).mean() * 100), 1))
    m['不合'] = [k for k, (lo, hi) in RANGE[mode].items() if not lo <= m[k] <= hi]; m['小图反差'] = round(float(np.array(Image.fromarray(a).convert('L').resize((160, 90), Image.BOX)).std())); return m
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
    if '--看' in A: x, y = (float(v) for v in A[A.index('--看') + 1].split(',')); a, m, o = shot(x, y, '地下' if '--地下' in A else '露天', 14, ft=int(A[A.index('--脚') + 1]) if '--脚' in A else None); Image.fromarray(red(a) if red_ else a).save(out); print(out, m, o); return
    pick = [a for a in A if not a.startswith('--')]; J = OUT / '数.json'; R = json.loads(J.read_text()) if J.exists() else {}
    for q in ('最新', '上一套'): (OUT / q).mkdir(parents=True, exist_ok=True)
    for no, n, (x, y), mode, deep in SHOTS:
        if pick and no not in pick and n not in pick: continue
        a, m, o = shot(x, y, mode, deep); f = OUT / '最新' / f'{no}_{n}.png'; same = f.exists() and np.array_equal(np.array(Image.open(f).convert('RGB')), a)
        if not same: Image.fromarray(a).save(f)
        if red_: Image.fromarray(red(a)).save(OUT / f'标旧_{no}_{n}.png')
        R[no] = dict(名=n, 镜头=[S.cx, S.cy], 光=mode, **m, **o); print(no, n, m['按哪套数量'], '没变' if same else '变了', '旧图', o['旧图占'], '不合', {k: m[k] for k in m['不合']}, '漏底' if m['漏底像素'] else '', m['漏底像素'] or '')
    J.write_text(json.dumps(R, ensure_ascii=False, indent=1)); sheet(R); [print('注意：', w) for w in sorted(WARN)]
if __name__ == '__main__': main(sys.argv[1:])
