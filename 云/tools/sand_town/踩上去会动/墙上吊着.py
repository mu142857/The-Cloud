"""房子正面画死的吊着的东西：灯笼、旗、吊篮、绳上的布、门帘、屋顶的坠布、窗帘、窗里的菜。照 沙漠房子/成品/<屋>/{前墙,屋身}.png 抠下来，一件一条数交给 cloud_steam/scripts/hang.gd 的 Dangle。
  python3 -B 墙上吊着.py 洞      出 沙漠房子/待审/吊着的洞/<屋>_<图>.png（抠掉以后带洞的墙）、_洞.png（白 = 要补的地方）。后头的墙由 sand-houses 补，补好的放 沙漠房子/待审/吊着的洞/补好/<屋>_<图>.png
  拆屋里.py 最后会叫 拆()：补好了的那几张才拆；没补的那几样照旧画死在墙上，不会看见两份，也不会看见洞。
画在前墙上的，进屋跟着前墙一起淡（layer = front@块/屋）；画在屋身上的（屋顶、旗杆）屋身不淡，它也不淡（layer = front）。"""
import sys; sys.dont_write_bytecode = True
import json, numpy as np
from scipy import ndimage as nd
from 件具 import ART_, 读, 剪
from PIL import Image
import 棕榈
夹 = ART_ / '沙漠房子/待审/吊着的洞'
亮 = lambda a: a[..., :3].astype(int).sum(2)
R, G, B = (lambda a: a[..., 0].astype(int)), (lambda a: a[..., 1].astype(int)), (lambda a: a[..., 2].astype(int))
列 = lambda a: np.arange(a.shape[1])[None]
行 = lambda a: np.arange(a.shape[0])[:, None]
黄 = lambda a: G(a) > R(a) * .74      # 墙是红褐的，布和灯笼发黄
# 名, 图, 画法, 框 [左 上 右 下], 拴在哪一行, 哪些像素是它, 碰着最多荡几格, 来回几秒, 风里几格[, 从拴的那行往下多长（同一块布画在两张图里的，两片写一样的）]
def 不是墙(a, 墙, 布=None):
    """墙 = 哪一块里全是墙和影子：那儿有的颜色都不算布"""
    l, t, r, b = 墙; 有 = np.unique(a[t:b, l:r][a[t:b, l:r, 3] > 0][:, :3].astype(int) @ [65536, 256, 1]); return ~np.isin(a[..., :3].astype(int) @ [65536, 256, 1], 有)
