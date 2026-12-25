"""镇上新.py 那几件里会动的拆成零件图（sand-touch，12-25），怎么晃交给 cloud_steam/scripts/sway.gd。图不重画：同一个函数多画几遍，每遍藏掉几笔。
  python3 -W ignore -B 镇上会晃.py [件名…]     → art/sand_town/前景/镇上新/会动/{名}_动.png、_傍晚.png、位置.json（sand_jing.json 的 wide 一条一件，换掉 镇上新/位置.json 里同名的那条）
镇上新.py 改了那几件就重跑一遍；认的是「画在哪儿」，不是第几笔。对不上原图会停。"""
import sys, json, math; from pathlib import Path; 令 = sys.argv[1:]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.argv = ['x']
import numpy as np; from PIL import Image; from scipy import ndimage as ND; import 镇上新 as 新
sys.path.insert(0, str(H.parents[3] / 'cloud_steam/tools')); import swing
出处 = 新.夹 / '会动'; 原F = 新.F; 账 = {}
def 记(名):
    def g(s, *a, **k):
        if 账['深']: return getattr(原F, 名)(s, *a, **k)
        n = 账['数']; 账['数'] += 1; 留 = {q: getattr(s, q).copy() for q in 'MZTE'}; 账['深'] = 1; r = getattr(原F, 名)(s, *a, **k); 账['深'] = 0; 变 = (s.M != 留['M']) | (s.Z != 留['Z'])
        if n in 账['藏']: [setattr(s, q, v) for q, v in 留.items()]; return np.zeros(s.X.shape, bool)
        账['主'] = np.where(变, n, 账['主']) if 账['主'] is not None else np.where(变, n, -1)
        if 变.any(): Y, X = np.nonzero(变); 账['笔'][n] = (名, int(X.min()), int(Y.min()), int(X.max()) + 1, int(Y.max()) + 1)
        return r
    return g
新.F = type('F', (原F,), {q: 记(q) for q in ('put', 'tube', 'poly', 'stone', 'plank', 'pot', 'cloth')})
def 画(名, 藏=()):
    账.update(深=0, 数=0, 藏=set(藏), 主=None, 笔={}); a = 新.表[名]().copy(); e = 新.晚[名].copy() if 名 in 新.晚 else np.zeros_like(a)
    b, k = ND.label(a[..., 3] > 0, np.ones((3, 3))); 碎 = np.isin(b, np.flatnonzero(np.bincount(b.ravel()) < 6)); a[碎] = 0; e[碎] = 0; return a, e, 账['主'], dict(账['笔'])
def 在(笔, 框, 除=()):
    if 框 and isinstance(框[0], int): return [n for n in 框 if n in 笔]      # 直接点名第几笔（暗渠会晃.py 用）
    return [n for n, (_, *q) in 笔.items() if any(q[0] >= f[0] and q[1] >= f[1] and q[2] <= f[2] and q[3] <= f[3] for f in 框) and not any(q[0] >= f[0] and q[1] >= f[1] and q[2] <= f[2] and q[3] <= f[3] for f in 除)]
