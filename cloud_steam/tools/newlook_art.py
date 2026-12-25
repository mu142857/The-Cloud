#!/usr/bin/env python3
"""陶瓦镇逆光新样子（main.newlook）的图：把 ../云/art/sand_town/逆光/（只读）里的地面、崖面、小物件和 沙漠房子/成品/ 里的房子拷进 art/newlook/areas/，
文件夹和文件名跟 art/areas/ 一模一样。游戏开着 newlook 时，scripts/stream.gd 的 look() 先找这里，没有才用旧的，所以画好多少换多少。
画的人改了图就重跑：python3 -B tools/newlook_art.py，再 python3 -B tools/jing_make.py（背景、跨块的图、光柱）、python3 -B tools/touch_make.py --逆光、
tools/gt_headless.sh 100 日志 --import、python3 -B tools/ground_make.py。
房子接哪几栋看 data/maps/sand_new.json 的 houses：新图比旧图大，位置和屋顶的走线也在那里。凉沟那几块不归这里，归 tools/lianggou_make.py。要接下一栋，把它的 at 和走线写进去再跑。
小物件先找 沙漠房子/成品/屋里的东西/（跟着屋里一起重画的），没有再找 逆光/小物件/。暗渠摆在外头的照 位置.json，屋里的没登记在那儿，位置照 walk.json。
屋里的小物件有「_光」的（照着光的样子）一起拷，scripts/town.gd 决定什么时候用。
"""
import json, sys
import fresh
import jishi_art as ji
import moved
import locks_make
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "../云/art/sand_town/逆光"
OLD, OUT = ROOT / "art/areas", ROOT / "art/newlook/areas"
BLOCKS = {"sand_huaishu": "槐树下", **{b: f"陶瓦镇/{b}" for b in ("sand_zhenxi", "sand_yaopo", "sand_shaichang", "sand_tukeng", "sand_tu_xi", "sand_tu_zhong", "sand_tu_dong", "sand_lan_xi", "sand_lan_dong", "sand_ganji")}, **{f"sand_qu_{r}{i}": f"暗渠/sand_qu_{r}{i}" for r in "sx" for i in range(1, 5)}, **{b: f"集市/{b}" for b in ji.RECT}}
HOUSE = ROOT / "../云/art/sand_town/沙漠房子/成品"
PARTS = ("屋身", "补瓦", "室内", "漏光", "前墙", "前景")        # 和 scripts/town.gd 的 PARTS 一样
LONGER = {"瓦匠家靠墙的长梯": (13, 20)}        # 新屋顶高了，梯子往上接两格：从第 13 行起抄 20 行（横档 10 行一格）插在那儿，sand_new.json 里的 at 跟着抬高 20
HOLD = {}      # 写法 {("sand_huaishu", "cliff"): "为什么"}。 云/ 里的新图还没过，游戏里先用原来那张。过了就把那一行删掉
bad, keep, wrote = [], set(), 0
fresh.SINK.clear()                                       # 这里核对的是摆的位置，不算斜坡上往下沉的那几像素
FLAT, FLAT_NOT = SRC.parent / "沙漠房子/待审/平色件", ("props/罐子摊的小罐",)      # 平色的罐子和桌子重画过（sand-houses）。小罐用 能变的东西 那张
EXTRA = {"卸下来的车轮": [38, 36]}                         # 新添的能变的（sand-things 的 能变的东西/），大小写在这儿
thing = lambda n: next((q for q in (SRC.parent / f"屋里摆设/{n}.png", SRC.parent / f"屋里的床/{n}.png", SRC.parent / f"能变的东西/{n}.png" if n in EXTRA else SRC / "没有", HOUSE / f"屋里的东西/{n}.png", SRC / f"小物件/{n}.png") if q.exists()), SRC / f"小物件/{n}.png")


ROOMY = {q["id"]: q["size"] for d in ("屋里摆设", "屋里的床") for q in json.loads((SRC.parent / d / "件.json").read_text())}      # 屋里自家的东西（sand-things），摆哪儿写在 sand_new.json 的 more


