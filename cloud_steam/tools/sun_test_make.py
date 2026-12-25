#!/usr/bin/env python3
"""太阳光测试地图的底图：python3 tools/sun_test_make.py [西 真 屋 物]，出到 art/sun_test/。
背景、地面、房子都是真的位置、真的图。坐标是「槐树下」那套（左上角 = 0, 0）。
直接调 ../云/tools/sand_town/ 里别人的画法，不改它们；他们重画了，重跑这个就跟上。"""
import json, sys
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parents[1]; OUT = R / "art/sun_test"; T = R.parent / "云/tools/sand_town"; A = R.parent / "云/art/sand_town"
save = lambda n, a: Image.fromarray(np.asarray(a, np.uint8)).save(OUT / f"{n}.png")
def mask(m): a = np.zeros((*m.shape, 4), np.uint8); a[m] = 255; return a
def west():
    """镇西开阔地：只要背景那几层。"""
    info = json.loads((A / "背景/逆光/层.json").read_text())["层"]; L = []
    for q in info:
        im = np.array(Image.open(A / f"背景/逆光/{q['名']}.png").convert("RGBA")); v = q["速"][0]; x0, w = 0, im.shape[1]
        save("西_" + q["名"], im[:, x0:x0 + w]); L.append(dict(q, x=q["x"] + x0, 图="西_" + q["名"]))
    for q in json.loads((A / "逆光/陶瓦镇/sand_ganji/背景/层.json").read_text())["层"]:      # 赶集路往东接的几张
        im = np.array(Image.open(A / f"逆光/陶瓦镇/sand_ganji/背景/{q['名']}.png").convert("RGBA")); save("西_" + q["名"], im); i = next(i for i, p in enumerate(L) if p["名"] == q["接在"]); L.insert(i + 1, dict(q, 名=q["名"].replace("_东", ""), 图="西_" + q["名"]))
    next(q for q in L if q["图"] == "西_沙尘")["淡"] = [4424, 4450]; return dict(层=L)
