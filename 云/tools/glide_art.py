"""弹射滑翔原型（scripts/launch_glide.gd）用的小飞船图。以后改图只改这个文件。

    python3 tools/glide_art.py [--preview 目录]

输入：art/cockpit/ship_out/ship_out_55.png（驾驶舱远景那艘船，182×82，机头朝左）。
输出：art/glide/ship.png —— 缩到 1/4（46×21），左右翻成机头朝右（滑翔是往右飞）。
缩小用每 4×4 格取平均：不透明像素超过一半才算不透明（alpha 只有 0 / 255，硬边），颜色取不透明像素的平均，
再整体提亮一档（远景船是按船外暗天调的，滑翔时船是画面里最亮的东西，规矩「晨最亮」）。
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art/cockpit/ship_out/ship_out_55.png"
OUT = ROOT / "art/glide/ship.png"
K = 4
LIFT = 1.25   # 提亮倍数


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", default="")
    a = ap.parse_args()
    src = Image.open(SRC).convert("RGBA")
    w, h = src.width // K, src.height // K
    px = src.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    po = out.load()
    for y in range(h):
        for x in range(w):
            rs = gs = bs = n = 0
            for dy in range(K):
                for dx in range(K):
                    r, g, b, al = px[x * K + dx, y * K + dy]
                    if al >= 128:
                        rs += r; gs += g; bs += b; n += 1
            if n * 2 > K * K:
                po[x, y] = (min(255, int(rs / n * LIFT)), min(255, int(gs / n * LIFT)), min(255, int(bs / n * LIFT)), 255)
    out = out.transpose(Image.FLIP_LEFT_RIGHT)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT)
    print(OUT, out.size)
    if a.preview:
        bg = Image.new("RGBA", out.size, (40, 60, 70, 255))
        bg.alpha_composite(out)
        bg.resize((out.width * 8, out.height * 8), Image.NEAREST).save(Path(a.preview) / "glide_ship.png")


if __name__ == "__main__":
    main()
