#!/usr/bin/env python3
"""tools/pack_sheets.py：把 ../art/characters 里动作图重新排格子，拷进新工程。tools/sync_art.sh canyon 会叫它。
有些显卡一张贴图最宽只认 4096；章鱼怪一行 144 帧有 13824 宽。只挪格子，不改像素：排完逐帧和原图比，差一个像素就报错。
json 原样拷，多写一项 cols（一行几格）。第 k 帧在第 k // cols 行、第 k % cols 列，帧号不变。

顺带把偷东西用的图拷进来：art/items 的小图标、art/steal 里同名的大图、每个摊主一个文件夹的半身像。
拷哪些：章鱼怪 → art/octo；data/world.json 的 patrols / residents 里 who 写到的人、所有 sand_* → art/patrol/<名字>。
有 <名>_素.png 的（每人两张图）一起拷，格子排得一样。
名字带 _old 的是谷底还在用的旧人形（豆子、缸婆），等谷底的人也换了就删。
巡逻的人 json 里要有 eyes（格式见 scripts/patrol_look.gd）。"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / "art" / "characters"
MAX = 2048


def pack(name, out):
    im = Image.open(SRC / name / f"{name}.png").convert("RGBA")
    book = json.loads((SRC / name / f"{name}.json").read_text())
    w, h = book["frame"]
    was = book.get("cols", im.width // w)
    n = book.get("count", was * (im.height // h))
    if im.width != was * w or im.height % h or n > was * (im.height // h):
        sys.exit(f"{name}.png 和 json 对不上：{im.size}，{was} 列 {w}×{h}，{n} 帧")
    old = [im.crop((k % was * w, k // was * h, k % was * w + w, k // was * h + h)) for k in range(n)]
    # 排得尽量方，一行不超过 MAX
    cols = min(n, MAX // w, max(1, round((n * h / w) ** 0.5)))
    rows = -(-n // cols)
    sheet = Image.new("RGBA", (cols * w, rows * h))
    cell = lambda k: (k % cols * w, k // cols * h)
    for k in range(n):
        sheet.paste(old[k], cell(k))
    assert max(sheet.size) <= 4096, sheet.size
    book.update(cols=cols, count=n)
    if name != "octo":
        book["tops"] = [(c.getbbox() or (0, 0))[1] for c in old]        # 每帧头顶在第几行，头上的记号放这上面
        if len(book.get("eyes", [])) != n:
            sys.exit(f"{name}.json 的 eyes 要每帧一条（{n} 条），现在有 {len(book.get('eyes', []))} 条")
        book.setdefault("look", [0] * n)
        if not name.startswith("empire_"):                              # 警察的动作名自己就全，不用接
            extra_anims(book["anims"], book["eyes"], book["look"])
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / f"{name}.png")
    (out / f"{name}.json").write_text(json.dumps(book, ensure_ascii=False, indent=1))
    again = Image.open(out / f"{name}.png").convert("RGBA")
    for k in range(n):
        x, y = cell(k)
        if again.crop((x, y, x + w, y + h)).tobytes() != old[k].tobytes():
            sys.exit(f"{name} 第 {k} 帧排完不一样")
    print(f"{name}: {n} 帧 {im.size} → {sheet.size}，逐帧和原图一样")
    plain = SRC / name / f"{name}_素.png"                                # 没画逆光的那张：格子一样排，开着太阳光的地方用它（scripts/patrol_look.gd）
    if plain.exists():
        p = Image.open(plain).convert("RGBA")
        if p.size != im.size or p.getchannel("A").tobytes() != im.getchannel("A").tobytes():
            sys.exit(f"{name}_素.png 的外形和 {name}.png 不一样，走过没填光的地方会闪")
        two = Image.new("RGBA", sheet.size)
        for k in range(n):
            two.paste(p.crop((k % was * w, k // was * h, k % was * w + w, k // was * h + h)), cell(k))
        two.save(out / f"{name}_素.png")
    else:
        (out / f"{name}_素.png").unlink(missing_ok=True)


def extra_anims(a, eyes, look):
    """把画好的动作接成 patrol.gd 要的几段（只重排帧号，不画新的）。"""
    f = lambda k: a[k]["frames"]
    if {"knocked", "stunned", "recover"} <= a.keys():                   # 弹开 → 晕 → 爬起来，正好 1.6 秒
        n = 16 - len(f("knocked")) - len(f("recover"))
        a["stunned"] = {"frames": f("knocked") + (f("stunned") * 3)[:n] + f("recover"), "loop": False}
    back = [k for k in f("watch") if eyes[k] and look[k] == 180] if "watch" in a else []
    if back:                                                            # 站岗的人：身子不动只转头，从 watch 里拆出「看身后」和「转到一半」
        a["idle_back"] = {"frames": back[:12], "loop": True}
        a["turn"] = {"frames": [k for k in f("watch") if eyes[k] is None][:1], "loop": True}
    if "sit_down" in a:                                                 # 打瞌睡的人：watch 是「抬头 → 看 → 又睡」一整段，看多久由 patrol_rules 定
        whole = f("watch")
        a["watch"] = {"frames": [k for k in whole if eyes[k]], "loop": True}
        a["doze"] = {"frames": [k for k in whole if eyes[k] is None], "loop": False}
        a["notice_up"] = {"frames": [f("walk")[0]], "loop": True}       # 站着的时候（走回去的路上）看见
        a["alert_up"] = {"frames": [f("alert")[-1]], "loop": True}


# 角色出图工具可以只调用 pack() 同步自己的图集。
if __name__ == "__main__":
    pack("octo", ROOT / "art/octo")
    world = json.loads((ROOT / "data/world.json").read_text())
    folk = {p["who"] for planet in world["planets"].values() for p in planet.get("patrols", []) + planet.get("residents", [])}
    folk |= {j.parent.name for j in SRC.glob("sand_*/sand_*.json") if j.stem == j.parent.name}
    folk |= {j.parent.name for j in SRC.glob("empire_*/empire_*.json") if j.stem == j.parent.name and json.loads(j.read_text()).get("anims", {}).keys() & {"notice", "wave"}}
    for who in sorted(folk):
        if not (SRC / who / f"{who}.json").exists() and (ROOT / "art/patrol" / who / f"{who}.json").exists():
            print(f"{who}: " + ("谷底留着用的旧样子（陶瓦镇已经换成外星居民），只存在新工程里" if who.endswith("_old") else "还没有正式图，先用 tools/taowa_build.py 出的色块"))
            continue
        pack(who, ROOT / "art/patrol" / who)
        if (SRC / who / "props.json").exists():                             # 他坐的凳子、桌子，单独的图
            for f in ["props.json", *(k + ".png" for k in json.loads((SRC / who / "props.json").read_text()) if k[0] != "_")]:
                (ROOT / "art/patrol" / who / f).write_bytes((SRC / who / f).read_bytes())

    ART = ROOT.parent / "art"
    want = [p for p in sorted((ART / "items").glob("*.png"))]
    want += [ART / "steal" / f"item_{p.stem}.png" for p in want]
    want += sorted((ART / "steal").glob("*/portrait_*.png"))
    for p in want:
        to = ROOT / "art" / p.relative_to(ART)
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(p.read_bytes())
    print(f"偷东西用的图：{len(want)} 张")