菜叶框 = [[20, 1, 25, 13], [25, 2, 29, 13], [29, 2, 35, 13], [35, 2, 39, 13], [39, 2, 46, 13], [135, 6, 140, 13], [140, 6, 147, 13], [147, 4, 154, 13], [154, 2, 159, 13]]
单 = {
 # 车马店：塔顶搭的布（边上坠块石头）、墙头搭的粉布（上半截在屋身、下半截在前墙）、窗台上搭的、小塔窗里的
 'sand_zhenxi/che': [('墙头粉布上', '屋身', '布', [190, 96, 212, 107], 99, lambda a: (列(a) < 212) & ((列(a) > 190) | (行(a) < 104)) & ((行(a) > 96) | (列(a) < 191)), 1.8, 1.3, 1.6, 18),
                     ('墙头粉布下', '前墙', '布', [191, 107, 213, 120], 99, lambda a: (行(a) < 115) | (R(a) - G(a) > 44) & (亮(a) > 235), 1.8, 1.3, 1.6, 18),
                     ('塔顶布', '屋身', '布', [58, 43, 94, 66], 42, lambda a: (行(a) < 52) & (列(a) > 58) & (列(a) < 93) | (行(a) > 51) & (行(a) < 55) & (列(a) < 93) | (列(a) > 72) & (列(a) < 75) & (行(a) < 59) | (行(a) > 54) & (行(a) < 59) & 不是墙(a, (57, 66, 98, 70)) & (黄(a) | (B(a) > 70)) | (行(a) > 57) & (列(a) > 70) & (列(a) < 76) & (B(a) > 90), 1.6, 1.5, 1.4),
                     ('窗台布', '前墙', '布', [138, 149, 155, 161], 148, lambda a: (列(a) < 154 + (行(a) > 154)) & (列(a) >= 138 + (行(a) > 154)), 1.4, 1.2, 1.3),
                     *((f'棕榈{n}', '屋身', 法, [130, 30, 203, 80], 棕榈.根[n], n, 3., 1.9 + i % 4 * .22, 2.9 - i % 3 * .3, ((P[-1][0] if 法 == '叶' else P[-1][1]) - 棕榈.根[n]) * (1.25 if n[1] == '四' else 1.08)) for i, (n, (P, 法)) in enumerate(棕榈.叶.items())),
                     ('小塔布', '屋身', '布', [231, 56, 241, 71], 56, lambda a: ((亮(a) > 45) & (G(a) < 98) | (行(a) < 60) & (列(a) == 231)) & ((行(a) < 67) | (列(a) < 240)) & ~((列(a) == 231) & (行(a) > 68)), 1.8, 1.1, 1.6)],
 'sand_huaishu/liang': [('灯笼影子', '前墙', '摆', [167, 176, 186, 206], 160, lambda a: 亮(a) < 170, 0., 1.7, 0.), ('灯笼', '前墙', '摆', [162, 160, 180, 196], 160, lambda a: 黄(a) & (行(a) > 175) | (列(a) == 170) & (行(a) < 178), 3.5, 1.7, 1.5)],
 'sand_huaishu/shu': [('三色旗', '屋身', '布', [89, 102, 111, 127], 102, lambda a: ((B(a) > 92) & (亮(a) > 240) | 黄(a) & (亮(a) > 250)) & ~((列(a) > 105) & (行(a) < 109) & (G(a) > 130)), 3.2, 1.3, 2.4)],
 'sand_huaishu/yan': [('吊篮', '前墙', '摆', [78, 92, 98, 120], 92, lambda a: (np.arange(a.shape[0])[:, None] >= 101) | np.isin(np.arange(a.shape[1]), (87,)), 3., 1.6, 1.8)],
 'sand_yaopo/pu': [('绳上粉布', '前墙', '布', [120, 89, 137, 109], 90, lambda a: B(a) > 88, 7., 1.2, 1.6), ('绳上黄布', '前墙', '布', [136, 90, 148, 106], 91, lambda a: (G(a) > 100) & (R(a) - G(a) < 45), 5., 1.1, 1.4), ('绳上红布', '前墙', '布', [154, 87, 165, 101], 88, lambda a: (R(a) > 120) & (G(a) < 75), 4.5, 1., 1.3),
                   ('屋顶粉布', '屋身', '布', [83, 32, 121, 47], 37, lambda a: (R(a) > 120) & (B(a) > 78) & ~((行(a) > 42) & (G(a) > 140) & (列(a) < 106)), 2., 1.2, 1.5), ('屋顶白布', '屋身', '布', [124, 25, 150, 39], 28, lambda a: (亮(a) > 200) & ((列(a) > 126) | (行(a) > 27)) & ((行(a) < 32) | (B(a) > 100) | (行(a) > 33) & (列(a) < 148) | (R(a) > 140) & (G(a) < 80)), 2., 1.2, 1.4)],
 'sand_huaishu/mian': [('面铺屋顶坠布', '屋身', '布', [68, 43, 153, 57], 47, lambda a: 亮(a) > 190, 1.6, 1.1, 1.3)],
 'sand_huaishu/pi': [('拉坯铺屋顶坠布', '屋身', '布', [47, 23, 114, 39], 28, lambda a: 亮(a) > 190, 1.6, 1.15, 1.3)],
 'sand_ji_s2/bu': [('白布影', '前墙', '摆', [54, 83, 104, 146], 0, None, 0., 1.6, 0.), ('窗帘', '前墙', '布', [66, 86, 106, 134], 89, lambda a: (R(a) > 140) & (G(a) > 95) & (列(a) >= 67 + (行(a) > 98) + (行(a) > 122)) | (R(a) > 118) & (行(a) > 119) & (行(a) < 131) & (列(a) > 69) & (列(a) < 102), 5., 1.6, 2.)],
 # 菜叶搭在矮墙头上，一片一件；影子贴着墙不动。单出的，后头的墙本来就是好的
 'sand_ji_s4/cai': [('菜叶影', '屋身', '摆', [0, 0, 171, 109], 0, None, 0., 2., 0.)] + [(f'菜叶{i + 1}', '屋身', '布', q, q[1], None, 1.3, .9 + i % 4 * .13, 1.1) for i, q in enumerate(菜叶框)] + [(f'窗里的菜{i + 1}', '前墙', '摆', q, 43, lambda a: 亮(a) > 105, 2., 1. + i % 3 * .15, .9) for i, q in enumerate(([36, 44, 44, 60], [44, 44, 54, 56], [56, 44, 63, 64], [63, 44, 75, 58], [76, 44, 85, 61], [87, 44, 95, 57]))],
}
八 = np.ones((3, 3), int)
def 认(a, 框, 是):
    if isinstance(是, str): return 棕榈.分(a)[是]
    l, t, r, b = 框; 里 = np.zeros(a.shape[:2], bool); 里[t:b, l:r] = True; m = 里 & (True if 是 is None else 是(a)) & (a[..., 3] > 0); q, n = nd.label(m, 八)
    大 = np.bincount(q.ravel())[1:]; m = np.isin(q, 1 + np.flatnonzero(大 >= max(6, 大.max() * .1)))
    m = nd.binary_fill_holes(m | nd.binary_closing(m, 八) & 里) & (a[..., 3] > 0); q, n = nd.label((a[..., 3] > 0) & ~m, 八)      # 抠完剩下孤零零的几格，也是它的
    for i in range(1, n + 1):
        k = q == i
        if k.sum() < 6 and k[t:b, l:r].sum() == k.sum(): m |= k
    return m