def take(src, blk, name, like=None, change=None):
    """要和旧图一样大（like = 和这个大小一样），只有全透明 / 不透明。change = 拷之前先过一道手（集市的桥和房子）"""
    global wrote
    old, src = OLD / blk / (name + ".png"), moved.stone(blk, name) or moved.moved(src)
    if moved.stone(blk, name) and (name == "cliff" or name == "main" and (blk in moved.WHOLE or any(d in str(moved.stone(blk, name)) for d in moved.FOOT))): change = None      # 照游戏里那张改的，拆过、裁过了，别再来一遍
    if (f := FLAT / blk / (name + ".png")).exists() and name not in FLAT_NOT:
        src = f
        if not like and not old.exists() and (OUT / blk / (name + ".png")).exists(): like = Image.open(OUT / blk / (name + ".png")).size      # 赶集路的瓦罐堆没有旧图可比
    # 梯子、踩板归 hang.gd 画的，用拆掉它们的那张
    p = OUT / blk / (name + ".png")
    if not src.exists():
        if "/" in name and p.exists(): keep.add(p)       # 云/ 里没有原稿、直接画进游戏的小物件（赶集路的瓦罐堆）：留着，别当废图删了
        return False
    if (blk, name) in HOLD and p.exists(): keep.add(p); print(f"{blk}/{name} 先不换：{HOLD[blk, name]}"); return True
    if src.parent.name in ("屋里摆设", "屋里的床"): like = ROOMY[src.stem]
    if src.parent.name == "能变的东西" and src.stem in EXTRA: like = EXTRA[src.stem]
    if not like and not old.exists(): return False
    im = Image.open(src).convert("RGBA")
    like = like or Image.open(old).size
    if im.size != tuple(like): bad.append(f"{src.parent.name}/{src.name} 是 {im.size}，该是 {tuple(like)}"); return False
    if not set(im.getchannel("A").tobytes()) <= {0, 255}: bad.append(f"{src.parent.name}/{src.name} 有半透明的像素"); return False
    p = OUT / blk / (name + ".png"); keep.add(p); p.parent.mkdir(parents=True, exist_ok=True)
    if change:
        new = change(im)
        if not p.exists() or Image.open(p).size != new.size or Image.open(p).convert("RGBA").tobytes() != new.tobytes(): new.save(p); wrote += 1
        return True
    if src.stem in LONGER:
        y, n = LONGER[src.stem]
        new = Image.new("RGBA", (im.width, im.height + n))
        for part, top in ((im.crop((0, 0, im.width, y + n)), 0), (im.crop((0, y, im.width, im.height)), y + n)): new.paste(part, (0, top))
        if not p.exists() or Image.open(p).convert("RGBA").tobytes() != new.tobytes(): new.save(p); wrote += 1
        return True
    if not p.exists() or p.read_bytes() != src.read_bytes(): p.write_bytes(src.read_bytes()); wrote += 1
    return True


# 暗渠的小物件：东西的大小、摆哪儿都照这一块的 位置.json（和旧图不一样大）；有几件换到隔壁那块去了，按名字找
CANAL = {n: (f.parent / f"props/{n}.png", [at[0] + J["块"][0], at[1] + J["块"][1]]) for f in sorted((SRC / "暗渠").glob("sand_qu_*/位置.json")) for J in [json.loads(f.read_text())] for n, at in J["props"].items()}
CORNER = {b["id"]: b["at"] for b in json.loads((ROOT / "data/maps/sand.json").read_text())["blocks"]}
SHIFT = {n: int(v.split()[1]) for q in (SRC.parent / "暗渠整段/待审").glob("*/位置.json") for n, v in json.loads(q.read_text()).get("小东西", {}).get("挪", {}).items() if v.startswith("往东 ")}      # 坑挖进来以后让开的小东西，sand-key 写在 位置.json 里
TORN = {"牲口棚顶接雨的盆": SRC.parent / "沙漠房子/待审/吊着的洞/单出/盆_没布.png"}      # 布拆下来归 hang.gd 了，图上不留
ROOFTOP = SRC.parent / "沙漠房子/待审/屋顶/小物件"      # 棚顶的铺盖、补片、接雨的盆（sand-houses），画布就是大小；跟着棚顶沉的名单在 拆集市.py
roof = lambda n: next((q for q in (ROOFTOP / f"{n}.png", SRC.parent / f"能变的东西/棚顶/{n}.png") if q.exists()), ROOFTOP / f"{n}.png")      # 后一夹是 sand-things 添的：皮卷、陶盆
SPOT = SRC.parent / "沙漠房子/待审/没人叫你去"      # 没人叫你去的角落：盖在墙上的，摆哪儿照它的 件.json（镇坐标）
SPOTS = json.loads((SPOT / "件.json").read_text()) | {n: q for n, q in json.loads((SPOT / "件_集市.json").read_text()).items() if n == "菜窖_亮着的墙洞"}
for n in ("菜窖_手", "菜窖_换来的东西"):               # 墙洞里那只手，scripts/cellar_hand.gd 画
    (ROOT / "art/newlook/cellar").mkdir(exist_ok=True); q = ROOT / f"art/newlook/cellar/{n}.png"
    if not q.exists() or q.read_bytes() != moved.held(SPOT / f"{n}.png").read_bytes(): q.write_bytes(moved.held(SPOT / f"{n}.png").read_bytes())