# 名: (一个来回几拍, [件…])，写在前头的在最前面。件 = 叫什么, 画法, [框…]（整笔都在框里的算它的）, [除开的框], 拴在第几行, 最多几格, 晚几成, 大风多几倍, 她走过带几格, 拴在杠上哪个 x
# 秤 = 支点 x, 臂长, 两头最多几格, 她走过带几格
单 = {
    '大秤': (44, [('盘和枣筐', '摆', [(0, 85, 74, 178)], [], 92, 1.0, .10, .8, 1.2, 36), ('石砣', '摆', [(148, 96, 196, 178)], [(178, 90, 194, 114)], 103, 1.0, .22, .8, 1.2, 172), ('杠', '杠', [(0, 80, 196, 116)], [(92, 78, 108, 94)], 0, 0, 0, .8, 0, None)], (100, 90, 1.7, 2.4)),
    '驼鞍': (22, [('铃和它那根绳', '摆', [(190, 80, 232, 184)], [(180, 80, 212, 100), (176, 84, 216, 146), (201, 157, 213, 175), (216, 167, 228, 184)], 90, 1.6, .0, .8, 2.4), ('缰绳圈', '摆', [(178, 84, 218, 148)], [(180, 76, 212, 102)], 90, 1.1, .18, .8, 1.6),
        ('穗一', '布', [(18, 160, 38, 214)], [], 176, .7, .0, .5, .8), ('穗二', '布', [(34, 150, 53, 214)], [], 167, .7, .12, .5, .8), ('穗三', '布', [(196, 150, 217, 214)], [], 167, .7, .06, .5, .8), ('穗四', '布', [(210, 160, 236, 214)], [], 176, .7, .2, .5, .8)], None),
    '织架': (28, [('线一', '摆', [(42, 34, 74, 110)], [(40, 36, 160, 53)], 46, .9, .0, .8, 1.3), ('线二', '摆', [(70, 34, 99, 94)], [(40, 36, 160, 53)], 46, .8, .16, .8, 1.2), ('线三', '摆', [(122, 34, 156, 116)], [(40, 36, 160, 53)], 46, .9, .3, .8, 1.3)], None),
    '线轮': (24, [('擦手的布', '布', [(100, 336, 140, 396)], [], 346, 1.2, .1, .8, 1.6), ('上天的线', '弦', [(70, 0, 306, 304)], [(70, 290, 110, 302)], 0, 1.1, 0, .8, 0)], None),
    '补船': (28, [('旧缆绳', '摆', [(0, 40, 62, 150)], [(20, 70, 50, 136), (0, 30, 40, 50)], 46, 1.2, .0, .8, 1.8)], None),
    '石碾': (26, [('杆头的布', '布', [(0, 34, 48, 98)], [(0, 30, 41, 53)], 45, 1.7, .05, .8, 2.2)], None),
}
def 拆(名, 位):
    拍, 件, 秤 = 单[名]; 期 = 拍 * .1; 全, 全晚, 主, 笔 = 画(名); 原 = np.array(Image.open(新.夹 / f'{名}.png').convert('RGBA')); 夜 = 新.夹 / f'{名}_傍晚.png'; 用过 = set(); 号 = []
    if 原.shape != 全.shape or (原 != 全).any(): raise SystemExit(f'{名}：重画出来的和 镇上新/{名}.png 不一样，先重画那张')
    for q in 件: k = [n for n in 在(笔, q[2], q[3]) if n not in 用过]; assert k, (名, q[0]); 用过 |= set(k); 号.append(k); print(' ', 名, q[0], [(笔[n][0], *笔[n][1:]) for n in k])
    前 = []; 出 = []                                           # 傍晚那层是半透明的，叠在最上面：让前头挡着的地方不放，不然透到前头那件上
    for q, k in zip(件, 号):                                   # 让前头那件挡着的地方，照没有前头那件的时候画
        a, e, z, _ = 画(名, 前) if 前 else (全, 全晚, 主, 0); m = np.isin(z, k) & (a[..., 3] > 0); 露 = np.isin(主, k) & (全[..., 3] > 0); a = np.where(露[..., None], 全, a); e = np.where(露[..., None], 全晚, 0); 出.append((a, e, m | 露)); 前 += k
    底, 底晚, _, _ = 画(名, 前); 露 = ~np.isin(主, 前) & (全[..., 3] > 0); 底, 底晚 = np.where(露[..., None], 全, 底), np.where(露[..., None], 全晚, 0); 底[..., 3].any() and 出.append((底, 底晚, 底[..., 3] > 0)); bits = []      # 整件都会动的（谷穗）就没有底
    for (a, e, m), (_, 法, _, _, 顶, 多, 晚, 大, 带, *拴) in list(zip(出, [*件, ('底', '摆', 0, 0, 0, 0, 0, 0, 0)]))[::-1]:
        im, b = swing._bit(a, m, 法, 顶, 多, 晚 * 期); 大 and b.update(gust=大); 带 and b.update(kick=带)
        if 法 == '弦': b['long'] = int(np.flatnonzero(m.any(1))[-1]) - 顶
        if 秤 and 拴: b['tip'] = [秤[0], 秤[1], 秤[2], 拴[0] if 拴[0] is not None else 秤[0], 秤[3]]
        bits.append((im, b))
    高, 宽 = 全.shape[:2]; pad = math.ceil(max(q[5] * (1 + q[7]) * 1.1 + q[8] for q in 件)) + 1; sheet, at, size, hang = swing._pack(bits, (宽, 高), pad, 期); assert at == (-pad, 0); 晚图 = np.zeros((sheet.height, sheet.width, 4), np.uint8)
    for b in hang['bits']:
        if 'tip' in b: b['tip'][0] += pad; b['tip'][3] += pad
    for (a, e, m), (im, b) in zip(出[::-1], bits): x, y, w, h = b['cell']; X, Y = b['at'][0] - pad, b['at'][1]; 晚图[y:y + h, x:x + w] = np.where(m[..., None], e, 0)[Y:Y + h, X:X + w]
    出处.mkdir(exist_ok=True); sheet.save(出处 / f'{名}_动.png'); 有晚 = 夜.exists(); 有晚 and Image.fromarray(晚图).save(出处 / f'{名}_动_傍晚.png')
    静 = np.array(swing.pose(sheet, size, hang))[:, pad:pad + 宽]; 静晚 = np.array(swing.pose(Image.fromarray(晚图), size, hang))[:, pad:pad + 宽]; 旧晚 = np.array(Image.open(夜).convert('RGBA')) if 夜.exists() else 全晚 * 0
    print(名, size, sheet.size, '不动时和原图不一样的', int((静 != 全).any(-1).sum()), '傍晚', int(((静晚 != 旧晚).any(-1) & ((静晚[..., 3] > 0) | (旧晚[..., 3] > 0))).sum()))
    q = next(q for q in 位['件'] if q['图'] == f'{名}.png'); return {**q, '图': f'会动/{名}_动.png', **({'傍晚': f'会动/{名}_动_傍晚.png'} if 有晚 else {}), 'at': [q['at'][0] - pad, q['at'][1]], 'size': list(size), 'sheet': list(sheet.size), 'hang': hang, 'kick': [0] * 30}
if __name__ == '__main__':
    位 = json.loads((新.夹 / '位置.json').read_text()); f = 出处 / '位置.json'; 有 = {q['图']: q for q in json.loads(f.read_text())['件']} if f.exists() else {}
    for n in 令 or 单: q = 拆(n, 位); 有[q['图']] = q
    f.write_text(json.dumps({'_说明': 'tools/sand_town/前景/镇上会晃.py 出的，别手改。一件换掉 ../位置.json 里同名的那条；傍晚那张用同一套 at、size、sheet、hang。kick 只借它的长度计时（三秒）', '件': list(有.values())}, ensure_ascii=False, indent=1))
