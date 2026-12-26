"""土洞整条看过以后的减法：只减实物，光一律不动。拿走 1123、2306、2806 三根木撑（画死在大图里的，墙顺着土层补上）；
2306 上头的洞顶空了，吊两撮细根（掖在洞顶土后头，会晃）。泥块她能变，不拿也不改颜色。原样先存 云/art/sand_town/整条洞/原/，出同名同尺寸 + 位置.json。在项目根跑"""
import json, shutil; from pathlib import Path; import numpy as np; from PIL import Image
区 = Path('cloud_steam/art/newlook/areas'); 出 = Path('云/art/sand_town/整条洞'); 原 = 出 / '原'; 原.mkdir(parents=True, exist_ok=True); 换 = []; 数 = np.random.default_rng(7)
def 读(路):
    名 = 路.replace('/', '__'); (原 / 名).exists() or shutil.copy(区 / 路, 原 / 名); return np.array(Image.open(原 / 名).convert('RGBA'))
def 存(路, a): 名 = 路.replace('/', '__'); Image.fromarray(a).save(出 / 名); 换.append(dict(图=名, 换掉='art/newlook/areas/' + 路))
def 补(a, x0, x1, y0, y1, 只=None):
    """[x0,x1) 这一段顺着土层横着接：左边的颜色往右拖、右边的往左拖，交界一行行歪着走，不留竖缝"""
    s = a.copy(); 歪 = 0.; w = x1 - x0
    for y in range(y0, y1):
        if y % 2 == 0: 歪 = float(np.clip(歪 + 数.integers(-4, 5), -w * .42, w * .42))
        界 = x0 + w / 2 + 歪
        for x in range(x0, x1):
            if 只 is not None and not 只[y, x]: continue
            f = x0 - 1 if x < 界 else x1
            if not s[y, f, 3]: f = x1 if x < 界 else x0 - 1
            if s[y, f, 3] and s[y, x, 3]: a[y, x] = s[y, f]
            elif not s[y, f, 3] and y > y1 - 12: a[y, x] = 0
def 槐():
    a = 读('sand_huaishu/cliff.png'); 补(a, 1100, 1146, 431, 442); 补(a, 1114, 1134, 441, 512); 存('sand_huaishu/cliff.png', a)
def 窑():
    a = 读('sand_yaopo/cliff.png'); X, Y = -1440, 270
    补(a, 2286 + X, 2323 + X, 464 + Y, 474 + Y); 补(a, 2300 + X, 2313 + X, 473 + Y, 623 + Y); 补(a, 2783 + X, 2832 + X, 556 + Y, 568 + Y); 补(a, 2796 + X, 2818 + X, 567 + Y, 633 + Y)
    存('sand_yaopo/cliff.png', a)
根色 = [(44, 13, 9), (84, 38, 24), (120, 62, 38), (150, 86, 54)]
def 根():
    """两撮：左长右短，一撮里几根粗细长短都不一样，尖上分叉；上头 9 格掖在洞顶土后头不动，越往下越软"""
    件 = []; 数 = np.random.default_rng(23)
    for 宽, 高, 条 in ((34, 66, ((14, 59, 2, -.4), (18, 43, 2, .8), (9, 33, 1, -.9), (22, 24, 1, .7), (11, 18, 1, .3), (6, 13, 1, -.4))), (20, 34, ((8, 27, 2, .5), (12, 17, 1, .6), (5, 13, 1, -.5)))):
        a = np.zeros((高, 宽, 4), np.uint8)
        def 点(x, y, c):
            if 0 <= x < 宽 and 0 <= y < 高: a[y, x] = (*根色[c], 255)
        for n, (x, 长, 粗, 斜) in enumerate(条):
            弯 = 数.uniform(0, 6.3); p = float(x)
            for y in range(长 + 6 if 长 + 6 < 高 else 高):
                k = y / (长 + 6); p += 斜 * .10 + .34 * np.sin(弯 + y * .23); q = int(round(p)); 点(q, y, 1 if n else 2)
                if 粗 > 1 and k < .78: 点(q + 1, y, 0); k < .25 and 点(q - 1, y, 1)
                if 粗 > 1 and k < .5 and (y // 6 + n) % 3: 点(q, y, 3)
                if y > 10 and y % 9 == (n * 4) % 9 and k < .85:       # 旁边岔出来的须
                    d = 1 if (y // 9 + n) % 2 else -1
                    for s in range(1, 数.integers(3, 6)): 点(q + d * ((s + 1) // 2), y + s, 0 if s > 2 else 1)
        土 = [(52, 16, 11), (63, 22, 15), (43, 9, 6)]                # 根头上抱着的一小坨土，跟洞顶一个色，下沿是碎的
        for x in range(1, 宽 - 3):
            for y in range(int(6 + max(0, 4.5 - abs(x - 宽 * .42) * .5) + 数.integers(0, 3))): a[y, x] = (*土[1 if y > 6 and 数.random() < .3 else 2 if y > 9 else 0], 255)
        件.append(a)
    A = np.zeros((max(a.shape[0] for a in 件), sum(a.shape[1] for a in 件), 4), np.uint8); x = 0; 位 = ((26, 0), (0, 4)); bits = []
    for i, a in enumerate(件):
        h, w = a.shape[:2]; A[:h, x:x + w] = a; bits.append(dict(kind='布', at=list(位[i]), hold=9, long=h - 10, most=(2.2, 1.4)[i], late=(0., .8)[i], gust=.4, kick=1.2, cell=[x, 0, w, h])); x += w
    Image.fromarray(A).save(出 / '洞顶细根.png')
    (出 / '件.json').write_text(json.dumps([dict(名='洞顶细根', at=[2280, 457], size=[62, 66], over=['cliff', 2], sheet=[A.shape[1], A.shape[0]], hang=dict(period=3.2, bits=bits), 说='2306 木撑拿走以后，洞顶吊两撮细根，会晃')], ensure_ascii=False, indent=1))
if __name__ == '__main__':
    槐(); 窑(); 根(); (出 / '位置.json').write_text(json.dumps(dict(_说明='同名同尺寸换掉；踩的高度不动', 换图=换), ensure_ascii=False, indent=1)); print(len(换))
