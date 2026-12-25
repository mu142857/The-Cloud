"""第 7 处湿印子：闸板、水、水帘、湿印子拼成一张 wet_gate.png。闸板和水是 sand-key 画的，原样拿来；它改了图，重跑这个就行。
python3 -B 湿印子.py [--装]     不写 --装 只出到 art/sand_town/门/湿印子/"""
import sys, json
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; A = ROOT / "art/sand_town"; K = A / "暗渠整段/待审/闸板"; OUT = A / "门/湿印子"; OUT.mkdir(exist_ok=True)
P = json.loads((K / "位置.json").read_text()); 读 = lambda p: Image.open(p).convert("RGBA")
水 = [(20, 36, 32, 255), (34, 56, 48, 255), (62, 90, 78, 255), (150, 176, 156, 255)]; 泥 = [(40, 19, 17, 255), (66, 34, 27, 255), (92, 52, 40, 255), (118, 70, 50, 255)]


def 切(n):
    a = 读(K / f"{n}.png"); q = P[n]; w, h = q["大小"]
    return [a.crop((i * w, 0, i * w + w, h)) for i in range(q.get("格", 1))]


def 沟形(W=152, H=8):
    """路边那条小沟：上沿、下沿都有起伏，左头越来越浅，没了"""
    r = np.random.default_rng(12); x = np.arange(W); 上 = (r.random(W // 9 + 2) * 1.6).repeat(9)[:W].astype(int); 深 = 3 + (r.random(W // 13 + 2) * 2.4).repeat(13)[:W].astype(int)
    深 = np.minimum(深, 1 + x // 7); return 上, 上 + 深


def 沟():
    W, H = 152, 8; 上, 下 = 沟形(); r = np.random.default_rng(4); 干 = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        for y in range(上[x], 下[x]):
            d = y - 上[x]; 裂 = (x * 5 + d * 3 + x // 11 * 4) % 19 < 1
            干[y, x] = 泥[0] if 裂 or d == 0 else 泥[3] if y == 下[x] - 1 and (x // 5) % 3 else 泥[2] if d > 1 and r.random() < .3 else 泥[1]
    出 = []
    for k in range(6):                                                          # 水面往左走：亮的一截一截挪过去，六格接得上
        a = 干.copy()
        for x in range(W):
            for y in range(上[x], 下[x] - (下[x] - 上[x] > 3)):
                d = y - 上[x]; u = (x + k * 4 + y * 9) % 24; 段 = ((x + k * 4) // 24 * 7 + y * 5) % 11
                a[y, x] = 水[0] if d == 0 else 水[3] if d == 1 and u < 3 + 段 % 3 and 段 < 5 else 水[2] if u < 9 and 段 % 3 else 水[1]
        出.append(Image.fromarray(a))
    return Image.fromarray(干), 出


def 水帘():
    """土坑那头：洞让水盖住。形状照崖上那个黑洞描（3541～3580，534～560），一道一道往下淌，八格接得上；底下挂几滴"""
    崖 = np.array(读(next((A / "踩上去会动/陶瓦镇/抠好的").rglob("sand_tukeng/cliff.png")))); x0, y0, W, H = 3536, 530, 50, 44; 块 = 崖[y0 - 220:y0 - 220 + H, x0 - 3100:x0 - 3100 + W, :3].astype(int)
    黑 = (块.sum(2) < 118) & (np.arange(H)[:, None] < 31)
    洞 = np.zeros_like(黑); q = deque([(20, 25)]); 洞[20, 25] = 1
    while q:
        y, x = q.popleft()
        for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= a < H and 0 <= b < W and 黑[a, b] and not 洞[a, b]: 洞[a, b] = 1; q.append((a, b))
    洞[:, :3536 + 5 - x0] = 0
    # 一层水从洞顶滑下来：上头薄，看得见后面的黑；越往下越白，到台子上摊开，从台沿一绺一绺挂下去
    r = np.random.default_rng(6); 亮道 = np.convolve(r.random(W + 8), np.ones(3) / 3, "same")[4:4 + W]; 快 = r.integers(0, 40, W); 出 = []
    绺 = [(9, 11), (10, 7), (17, 5), (18, 9), (24, 14), (25, 12), (33, 6), (39, 10), (40, 8)]
    for k in range(8):
        a = np.zeros((H, W, 4), np.uint8); q = np.random.default_rng(100 + k); 沫 = np.round(np.convolve(q.random(W + 4), np.ones(3) / 3, "same")[2:2 + W] * 7 - 1.2).astype(int)      # 砸起来的水花，每格重新高低
        for i in range(W):
            列 = np.flatnonzero(洞[:, i])
            if not len(列): continue
            顶, 底 = 列[0], 列[-1]
            for y in range(顶, 底 + 1):
                v = (y - 顶) / 27; u = (y - k * 5 - 快[i // 2 * 2]) % 40; n = 亮道[i]
                c = 3 if u < 3 + v * 7 and n > .56 else 2 if u < 16 and n > .44 or n > .7 else 1 if n > .3 or v > .55 else 0
                if y - 顶 < 2: c = 0
                if 底 - y < 沫[i]: c = 3 if 底 - y == 沫[i] - 1 and i % 5 != k % 5 else 2
                if v < (.62 if 11 <= i <= 14 else .4 if 30 <= i <= 32 else 0) - .12 * (i % 2): continue                                             # 水薄的地方露出后头的黑
                a[y, i] = 水[c]
        台 = np.flatnonzero(洞.any(1)).max() + 1
        for i in range(6, W - 5):                                                                     # 台面上摊着的一层，两头参差
            if (i * 7 + k * 2) % 9 < 7: a[台, i] = 水[3 if (i + k * 3) % 8 < 2 else 2]
        for i, 长 in 绺:
            for d in range(长):
                y = 台 + 1 + d; u = (d - k * 2 + i * 3) % 16
                if y < H and (d < 长 * .6 or u < 5): a[y, i] = 水[3 if u < 2 else 2 if u < 9 else 1]
        出.append(Image.fromarray(a))
    return 出, (x0, y0)


def 湿印():
    """洞底往下淌开的一片深色，只压暗，不改墙的颜色。中间长两边短，边上参差，往下越来越淡"""
    x0, y0, W, H = 3524, 562, 76, 76; r = np.random.default_rng(21); a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[0:H, 0:W]
    粗 = np.interp(np.arange(W), np.arange(0, W + 6, 6), r.random(W // 6 + 2)); 细 = (r.random(W // 2 + 1)).repeat(2)[:W]
    长 = 74 * np.exp(-((np.arange(W) - 36) / 19.5) ** 2) * (.62 + .45 * 粗 + .22 * 细); 长[长 < 7] = 0; 歪 = np.round(1.6 * np.sin(Y * .12)).astype(int)
    L = 长[np.clip(X + 歪, 0, W - 1)]; 深 = np.clip((L - Y) / 26, 0, 1); m = np.where(Y < L, .45 + .55 * np.round(深 * 3) / 3, 0) * (1 - .25 * Y / H)
    a[..., :3] = (20, 15, 16); a[..., 3] = m * 150
    for _ in range(26):                                                            # 往下爬的水：一小段亮的，不是整齐的点
        i, y = int(36 + r.normal() * 11), int(r.random() * 62)
        if 0 <= i < W and m[y, i] > .4:
            n = int(r.integers(1, 5)); a[y:y + n, i] = (*水[2][:3], 190); a[min(H - 1, y + n), i] = (*水[3][:3], 190)
    return Image.fromarray(a), (x0, y0)


def 梯子():
    d = json.loads((A / "踩上去会动/陶瓦镇/件.json").read_text()); 图 = 读(A / "踩上去会动/陶瓦镇/图.png"); q = next(t for t in d["locked"] if t["name"] == "坑壁梯"); L = Image.new("RGBA", (30, 90)); o = (3545, 546)
    for c, at in [(q["side"], q["side_at"])] + [(z["cell"], z["at"]) for z in q["rungs"]]: L.alpha_composite(图.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])), (at[0] - o[0], at[1] - o[1]))
    return L, o


def 拼():
    干, 流 = 沟(); 帘, 帘在 = 水帘(); 印, 印在 = 湿印(); 梯, 梯在 = 梯子()
    格 = {"frame": 切("洞框"), "board": 切("闸板"), "seep": 切("渗水"), "surge": 切("涌水"), "dry": [干], "run": 流, "fall": 帘, "stain": [印], "ladder": [梯]}
    W = 1040; x = y = h = 0; 位 = {}; 放 = []
    for n, l in 格.items():
        位[n] = []
        for a in l:
            if x + a.width > W: x = 0; y += h + 1; h = 0
            位[n].append([x, y, a.width, a.height]); 放.append((a, x, y)); x += a.width + 1; h = max(h, a.height)
    T = Image.new("RGBA", (W, y + h)); [T.paste(a, (x, y)) for a, x, y in 放]
    return T, {"cells": 位, "at": {"frame": P["洞框"]["镇"], "board": P["闸板"]["镇"], "seep": P["渗水"]["镇"], "surge": P["涌水"]["镇"], "ditch": [3722, -1008], "fall": list(帘在), "stain": list(印在), "ladder": list(梯在)}, "up": P["涌水"]["板抬多高"]}


if __name__ == "__main__":
    T, J = 拼()
    for d in [OUT] + ([ROOT.parent / "cloud_steam/art/newlook"] if "--装" in sys.argv else []): T.save(d / "wet_gate.png"); (d / "wet_gate.json").write_text(json.dumps(J, ensure_ascii=False))
    print(T.size, {k: len(v) for k, v in J["cells"].items()}, J["up"])
