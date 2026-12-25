"""看包，从头到尾一段：按 B 拉开，左右键挑，旁边一行小字，E 放在脚边，合上，再捡回来。python3 -B 看包.py 出图的文件夹"""
from 看包_画 import *
from PIL import ImageDraw, ImageFont
字体 = ImageFont.truetype(str(游 / "fonts/PixelFont_ui.ttf"), 12); 块 = {x["id"]: x["at"] for x in J(游 / "data/maps/sand.json")["blocks"]}
def 景(area, at, y, part="noon"):
    CP.INSIDE = False; T.WHERE = area; ax, ay = 块[area]; cam = [ax + at - 240, ay + y - 185]; P.CAM[:] = cam; return shot(cam, part, crowd_new, {}, None)[1].copy(), 240, 185
def 写(A, x, y, s, a=1., 右对齐=False):
    """一行小字，没有框：深色描一圈，压在哪儿都看得清"""
    w = int(字体.getlength(s)); im = I.new("L", (w + 4, 20)); d = ImageDraw.Draw(im); d.text((2, 1), s, 255, font=字体); m = np.array(im) / 255.
    边 = m.copy()                                                                             # 12 号，跟游戏里别处一样
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): 边 = np.maximum(边, np.roll(m, (dy, dx), (0, 1)))
    x = x - w - 2 if 右对齐 else x; x = max(2, min(A.shape[1] - w - 6, x)); z = A[y:y + 20, x:x + w + 4].astype(float)
    for k, c in ((边, (30, 16, 22)), (m, (246, 227, 199))): z = z * (1 - a * k[..., None]) + np.array(c) * a * k[..., None]
    A[y:y + 20, x:x + w + 4] = z
def 顺序(位, 包):
    """左右键照眼睛看的走：先左片后右片，一排一排，从左到右"""
    return sorted(range(len(包)), key=lambda k: (位[k][0], round((位[k][2] + 图标(包[k]).shape[0] / 2) / 9), 位[k][1]))