def land():
    """整个陶瓦镇的真地面：sand-land 交的逆光图原样拷，照真位置摆。地面、洞地的折线也从它的脚本里拿。"""
    sys.path.insert(0, str(T / "land")); import 镇 as Z
    N = dict(sand_huaishu=("槐树下", (0, 0))); N |= {k: ("陶瓦镇/" + k, tuple(v[:2])) for k, v in Z.RECT.items() if k not in ("sand_huaishu", "sand_lan_dong")} | dict(sand_ganji=("陶瓦镇/sand_ganji", (4040, 40))); L = []
    for i in range(4):                                   # 暗渠下层
        d = A / f"逆光/暗渠/sand_qu_x{i + 1}"; at = json.loads((d / "位置.json").read_text())["动画"]
        for lay in ("cliff", "lower", "main", "影", "灯火_0", "水_0", "近岸", "波光_0"):
            if not (d / f"{lay}.png").exists(): continue
            q = at.get(lay.split("_")[0], dict(x=0, y=0)); save(f"真_qu_x{i + 1}_{lay}", np.array(Image.open(d / f"{lay}.png").convert("RGBA"))); L.append(dict(图=f"真_qu_x{i + 1}_{lay}", 在=[640 + 1200 * i + q["x"], -1400 + q["y"]], 块=f"sand_qu_x{i + 1}", 层=lay.split("_")[0], 叠亮=lay == "波光_0"))
        d = A / f"逆光/暗渠/sand_qu_s{i + 1}"
        for lay in ("cliff", "lower", "main", "影"):
            if (d / f"{lay}.png").exists(): save(f"真_qu_s{i + 1}_{lay}", np.array(Image.open(d / f"{lay}.png").convert("RGBA"))); L.append(dict(图=f"真_qu_s{i + 1}_{lay}", 在=[640 + 1200 * i, -1960], 块=f"sand_qu_s{i + 1}", 层=lay))
    UP = [(24, 432), (326, 436), (394, 411), (470, 411), (554, 438), (700, 440), (796, 437), (864, 401), (940, 401), (1024, 431), (1086, 430), (1154, 405), (1230, 405), (1314, 424), (1706, 424), (1774, 389), (1850, 389), (1934, 413), (2050, 408), (2196, 414), (2264, 384), (2340, 384), (2424, 424), (2560, 424), (2696, 421), (2764, 391), (2840, 391), (2924, 416), (3286, 416), (3354, 394), (3430, 394), (3514, 421), (3700, 424), (4100, 424), (4450, 408), (4524, 385), (4600, 385), (4684, 423), (4776, 428)]
    QU = [(24, 842), (560, 838), (900, 834), (1200, 831), (1360, 830), (1960, 820), (2300, 820), (2560, 818), (2620, 796), (2800, 794), (3100, 788), (3300, 786), (3600, 780), (4000, 772), (4330, 764), (4500, 760), (4776, 752)]; OLD = [(1560, 664), (1760, 652), (1990, 640), (2300, 640), (2400, 634), (2520, 628), (2800, 632)]; mv = lambda a: [[x + 640., y - 1960.] for x, y in a]
    W = json.loads((R / "art/areas/sand_ganji/walk.json").read_text()); road = [(x + 4040, y + 40) for p in W["paths"] if p["kind"] == "walk" for x, y in p["points"]]; surf = [q for q in Z.SURF if q[0] < 4036]
    for lay in ("cliff", "lower", "main", "影"):
        for k, (d, at) in N.items():
            f = A / "逆光" / d / f"{lay}.png"
            if f.exists(): save(f"真_{k}_{lay}", np.array(Image.open(f).convert("RGBA"))); L.append(dict(图=f"真_{k}_{lay}", 在=at, 块=k, 层=lay))
    return dict(层=L, 地=[[float(a), float(b)] for a, b in surf + road], 板=[[float(a), float(b)] for a, b in surf + [q for q in road if not 4520 < q[0] < 4840]], 渠=mv(QU), 渠上=mv(UP), 旧渠=mv(OLD), 洞=[[float(a), float(b)] for a, b in Z.CAVE_ALL])
def house():
    """旧面铺，拿提交过的 逆光.py 临时换一遍光，只为了试窗和屋里的灯。新房子来了就不用它了。"""
    import subprocess, types; D = T / "标杆_镇里"; sys.path.insert(0, str(D)); src = subprocess.run(["git", "show", "71cecdd:./逆光.py"], cwd=D, capture_output=True, text=True, check=True).stdout; P = types.ModuleType("逆光"); P.__file__ = str(D / "逆光.py"); exec(compile(src, P.__file__, "exec"), P.__dict__); (OUT / "屋_mian").mkdir(exist_ok=True)
    for k in ("屋身", "室内", "前墙"): save(f"屋_mian/{k}", P.house("mian", k, np.array(Image.open(R / f"art/areas/sand_huaishu/houses/mian/{k}.png").convert("RGBA")), 214, 238))
    return dict(mian=[214, 238])
def things():
    """能推的小东西，逆光那套里挑三样。"""
    for a, b in (("小物件/大水缸", "缸"), ("小物件/坑底的土筐", "筐"), ("小东西/推到半坡的柴车", "车")): save("物_" + b, np.array(Image.open(A / f"逆光/{a}.png").convert("RGBA")))
    return {}
JOBS = dict(物=things, 西=west, 真=land, 屋=house)
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); f = OUT / "底图.json"; j = json.loads(f.read_text()) if f.exists() else {}
    with get_context("spawn").Pool(4) as p: r = {k: p.apply_async(JOBS[k]) for k in sys.argv[1:] or JOBS}; j.update({k: v.get() for k, v in r.items()})
    f.write_text(json.dumps(j, ensure_ascii=False)); print({k: str(v)[:200] for k, v in j.items()})
