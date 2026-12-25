"""集市一屏分主次的样张：python3 主次_集市.py [出图.png]。照 背景/集市.py 的 近() 重摆一遍，只在内存和临时文件夹里改，不动原脚本和原图。
主角：鼓楼那座塔。配角：塔脚下一块黄篷布。其余的篷布合成左右两大片，房子压平，彩旗少一半多。算法在 主次压.py。"""
import sys, shutil, tempfile; from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
[sys.path.insert(0, str(HERE.parent / d)) for d in ('标杆_镇里', '背景', '定调一屏', 'land')]
import 赶集 as Z, 集市 as J, 主次压 as Y, numpy as np; from PIL import Image
OUT = ROOT / 'art/sand_town/定调一屏/主次'; CX, FT, U, V = 4990, 403, 275, 207          # 镜头、脚高、集市原点在屏幕哪儿
# 每一档：掺多少空气、亮边多亮、里头怎么压
主 = dict(air=.10, rim=.92, 压=None)
配 = dict(air=.05, rim=.80, 压=None)
中 = dict(air=.33, rim=.20, 压=dict(合=9, 块=2, 拢=.60, 留=.34, 顶=.03, 底=.09, 彩=.80, 杂=.4))          # 塔脚下的房子
布 = dict(air=.27, rim=.18, 压=dict(合=12, 块=3, 拢=.75, 留=.40, 顶=.03, 底=.05, 彩=.85, 杂=.5, 往=(206, 150, 112), 掺=.25))          # 合成的两大片篷布和底下的暗处
后 = dict(air=.56, rim=.12, 压=dict(合=9, 块=1, 留=.25, 顶=.02, 底=.05, 彩=.75, 杂=.3))                  # 最后一排
桥 = dict(air=.20, rim=.30, 压=dict(合=12, 块=3, 拢=.75, 留=.36, 顶=.03, 底=.06, 彩=.88, 杂=.5))
class 场(J.场):
    def 上(s, h, 档, sh=4, k=.74):
        出 = h.出
        if 档['压']: h.出 = lambda **q: Y.压(出(**q), **档['压'])
        return s.贴(h, 档['air'], sh, k, 档['rim'])
def 近():
    c = 场(); new, 墙, 窗, 木头, 暗处, 布棚, 客, 后屋 = J.new, J.墙, J.窗, J.木头, J.暗处, J.布棚, J.客, J.后屋
    c.上(后屋(38, 66, -84, '粉', 1), 后); c.上(后屋(60, 92, -100, '黄', 2, ((74, -86),)), 后); c.上(后屋(146, 172, -98, '红', 3), 后); c.上(后屋(166, 198, -82, '黄', 4), 后); c.上(后屋(196, 224, -104, '粉', 5, ((210, -88),)), 后)
    # ---- 塔：原样，空气少一半，左边的光和右边的影都比别人重
    h = J.塔(); X = h.X; h.dv(h.M & (X > 128 + (h.ns(7, 5) - .5) * 9), -.09); h.dv(h.M & (X > 138 + (h.ns(7, 5) - .5) * 5), -.06)
    c.上(J.塔顶(), 主, 0); c.上(J.塔柱(), 主, 2); c.上(h, 主, 0); c.上(J.塔沿(), 主, 2); c.上(J.塔棚(), 主, 3)
    # ---- 塔脚下的房子：位置大小不变，窗洞从七个减到四个，木梁头和墙头的罐子去掉
    h = new(31, .42); 墙(h, 66, 104, -78, -34, '粉', horn=(3, 0), top=[(66, -77), (84, -78), (85, -86), (104, -86)], patch=0); 窗(h, 94, -70, 5, 8); c.上(h, 中, 5)
    h = new(32, .38); 墙(h, 136, 172, -92, -34, '红', horn=(0, 3), top=[(136, -98), (150, -98), (151, -90), (172, -90)], patch=0); 窗(h, 160, -74, 5, 8); h.陶管(168, -90, 9, 3); c.上(h, 中, 5)
    c.罩([(141, -140), (150, -128), (164, -92), (170, -60), (166, -34), (140, -34)], .80)
    h = new(33, .44); 墙(h, 24, 56, -74, -34, '黄', horn=(2, 2), patch=0); c.上(h, 中, 5)
    h = new(35, .44); 墙(h, 170, 206, -82, -34, '粉', horn=(3, 0), patch=0); 窗(h, 178, -66, 4, 8); 窗(h, 198, -66, 4, 8); c.上(h, 中, 5)
    h = new(44, .42); 墙(h, 146, 168, -72, -36, '黄', horn=(2, 0), patch=0); c.上(h, 中, 4)
    # ---- 篷布：左边一大片、右边一大片，底下各一整块暗；正中一块黄的留给塔脚
    h = new(41); [J.歪杆(h, p, w, v, s) for p, w, v, s in (([(0, -32), (-1, -46), (2, -66)], 3, .30, 4), ([(25, -36), (26, -52), (24, -66)], 3, .26, 6))]; J.席棚(h, [(6, -66), (17, -67), (29, -64), (30, -56), (26, -52), (22, -56), (17, -52), (12, -57), (7, -55)], .50); c.上(h, 布, 3)
    h = new(34); 暗处(h, 31, 106, -60, seed=5, v=.24); 布棚(h, 27, -63, 111, -70, 5, 12, '布麻', None, .54, 1); 客(h, 66, 12, '布粉'); 客(h, 92, 11, '布红'); c.上(h, 布, 5)
    h = new(45); 暗处(h, 156, 224, -58, seed=15, v=.24); 布棚(h, 151, -66, 232, -74, 5, 12, '布粉', None, .50, 9); 客(h, 172, 12, '布麻', 1); c.上(h, 布, 5)
    h = new(43); 暗处(h, 112, 146, -70, goods=0, seed=11, v=.12); c.上(h, dict(配, rim=.2), 0); h = new(43); 布棚(h, 108, -86, 149, -76, 7, 14, '布黄', None, .62, 5); 客(h, 133, 12, '布红', 1); c.上(h, 配, 6)
    c.上(J.桥(), 桥, 3); c.上(J.搭着的(((90, 99, 15, '布红', None),)), dict(布, air=.18), 2); return c.a