漏 = {'塔顶布': [(93, 46), (93, 47), (93, 48), (93, 49), (58, 51), (81, 55), (86, 55), (87, 55), (90, 55), (91, 55), (88, 56), (89, 56), (90, 56), (91, 56), (59, 57), (60, 57), (61, 57), (75, 58)], '墙头粉布上': [(190, 104), (190, 105)],
      '绳上粉布': [(120, 99), (121, 99), (122, 104), (123, 107), (124, 106), (125, 106), (126, 105)], '绳上黄布': [(139, 103), (140, 102)], '绳上红布': [(164, 93)], '灯笼': [(174, 179)], '屋顶白布': [(149, 32), (125, 27), (126, 27)],
      **{f'窗里的菜{i + 1}': [(x, 43) for x in range(c - 1, c + 2)] for i, c in enumerate((40, 49, 60, 69, 80, 91))}}      # 颜色认不出来的零星几格（sand-houses 补墙时挑出来的）
def 圈(q, k):
    for x, y in 漏.get(q[0], ()): k[y, x] = True
    return k
源 = {'灯笼影子': '待审/吊着的洞/liang_前墙_带影.png', '菜叶影': '待审/吊着的洞/单出/cai_菜叶_影.png', '白布影': '待审/吊着的洞/单出/bu_白布影.png', **{f'菜叶{i + 1}': '待审/吊着的洞/单出/cai_菜叶.png' for i in range(9)}}      # 影子让灯笼挡着的那半，成品里没有，从 sand-houses 补全的那张上取
跟 = {'灯笼影子': 1}                                            # 影子跟着同一张图里的第几件（排在它前头）：晚一拍，幅度一半
代 = {'窗帘': ('集市街上/布庄/布庄的白布.png', 56, 82, 87)}      # 抠掉旧的，换上这张：贴在哪、绳子拴在哪一行（sand-key 画的白布）
代墙 = {}               # (屋, 图): 换成哪张墙。布庄白布的影子原来画死在墙上，布淡了影子还在：改成单独一件「白布影」（sand-houses）
第三轮 = {f'棕榈{n}' for n in 棕榈.叶}
跟墙淡 = {'墙头粉布上'}      # 画在屋身上、可下半截在前墙上的：跟着前墙一起淡
透 = {f'棕榈{n}' for n in 棕榈.叶}      # 后头是天，抠掉就行
第二轮 = {'che', '灯笼影子', '菜叶影', *(f'菜叶{i + 1}' for i in range(9))}      # 屋名或者件名
搭着 = [('滤沙布', 'sand_ji_x2', '牲口棚顶接雨的盆', [320, 438], '待审/吊着的洞/单出/滤沙布.png', 7, 1.4, 1.2, 1.2)]      # 搭在小物件上的：名, 块, 小物件, 它的位置, 图, 拴行, 碰着几格, 几秒, 风里几格
def 取(q, a): return 读(ART_ / '沙漠房子' / 源[q[0]]) if q[0] in 源 else a
def 每张(只洞=False):
    import fresh
    for 哪, 表 in 单.items():
        b, h = 哪.split('/'); 屋 = fresh.FOLDER.get((b, h), h)
        for 图 in ('前墙', '屋身'):
            们 = [q for q in 表 if q[1] == 图]
            们 = [q for q in 们 if '单出' not in 源.get(q[0], '')] if 只洞 else 们
            if 们: p = f'沙漠房子/成品/{屋}/{图}.png'; a = 读(ART_ / p); yield b, h, 屋, 图, p, a, [(q, 圈(q, 认(取(q, a), q[3], q[5]))) for q in 们]
