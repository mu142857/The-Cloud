"""大耳朵的图：把 云/art/sand_town/大耳朵/零件/ 抄给 scripts/big_ear.gd。  python3 -B tools/big_ear_pack.py
写 art/newlook/big_ear/*.png 和 件.json。源图是 云/tools/sand_town/大秤/大耳朵_件.py 交 出的，别在这边改。"""
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FROM, TO = ROOT.parent / "art/sand_town/大耳朵/零件", ROOT / "art/newlook/big_ear"
book = json.loads((FROM / "零件.json").read_text())["件"]
lost = [n for n, q in book.items() if not (FROM / q["图"]).exists()]
assert not lost, f"缺 {lost}，是不是正在重出？什么都没写"
TO.mkdir(parents=True, exist_ok=True)
for f in TO.glob("*.png"):
    if f.name == "水塞.png": continue  # 由 gorge_art.py 单独出
    if f.stem not in book: f.unlink(); f.with_suffix(".png.import").unlink(missing_ok=True)
out = {}
for n, q in book.items():
    shutil.copyfile(FROM / q["图"], TO / q["图"])
    out[n] = {"cell": q["格"], "cols": q["列"], "n": q["几格"], "at": q.get("每格at") or [q["at"]]}
(TO / "件.json").write_text(json.dumps({"_": "tools/big_ear_pack.py 出的，别手改。一格 100 毫秒，cell 一格多大，cols 一行几格，n 几格，at 每一格左上角的沟坐标（只有一个的是都一样）",
    "clips": out, "tread": book["爬下来"]["压着的踏板"]}, ensure_ascii=False, separators=(",", ":")))
print(len(out), "组")
