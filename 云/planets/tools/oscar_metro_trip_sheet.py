"""「越开越快」的对照图：python -B tools/oscar_metro_trip_sheet.py 速度 | 放大 | 对位 | 冲站
速度：左列是这趟车真的开到这个速度的那一刻；右列是同一个地方只改速度，看得出每一样东西怎么一点点糊开。
对位：每一站从两边来、往两边走，停稳那一屏互相比整屏，再和站台开场比车顶以上（y < 85）。直接读现在的图，站台图换了重跑一遍就行。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import oscar_metro_preview as mp, oscar_metro_fast as F
OUT = Path(__file__).resolve().parents[2] / "docs/奥斯卡地铁/越开越快"; WANT = (0, .10, .25, .40, .60, .80, 1.0, .25)


def view(a, b, t, hurry=1.0): return np.clip(F.window(mp.D, a, b, t, 0, hurry, words=mp.words(1))[0], 0, 255).astype(np.uint8)[50:170]


def moments(a, b):
    r = mp.route(a, b); T = np.arange(0, r["total"], 1 / 60); V = np.array([F.at(r["curve"], t)[1] for t in T]) / r["top"]; k = int(V.argmax()); out = []
    for i, w in enumerate(WANT): out.append(T[k] if w == 1 else T[k + int(np.argmax(V[k:] <= w))] if i == 7 else T[int(np.argmax(V[:k] >= w))])
    return out, r["top"]


def speeds():
    a, b = "central", "law"; T, top = moments(a, b); rows = []
    for i, (t, w) in enumerate(zip(T, WANT)):
        tt = 5.2; v0 = F.at(mp.route(a, b)["curve"], tt)[1]; left = view(a, b, t); right = view(a, b, tt, max(w, 1e-6) * top / v0); bar = Image.new("RGB", (968, 18), (18, 18, 20)); d = ImageDraw.Draw(bar); d.fontmode = "1"
        d.text((4, 1), f"{'又慢到 ' if i == 7 else ''}{round(w * 100)}%  第 {t:.1f} 秒", font=mp.FONT, fill=(230, 220, 200)); d.text((492, 1), "同一个地方，只改速度", font=mp.FONT, fill=(150, 146, 138)); rows += [np.asarray(bar), np.concatenate([left, np.full((120, 8, 3), 18, np.uint8), right], 1)]
    im = Image.fromarray(np.concatenate(rows)); im.resize((im.width * 2, im.height * 2), 0).save(OUT / "窗外_按速度排_8格.png")


def big():
    from oscar_metro_trip import frame
    q = []
    for a, b, t, x, y in (("central", "law", 15.5, 130, 56), ("central", "law", 18.0, 130, 56), ("law", "visit", 18.45, 200, 56), ("visit", "law", 30.4, 130, 56)): q.append(np.asarray(frame(a, b, t)[0].convert("RGB"))[y:y + 112, x:x + 240])
    im = Image.fromarray(np.concatenate([np.concatenate(q[:2], 1), np.concatenate(q[2:], 1)])); im.resize((im.width * 4, im.height * 4), 0).save(OUT / "最快时_放大4倍.png")


def dock():
    import oscar_station_preview as pv
    F.rain = lambda *_: None                                                      # 雨点按时间落，比之前去掉
    row = mp.D["row"]; strips = []; S = 480
    still = pv.sweep_light; pv.sweep_light = lambda o, x, t: still(o, x, 2.0)     # 探照灯按时间扫，都停在同一刻
    pv.View.vig = lambda *_: None                                                 # 站台开场四周另压了一层暗，车窗外没有，比之前去掉
    for n in ("central", "visit", "law"):
        shots = [(f"从{mp.NAMES[m][1]}来", mp.outside(m, n, mp.route(m, n)["total"])[0]) for m in row if m != n] + [(f"往{mp.NAMES[m][1]}走", mp.outside(n, m, 0)[0]) for m in row if m != n]; base = np.floor(np.clip(shots[0][1], 0, 255))
        far = lambda q, y=270: int((np.abs(np.floor(np.clip(q, 0, 255)) - base)[:y].max(-1) > 1).sum()); note = [f"{k} {far(q)} 格" for k, q in shots[1:]]; pics = [(f"{mp.NAMES[n][1]}：{shots[0][0]}，停稳", base)]
        if n != "law":                                                            # 法务街的站台就是主街，没有同一屏可比
            v = pv.central(280) if n == "central" else pv.visit(0, sweep=2.0); st = np.asarray(v.a if hasattr(v, "a") else v).astype(float)[..., :3]; pics.append(("站台开场，车顶以上比：%d 格不同" % far(st, 85), np.clip(st, 0, 255)))
        else: pics.append(("法务街的站台是主街，没有同一屏", np.full((270, S, 3), 18.)))
        bar = Image.new("RGB", (S * 2 + 8, 36), (18, 18, 20)); d = ImageDraw.Draw(bar); d.fontmode = "1"; [d.text((4 + i * (S + 8), 1), k, font=mp.FONT, fill=(230, 220, 200)) for i, (k, _) in enumerate(pics)]; d.text((4, 18), "和第一张整屏比，不同的格子：" + "，".join(note), font=mp.FONT, fill=(150, 146, 138)); print(n, pics[1][0], note)
        strips += [np.asarray(bar), np.concatenate([pics[0][1], np.full((270, 8, 3), 18.), pics[1][1][:270]], 1).astype(np.uint8)]
    Image.fromarray(np.concatenate(strips)).save(OUT / "进站停稳_对位.png")


def rush():
    """法务街到探监区冲过金融街，18.2 到 19.2 秒，一秒三十张一张不少。车窗那一条，镜头在右门口（看得见金楼那扇大窗），放大 4 倍"""
    from oscar_metro_trip import frame
    tiles = []
    for i in range(31):
        t = 18.2 + i / 30; q = frame("law", "visit", t, 240)[0].convert("RGB").crop((0, 50, 480, 170)).resize((1920, 480), 0); bar = Image.new("RGB", (640, 18), (18, 18, 20)); d = ImageDraw.Draw(bar); d.fontmode = "1"; d.text((4, 1), f"第 {t:.2f} 秒", font=mp.FONT, fill=(230, 220, 200)); bar = bar.resize((1920, 54), 0); tiles.append(np.concatenate([np.asarray(bar), np.asarray(q)]))
    tiles.append(np.full_like(tiles[0], 18)); Image.fromarray(np.concatenate([np.concatenate(tiles[i:i + 2], 1) for i in range(0, 32, 2)])).save(OUT / "冲过金融街_逐帧_4倍.png")


if __name__ == "__main__": {"速度": speeds, "放大": big, "对位": dock, "冲站": rush}[sys.argv[1]]()