class 看:
    开秒, 合秒, 落 = .25, .18, .42
    def __init__(s, 包): s.包 = list(包); s.开 = 0.; s.要 = False; s.t = 0.; s.选 = 0; s.选了 = 9.; s.飞 = None; s.地 = []; s.摆 = 0.; s.速 = 0.; s.重挂()
    def 重挂(s): s.位 = 摆格(s.包) or 挂(s.包); s.序 = 顺序(s.位, s.包)
    def 按(s, k):
        if k == "B": s.要 = not s.要; s.选了 = 0.; s.速 += 26 if s.要 else 0; s.重挂() if s.要 else None
        elif k in "←→" and s.要 and s.序: s.选 = (s.选 + (1 if k == "→" else -1)) % len(s.序); s.选了 = 0.
        elif k == "E" and s.要 and s.序: j = s.序.pop(s.选); s.飞 = [s.包[j], s.位[j], 0., "放"]; s.包[j] = None; s.选 = min(s.选, max(0, len(s.序) - 1)); s.选了 = 0.
        elif k == "E" and s.地: s.飞 = [s.地.pop(), None, 0., "捡"]
    def step(s, dt=1 / 60):
        s.t += dt; s.选了 += dt; s.开 = min(1, s.开 + dt / s.开秒) if s.要 else max(0, s.开 - dt / s.合秒); s.速 += (-170 * s.摆 - 7 * s.速) * dt; s.摆 += s.速 * dt
        if s.飞:
            s.飞[2] += dt / s.落
            if s.飞[2] >= 1:
                if s.飞[3] == "放": s.地.append(s.飞[0])
                else: s.包 = [i for i in s.包 if i] + [s.飞[0]]
                s.飞 = None
    def paint(s, A, x, y, 看一眼=None):
       
        for n, i in enumerate(s.地): q = 图标(i); h, w = q.shape[:2]; s.放图(A, q, x + 35 - w // 2 + n * 11, y - h); A[y, x + 34 - w // 2 + n * 11:x + 36 + w - w // 2 + n * 11] = A[y, x + 34 - w // 2 + n * 11:x + 36 + w - w // 2 + n * 11] * .6
        挑 = s.序[s.选] if s.序 else -1; 挑 = -1 if 看一眼 is not None else 挑; 她站着(A, x, y, s.开, s.t, 看一眼 if 看一眼 is not None else s.位[挑][0] if 挑 >= 0 and s.开 >= 1 else 0)
        for k, i in sorted(enumerate(s.包), key=lambda q: (q[0] == 挑, -图标(q[1]).size if q[1] else 0)):                                       # 大的先画，小的压在上头；挑到的最后画
            if not i or s.开 < .34: continue
            晃 = s.摆 * (1 + .3 * math.sin(k * 2.1)); 是 = k == 挑 and s.开 >= 1
            if 是: 晃 += 2.6 * math.exp(-s.选了 * 3.2) * math.sin(s.选了 * 15) + .7 * math.sin(s.t * 3.4)
            画件(A, x, y, i, 在哪(s.位[k], s.开), 晃, 是, s.开 >= 1 and not 是 and 看一眼 is None)
        if s.飞:
            i, 位, u, 做 = s.飞; q = 图标(i); h, w = q.shape[:2]; a = np.array(在哪(位) if 位 else (4, -30)); b = np.array((35 - w // 2, -h)); u = u if 做 == "放" else 1 - u
            p = a + (b - a) * (u if 做 == "放" else u); p[1] = a[1] + (b[1] - a[1]) * u * u - (10 * u * (1 - u)); 
            if 做 == "放" or u > .12: s.放图(A, q, x + int(p[0]), y + int(p[1]))
        if s.开 >= 1 and 挑 >= 0:
            px, py = 在哪(s.位[挑]); 话 = 件[s.包[挑]]["desc"]["zh"]; 左 = px < 0; 宽 = 28; 量 = lambda q: int(字体.getlength(q)) + 6; 空 = lambda l: x - 宽 - 13 if l else A.shape[1] - x - 宽 - 18; 行 = [话]
            if 量(话) > 空(左):                                                                             # 写不下：在标点后头折成两行；还不行就写到另一边去
                点 = [k + 1 for k, c in enumerate(话[:-1]) if c in "，、。"]
                if 点: k = min(点, key=lambda k: abs(k - len(话) / 2)); 行 = [话[:k], 话[k:]]
                if max(map(量, 行)) > 空(左) and 空(not 左) > 空(左): 左 = not 左; 行 = [话] if 量(话) <= 空(左) else 行
            for n, q in enumerate(行): 写(A, x - 宽 - 11 if 左 else x + 宽 + 16, y + py - 4 + n * 14, q, min(1, s.选了 / .12), 左)
    def 放图(s, A, q, x, y): h, w = q.shape[:2]; z = A[y:y + h, x:x + w]; m = q[..., 3] > 127; z[m] = q[m][:, :3]
包十 = ["jar", "candy", "salt", "clay_bowl", "shard", "odd_sock", "copper_bell", "pickle", "melon_strip", "button"]
if __name__ == "__main__":
    底图, x, y = 景("sand_ji_s2", 350, 606); 按 = [(.7, "B")] + [(1.9 + k * 1.0, "→") for k in range(6)] + [(8.9, "E"), (10.4, "B"), (11.6, "E")]; s = 看(包十); F = []; 刻 = []
    字 = {.95: "拉开", 2.05: "挑到的晃一下，旁边一行字", 7.6: "换到右边那片", 9.1: "放下", 9.9: "在脚边", 11.0: "合上，世界一直没停"}
    for n in range(int(12.8 * 60)):
        t = n / 60
        for q, k in 按:
            if n == round(q * 60): s.按(k)
        s.step()
        if n % 3 == 0 or any(n == round(q * 60) for q in 字):
            A = 底图.copy(); s.paint(A, x, y); im = I.fromarray(A).crop((40, 95, 440, 215))
            if n % 3 == 0: F.append(im)
            for q in 字:
                if n == round(q * 60): 刻.append((字[q], im))
    board(刻, OUT / "看包六刻.png", cols=2, sc=3); 存(F, "看包.gif", 1200, 360)
    满包 = ["jar", "candy", "salt", "clay_bowl", "shard", "odd_sock", "copper_bell", "pickle", "melon_strip", "button", "tap_handle", "greens", "stamp", "dried_fish", "cloth", "copper_bead"]; l = []
    for 字, 包, 选, (底, x, y), 框 in (("十六件，满了", 满包, 11, (底图, x, y), (120, 95, 440, 215)), ("什么都没有", [], 0, (底图, x, y), (120, 95, 440, 215)), ("满的，挑到最左边", 满包, 0, (底图, x, y), (0, 95, 320, 215))):
        s = 看(包); s.按("B"); [s.step() for _ in range(120)]; [s.按("→") for _ in range(选)]; [s.step() for _ in range(40)]; A = 底.copy(); s.paint(A, x, y); l.append((字, I.fromarray(A).crop(框)))
    A = 底图.copy(); s = 看(包十); s.按("B"); [s.step() for _ in range(120)]; s.paint(A, 92, 185); l.append(("贴着屏幕左边：字写到另一边去", I.fromarray(A).crop((0, 95, 320, 215)))); board(l, OUT / "看包_满的空的.png", cols=2, sc=4)
    s = 看(满包); s.按("B"); s.速 = 26; F = []                                                              # 装不下：拉开，看左看右，闭着眼摇头，合上
    for n in range(int(2.4 * 60)):
        t = n / 60 - .3; s.要 = 0 <= t < 1.5; s.step() if t >= 0 else None
        if n % 3 == 0: A = 底图.copy(); s.paint(A, x, y, 0 if t < .35 else -1 if t < .62 else 1 if t < .9 else 2); F.append(I.fromarray(A).crop((120, 95, 440, 215)))
    存(F, "看包_装不下.gif", 960, 360); board([("看左边", F[16]), ("看右边", F[21]), ("闭着眼摇头", F[27]), ("合上", F[-1])], OUT / "看包_装不下.png", cols=2, sc=3)