def 出洞():
    夹.mkdir(parents=True, exist_ok=True); 账 = {}
    for b, h, 屋, 图, p, a, 们 in 每张(True):
        m = np.zeros(a.shape[:2], bool)
        们 = [z for z in 们 if z[0][0] not in 透]
        for q, k in 们: m |= k; print(h, q[0], int(k.sum()), '格', [int(v) for v in (np.nonzero(k.any(0))[0][0], np.nonzero(k.any(1))[0][0], np.nonzero(k.any(0))[0][-1], np.nonzero(k.any(1))[0][-1])])
        c = a.copy(); c[m] = 0; Image.fromarray(c).save(夹 / f'{屋}_{图}.png'); Image.fromarray((m * 255).astype(np.uint8)).save(夹 / f'{屋}_{图}_洞.png')
过审 = 3      # 过到第几轮就写几（1、2），再跑 拆屋里.py。没过的那几件照旧画在墙上。没过审的不许混进 抠好的/，不然谁一装图就装一半进去
## 面铺、通铺东门的门帘不在这儿：门洞和帘子归 door.gd（云/tools/sand_town/门/），装图时墙上画的那块会切掉，这儿再抠就成两块
def 铃件(T, 件, 角, 试=False):
    """两处路口门洞上的一串驼铃（门/路口画.py 的 铃）：绳子不动，一只一只晃。用它自己的画法再出一张只有绳子的门洞 路口/<名>_没铃.png，装门.py 看见 件.json 里有铃就贴那张"""
    import fresh; sys.path.insert(0, str(ART_.parents[1] / 'tools/sand_town/门')); import 路口画 as L; 原铃 = L.铃; O = ART_ / '门/路口'; 位 = json.loads((O / '位置.json').read_text())
    for 名, 块, 层 in (('车马店口', 'sand_zhenxi', 'front@sand_zhenxi/che'), ('上西口', 'sand_qu_s1', 'main')):
        有, _ = L.贴[名][0](); assert (有 == 读(O / f'{名}.png')).all(), f'{名} 重画过了'; 参 = []
        def 只绳(a, x0, x1, y, n, seed): 参.append((x0, x1, y, n)); 原铃(a, x0, x1, y, 0, seed)
        L.铃 = 只绳; 没, _ = L.贴[名][0](); L.铃 = 原铃; X, Y = 位[名]['at']; bx, by = 角[块]
        if 名 == '车马店口': q = next(h for h in fresh.walk(块, True)['houses'] if h['id'] == 'che')['at']; bx, by = bx + q[0], by + q[1]
        x0, x1, y, n = 参[0]; 差 = (有 != 没).any(2); 们 = []
        for i in range(n):
            x = round(x0 + (x1 - x0) * (i + 1) / (n + 1)); t = (x - x0) / (x1 - x0); 顶 = round(y + 14.4 * t * (1 - t)) + 1; k = 差.copy(); k[:, :x - 1] = False; k[:, x + 2:] = False
            g, at = 剪(有, k, bx + X, by + Y); 们.append(dict(kind='摆', cell=T.放(g), at=at, hold=by + Y + 顶 - 1, long=int(at[1] + len(g) - 1 - (by + Y + 顶 - 1)), most=1.7, blow=1.3, period=round(.8 + i % 3 * .12, 2), late=round(i * .19, 2), sound=['cup_clink', -27, 1.6]))
        assert 差.sum() == sum(int((有[k_] != 没[k_]).any(-1).sum()) for k_ in [差]); 件.append(dict(type='dangle', name=f'门口的铃_{名}', bits=们, layer=层))
        if 名 == '车马店口':      # 门洞顶上原来露着半圈墙上那只陶圈，铃一晃就看得见，拿墙色盖上
            w = 读(ART_ / '沙漠房子/成品/che/前墙.png')[Y:Y + len(没), X:X + 没.shape[1]].astype(int); 圈_ = (w[..., 0] - w[..., 1] > 58) & (np.arange(len(没))[:, None] > 18) & (np.arange(len(没))[:, None] < 30) & (没[..., 3] == 0); 没[圈_] = [117, 67, 49, 255]
        Image.fromarray(没).save(O / f'{名}_没铃.png')
