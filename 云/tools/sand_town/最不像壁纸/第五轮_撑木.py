"""第 5 轮：河滩桥洞底下的撑木隔一根去一根（sand-key，12-25；坐标和 sand-land 一起查过）。只读工程，写 云/art/sand_town/最不像壁纸/第5轮/换图/
  python3 -B 第五轮_撑木.py [工程文件夹]
去掉的（局部坐标）：x2 935 的两条斜腿（柱子留）、x3 403、x3 865 和它的细斜撑。x2 288 撑着木廊，留。能走的坡、楼梯、平台一格不碰"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
CL = Path(__file__).resolve().parents[4]; G = Path(sys.argv[1]) if len(sys.argv) > 1 else CL / 'cloud_steam'; 出 = CL / '云/art/sand_town/最不像壁纸/第5轮/换图'; 出.mkdir(parents=True, exist_ok=True)
读 = lambda b: np.array(Image.open(G / f'art/newlook/areas/{b}/lower.png').convert('RGBA'))
def 块(a, *形):
    m = Image.new('1', (a.shape[1], a.shape[0])); d = ImageDraw.Draw(m); [d.polygon(p, fill=1) for p in 形]; return np.array(m)
def 梁底(a, x, y):                                       # 从 y 往下，第一格空的
    while a[y, x, 3]: y += 1
    return y
def x2():
    a = 读('sand_ji_x2'); o = a.copy()
    # 288 那根撑着木廊，sand-land 查过，不去。935 那根顶着楼梯，柱子和绑着的夹木留；只去两条斜腿和斜腿的垫脚石
    中 = np.zeros(a.shape[:2], bool); 中[537:548, 920:950] = 1; 去 = np.zeros(a.shape[:2], bool); 去[430:560, 888:931] = 1; 去[430:560, 945:981] = 1; 去[430:536, 945:986] = 1; o[去 & ~中] = 0
    o[492:500, 931:939] = a[510:518, 931:939]; return a, o      # 左腿搭在柱子上的几格，照柱子下头一截补
def x3():
    a = 读('sand_ji_x3'); o = a.copy()
    for x in range(372, 442): o[197:240, x] = 0; o[191:197, x] = a[191:197, 352 + (x - 372) % 18]
    o[197:361, 392:416] = 0; o[361:367, 394:414] = a[361:367, 384:394].repeat(2, 1); o[367:532, 354:425] = 0; o[367:371, 378:384] = a[367:371, 378:384]      # 晒药台底下那个梁头留着
    # 865 短柱：坡底下起；细斜撑：压在 890 那根上的几格，照它上头一截补
    L, R = 梁底(a, 858, 400), 梁底(a, 874, 390)
    for x in range(859, 874): o[round(L + (R - L) * (x - 858) / 16):560, x] = 0
    s = 块(a, [(862, 512), (948, 336), (962, 340), (874, 522)]); s[:, 885:898] = 0; s[:348, 952:] = 0; s[:, 954:] = 0; o[s] = 0; o[455:481, 885:898] = a[429:455, 885:898]; o[430:482, 895:902] = 0; o[474:481, 882:887] = 0; return a, o
暗 = lambda c: c[..., :3].astype(int).sum(-1)
def 地(b):
    """地面（main）：垫脚石压在地沿上的下半截、柱子画死的细影子，跟着柱子收。照同一行旁边的土接"""
    a = np.array(Image.open(G / f'art/newlook/areas/{b}/main.png').convert('RGBA')); o = a.copy()
    for x0, x1, y1 in {'sand_ji_x2': ((892, 920, 549), (966, 981, 549)), 'sand_ji_x3': ((355, 385, 533), (393, 423, 533), (862, 870, 544))}[b]:
        for x in range(x0, x1):
            y = 520 + np.nonzero(a[520:, x, 3])[0][0]; k = y
            while k < y1 and 暗(a[k, x]) < 330: k += 1
            if k > y: o[y:k, x] = o[k, x]
    if b == 'sand_ji_x3':
        def 接(y, l, r, 只右=False):
            n = r - l
            for x in range(l, r):
                c = o[y, r + (x - l)] if 只右 or x - l >= n // 2 else o[y, l - 1 - (x - l)]
                if o[y, x, 3] and c[3]: o[y, x] = c
        for y in range(527, 539): 接(y, 404, 414)
        for y in range(544, 564): q = 409 + max(0, (y - 550)) * .55; 接(y, int(q), int(q) + (9 if y < 562 else 10))
        for y in range(542, 555): 接(y, 863, 871, True)
        o[555, 420] = o[555, 422]
    return a, o
if __name__ == '__main__':
    for n, f in (('sand_ji_x2', x2), ('sand_ji_x3', x3)):
        a, o = f(); Image.fromarray(o).save(出 / f'{n}_lower.png'); print(n, '去掉', int(((a[..., 3] > 0) & (o[..., 3] == 0)).sum()), '补上', int(((a != o).any(-1) & (o[..., 3] > 0)).sum()))
    for n in ('sand_ji_x2', 'sand_ji_x3'): a, o = 地(n); assert (a[..., 3] == o[..., 3]).all(); Image.fromarray(o).save(出 / f'{n}_main.png'); print(n, '地面改', int((a != o).any(-1).sum()))
