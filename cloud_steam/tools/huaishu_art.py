#!/usr/bin/env python3
"""把「槐树下」的正式图从 ../云/art/sand_town/（只读）接进 art/areas/sand_huaishu/，登记到 正式.json，再出一张整图。
画的人改了图就重跑：python3 tools/huaishu_art.py，再 tools/gt_headless.sh 100 日志 --import。
尺寸和走的线对不上的不接，列出来；要改就让画的人改，这里不动图。
整图 docs/槐树下_正式版.png：上半是外面，下半是进屋以后（前墙都去掉），两张都是地图原大。
"""
import json, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "../云/art/sand_town"
OUT = ROOT / "art/areas/sand_huaishu"
W = json.loads((OUT / "walk.json").read_text())
files, bad = {}, []


def take(src, name, size=None):
    im = Image.open(src).convert("RGBA")
    if size and im.size != size: bad.append(f"{src.relative_to(SRC)} 是 {im.size[0]}×{im.size[1]}，该是 {size[0]}×{size[1]}"); return
    if not set(im.getchannel("A").tobytes()) <= {0, 255}: bad.append(f"{src.relative_to(SRC)} 有半透明的像素"); return
    files[name] = src.read_bytes()


w, h = W["size"]
for l in W["layers"]:
    n = l["name"]
    take(SRC / f"槐树下/{n}.png", n, dict(sky=(480, 270), plain=(640, 540)).get(n, (round(w * l["speed"][0]), h)))
for hs in W["houses"]:
    d = SRC / hs["id"]
    base = json.loads((d / f"{hs['id']}.json").read_text())
    # 画布里的地面要正好落在这栋的地面上，墙的左边也要对上
    ground = hs["rooms"][0][3]
    if hs["at"][1] + base["base"] != ground: bad.append(f"{hs['name']} 的地面在 {hs['at'][1] + base['base']}，该在 {ground}")
    if hs["at"][0] + base["x0"] != hs["rooms"][0][0]: bad.append(f"{hs['name']} 的左墙在 {hs['at'][0] + base['x0']}，该在 {hs['rooms'][0][0]}")
    for p in sorted(d.glob("*.png")): take(p, f"houses/{hs['id']}/{p.stem}", (base["w"], base["h"]))
for p in W["props"]:
    f = p.get("file", p["id"])
    old = OUT / f"props/{f}.png"
    src = next((q for q in (SRC / f"槐树下/props/{f}.png", SRC / f"小物件/{f}.png") if q.exists()), None)
    if src is None: bad.append(f"小物件 {f} 还没画"); continue
    im = Image.open(src).convert("RGBA")
    if im.getbbox() != (0, 0, *im.size): bad.append(f"{f} 四边没裁到刚好 {im.getbbox()} / {im.size}")
    take(src, f"props/{f}", Image.open(old).size)
    sh = src.with_name(f + "_影.png")
    if sh.exists(): take(sh, f"props/{f}_影")
for n, b in files.items():
    p = OUT / (n + ".png")
    if not p.exists() or p.read_bytes() != b: p.write_bytes(b)
(OUT / "正式.json").write_text(json.dumps(sorted(files), ensure_ascii=False, indent=1))
print(f"接好 {len(files)} 张。" + ("对不上的：\n" + "\n".join(bad) if bad else "全部对得上"))

# ---------------------------------------------------------------- 整图
P = json.loads((ROOT / "data/world.json").read_text())["planets"]["sand"]
pic = lambda n: Image.open(OUT / (n + ".png")).convert("RGBA")
exists = lambda n: (OUT / (n + ".png")).exists()


def person(im, s):
    b = json.loads((ROOT / f"art/patrol/{s['who']}/{s['who']}.json").read_text())
    (fw, fh), (ax, ay) = b["frame"], b["anchor"]
    k = b["anims"].get(s.get("act", "idle"), b["anims"]["idle"])["frames"][0]
    c = Image.open(ROOT / f"art/patrol/{s['who']}/{s['who']}.png").convert("RGBA").crop((k % b["cols"] * fw, k // b["cols"] * fh, k % b["cols"] * fw + fw, k // b["cols"] * fh + fh))
    if s.get("facing", 1) < 0: c, ax = c.transpose(Image.FLIP_LEFT_RIGHT), fw - 1 - ax
    im.alpha_composite(c, (max(0, s["at"] - ax), round(s["y"]) - ay)) if s["at"] >= ax else None


def whole(open_):
    im = Image.new("RGBA", (w, h))
    sky = pic("sky").resize((w, h), Image.NEAREST)          # 天在游戏里不动，这里拉开垫底
    im.alpha_composite(sky)
    for x in range(0, w, 640): im.alpha_composite(pic("plain"), (x, 0))
    for n in ("cliff", "upper", "lower", "main"): im.alpha_composite(pic(n))
    def put(n, at):
        if exists(n):
            t = pic(n); y = max(0, -at[1]); im.alpha_composite(t.crop((0, y, *t.size)), (round(at[0]), round(at[1]) + y))
    for part in ("屋身", "室内", "漏光"):
        for hs in W["houses"]: put(f"houses/{hs['id']}/{part}", hs["at"])
    def props(inside):
        for p in W["props"]:
            if bool(p.get("house")) != inside or (open_ and p.get("fades")): continue
            for tail in ("_影", ""): put(f"props/{p.get('file', p['id'])}{tail}", p["at"])
    props(True)
    folk = [s for s in P["residents"] + P["patrols"] if s["area"] == "sand_huaishu"]
    for s in folk: person(im, s) if s.get("house") else None
    if not open_:
        for hs in W["houses"]: put(f"houses/{hs['id']}/前墙", hs["at"])
    props(False)
    for s in folk: person(im, s) if not s.get("house") and not (open_ and s.get("fades")) else None
    if not open_:
        for hs in W["houses"]: put(f"houses/{hs['id']}/前景", hs["at"])
    return im


both = Image.new("RGBA", (w, h * 2 + 12), (25, 24, 40, 255))
both.paste(whole(False), (0, 0)); both.paste(whole(True), (0, h + 12))
both.convert("RGB").save(ROOT / "docs/槐树下_正式版.png")
sys.exit(bool(bad))
