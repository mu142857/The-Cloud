"""拆层导出：每一层在 480×270 的画面坐标里画，裁紧、排进一张图集。
json 里每一帧记 [图集里 x, y, 宽, 高, 画的时候往右几格, 往下几格]，游戏和离线试玩读的是同一份。"""
import json
from .board import *
OUT_ART = ROOT / "planets/art/oscar/mall/jobs"
SHADE = (16, 10, 22, 104)


def sheet(w=W, h=H): k = B(w, h); k.sh = np.zeros((h, w), bool); return k


def rgba(k):
    a = np.array(k.image().convert("RGBA"))
    if getattr(k, "sh", None) is not None: a[k.sh & (k.m == 0)] = SHADE
    return a


def pack(name, frames, at=(0, 0), wide=1024):
    """frames：同一张大画布上的 RGBA。at：画布上哪一点算原点。一样的帧只存一份。返回 json 里那一行。"""
    cut, seen, rows = [], {}, []
    for a in frames:
        ys, xs = np.nonzero(a[..., 3])
        if not len(ys): rows.append(None); continue
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = a[y0:y1, x0:x1].copy(); q[q[..., 3] == 0] = 0; key = (q.shape, q.tobytes())
        if key not in seen: seen[key] = len(cut); cut.append(q)
        rows.append([seen[key], int(x0 - at[0]), int(y0 - at[1])])
    wide = max(wide, max(q.shape[1] for q in cut) + 1); order = sorted(range(len(cut)), key=lambda i: -cut[i].shape[0]); put = {}; x = y = tall = 0
    for i in order:
        h, w = cut[i].shape[:2]
        if x + w > wide: x, y, tall = 0, y + tall + 1, 0
        put[i] = (x, y); x += w + 1; tall = max(tall, h)
    o = np.zeros((y + tall, min(wide, max(put[i][0] + cut[i].shape[1] for i in put)), 4), np.uint8)
    for i, (x, y) in put.items(): h, w = cut[i].shape[:2]; o[y:y + h, x:x + w] = cut[i]
    OUT_ART.mkdir(parents=True, exist_ok=True); Image.fromarray(o).save(OUT_ART / f"{name}.png", optimize=True)
    return [[0, 0, 0, 0, 0, 0] if r is None else [*put[r[0]], cut[r[0]].shape[1], cut[r[0]].shape[0], r[1], r[2]] for r in rows]


def write(name, data):
    """一帧一行，好看差别。"""
    out = ["{"]
    for i, (k, v) in enumerate(data.items()): out.append(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False, separators=(',', ':'))}" + ("," if i < len(data) - 1 else ""))
    (OUT_ART / f"{name}.json").write_text("\n".join(out + ["}"]) + "\n")
