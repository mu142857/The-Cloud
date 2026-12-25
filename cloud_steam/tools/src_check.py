#!/usr/bin/env python3
"""源图和游戏里的图对不对得上：python3 -B tools/src_check.py [存成.md]。约一分钟，不开 Godot。
做法：把出图的几支脚本照次序再跑一遍，记下每支读了 云/art/sand_town 里哪些图。
  一、跑完游戏里的图变了 = 游戏里原来那张过期了（跑完这一遍就已经是新的，还要 --import）
  二、镇和暗渠的地面、房子、小物件，直接拿源图一个像素一个像素比
  三、源图文件夹里没有一支脚本读过的图：画了没接的，或者只是样张
出图脚本改了读法，这里不用改；多了一支脚本就加进 RUN。"""
import hashlib, json, subprocess, sys
from collections import defaultdict
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ART = (ROOT / "../云/art/sand_town").resolve()
RUN = ["lianggou_make.py", "lianggou_dusk.py", "newlook_art.py", "jing_make.py", "anqu_new.py", "touch_make.py --逆光", "sun_bake.py"]
GAME = ["art/newlook", "art/jing", "art/sun", "data/maps", "art/touch"]
LOOK = ["逆光", "沙漠房子/成品", "凉沟", "前景/样张/件", "背景"]                       # 该进游戏的源图放在这几处
PEEK = ("预览", "样张", "_4倍", "4倍", "整块", "打磨", "改前", "对照", "拼", "_动图", "倍", "看图", "全镇", "草稿", "旧")      # 名字里有这些的是给人看的
WHY = [                                                  # 没接也对的：[路径里有这个, 为什么]，从上往下先对上哪条算哪条
    ("凉沟/补前_原图", "改前的底稿"),
    ("前景/样张/件", "会晃的前景的静止图：游戏读同名的 _动（七格），不会晃的都接了"),
    ("背景/集市重画", "集市背景的历次草稿"),
    ("成品/集市/房_", "集市十一栋房子的整张：游戏用各自文件夹里拆开的五张"),
    ("逆光/小东西", "能变的小东西：等点头"), 
    ("挡光", "光照用的中间图，烘光没用到"), ("平地", "data/sun/taowa.json 没登记这三块的平地（登记了人才有长影子），归 sand-light"), ("窑棚顶", "给 sand-land 贴进 lower 的"),
    ("8b_小东西", "整层的小东西，已经拆成一件件接了"), ("秤砣绳", "绳子是代码画的"), ("筐/空筐", "拆成后壁、前沿两张用"), ("标杆_镇里/件/染布", "换成 成品/晒场染布 了"),
    ("逆光/沙漠房子", "成品/ 的旧拷贝，游戏只认 成品/。把关/拼屏.py 还先读这里，会拼出旧房子"), ("逆光/gang", "成品/ 的旧拷贝"), ("磨前_", "改前的底稿"), ("/原", "改前的底稿"), ("_只有罐架", "中间稿"),
    ("逆光/小物件", "屋里的东西/ 里有新的，用新的"), ("sand_yaopo/touch", "和 标杆_碎瓦坡/件 是同一批，用那边的"), ("逆光/标杆_", "换成 成品/后层 或者新画面不要了"), ("东头_接长", "凉沟接上以后不用了"),
    ("sand_ganji/背景", "旧的天，换成 背景/天 了"), ("背景/逆光", "旧的天，换成 背景/天 了"), ("背景/新天", "天的样张，定稿在 背景/天"), ("背景/_preview", "样张"), ("背景/天", "样张"), ("背景", "第一版背景"), ("暗渠/sand_qu_", "隔壁那块有同名的，位置.json 登记的是隔壁那张"), ("逆光", "整屏样张")]
HOOK = """
import sys, runpy, pathlib, builtins
from PIL import Image
log = open(sys.argv[1], 'a'); art = sys.argv[2]; sys.argv = sys.argv[3:]
def note(p):
    try: q = str(pathlib.Path(p).resolve())
    except TypeError: return
    if q.startswith(art) and q.endswith('.png'): log.write(q + '\\n')
o, r = Image.open, pathlib.Path.read_bytes
def op(f, *a, **k): note(f); return o(f, *a, **k)
def rb(s): note(s); return r(s)
Image.open = op; pathlib.Path.read_bytes = rb
sys.path.insert(0, str(pathlib.Path(sys.argv[0]).parent)); runpy.run_path(sys.argv[0], run_name='__main__')
"""


def prints():
    return {str(p.relative_to(ROOT)): hashlib.md5(Image.open(p).convert("RGBA").tobytes() if p.suffix == ".png" else p.read_bytes()).hexdigest()
            for g in GAME for p in (ROOT / g).rglob("*") if p.suffix in (".png", ".json")}


