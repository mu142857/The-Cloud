"""井底的梯子照在水里，不开 Godot 算一遍：和 scripts/sun_dip.gdshader、sun.gd 的 _dip_at 一样。town_map.py（停着的）和 hang_town.py（动着的）用。坐标 = 镇上大图的。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]; SUN = ROOT / "art/sun"; SHEETS = json.loads((SUN / "sheets.json").read_text()); LINES = json.loads((ROOT / "data/sun/taowa.json").read_text())["水面"]
WET = [(k, v) for k, v in SHEETS.items() if k.startswith("taowa_") and k.endswith("_水")]


def blob(x, y, sx, sy, seed):
    gx, gy = x / sx, y / sy; ix, iy = np.floor(gx), np.floor(gy); fx, fy = ((t := gx - ix) * t * (3 - 2 * t)), ((u := gy - iy) * u * (3 - 2 * u))
    spot = lambda a, b: np.modf(np.abs(np.sin(np.mod(a, 64) * 12.9898 + np.mod(b, 64) * 78.233 + seed) * 43758.5453 % 1))[0] * 2 - 1
    return (spot(ix, iy) * (1 - fx) + spot(ix + 1, iy) * fx) * (1 - fy) + (spot(ix, iy + 1) * (1 - fx) + spot(ix + 1, iy + 1) * fx) * fy


def lab(c):
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); l = np.cbrt(c @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]).T)
    return l @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]).T


def rgb(q):
    l = (q @ np.array([[1, .3963377774, .2158037573], [1, -.1055613458, -.0638541728], [1, -.0894841775, -1.2914855480]]).T) ** 3
    c = np.clip(l @ np.array([[4.0767416621, -3.3077115913, .2309699292], [-1.2684380046, 2.6097574011, -.3413193965], [-.0041960863, -.7034186147, 1.7076147010]]).T, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def draw(a, cx, cy, ladder, foot, at, lean, frame):
    """a：一屏 H×W×3，左上角 (cx, cy)；ladder：整架那张；foot：脚在第几列；at：脚底；lean：往上一像素歪多少；frame：第几个 100 毫秒"""
    H, W = a.shape[:2]; h, w = ladder.shape[:2]; x, y = at
    for name, (bx, by, bw, bh) in WET:
        if x + w < bx or x - w > bx + bw: continue
        for line in LINES:
            top = float(np.interp(x, *zip(*line)))
            if not 4 <= top - y <= 18: continue
            T = np.array(Image.open(SUN / f"{name}.png")); T = T if T.ndim == 2 else T[..., 0]
            Y, X = np.mgrid[int(top) + 1:int(top) + 49, int(x) - w:int(x) + w]; ok = (X >= bx) & (X < bx + bw) & (Y >= by) & (Y < by + bh) & (X >= cx) & (X < cx + W) & (Y >= cy) & (Y < cy + H)
            Y, X = Y[ok], X[ok]; wet = (T[(Y - by).astype(int), (X - bx).astype(int)] >> (int(frame) % 8)) & 1; Y, X = Y[wet == 1], X[wet == 1]
            line_y = np.interp(X, *zip(*line)); k = np.floor(Y + .5 - line_y); u = X + .5 - x - lean * 1.95 * k; n = np.floor(np.sqrt(np.maximum(k, 0) * 5)) * 7.3; m = X + 2. * (frame % 4096); amp = (.6 + k * .075) * .55
            sx = foot + np.floor(u) + np.floor(amp * 2 * blob(m, n, 26, 5, 1) + amp * blob(m, n, 9, 5, 2) + .5); sy = h - 1 - np.floor(k * 1.95 - 1.2 * blob(m, n, 15, 5, 3) + .5)
            g = (k >= 1) & (sx >= 0) & (sy >= 0) & (sx < w) & (sy < h); Y, X, k, sx, sy = Y[g], X[g], k[g], sx[g].astype(int), sy[g].astype(int); c = ladder[sy, sx]; g = c[:, 3] > 127; q = lab(c[g, :3] / 255.)
            q[:, 0] = .165 + np.maximum(np.minimum(q[:, 0], .8) * .92 - .17, 0) * (.70 - .004 * k[g]); q[:, 1:] = q[:, 1:] * .72 + np.array([-.039, .008]) * .28; a[Y[g] - cy, X[g] - cx] = (rgb(q) * 255).round().astype(np.uint8)


def paint(a, cx, cy, things, atlas, frame, lean=lambda t: 0.):
    """things：(件.json 里的一样, 它的坐标往镇坐标挪多少)"""
    for d, (dx, dy) in things:
        if "dip" not in d or not (cx - 60 < d["x"] + dx < cx + a.shape[1] + 60 and cy - 60 < d["y1"] + dy < cy + a.shape[0] + 20): continue
        x, y, w, h = d["dip"]["cell"]; draw(a, cx, cy, atlas[y:y + h, x:x + w], d["dip"]["foot"], (d["x"] + dx, d["y1"] + dy), lean(d), frame)
