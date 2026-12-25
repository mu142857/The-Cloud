"""踩上去会动的东西（scripts/hang.gd 画）从原图里拆走以后，剩下的那张在 云/art/sand_town/踩上去会动/<区>/抠好的/ 里，路径和原图在 art/sand_town/ 底下的一样。
newlook_art.py 拷图、hang_town.py 看图时都从这儿问。零件（件.json）没拷进游戏的区照旧用原图，不然梯子会凭空不见。集市的不在这儿，在 jishi_art.py。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT.parent / "云/art/sand_town"
REGIONS = ("暗渠", "陶瓦镇")
HOME = {"茶铺_gang": ("sand_qu_s2", "gang"), "mian": ("sand_huaishu", "mian")}      # 房子的文件夹 → 在哪一块、叫什么


def moved(src):
    p = Path(src).resolve()
    if not p.is_relative_to(ART.resolve()): return src
    for r in REGIONS:
        q = ART / "踩上去会动" / r / "抠好的" / p.relative_to(ART.resolve())
        if q.exists() and (ROOT / "art/newlook/踩上去会动" / r / "件.json").exists(): return q
    return src


def every():
    """(拆过的图, 哪一块, 在 art/newlook/areas/<块>/ 里叫什么)"""
    for r in REGIONS:
        for f in sorted((ART / "踩上去会动" / r / "抠好的").rglob("*.png")):
            q = f.relative_to(ART / "踩上去会动" / r / "抠好的").parts
            if q[0] == "沙漠房子": b, h = HOME[q[-2]]; yield f, b, f"houses/{h}/{f.stem}"
            elif "小物件" in q: yield f, "sand_huaishu", f"props/{f.stem}"
            else: yield f, "sand_huaishu" if q[1] == "槐树下" else q[2], f.stem
