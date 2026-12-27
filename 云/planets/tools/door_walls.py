"""装图.sh 里跟在 装门.py 后头跑。装门.py 的门洞是贴在它自己存的「原墙」（云/art/sand_town/门/原墙/）上的，房子的前墙后来重画过，就会让那张旧墙盖回去。
这儿把门洞改过的那几格拿出来，贴到现在的前墙上。轮廓照原墙那张（压进地里的几行、被桥挡住的已经切掉了）。
前墙没重画过的不动；门那边已经整面照新墙重画了的（淘渠人家）用它的；轮廓差太多的不敢贴，停下来喊人。"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image
import fresh
import jishi_art as ji
import moved
ROOT = Path(__file__).resolve().parents[1]
DOOR = moved.ART / "门"
def read(p): return np.array(Image.open(p).convert("RGBA"))

done, bad = [], []
for blk, h in fresh.houses():
    cut, was = DOOR / "成品/前墙" / f"{blk}_{h}.png", DOOR / "原墙" / f"{blk}_{h}.png"
    if not cut.exists() or not was.exists(): continue
    src = moved.moved(moved.ART / "沙漠房子/成品" / fresh.FOLDER.get((blk, h), h) / "前墙.png")
    im = Image.open(src).convert("RGBA")
    if blk in ji.RECT:
        at = fresh.FRESH[blk]["houses"][h]["at"]; im = ji.under(im, [at[i] + ji.RECT[blk][i] for i in (0, 1)])
    new, old, door = np.array(im), read(was), read(cut)
    if new.shape == old.shape and (new == old).all(): continue
    m = (door != old).any(-1); solid = old[..., 3] > 0
    if m.sum() > solid.sum() / 2: continue
    if new.shape != old.shape or ((new[..., 3] > 0) != solid).sum() > solid.sum() * .05: bad.append(f"{blk}/{h} 的轮廓和 门/原墙 里那张不一样，门洞没敢贴"); continue
    raw = read(moved.ART / "沙漠房子/成品" / fresh.FOLDER.get((blk, h), h) / "前墙.png")
    gone = solid & (new[..., 3] == 0)
    if raw.shape == new.shape: gone &= raw[..., 3] == 0      # 原画上有、拆走了的（吊篮）归 hang.gd 画，后头本来就是空的，别填回去
    new[gone] = old[gone]; new[~solid] = 0; new[m] = door[m]
    Image.fromarray(new).save(ROOT / "art/newlook/areas" / blk / "houses" / h / "前墙.png"); done.append(f"{blk}/{h}（门洞 {m.sum()} 格）")
print("门洞贴到重画过的前墙上：" + ("、".join(done) or "没有"))
if bad: print("\n".join(bad)); sys.exit(1)
# 两块活板的贴片四边带着一圈路面，是从旧路面上剪的：盖上去把 sand-land 后来补的石缝压没了，照新路面贴回来。贴片里的门和路面现在一格不差，只有石缝那几十格不同
for b, (x, y), n in (("sand_ji_s2", (340, 581), "活板二"), ("sand_ji_s3", (695, 554), "活板三")):
    p = ROOT / "art/newlook/areas" / b / "main.png"; road, now = (np.array(Image.open(q).convert("RGBA")) for q in (moved.stone(b, "main"), p)); h, w = np.array(Image.open(moved.held(moved.ART / f"门/井口/{n}.png"))).shape[:2]
    a, c = road[y:y + h, x:x + w], now[y:y + h, x:x + w]; k = int((a != c).any(-1).sum()); assert k <= 120, (n, k)
    if k: c[:] = a; Image.fromarray(now).save(p); print(f"{n}：石缝补回 {k} 格")
