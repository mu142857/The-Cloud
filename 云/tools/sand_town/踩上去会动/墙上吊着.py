"""房子正面画死的吊着的东西：灯笼、旗、吊篮、绳上的布、门帘、屋顶的坠布、窗帘、窗里的菜。照 沙漠房子/成品/<屋>/{前墙,屋身}.png 抠下来，一件一条数交给 cloud_steam/scripts/hang.gd 的 Dangle。
  python3 -B 墙上吊着.py 洞      出 沙漠房子/待审/吊着的洞/<屋>_<图>.png（抠掉以后带洞的墙）、_洞.png（白 = 要补的地方）。后头的墙由 sand-houses 补，补好的放 沙漠房子/待审/吊着的洞/补好/<屋>_<图>.png
  拆屋里.py 最后会叫 拆()：补好了的那几张才拆；没补的那几样照旧画死在墙上，不会看见两份，也不会看见洞。
画在前墙上的，进屋跟着前墙一起淡（layer = front@块/屋）；画在屋身上的（屋顶、旗杆）屋身不淡，它也不淡（layer = front）。"""
import sys; sys.dont_write_bytecode = True
import json, numpy as np
from scipy import ndimage as nd
from 件具 import ART_, 读, 剪
from PIL import Image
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
单 = {
 # 车马店：塔顶搭的布（边上坠块石头）、墙头搭的粉布（上半截在屋身、下半截在前墙）、窗台上搭的、小塔窗里的
 'sand_zhenxi/che': [('墙头粉布上', '屋身', '布', [190, 100, 212, 107], 99, lambda a: (列(a) < 212) & ((列(a) > 190) | (行(a) < 104)), 1.8, 1.3, 1.6, 18),
                     ('墙头粉布下', '前墙', '布', [191, 107, 213, 120], 99, lambda a: (行(a) < 115) | (R(a) - G(a) > 44) & (亮(a) > 235), 1.8, 1.3, 1.6, 18),
                     ('塔顶布', '屋身', '布', [58, 43, 94, 66], 42, lambda a: (行(a) < 52) & (列(a) > 58) & (列(a) < 93) | (行(a) > 51) & (行(a) < 55) & (列(a) < 93) | (列(a) > 72) & (列(a) < 75) & (行(a) < 59) | (行(a) > 54) & (行(a) < 59) & 不是墙(a, (57, 66, 98, 70)) & (黄(a) | (B(a) > 70)) | (行(a) > 57) & (列(a) > 70) & (列(a) < 76) & (B(a) > 90), 1.6, 1.5, 1.4),
                     ('窗台布', '前墙', '布', [138, 149, 155, 161], 148, lambda a: (列(a) < 154 + (行(a) > 154)) & (列(a) >= 138 + (行(a) > 154)), 1.4, 1.2, 1.3),
                     ('小塔布', '屋身', '布', [231, 56, 241, 71], 56, lambda a: ((亮(a) > 45) & (G(a) < 98) | (行(a) < 60) & (列(a) == 231)) & ((行(a) < 67) | (列(a) < 240)) & ~((列(a) == 231) & (行(a) > 68)), 1.8, 1.1, 1.6)],
 'sand_huaishu/liang': [('灯笼影子', '前墙', '摆', [167, 176, 186, 206], 160, lambda a: 亮(a) < 170, 0., 1.7, 0.), ('灯笼', '前墙', '摆', [162, 160, 180, 196], 160, lambda a: 黄(a) & (行(a) > 175) | (列(a) == 170) & (行(a) < 178), 3.5, 1.7, 1.5)],
 'sand_huaishu/shu': [('三色旗', '屋身', '布', [89, 102, 111, 127], 102, lambda a: ((B(a) > 92) & (亮(a) > 240) | 黄(a) & (亮(a) > 250)) & ~((列(a) > 105) & (行(a) < 109) & (G(a) > 130)), 3.2, 1.3, 2.4)],
 'sand_huaishu/yan': [('吊篮', '前墙', '摆', [78, 92, 98, 120], 92, lambda a: (np.arange(a.shape[0])[:, None] >= 101) | np.isin(np.arange(a.shape[1]), (87,)), 3., 1.6, 1.8)],
 'sand_yaopo/pu': [('绳上粉布', '前墙', '布', [120, 89, 137, 109], 90, lambda a: B(a) > 88, 7., 1.2, 1.6), ('绳上黄布', '前墙', '布', [136, 90, 148, 106], 91, lambda a: (G(a) > 100) & (R(a) - G(a) < 45), 5., 1.1, 1.4), ('绳上红布', '前墙', '布', [154, 87, 165, 101], 88, lambda a: (R(a) > 120) & (G(a) < 75), 4.5, 1., 1.3),
                   ('屋顶粉布', '屋身', '布', [83, 32, 121, 47], 37, lambda a: (R(a) > 120) & (B(a) > 78) & ~((行(a) > 42) & (G(a) > 140) & (列(a) < 106)), 2., 1.2, 1.5), ('屋顶白布', '屋身', '布', [124, 25, 150, 39], 28, lambda a: (亮(a) > 200) & ((列(a) > 126) | (行(a) > 27)) & ((行(a) < 32) | (B(a) > 100) | (行(a) > 33) & (列(a) < 148) | (R(a) > 140) & (G(a) < 80)), 2., 1.2, 1.4)],
 'sand_huaishu/mian': [('面铺屋顶坠布', '屋身', '布', [68, 43, 153, 57], 47, lambda a: 亮(a) > 190, 1.6, 1.1, 1.3)],
 'sand_huaishu/pi': [('拉坯铺屋顶坠布', '屋身', '布', [47, 23, 114, 39], 28, lambda a: 亮(a) > 190, 1.6, 1.15, 1.3)],
 'sand_ji_s2/bu': [('窗帘', '前墙', '布', [66, 86, 106, 134], 89, lambda a: (R(a) > 140) & (G(a) > 95) & (列(a) >= 67 + (行(a) > 98) + (行(a) > 122)) | (R(a) > 118) & (行(a) > 119) & (行(a) < 131) & (列(a) > 69) & (列(a) < 102), 5., 1.6, 2.)],
 'sand_ji_s4/cai': [(f'窗里的菜{i + 1}', '前墙', '摆', q, 43, lambda a: 亮(a) > 105, 2., 1. + i % 3 * .15, .9) for i, q in enumerate(([36, 44, 44, 60], [44, 44, 54, 56], [56, 44, 63, 64], [63, 44, 75, 58], [76, 44, 85, 61], [87, 44, 95, 57]))],
}
八 = np.ones((3, 3), int)
def 认(a, 框, 是):
    l, t, r, b = 框; 里 = np.zeros(a.shape[:2], bool); 里[t:b, l:r] = True; m = 里 & 是(a) & (a[..., 3] > 0); q, n = nd.label(m, 八)
    大 = np.bincount(q.ravel())[1:]; m = np.isin(q, 1 + np.flatnonzero(大 >= max(6, 大.max() * .1)))
    m = nd.binary_fill_holes(m | nd.binary_closing(m, 八) & 里) & (a[..., 3] > 0); q, n = nd.label((a[..., 3] > 0) & ~m, 八)      # 抠完剩下孤零零的几格，也是它的
    for i in range(1, n + 1):
        k = q == i
        if k.sum() < 6 and k[t:b, l:r].sum() == k.sum(): m |= k
    return m