def direct():
    """不靠出图脚本，直接比：[(游戏里的, 说明)]，和比过几张"""
    sys.path.insert(0, str(ROOT / "tools"))
    import fresh
    import jishi_art as ji
    bad, n = [], 0
    where = {i: f.parent / f"props/{i}.png" for f in sorted((ART / "逆光/暗渠").glob("sand_qu_*/位置.json")) for i in json.loads(f.read_text())["props"]}      # 同名的有两张时，登记过的那张才算
    same = lambda a, b: Image.open(a).size == Image.open(b).size and Image.open(a).convert("RGBA").tobytes() == Image.open(b).convert("RGBA").tobytes()
    for p in sorted((ROOT / "art/newlook/areas").rglob("*.png")):
        q = p.relative_to(ROOT / "art/newlook/areas"); blk = q.parts[0]
        if blk in fresh.MORE: continue                      # 凉沟是几层压成一张的，归「一」
        fair = blk in ji.RECT                              # 集市：图过了一道手（jishi_art.py），照同样的手法过一遍再比
        if q.parts[1] == "houses": src = [ART / "沙漠房子/成品" / fresh.FOLDER.get((blk, q.parts[2]), q.parts[2]) / q.name]
        elif q.parts[1] == "props" and fair and q.stem in ji.LITTLE: src = [ji.SMALL / q.name]
        elif q.parts[1] == "props" and fair and (ji.THINGS / f"{ji.SAME.get(q.stem, q.stem)}.png").exists(): src = [ji.THINGS / f"{ji.SAME.get(q.stem, q.stem)}.png"]
        elif q.parts[1] == "props": src = [ART / "沙漠房子/成品/屋里的东西" / q.name, *([where[q.stem]] if q.stem in where else []), ART / "逆光/小物件" / q.name, *sorted((ART / "逆光").glob(f"*/{blk}/props/{q.name}")), ART / "逆光/槐树下/props" / q.name]
        else: src = [*sorted((ART / "逆光").glob(f"*/{blk}/{q.name}")), *([ART / "逆光/槐树下" / q.name] if blk == "sand_huaishu" else []), ART / "逆光/标杆_碎瓦坡" / q.name]
        src = [s for s in src if s.exists()]; n += 1
        if not src: bad.append((q, "找不到源图"))
        elif fair and q.name == "main.png": bad += [(q, "和源图不一样")] * (Image.open(p).convert("RGBA").tobytes() != ji.flat(blk).tobytes())
        elif fair and q.parts[1] == "houses": bad += [(q, f"和 {src[0].relative_to(ART)} 不一样")] * (Image.open(p).convert("RGBA").tobytes() != ji.under(Image.open(src[0]), json.loads((src[0].parent / "说明.json").read_text())["at"]).tobytes())
        elif not same(p, src[0]): bad.append((q, f"和 {src[0].relative_to(ART)} 不一样" + ("（故意的：梯子接长了两格）" if q.stem == "瓦匠家靠墙的长梯" else "")))
    return bad, n


def main():
    log = ROOT / ".src_check.log"; log.write_text(""); was, out, fail = prints(), [], []
    try:
        for r in RUN:
            name, *more = r.split()
            q = subprocess.run([sys.executable, "-B", "-c", HOOK, str(log), str(ART), str(ROOT / "tools" / name), *more], cwd=ROOT, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            if q.returncode: fail.append(f"{r} 出错：{(q.stderr or q.stdout).strip()[-400:]}")
        read = set(log.read_text().splitlines())
    finally: log.unlink()
    now = prints()
    moved = [f"{k}（{'新多出来' if k not in was else '没有了' if k not in now else '换了'}）" for k in sorted(was.keys() | now.keys()) if was.get(k) != now.get(k)]
    bad, n = direct()
    left, peek = defaultdict(list), 0
    for d in LOOK:
        for p in sorted((ART / d).rglob("*.png")):
            if str(p) in read: continue
            r = p.relative_to(ART)
            if any(w in part for part in p.relative_to(ART / d).parts for w in PEEK): peek += 1; continue
            left[next((why for key, why in WHY if key in str(r)), "【说不清为什么没接】")].append(f"{r.parent}/{p.stem}")
    out += ["# 源图和游戏里的图对不对得上", "", f"`python3 -B tools/src_check.py` 出的。脚本一共读了 {len(read)} 张源图。", ""]
    if fail: out += ["## 有脚本没跑通", "", *("- " + f for f in fail), ""]
    out += ["## 一、游戏里过期的", "", *(["- " + m for m in moved] or ["没有：出图脚本再跑一遍，一张都没变。"]), ""]
    out += ["## 二、直接一张张比", "", f"镇和暗渠比过 {n} 张。", *([f"- {q}：{why}" for q, why in bad] or ["全都一样。"]), ""]
    out += ["## 三、源图画了、没有脚本读过的", "", f"给人看的样张、预览另有 {peek} 张，不算在内。", "", *(f"- {d}：{len(v)} 张。{'、'.join(v if d[0] == '【' else sorted({str(Path(x).parent) for x in v}))}" for d, v in sorted(left.items(), key=lambda q: (q[0][0] != "【", -len(q[1])))), ""]
    text = "\n".join(out)
    if len(sys.argv) > 1: Path(sys.argv[1]).write_text(text)
    print(text)
    sys.exit(bool(fail or moved or left.get("【说不清为什么没接】") or [b for b in bad if "故意" not in b[1]]))


if __name__ == "__main__": main()
