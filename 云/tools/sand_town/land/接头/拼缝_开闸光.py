"""拼缝_开闸光.py  暗渠 7 号水闸开着时的光（叠亮的那张）：右头原来在 x=5461 竖着一刀，石沿到这儿全黑，水里反过来多铺一块方的淡绿。
python3 -B 拼缝_开闸光.py    从 docs/连接处/旧图/8_砂岩星拼缝/ 的原样读，改完写回：art/sand_town/逆光/暗渠/水闸/开闸光.png（原稿）、planets/art/newlook/anqu/开闸光.png、planets/art/sun/taowa_sand_qu_x4_光_水闸.png（游戏里平时用的），水光那八帧也一样写回原稿和 anqu/。跑几遍都一样。
光的颜色和最亮处不动，只收 x=5461 那道断口；砖和墙上的光一格不动。渠闸.py 交 会把原稿写回老样子，跑完它要再跑这个。
底图() 现算没有光的底图：实拍 水闸开后_走过去.png 减掉旧光。石头亮光就亮一点，和 渠闸.py 的 light() 一样算。"""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
根 = Path(__file__).resolve().parents[4]; 旧 = 根 / 'docs/连接处/旧图/8_砂岩星拼缝'
路 = ('art/sand_town/逆光/暗渠/水闸/开闸光.png', 'planets/art/newlook/anqu/开闸光.png', 'planets/art/sun/taowa_sand_qu_x4_光_水闸.png')
门, 墙, 沿, 水 = 157, 185, 94, 104     # 光图里的格子（左上角是世界 5303,-1302）：门洞、门洞外头的墙 从第几列起；石沿、水 从第几行起
色 = np.array([.8, 1., .42])
def 存样(p):
    q = 旧 / '开闸光' / p
    if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(根 / p, q)
    return np.array(Image.open(q).convert('RGBA'))
def 底图():
    a = np.array(Image.open(根 / 'docs/连接处/实拍/水闸开后_走过去.png').convert('RGB')).astype(int)[106:252, 182:417]
    return np.clip(a - 存样(路[2])[..., :3].astype(int), 0, 255)
def 抖(n, 格, 种):                                                             # 一条慢慢起伏的线，-1 到 1
    r = np.random.default_rng(种).uniform(-1, 1, n // 格 + 3); return np.interp(np.arange(n) / 格, np.arange(len(r)), r)
亮 = 底图() @ np.array([.3, .59, .11]) / 255
整 = lambda v: np.clip(np.round(v / 5) * 5, 0, 190)

def 改(a):
    a = a.copy(); c = a[..., :3].astype(float); H, W = c.shape[:2]; 斜 = 抖(H, 6, 3)
    c[:沿, 门:门 + 2] = c[:沿, 门 + 2:门 + 3] * ((30 + 230 * 亮[:沿, 门:门 + 2]) / (30 + 230 * 亮[:沿, 门 + 2:门 + 3]))[..., None]      # 门洞头两列本来照外墙算，亮成一条；归回门洞
    for y in range(沿, 水):                                                    # 石沿：接着左边的往东暗，过一道石缝再暗一档；每一档的边随石头错开
        行 = 1.25 if y == 沿 else .85 if y < 沿 + 3 else .13          # 正面那几行和左边木沿一样只有薄薄一层
        顶 = np.sort(c[y, 门 - 24:门], axis=0)[-4]                             # 不许比左边同一行还亮
        for x in range(门 + 2, W):
            q = x - 门 - 2 + (y - 沿) * .9 + 3 * 斜[(y * 7 + x // 9) % H]
            v = np.exp(-max(q, 0) / 24) * (1 if x < 墙 else .75); v = np.floor(v * 8 + .5) / 8
            c[y, x] = np.minimum(色 * (40 + 230 * 亮[y, x]) * 行 * v, 顶)
    c[水:, 门 + 2:] = 0                                                        # 水：左边没有这层绿，右边也不要；水面上的亮由开闸水光自己一条条收
    a[..., :3] = np.where((np.arange(W)[None] >= 门)[..., None], 整(c), c).astype(np.uint8); a[..., 3] = np.where(a[..., :3].any(-1), 255, 0); return a

def 收(a):
    """开闸水光：几条亮纹的右头原来齐在同一列，各缩几格错开"""
    a = a.copy()
    for y, n in ((17, 6), (23, 13), (30, 9), (13, 3)):
        x = np.flatnonzero(a[y, :, 3])
        if len(x) and x[-1] > 150: a[y, x[-1] - n + 1:] = 0
    return a

if __name__ == '__main__':
    sys.path.insert(0, str(根 / 'planets/tools')); from sun_bake import quiet
    def 写(p, a, b):
        if not np.array_equal(b, np.array(Image.open(根 / p).convert('RGBA'))): Image.fromarray(b).save(根 / p)
        print(p, int((a != b).any(-1).sum()), '格')
    原, 图, 阳 = (存样(p) for p in 路); assert np.array_equal(原[..., :3], 图[..., :3]) and (原[..., 3] == 255).all()      # 原稿黑底不透明，anqu/ 那张黑的地方是透明的
    新 = 改(原); 稿 = 新.copy(); 稿[..., 3] = 255; 烘 = quiet(稿); on = (烘[..., 3] > 0) & 烘[..., :3].any(-1); 烘[~on] = 0; 烘[on, 3] = 255      # 和 sun_bake.py 的「开关」一样
    写(路[0], 原, 稿); 写(路[1], 图, 新); 写(路[2], 阳, 烘)
    水纹 = [f'art/sand_town/逆光/暗渠/水闸/开闸水光_{k:02d}.png' for k in range(8)]; 样 = [存样(p) for p in 水纹]; 条 = 存样('planets/art/newlook/anqu/开闸水光.png'); assert np.array_equal(条, np.vstack(样))
    for p, a in zip(水纹, 样): 写(p, a, 收(a))
    写('planets/art/newlook/anqu/开闸水光.png', 条, np.vstack([收(a) for a in 样]))