漏 = {'绳上粉布': [(120, 99), (121, 99), (122, 104), (123, 107), (124, 106), (125, 106), (126, 105)], '绳上黄布': [(139, 103), (140, 102)], '绳上红布': [(164, 93)], '灯笼': [(174, 179)], '屋顶白布': [(149, 32), (125, 27), (126, 27)],
      **{f'窗里的菜{i + 1}': [(x, 43) for x in range(c - 1, c + 2)] for i, c in enumerate((40, 49, 60, 69, 80, 91))}}      # 颜色认不出来的零星几格（sand-houses 补墙时挑出来的）
def 圈(q, k):
    for x, y in 漏.get(q[0], ()): k[y, x] = True
    return k
源 = {'灯笼影子': '待审/吊着的洞/liang_前墙_带影.png'}      # 影子让灯笼挡着的那半，成品里没有，从 sand-houses 补全的那张上取
跟 = {'灯笼影子': 1}                                            # 影子跟着同一张图里的第几件（排在它前头）：晚一拍，幅度一半
def 取(q, a): return 读(ART_ / '沙漠房子' / 源[q[0]]) if q[0] in 源 else a
def 每张():
    import fresh
    for 哪, 表 in 单.items():
        b, h = 哪.split('/'); 屋 = fresh.FOLDER.get((b, h), h)
        for 图 in ('前墙', '屋身'):
            们 = [q for q in 表 if q[1] == 图]
            if 们: p = f'沙漠房子/成品/{屋}/{图}.png'; a = 读(ART_ / p); yield b, h, 屋, 图, p, a, [(q, 圈(q, 认(取(q, a), q[3], q[5]))) for q in 们]