for i, n in enumerate(("pickle", "wooden_spoon", "button", "dried_fish", "odd_sock")):      # 换来的五样，包里也用
    im, q = Image.open(moved.held(SPOT / "菜窖_换来的东西.png")).convert("RGBA").crop((i * 16, 0, i * 16 + 16, 16)), ROOT / f"art/items/{n}.png"
    if not q.exists() or Image.open(q).convert("RGBA").tobytes() != im.tobytes(): im.save(q)
for n in ("床头小灯", "窗里的天"):      # 客栈睡觉的两样（scripts/inn_bed.gd；位置和一格多大在 data/day.json 的「睡」）
    q, w = ROOT / f"art/newlook/inn/{n}.png", SRC.parent / f"街影/客栈睡觉/{n}.png"
    if q.read_bytes() != w.read_bytes(): q.write_bytes(w.read_bytes())
PAD = {q["id"]: q for q in json.loads((SRC.parent / "垫石/垫石.json").read_text())}
for blk, d in BLOCKS.items():
    w = fresh.walk(blk, True)
    canal, fair = blk.startswith("sand_qu_"), blk in ji.RECT
    for p in [p for p in w["props"] if p["id"].startswith("垫石_")]:      # 斜路上垫在东西底下的石头和土（sand-land 的 land/垫石）：摆哪儿照 垫石.json，不能变、不能拿
        q = PAD[p["id"][3:]]; w["props"].remove(p)
        if q["block"] != blk or [p["at"][i] + CORNER[blk][i] for i in (0, 1)] != q["at"]: bad.append(f"{p['id']} 该摆在 {q['block']} 的 {q['at']}，sand_new.json 写的是 {blk} 里 {p['at']}")
        take(SRC.parent / f"垫石/{q['id']}.png", blk, f"props/{p['id']}", q["size"])
    layers = [l["name"] for l in w["layers"] if l["speed"][0] >= 1 and ((OLD / blk / (l["name"] + ".png")).exists() or canal)]
    got = [n for n in layers if take(SRC / d / f"{n}.png", blk, n, w["size"] if canal else None, (lambda im: ji.flat(blk)) if fair and n == "main" else (lambda im, blk=blk: Image.fromarray(ji.pic(blk, "lower"))) if fair and n == "lower" else (lambda im, n=n: locks_make.lift(blk, n, im)) if (blk, n) in locks_make.TOUCH else None)]          # 堵着的两架梯子剪掉，由 opens.gd 画；暗渠两口直井的井壁往下压暗
    if (SRC / "标杆_碎瓦坡/feet.png").exists() and blk == "sand_yaopo": take(SRC / "标杆_碎瓦坡/feet.png", blk, "feet")
    props = sorted({p.get("file", p["id"]) for p in w["props"]})
    lit = [] if canal or fair else [n for n in props if take(thing(n), blk, f"props/{n}") or take(SRC / d / f"props/{n}.png", blk, f"props/{n}")]
    if canal:
        x0, y0 = json.loads((SRC / d / "位置.json").read_text())["块"][:2]
        for p in w["props"]:
            if p["id"] not in CANAL:
                n = p.get("file", p["id"])
                if n in SPOTS:
                    if [p["at"][i] + CORNER[blk][i] for i in (0, 1)] != SPOTS[n]["at"]: bad.append(f"{n} 该摆在镇坐标 {SPOTS[n]['at']}，sand_new.json 写的是 {blk} 里 {p['at']}")
                    if take(SPOT / f"{n}.png", blk, f"props/{n}", SPOTS[n]["size"]): lit.append(n)
                    continue
                if p.get("house") and take(thing(n), blk, f"props/{n}"): lit.append(n)
                continue
            src, at = CANAL[p["id"]]
            if p["id"] in SHIFT:                                               # 往东挪了，脚跟着岸的坡高低一两像素
                at = [at[0] + SHIFT[p["id"]], at[1]]
                if abs(p["at"][1] + y0 - at[1]) <= 3: at[1] = p["at"][1] + y0
            if [p["at"][0] + x0, p["at"][1] + y0] != at: bad.append(f"{p['id']} 该摆在暗渠坐标 {at}，sand_new.json 写的是 {blk} 里 {p['at']}")
            if take(src, blk, f"props/{p['id']}", Image.open(src).size): lit.append(p["id"])
    for p in w["props"] if fair else []:               # 集市：屋里的照旧，外头的在 成品/集市/，摆哪儿照 件.json
        n = p.get("file", p["id"]); k = ji.SAME.get(n, n)
        if n in SPOTS:
            if [p["at"][i] + CORNER[blk][i] for i in (0, 1)] != SPOTS[n]["at"]: bad.append(f"{n} 该摆在镇坐标 {SPOTS[n]['at']}，sand_new.json 写的是 {blk} 里 {p['at']}")
            if take(SPOT / f"{n}.png", blk, f"props/{n}", SPOTS[n]["size"]): lit.append(n)
        elif roof(n).exists():
            if take(TORN.get(n, roof(n)), blk, f"props/{n}", Image.open(roof(n)).size): lit.append(n)
        elif n in ji.LITTLE:
            q = ji.LITTLE[n]
            if [q["块"], {"药铺边的箱子": [499, 160], "木廊三的罐": [852, 200]}.get(n, q["本地"]), q["时"]] != [blk, p["at"], p.get("when")]: bad.append(f"{n} 该是 {q}，现在是 {blk} 里 {p}")
            if take(ji.SMALL / f"{n}.png", blk, f"props/{n}", q["大小"]): lit.append(n)
        elif p.get("house"):
            if take(thing(n), blk, f"props/{n}"): lit.append(n)
        elif k in ji.PIECE:
            at = [ji.PIECE[k]["at"][i] - ji.RECT[blk][i] for i in (0, 1)]
            if p["at"] != at: bad.append(f"{n} 该摆在 {blk} 里 {at}，sand_new.json 写的是 {p['at']}")
            if take(ji.thing(k), blk, f"props/{n}", ji.PIECE[k]["大小"]): lit.append(n)
    print(f"{blk}：地面 {'、'.join(got) or '没有'}（还是旧的：{'、'.join(n for n in layers if n not in got) or '没有'}），小物件 {len(lit)}/{len(props)}" + (f"，还是旧的：{'、'.join(n for n in props if n not in lit)}" if len(lit) < len(props) else ""))
    for n in props:                                  # 云/ 里没有原稿的（粮水铺那三口缸）：平常那张留着，照着光的也留着
        if (OUT / blk / f"props/{n}.png") in keep and n not in lit and (OUT / blk / f"props/{n}_光.png").exists(): keep.add(OUT / blk / f"props/{n}_光.png")
    for n in lit:                                    # 照着光的那张要和平常那张轮廓一样，盖上去才严实
        a, b = thing(n + "_光"), OUT / blk / f"props/{n}.png"
        if a.exists() and take(a, blk, f"props/{n}_光", Image.open(b).size) and Image.open(a).convert("RGBA").getchannel("A").tobytes() != Image.open(b).convert("RGBA").getchannel("A").tobytes(): bad.append(f"{n}_光 和 {n} 的轮廓不一样")