def 旗():
    """三根绳留两根，十八面旗留七面：麻的、粉的，只有一面黄。"""
    keep = J.ROPES, J.FC
    J.ROPES = [((93, -156), (1, -64), 15, 3.0, .30, [(.14, 5, 'a'), (.30, 6, 'c'), (.50, 5, 'a'), (.72, 6, 'b')], 0), ((140, -146), (232, -100), 12, 2.0, .28, [(.18, 5, 'b'), (.42, 6, 'a'), (.70, 5, 'b')], 1)]; J.FC = dict(a=('布麻', .58), b=('布粉', .58), c=('布黄', .62), d=('布粉', .6)); a = J.旗(0); J.ROPES, J.FC = keep; return a
土堆 = dict(块=1, 留=.75, 顶=.10, 底=.05, 彩=1., 杂=.7, 往=(66, 36, 26), 掺=.30, 不低于=.22)      # 最前头那堆土：一整块暗，深暖褐
地 = dict(合=12, 块=0, 拢=1., 留=.50, 顶=.09, 底=.08, 彩=1., 杂=.9, 不低于=.29)      # 近处的地：干裂的纹路收一半，颜色不动，暗处不到黑
石 = dict(合=10, 块=3, 拢=.75, 留=.40, 顶=.04, 底=.06, 彩=.90, 杂=.7, 不低于=.26, 往=(84, 48, 34), 掺=.12)      # 左边的石条、门板、罐
def 一屏():
    D = Path(tempfile.mkdtemp()); shutil.copytree(Z.OUTR, D, dirs_exist_ok=True); Z.OUTN = D; m0, n0 = Z.market, J.近; J.近 = 近; Z.far(); J.近 = n0
    # 地面：主块和东头接长是同一块地，拼成一张再压，不然中位数不一样会出接缝。只压地面线下 6～90 行，最上头照着太阳的不动
    m = np.array(Image.open(D / 'main.png').convert('RGBA')); e = np.array(Image.open(D / '东头_接长.png').convert('RGBA')); dy = 340 - Z.PY; W = np.zeros((max(m.shape[0], dy + e.shape[0]), m.shape[1] + e.shape[1], 4), np.uint8); W[:m.shape[0], :m.shape[1]] = m; W[dy:dy + e.shape[0], m.shape[1]:] = e
    g = Z.G_(np.arange(W.shape[1]) + Z.PX + .5) - Z.PY; g[m.shape[1]:] = g[m.shape[1] - 1]; d = np.mgrid[0:W.shape[0], 0:W.shape[1]][0] - g[None]; xx = np.mgrid[0:W.shape[0], 0:W.shape[1]][1]; L = np.where(W[..., 3] > 0, Y.lab(W[..., :3])[..., 0], 1); sx = xx + Z.PX - CX; 堆 = (Y.糊(L, W[..., 3] > 0, 3) < .50) & (L < .44) & (sx > 60) & (sx < 220) & (d > 6) & (d < 60)      # 糊开以后还是一大块暗的，就是那堆土
    print('土堆像素', int(堆.sum())); W0 = Y.压(W, **地, 只=(d >= 6) & (d < 90) & (xx > 500) & ~堆); W = np.where(堆[..., None], Y.压(W, **土堆, 只=堆), W0)
    Image.fromarray(W[:m.shape[0], :m.shape[1]]).save(D / 'main.png'); Image.fromarray(W[dy:dy + e.shape[0], m.shape[1]:]).save(D / '东头_接长.png')
    Image.fromarray(Y.压(np.array(Image.open(D / 'lower.png').convert('RGBA')), **石)).save(D / 'lower.png')
    for p in (D / 'props').glob('*.png'): Image.fromarray(Y.压(np.array(Image.open(p).convert('RGBA')), **石)).save(p)
    a, h = Z.screen(CX, FT, D); im = Image.fromarray(a).convert('RGBA'); im.alpha_composite(Z.big(Image.fromarray(旗()), U + J.U0, V + J.V0)); shutil.rmtree(D); return im.convert('RGB'), h
if __name__ == '__main__': im, h = 一屏(); print('全黑像素', h); im.save(ARG[0] if ARG else OUT / '集市.png')