def 出洞():
    夹.mkdir(parents=True, exist_ok=True); 账 = {}
    for b, h, 屋, 图, p, a, 们 in 每张():
        m = np.zeros(a.shape[:2], bool)
        for q, k in 们: m |= k; print(h, q[0], int(k.sum()), '格', [int(v) for v in (np.nonzero(k.any(0))[0][0], np.nonzero(k.any(1))[0][0], np.nonzero(k.any(0))[0][-1], np.nonzero(k.any(1))[0][-1])])
        c = a.copy(); c[m] = 0; Image.fromarray(c).save(夹 / f'{屋}_{图}.png'); Image.fromarray((m * 255).astype(np.uint8)).save(夹 / f'{屋}_{图}_洞.png')
过审 = False      # 过审了改成 True，再跑 拆屋里.py。没过审的不许混进 抠好的/，不然谁一装图就装一半进去
## 面铺、通铺东门的门帘不在这儿：门洞和帘子归 door.gd（云/tools/sand_town/门/），装图时墙上画的那块会切掉，这儿再抠就成两块
def 拆(T, 件, 抠, 角, 试=False):
    """试 = 没补好的也拆，后头空着（看样子用）"""
    import fresh; 等 = []
    if not 过审 and not 试: print('✗ 墙上吊着的还没过审，没拆'); return
    for b, h, 屋, 图, p, a, 们 in 每张():
        补 = 夹 / '补好' / f'{屋}_{图}.png'
        if not 补.exists() and not 试: 等.append(f'{屋}_{图}'); continue
        底 = 读(补) if 补.exists() else a.copy()
        if 补.exists() and (屋, 图) == ('pu', '前墙'): 底[110:142, 189:210] = a[110:142, 189:210]      # 门帘照旧留着，装门.py 会切
        if not 补.exists():
            for _, k in 们: 底[k] = 0
        elif 补.exists():      # 补墙的只许动洞里：别处要和成品一样，成品后来又改过的也在这儿认出来
            m = np.any([k for _, k in 们], 0)
            assert (底[~m] == a[~m]).all(), f'{补} 洞外头和成品对不上，成品又改过了，或者补到了外头'
        ax, ay = next(q['at'] for q in fresh.walk(b, True)['houses'] if q['id'] == h); dx, dy = 角[b][0] + ax, 角[b][1] + ay; 出 = []
        for i, (q, k) in enumerate(们):
            名, _, 画法, _, 拴, _, 荡, 秒, 风, *定 = q
            g, at = 剪(取(q, a), k, dx, dy); 长 = 定[0] if 定 else max(at[1] + g.shape[0] - 1 - 拴 - dy, 1); 出.append(dict(kind=画法, cell=T.放(g), at=at, hold=拴 + dy, long=长, most=荡, blow=风, period=秒, late=round(i * .31, 2)) | ({'shade': 跟[名]} if 名 in 跟 else {}))
        件.append(dict(type='dangle', name=f'墙上吊着_{屋}_{图}', bits=出, layer=f'front@{b}/{h}' if 图 == '前墙' else 'front')); 抠[p] = 底
    if 等: print('✗ 墙上吊着的先不拆（洞还没补）：', '、'.join(等))
if __name__ == '__main__': sys.path.insert(0, str(ART_.parents[2] / 'cloud_steam/tools')); 出洞()
