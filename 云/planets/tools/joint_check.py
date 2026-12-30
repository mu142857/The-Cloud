#!/usr/bin/env python3
"""查连接处：找「差一两格没接上」的地方，裁成 8 倍小图给人看。规矩见 云/docs/连接处/规矩.md。
  python3 -B tools/joint_check.py 断口 图.png [图.png …] [--格 80x68] [--远 3] [--出 拼图.png]
      一张透明底的图（或者帧图，--格 写一帧多大；旁边有同名 json 且写了 frame 就自己读）里，两块东西挨得很近却没碰上、或者只碰到一个角的，全列出来
  python3 -B tools/joint_check.py 裁 图.png 拼图.png x,y[,名字] …     把这几处各裁 60x45，放大 8 倍拼一张。已经拼好的整屏、不透明的图用这个
只是帮着找。列出来的不一定是毛病（眼睛、火星、本来就分开的两件），没列出来的也不一定没毛病（冒头、横穿、挤在一起它看不出来），最后都要人放大看。"""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[2]
FONT = ROOT / "fonts/PixelFont_ui.ttf"
CW, CH, Z = 60, 45, 8


def cells(p, size):
    """一张图拆成一帧帧：(第几帧, 左, 上, 透明度)"""
    a = np.asarray(Image.open(p).convert("RGBA"))[..., 3] > 0
    if size is None:
        j = Path(p).with_suffix(".json")
        try: size = tuple(json.loads(j.read_text())["frame"])
        except Exception: size = None
    w, h = size or (a.shape[1], a.shape[0]); n = 0
    for y in range(0, a.shape[0] - h + 1, h):
        for x in range(0, a.shape[1] - w + 1, w):
            q = a[y:y + h, x:x + w]
            if q.any(): yield n, x, y, q
            n += 1


def gaps(a, far=3, least=3):
    """挨着没碰上的两块：[(x, y, 隔几格, 小的那块多大, 毛病)]。least：比这还小的碎点不算"""
    out = []
    lab, n = nd.label(a, np.ones((3, 3)))
    size = np.bincount(lab.ravel()); box = nd.find_objects(lab)
    for i in range(1, n + 1):
        if size[i] < least: continue
        s = tuple(slice(max(0, q.start - far - 1), q.stop + far + 1) for q in box[i - 1])
        sub = lab[s]; me = sub == i; d, near = nd.distance_transform_edt(~me, return_indices=True)
        for j in np.unique(sub[(d <= far + 1) & (sub > 0) & ~me]):
            if size[j] < least or (size[j], j) < (size[i], i): continue      # 一对只记一次，从小的那块记
            m = np.where(sub == j, d, 1e9); y, x = np.unravel_index(m.argmin(), m.shape); k = near[:, y, x]
            out.append((s[1].start + (x + int(k[1])) // 2, s[0].start + (y + int(k[0])) // 2, max(1, round(float(m.min())) - 1), int(size[i]), "断开"))
    four, m = nd.label(a)                                                   # 只碰到一个角的：四邻看是两块，八邻看是一块
    fs = np.bincount(four.ravel())
    for dy, dx in ((1, 1), (1, -1)):
        p, q = four[:-1, max(0, -dx):four.shape[1] - max(0, dx)], four[1:, max(0, dx):four.shape[1] - max(0, -dx)]
        seen = set()
        for y, x in zip(*np.nonzero((p > 0) & (q > 0) & (p != q))):
            u, v = int(p[y, x]), int(q[y, x])
            if min(fs[u], fs[v]) < max(8, least) or (u, v) in seen: continue
            seen.add((u, v)); out.append((x + max(0, -dx), y, 0, int(min(fs[u], fs[v])), "只碰到角"))
    return out


def sheet(shots, out, per=5):
    """shots：[(图, x, y, 字)]"""
    f = ImageFont.truetype(str(FONT), 24); w, h = CW * Z, CH * Z + 30; rows = -(-len(shots) // per)
    o = Image.new("RGB", (per * (w + 8), rows * (h + 8)), (92, 92, 96)); d = ImageDraw.Draw(o); d.fontmode = "1"
    for i, (im, x, y, name) in enumerate(shots):
        c = Image.new("RGBA", (CW, CH), (64, 78, 92, 255)); q = im.crop((x - CW // 2, y - CH // 2, x + CW // 2, y - CH // 2 + CH)); c.alpha_composite(q)
        X, Y = i % per * (w + 8), i // per * (h + 8); o.paste(c.convert("RGB").resize((w, CH * Z), 0), (X, Y + 30)); d.text((X + 4, Y + 1), name, font=f, fill=(255, 226, 150))
        cx, cy = X + CW // 2 * Z + Z // 2, Y + 30 + CH // 2 * Z + Z // 2; d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), outline=(255, 70, 70), width=2)
    o.save(out)


def scan(q):
    p, size, far = q
    return p, [(n, x, y, a.shape[1], a.shape[0], g) for n, x, y, a in cells(p, size) for g in gaps(a, far)]


def main(v):
    if v[:1] == ["裁"]:
        im = Image.open(v[1]).convert("RGBA"); s = []
        for i, q in enumerate(v[3:]): q = q.split(",", 2); s.append((im, int(q[0]), int(q[1]), q[2] if len(q) > 2 else f"{i + 1}  {q[0]},{q[1]}"))
        sheet(s, v[2]); print(v[2]); return
    if v[:1] != ["断口"]: print(__doc__); return
    size, far, out, files, i = None, 3, None, [], 1
    while i < len(v):
        if v[i] == "--格": size = tuple(int(q) for q in v[i + 1].split("x")); i += 2
        elif v[i] == "--远": far = int(v[i + 1]); i += 2
        elif v[i] == "--出": out = v[i + 1]; i += 2
        else: files.append(v[i]); i += 1
    shots = []
    with Pool(min(5, len(files))) as pool:
        for p, hit in pool.imap(scan, [(p, size, far) for p in files]):
            im = Image.open(p).convert("RGBA") if out else None
            print(f"{p}：{len(hit)} 处，{len({q[0] for q in hit})} 帧")
            for n, x, y, w, h, g in hit:
                if out: shots.append((im.crop((x, y, x + w, y + h)), g[0], g[1], f"{Path(p).stem} 第{n}帧 {g[4]}{g[2] or ''}"))
                print(f"  第{n}帧 ({g[0]},{g[1]}) {g[4]}{'，隔 %d 格' % g[2] if g[2] else ''}，小的那块 {g[3]} 格")
    if out and shots:
        for k in range(0, len(shots), 40): q = Path(out); q = q if k == 0 else q.with_name(f"{q.stem}_{k // 40 + 1}{q.suffix}"); sheet(shots[k:k + 40], q); print(q)


if __name__ == "__main__": main(sys.argv[1:])
