"""老瘪的铜铃，梁下两道活结。12x8 四格，照铜铃的左侧板缝光。"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/junk/活结.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT/"art/手改清单.json").read_text())["files"]
ink=dict(k="3b211d", b="82442b", o="b46936", a="df9955", y="face8a", w="fff5ba")
poses=[
    ["..bb..bboo..", ".ayoaayo.ao.", ".yb.byob.bo.", ".baoaooboo..", "..kkobk.k...", "...ob.......", "...b........"],
    ["..ob...boo..", ".yoaaaao.ao.", ".b.bbybb.bo.", "..bbob.oo...", "...ab.......", "...b........"],
    ["........oao.", "...byayao.bo", "..aoob.bb.b.", "..y..b..oo..", "..o.........", "..b........."],
    ["..........b.", "....bo.oaao.", "...yaaoobb..", "..ab.b......", "..o.........", ".b.........."],
]
c=Canvas(48,8)
for i,frame in enumerate(poses):
    for j,row in enumerate(frame):
        for x,k in enumerate(row):
            if k!=".": c.rect(i*12+x,j,i*12+x,j,ink[k])
c.save(dst)