def 拆(T, 件, 抠, 角, 试=False):
    """试 = 没补好的也拆，后头空着（看样子用）"""
    import fresh; 等 = []
    if not 过审 and not 试: print('✗ 墙上吊着的还没过审，没拆'); return
    for b, h, 屋, 图, p, a, 们 in 每张():
        全 = 们; 没过 = [(q, k) for q, k in 们 if not 试 and 过审 < (3 if q[0] in 第三轮 else 2 if {屋, q[0]} & 第二轮 else 1)]; 们 = [(q, k) for q, k in 们 if not any(q is z for z, _ in 没过)]
        if not 们: continue
        补 = 夹 / '补好' / f'{屋}_{图}.png'; 新墙 = 代墙.get((屋, 图))
        if all(q[0] in 源 and '单出' in 源[q[0]] for q, _ in 们): 补 = ART_ / p      # 单出的：成品上本来就没画
        if not 补.exists() and not 试: 等.append(f'{屋}_{图}'); continue
        底 = 读(补) if 补.exists() else a.copy()
        if 补.exists() and (屋, 图) == ('pu', '前墙'): 底[110:142, 189:210] = a[110:142, 189:210]      # 门帘照旧留着，装门.py 会切
        if not 补.exists():
            for _, k in 们: 底[k] = 0
        elif 补.exists():      # 补墙的只许动洞里：别处要和成品一样，成品后来又改过的也在这儿认出来
            m = np.any([k for _, k in 全], 0)
            assert (底[~m] == a[~m]).all(), f'{补} 洞外头和成品对不上，成品又改过了，或者补到了外头'
            for q, k in 没过: 底[k] = 取(q, a)[k]      # 没过审的画回墙上
            if 新墙: z = 读(ART_ / 新墙); y = (z != 底).any(2); assert not y[:83].any() and not y[146:].any() and not y[:, :54].any() and not y[:, 104:].any(); 底 = z
        for q, k in 们:
            if q[0] in 透: 底[k] = 0
        ax, ay = next(q['at'] for q in fresh.walk(b, True)['houses'] if q['id'] == h); dx, dy = 角[b][0] + ax, 角[b][1] + ay; 出, 淡 = [], []
        for i, (q, k) in enumerate(们):
            名, _, 画法, _, 拴, _, 荡, 秒, 风, *定 = q
            if 名 in 代: f, fx, fy, 拴 = 代[名]; g = 读(ART_ / f); at = [fx + dx, fy + dy]
            else: g, at = 剪(取(q, a), k, dx, dy)
            长 = 定[0] if 定 else max(at[1] + g.shape[0] - 1 - 拴 - dy, 1); (淡 if 名 in 跟墙淡 and (试 or 过审 >= 3) else 出).append(dict(kind=画法, cell=T.放(g), at=at, hold=拴 + (dx if 画法 == '叶' else dy), long=长, most=荡, blow=风, period=秒, late=round(i * .31, 2)) | ({'shade': 跟[名]} if 名 in 跟 else {}))
        件.append(dict(type='dangle', name=f'墙上吊着_{屋}_{图}', bits=出, layer=f'front@{b}/{h}' if 图 == '前墙' else 'front')); 抠[p] = 底
        if 淡: 件.append(dict(type='dangle', name=f'墙上吊着_{屋}_{图}_跟墙淡', bits=淡, layer=f'front@{b}/{h}'))
    for 名, b, 物, (bx, by), f, 拴, 荡, 秒, 风 in 搭着 if 试 or 过审 >= 2 else []:
        z = 读(ART_ / '沙漠房子' / f); g, at = 剪(z, z[..., 3] > 0, 角[b][0] + bx, 角[b][1] + by); 拴 += 角[b][1] + by
        件.append({'type': 'dangle', 'name': 名, 'with': f'{b}/{物}', 'bits': [dict(kind='布', cell=T.放(g), at=at, hold=拴, long=at[1] + len(g) - 1 - 拴, most=荡, blow=风, period=秒, late=0.)], 'layer': 'prop'})
    if 试 or 过审 >= 3: 铃件(T, 件, 角, 试)
    if 等: print('✗ 墙上吊着的先不拆（洞还没补）：', '、'.join(等))
if __name__ == '__main__': sys.path.insert(0, str(ART_.parents[2] / 'cloud_steam/tools')); 出洞()