for blk, h in fresh.houses():
    src = HOUSE / fresh.FOLDER.get((blk, h), h)
    say = json.loads((src / "说明.json").read_text())
    at = fresh.FRESH[blk]["houses"][h]["at"]
    if [at[0] + CORNER[blk][0], at[1] + CORNER[blk][1]] != [say["at"][k] + (CORNER["sand_qu_s1"][k] if blk.startswith("sand_qu_") else -ji.CORNER[k] if blk in ji.RECT else 0) for k in (0, 1)]: 
        bad.append(f"{h}（{say['名']}）该摆在镇子坐标 {say['at']}，sand_new.json 写的是块里 {at}。这栋一张没拷，还是原来的：先看是不是重名把源图盖掉了")
        keep |= set((OUT / blk / "houses" / h).glob("*.png")); continue
    had = [p for p in PARTS if (OLD / blk / "houses" / h / f"{p}.png").exists()]
    got = [p for p in PARTS if take(src / f"{p}.png", blk, f"houses/{h}/{p}", say["画布"], (lambda im: ji.under(im, say["at"])) if blk in ji.RECT else None)]
    if got != had: bad.append(f"{h} 的图对不上：旧的有 {had}，新的有 {got}")
    print(f"{blk} 的 {say['名']}：{'、'.join(got)}")
for blk in fresh.FRESH: bad += fresh.faults(blk)
for p in OUT.rglob("*.png"):
    if p not in keep and p.relative_to(OUT).parts[0] not in fresh.MORE: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
print(f"一共 {len(keep)} 张，这次新换 {wrote} 张")
if bad: print("对不上的：\n" + "\n".join(bad))
sys.exit(bool(bad))
