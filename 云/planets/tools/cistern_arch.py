"""小奥斯卡 · 水窖后门。两面共用一圈湿砂岩，末格是井架上同样的滴水牌。门板和手的位置沿用原画。"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/cistern_arch.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(80, 64)
# 向右上借灯光。灰泥、缝里的锈和水迹，比木门暗一档。
dark, cut, rust, clay, dry, sun, hot = "301819", "492223", "65352c", "834635", "a66345", "c5895b", "ecc18a"
c.poly([(5,61),(6,55),(9,52),(8,32),(10,30),(10,22),(14,15),(21,10),
        (29,8),(38,10),(46,16),(50,24),(50,52),(54,57),(54,61)],dark)
for side in [-1,1]:
    def xy(x,y):
        return 30 + x*side, y
    def shape(pts, col):
        c.poly([xy(x,y) for x,y in pts],col)
    def stroke(pts, col):
        c.polyline([xy(x,y) for x,y in pts],col)
    light, mid, shade = (sun, dry, clay) if side==1 else (dry, clay, rust)
    # 错缝石墩。底下几块被井水泡黑。
    for i,(a,b,l,r) in enumerate([(31,40,14,20),(41,47,15,19),(48,56,14,20),(57,60,13,23)]):
        if side==-1 and i in (1,2): a,b = (41,50) if i==1 else (51,56)
        shape([(l,a),(r-1,a),(r,a+1),(r,b-1),(r-1,b),(l,b)],cut)
        shape([(l+1,a),(r-1,a),(r,a+1),(r,b-2),(r-2,b-2),(r-3,b-1),(l+1,b-1)],shade if i<2 else rust)
        stroke([(l+1,a),(r-1,a),(r,a+1),(r,a+2)],mid if i<2 else clay)
        if i==1: stroke([(r-1,a),(r,a+1)],light)
    shape([(13,30),(13,27),(21,27),(21,29),(20,30)],rust)
    stroke([(14,27),(21,27),(21,28)],light)
    stroke([(16,28),(19,28)],mid)
    # 拱顶。每块单独缺角、压暗下缘和露出朝外的一面。
    for edge, inner, worn in [
        ([(13,26),(12,21),(18,18),(20,22),(20,26)],[(14,24),(13,21),(18,19),(20,22),(18,22),(17,25)],[(14,21),(17,19)]),
        ([(12,20),(8,16),(11,11),(14,12),(17,17)],[(12,18),(9,16),(11,11),(14,12),(16,16),(13,16)],[(12,11),(14,12),(16,15)]),
        ([(7,16),(1,14),(3,7),(10,10)],[(7,14),(3,12),(4,8),(10,10)],[(5,8),(9,10)])]:
        shape(edge,shade)
        shape(inner,mid)
        stroke(worn,light)
    stroke([(18,52),(19,52),(19,50)],clay)
    stroke([(15,33),(16,34),(16,36)],cut)
    stroke([(19,31),(20,31),(20,35)],shade)
c.line(46,27,50,27,hot)
c.line(48,19,49,21,sun)
c.line(24,8,26,7,sun)
c.poly([(22,6),(38,6),(36,17),(34,19),(26,19),(24,17)],cut)
c.poly([(23,6),(37,6),(35,15),(32,17),(25,16)],dry)
c.line(24,6,36,6,sun)
c.line(31,6,36,6,hot)
# 旧铜牌里嵌一滴釉，边缘留出金属的厚度
sign = [
    ".rrrrrrrrrrr.",
    "rdsssyyyyyysr",
    "rdkkkkkkkkksr",
    "rdkkkkakkkkdr",
    "rdkkkaabkkkdr",
    "rdkkawabbkkdr",
    "rdkkwaabbkkdr",
    "rdkkbaabbkkdr",
    "rdkkkbbbkkkdr",
    "krdskkkkksdrk",
    ".krdsssssdrk.",
    "..kkrrrrrkk..",
]
colors = dict(k="352321",r=rust,d=dry,s=sun,y=hot,a="aedfc3",w="ffefbc",b="508e86")
for x0,y0 in [(24,7),(64,2)]:
    for y,row in enumerate(sign,y0):
        for x,p in enumerate(row,x0):
            if p != ".": c.rect(x,y,x,y,colors[p])
c.save(dst)
