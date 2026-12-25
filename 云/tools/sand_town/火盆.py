"""飞船边的火盆（sand-things，12-25）：盆、五档火、四扇舷窗、白汽、火光 → art/sand_town/火盆/。
盆是飞船掉下来的零件拼的：半片翻过来的船壳（带着那道紫红条）当盆，前头一扇旧圆窗，一条腿是弯管子，当中垫着喷口，右边撑着一块尾翼。
火亮心黄、外圈深橘红：后头的天早晚都是亮的，外圈不压深就看不见。交法 → docs/砂岩星球/火盆_图怎么交.md
跑：python3 -B tools/sand_town/火盆.py"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
OUT = Path(__file__).resolve().parents[2] / "art/sand_town/火盆"

POT = """
...........................h..
..........................hr..
.....hhhhhhhhhhhhhhh....hhrb..
...hhrrrrrrrrrrrrrrrhhhhrrab..
..hrkkkkkkkkkkkkkkkkkkkkkrbb..
.hrkkkeekeeEekeeEekeekkkkkrb..
.rrkkeeEeeEEeeEEeeEeeekkkrrb..
..arrhrrrrrrhrrrrrrrrhrrrrbc..
..aabsbbbdbbrrrrbbdbbbsbbbcc..
..ammmbbbdbrggGGrbdbbbbbbbcc..
...mmmmmmdrggggGgrdbbbbbbcc...
...abnmmmdrgggdggrdmmbbbbcc...
....abbnndrdgddggcdmmmmmcc....
.....abbbdbcggggcbdnnmmcc.....
......pcccccccccccccccccaa....
.....pq..cabbbbdc.....abbc....
....pq..cabbbbbbdc....abbbc...
...pqq..cddddddddc....cccccc..
""".split()
DAY = dict(h="f2cfa0", r="8f6c50", a="65503d", b="4b3a2c", c="382a20", d="261911", m="70303a", n="502029", k="2b0d08", e="a83216", E="f58a2e", g="26302a", G="93a08a", p="9a7355", q="573c2c", s="b48f6c")
EVE = dict(h="ffbd7c", r="8c573a", a="60402d", b="482c20", c="371f18", d="25120d", m="6e2430", n="4d1822", k="2b0b07", e="b2340f", E="ff962f", g="2b2a20", G="b08458", p="985a3b", q="552e20", s="b87a4e")
FIRE = [(166, 38, 20), (226, 88, 26), (252, 158, 48), (255, 226, 132)]      # 从外到里


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def pot(pal):
    a = np.zeros((20, 30, 4), np.uint8); a[18, 2:26] = (58, 18, 22, 150); a[19, 0:21] = (58, 18, 22, 95)      # 脚下的影子：太阳在右后头，往左前方拖
    for y, row in enumerate(POT):
        assert len(row) == 30, (y, len(row))
        for x, c in enumerate(row):
            if c != ".": a[y, x] = (*rgb(pal[c]), 255)
    return a


# ---------------------------------------------------------------- 火
HIGH = [6, 12, 18, 24, 30]
W, H, N = 24, 44, 8
# 一档几条火舌：(根在哪, 半宽, 多高（占这一档几成）, 晚几拍)
TONGUE = [[(0, 2.7, 1, 0), (-3.4, 1.4, .5, 3)],
          [(0, 3.6, 1, 0), (-4.4, 2, .55, 3), (4.4, 2, .68, 6)],
          [(-.6, 4.4, 1, 0), (-5.6, 2.4, .52, 3), (5, 2.7, .7, 6)],
          [(.4, 5, 1, 0), (-6, 2.9, .68, 3), (6, 2.7, .46, 6)],
          [(-.2, 5.6, 1, 0), (-6.6, 3, .52, 3), (6.2, 3.3, .74, 6)]]


def flame(tier, f):
    """每一条舌头：根收着、肚子鼓、往上收尖，身子从下往上一拐一拐；尖上那截到时候断开，自己飘上去。颜色照离边多远一层包一层"""
    from scipy.ndimage import distance_transform_edt, label
    out = np.zeros((H, W, 4), np.uint8); on = np.zeros((H, W), bool); big = HIGH[tier]
    for i, (bx, half, part, lag) in enumerate(TONGUE[tier]):
        ph = (f - lag) / N; tall = min(big * part * (1 + (.09 if big > 6 else .16) * math.sin(math.tau * ph)), big + 1); sway = .5 + big * .085; gap = .6 + (ph % 1) * .8
        for y in range(H):
            v = H - 1 - y; t = (v + .5) / tall
            if t >= 1: continue
            w = half * (.62 + .38 * math.sin(min(t / .26, 1) * math.pi / 2) if t < .26 else (1 - ((t - .26) / .74) ** 1.25) ** .95); w *= 1 + .1 * math.sin(math.tau * (ph * 1 - t * 1.6))
            if big >= 18 and i == 0 and t < gap < 1: w *= min(1, max(gap - t, 0) / .3 + .08) ** .7      # 断开以后，底下那截自己也收成尖
            if t > .5: w = max(w, .7)
            c = 11.5 + bx * (1 - .5 * t if t > .3 else .7 + .5 * t) + sway * t ** 1.3 * math.sin(math.tau * (ph - t * .75) + i * 1.7)
            for x in range(W):
                u = (x - c) / max(w, .6)
                if abs(u) > 1 or big >= 18 and i == 0 and abs(t - gap + .035 * u) < 1.1 / tall: continue
                on[y, x] = True
    lab, n = label(on, np.ones((3, 3)))
    for k in range(1, n + 1):
        if (lab == k).sum() < 3: on[lab == k] = False
    pad = np.pad(on, 1); pad[-1] = pad[-2]; far = distance_transform_edt(pad)[1:-1, 1:-1]; lev = np.full((H, W), -1)
    for y in range(H):
        v = H - 1 - y; t = v / big; low = np.array([1.05, 2.4, 4.3]) * (.62 + big / 75) * (.74 + .85 * t)
        for x in np.flatnonzero(on[y]): lev[y, x] = int((far[y, x] > low).sum())
    for y in range(H):
        for x in range(W):                                    # 落单的一格并掉
            if lev[y, x] >= 0:
                near = [lev[b, a] for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if 0 <= a < W and 0 <= b < H]
                if lev[y, x] > max(near): lev[y, x] = max(near)
    for k, c in enumerate(FIRE): out[lev == k] = (*c, 255)
    if tier == 0:                                             # 快灭了：一丝烟，拐着上去
        for v in range(9, 34):
            u = (v - 9) / 25
            if ((v - f * 25 / 8 * .64) % 8) > 5.2 - 2.6 * u: continue
            x = 12 + round(2.6 * u * math.sin(v / 4.2 - math.tau * f / N) + 2 * u); r = 1 if u < .45 else 2
            out[H - 1 - v, x:x + r] = (128, 88, 84, int(190 - 110 * u))
    return out


# ---------------------------------------------------------------- 白汽：一大口冲上来，散开
def steam(f):
    a = np.zeros((32, 24, 4), np.uint8); puff = [(0, 0, 5.4, 0), (-5, 1, 4.2, .3), (5, 2, 4.4, .5), (-1, 7, 5, .2), (4, 10, 4.2, .7), (-5, 9, 3.8, .9)]
    u = (f + 1) / 6; yy, xx = np.mgrid[:32, :24]
    for lay in (0, 1):
        for i, (px, py, r, lag) in enumerate(puff):
            g = min(max(u * 1.5 - lag * .35, 0), 1.25)
            if g <= .1: continue
            cx = 11.5 + px * (.5 + .75 * g) + .8 * math.sin(i * 2 + f); cy = 27 - py * g * 1.15 - 13 * g ** .8; rr = r * min(1, .45 + g) * (1 if u < .6 else 1 - (u - .6) * (1.3 + .5 * (i % 2)))
            if rr < .8: continue
            m = (xx - cx) ** 2 + (yy - cy) ** 2 <= rr * rr if lay == 0 else (xx - cx + .9) ** 2 + (yy - cy + 1.1) ** 2 <= (rr - 1.) ** 2
            a[m] = ((206, 164, 150) if lay == 0 else (255, 246, 230)) + (int(235 if u < .7 else 150 if u < .9 else 95),)
    return a


def light():
    """一圈一圈往外暗，边上不圆，别像盏灯"""
    n = 96; a = np.zeros((n, n, 4), np.uint8); a[..., 3] = 255; yy, xx = np.mgrid[:n, :n] - (n - 1) / 2; r = np.hypot(xx, yy) / (n / 2); th = np.arctan2(yy, xx)
    r = r * (1 + .05 * np.sin(th * 5 + 1) + .035 * np.sin(th * 9 + 2.2)); band = [(.96, (14, 5, 2)), (.8, (30, 11, 3)), (.64, (52, 20, 6)), (.48, (80, 32, 9)), (.33, (112, 47, 14)), (.19, (148, 66, 20)), (.09, (184, 90, 30))]
    for lim, c in band: a[r < lim] = (*c, 255)
    return a


# 6×6 的圆窗，外头再带一圈被照亮的窗框。o 框，1～4 从暗到亮，- 是屋里东西的影子
PANE = {1: ("..oooo..", ".o3444o.", "o334443o", "o344443o", "o333433o", "o233332o", ".o2222o.", "..oooo.."),
        2: ("..oooo..", ".o3443o.", "o33-443o", "o34-444o", "o33-433o", "o23-332o", ".o2222o.", "..oooo.."),
        3: ("..oooo..", ".o3444o.", "o344443o", "o344433o", "o333332o", "o2--332o", ".o--22o.", "..oooo.."),
        4: ("..oooo..", ".o2222o.", "o222222o", "o344443o", "o334443o", "o233332o", ".o2222o.", "..oooo..")}
GLOW = {"o": "7c4424", "1": "b0561e", "2": "e08a34", "3": "ffbe5c", "4": "ffe8a4", "-": "8a3f1c"}
AT = {1: (354, 380), 2: (341, 380), 3: (313, 380), 4: (299, 380)}


def main():
    OUT.mkdir(exist_ok=True); save = lambda a, n: Image.fromarray(a).save(OUT / f"{n}.png")
    save(pot(DAY), "盆"); save(pot(EVE), "盆_晚"); save(np.vstack([np.hstack([flame(t, f) for f in range(N)]) for t in range(5)]), "火苗"); save(np.hstack([steam(f) for f in range(6)]), "白汽"); save(light(), "火光")
    kit = {"盆": {"图": "盆", "脚": [15, 18], "口": [13, 5]}, "盆_晚": {"图": "盆_晚"}, "火苗": {"图": "火苗", "大小": [W, H], "格": N, "脚": [12, 43], "高": HIGH, "中": [[40, 42], [34, 40], [31, 38], [27, 36], [23, 35]]}, "白汽": {"图": "白汽", "大小": [24, 32], "格": 6, "脚": [12, 31]}, "火光": {"图": "火光"}}
    for k, rows in PANE.items():
        a = np.zeros((8, 8, 4), np.uint8)
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != ".": a[y, x] = (*rgb(GLOW[c]), 255)
        save(a, f"窗{k}"); kit[f"窗{k}"] = {"图": f"窗{k}", "在": [AT[k][0] - 1, AT[k][1] - 1]}
    (OUT / "件.json").write_text("{\n" + ",\n".join(f' "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in kit.items()) + "\n}\n")


if __name__ == "__main__": main()
