"""身子擦过去会动的第六批（sand-touch，12-25，轻重第 2 轮反查「站着不动、什么都不动」的屏）：吊床台板底下垂的藤、姐妹家梯子边崖上垂的藤
  python3 -B 出六.py       出 云/art/sand_town/擦过去六/
  python3 -B 出六.py 装    再拷进游戏。排在 出五.py 装 后头；area.gd 的 _build_hang 那一行要加上「擦过去六」
怎么抠、怎么收都在 出.py、出二.py。"""
import math, sys; sys.dont_write_bytecode = True
from pathlib import Path
_六 = Path(__file__).resolve().parent; exec(compile((_六 / '出二.py').read_text().split('# ---- 沟底：')[0].replace("__file__", "str(_六 / '出二.py')"), str(_六 / '出二.py'), 'exec'))
O = C / '云/art/sand_town/擦过去六'
yao = ('sand_lg_yao', 'main')
def 揭(b, l, 框, 要, 补):
    """框（镇坐标）里 要(颜色, 行, 列) 的抠出来，露出来的地方交给 补(新, 原, 全, y, x) 想办法"""
    新, 原, (ax, ay) = 图(b, l); x0, y0, x1, y1 = 框; s = 原[y0 - ay:y1 - ay, x0 - ax:x1 - ax]; Y, X = np.mgrid[y0:y1, x0:x1]; m = 要(s.astype(int), Y, X) & (s[..., 3] > 0); 全 = np.zeros(原.shape[:2], bool); 全[y0 - ay:y1 - ay, x0 - ax:x1 - ax] = m
    for y, x in zip(*np.nonzero(全)): 新[y, x] = 补(原, 全, y, x)
    return np.where(m[..., None], s, 0).astype(np.uint8)
def 撑木(原, 全, y, x):
    """藤后头是空的，或者是斜撑木：沿着撑木的斜度往右下抄（每 3 格 x 走 2 格 y），抄到空的就是空的"""
    for k in range(3, 9):
        if not 全[y + 2 * k, x + 3 * k]: return 原[y + 2 * k, x + 3 * k] if y - (-1829 - 图们[yao][2][1]) >= -1 else np.zeros(4, np.uint8)
    return np.zeros(4, np.uint8)
def 墙(原, 全, y, x, 左=7940 - 图(*yao)[2][0], 右=7963 - 图(*yao)[2][0]):
    """两块布后头是崖面：从两块布外头的墙翻过来抄（中间那条缝太窄，抄它会抄到隔壁的布），左半边抄左边、右半边抄右边，纹路接得上"""
    return 原[y, 左 - (x - 左 - 1)] if x - 左 <= 5 + 2.5 * math.sin(y * .9) else 原[y, 右 + (右 - 1 - x)]
绿 = lambda s: s[..., 1] > s[..., 0] + 6
梗 = lambda s: (s[..., 0] < 0x22) & (s[..., 1] < 0x22)
# ---- 吊床台板底下垂的四缕藤：上头那一大团不动，只有垂下来的晃
缕 = [((7631, -1860, 7642, -1843), lambda s, Y, X: 绿(s) | 梗(s) & (Y < -1851), 1.2, 3., 1.6, 0.),
      ((7650, -1861, 7672, -1824), lambda s, Y, X: (绿(s) | 梗(s) & (Y < -1828) & (X >= 7656) & (X < 7660) | 梗(s) & (X > 7663) | 梗(s) & (Y < -1836) & (X > 7656)) & ((X < 7669) | (Y > -1845)), 1.9, 4., 1.9, .15),
      ((7675, -1853, 7686, -1832), lambda s, Y, X: (绿(s) | 梗(s)) & ~((X >= 7684) & (Y < -1848)), 1.35, 3., 1.6, .3),
      ((7684, -1860, 7691, -1838), lambda s, Y, X: (绿(s) | 梗(s)) & ((X >= 7686) | (Y < -1848)), 1.3, 3., 1.5, .4)]
加('dangle', '吊床台底下的藤', 'main', 'main', 'sand_lg_yao', [挂('布', 揭(*yao, q, 要, 撑木), q[0], q[1], q[1], 秒, 多, 风, 晚) for q, 要, 秒, 多, 风, 晚 in 缕])
# ---- 姐妹家梯子边，崖上小窗底下晾着的两块布，杆子不动
布们 = [((7941, -2314, 7950, -2300), .95, 2.5, 2., 0.), ((7953, -2314, 7962, -2302), .75, 2.5, 2., .12)]
是布 = lambda s, Y, X: s[..., 1] > s[..., 0] * .62      # 墙发红，布发黄
加('dangle', '崖上小窗晾的布', 'main', 'main', 'sand_lg_yao', [挂('布', 揭(*yao, q, 是布, 墙), q[0], q[1], q[1], 秒, 多, 风, 晚) for q, 秒, 多, 风, 晚 in 布们])
if __name__ == '__main__': 收('擦过去六')
