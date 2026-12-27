"""站得上去、踩了才动的六样：python3 -B tools/touch_tread.py，再 --import。先跑 ../tools/sand_town/踩得动/出.py（画格子）。
写 art/newlook/touch/踩/图.png、data/maps/touch_踩_<块>.json，登记进 sand_new.json 的 touch。动法 scripts/touch_tread.gd，手感 data/touch.json。
大车、破车架、草料包原来画死在 lower.png 里：装图.sh 里装完地面就由 出.py 抠掉，单独那张由 jing_make.py 收进 sand_jing.json 的 wide。"""
import json
from pathlib import Path
from PIL import Image
import fresh
R = Path(__file__).resolve().parent.parent; SRC = R.parent / "art/sand_town/踩得动"; AT = {b["id"]: b["at"] for b in fresh.blocks(True)}
SOIL = [[0, "#a97f66", "#8a5f49", "#6b4438"]]


def rest(block, im):
    """把抠出来的那几件贴回这一块的 lower 上：ground_make.py 要量她站在哪一行"""
    f = SRC / "大图.json"
    for q in json.loads(f.read_text()) if f.exists() else []:
        one = Image.open(SRC / q["pic"]).convert("RGBA"); x, y = q["at"][0] - AT[block][0], q["at"][1] - AT[block][1]
        if 0 <= x < im.width and 0 <= y < im.height: im.paste(one, (x, y), one)
    return im


def main():
    J = json.loads((SRC / "件.json").read_text()); out = R / "art/newlook/touch/踩"; out.mkdir(parents=True, exist_ok=True); (out / "图.png").write_bytes((SRC / "图.png").read_bytes()); B = {}
    def add(b, kind, name, pic, x, y, w, **d):
        q = B.setdefault(b, {"pics": {}, "things": []}); ax, ay = AT[b]
        if pic: q["pics"][name] = pic
        for k in ("x0", "x1", "left"):
            if k in d: d[k] -= ax
        q["things"].append({"kind": kind, **({"pic": name} if pic else {}), "x": x - ax, "y": y - ay, "w": w, "key": name, **d})
    for n, b in (("一摞菜筐", "sand_ji_s2"), ("一堆菜筐", "sand_ji_s3")):
        q = J["菜筐"][n]; w = q["size"][0]; add(b, "踩_筐", n, {k: q[k] for k in ("cells", "peak", "dips")}, q["at"][0] + w / 2, q["at"][1], w, wide=n, left=q["at"][0], x0=q["at"][0], x1=q["at"][0] + w)
    q = J["大轮"]; add(q["block"], "踩_大车", "大车轮", {"cells": [q["cells"][f"{t},{s}"] for t in range(-2, 3) for s in (-1, 0, 1)], "dips": [q["dips"][str(t)] for t in range(-2, 3)], "mid": 32.5, "arm": 22}, 4362, 336, 44, wide="踩_大车轮", left=q["at"][0], x0=4340, x1=4384)
    q = J["破车"]; add(q["block"], "踩_破车", "破车架", {"cells": [q["cells"][str(t)] for t in range(-3, 4)], "mid": 46}, 8840, 924, 80, wide="踩_破车架", left=q["at"][0], x0=8800, x1=8880)
    q = J["草料"]; add(q["block"], "踩_草料", "草料包", {k: q[k] for k in ("cells", "peak", "dips")}, 6858, 914, 52, wide="踩_草料包", left=q["at"][0], x0=6832, x1=6884)
    for n, h in J["瓦"].items():
        for i, t in enumerate(h["tiles"]):
            add("sand_huaishu", "踩_瓦", f"{n}{i}", {"cells": t["cells"]}, t["x"] + t["w"] / 2, t["y"], t["w"], left=t["x"], foot=t["foot"], **({"loose": True} if i in h["loose"] else {}))
    for n, q in J["土顶"].items():
        ax, ay = AT[q["block"]]; add(q["block"], q.get("kind", "踩_土顶"), n, None, (q["x0"] + q["x1"]) / 2, q["y"], q["x1"] - q["x0"], x0=q["x0"], x1=q["x1"], hops=[{**h, "at": [h["at"][0] - ax, h["at"][1] - ay]} for h in q["hops"]])
    for f in (R / "data/maps").glob("touch_踩_*.json"): f.unlink()
    for b, q in B.items():
        xs = [v for t in q["things"] for v in (t["x"] - t["w"] / 2, t["x"] + t["w"] / 2)]; ys = [t["y"] for t in q["things"]]
        (R / f"data/maps/touch_踩_{b}.json").write_text(json.dumps({"_comment": "tools/touch_tread.py 生成，不要手改", "id": "踩_" + b, "block": b, "pic": "res://planets/art/newlook/touch/踩/图.png", "props": "", "dust": False, "rect": [min(xs) - 60, min(ys) - 80, max(xs) - min(xs) + 120, max(ys) - min(ys) + 160], "soil": SOIL, **q}, ensure_ascii=False) + "\n")
    print({b: len(q["things"]) for b, q in B.items()})


if __name__ == "__main__":
    main()
    import touch_street; touch_street.register()
