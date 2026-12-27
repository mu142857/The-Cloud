"""傍晚亮起来的七扇窗（sand-houses 的 待审/傍晚的灯/lamps/）：图拷进 art/newlook/lamps/，件_加.json 接在那边的 件.json 后头。装图.sh 刚把 件.json 换成 云/ 那份以后跑；重跑不会接两遍。"""
import json
from pathlib import Path
import moved
SRC, OUT = moved.ART / "沙漠房子/待审/傍晚的灯/lamps", moved.ROOT / "art/newlook/lamps"
add = json.loads(moved.held(SRC / "件_加.json").read_text()); book = json.loads((OUT / "件.json").read_text()); names = {q["图"] for q in add}
for n in names:
    a, b = moved.held(SRC / f"{n}.png"), OUT / f"{n}.png"
    if not b.exists() or a.read_bytes() != b.read_bytes(): b.write_bytes(a.read_bytes())
book = [q for q in book if q["图"] not in names] + add
(OUT / "件.json").write_text("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False) for q in book) + "\n]\n")
print(f"窗 {len(add)} 条，一共 {len(book)} 条")
