"""镇西货台。釉陶盖和从陶罐底下探出来的触手，原大 1:1。"""
from pathlib import Path
import json
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / "AI Oscar"))
from oscarkit.canvas import Canvas

dst = ROOT / "planets/art/newlook/west/lid.png"
assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT / "art/手改清单.json").read_text())["files"]
c = Canvas(48, 64)
# 青釉碟盖，暖边在右上。末帧翻身后落地，保持圆弧和釉线。
for n in range(4):
    y = n*16
    b = lambda x,dy,w,h,color: c.rect(x,dy+y,x+w-1,dy+y+h-1,color)
    if n==0:
        b(5,11,14,3,"512630")
        b(3,9,18,3,"774032")
        b(5,8,14,3,"1c4046")
        b(7,7,10,2,"387474")
        b(11,5,3,3,"613332")
        b(10,3,5,3,"a96039")
        b(11,3,4,1,"ffd387")
        b(13,4,2,1,"e29d4d")
        b(8,8,9,1,"69a59a")
        b(14,8,3,1,"b6dbb5")
        b(5,9,14,1,"377471")
        b(15,9,4,1,"8ac6af")
        b(3,10,18,1,"649b88")
        b(16,10,5,1,"ffe09c")
        b(4,12,16,1,"d18a51")
    elif n==1:
        for x in range(7,17):
            b(x,x-4,4,3,"693131")
            b(x,x-5,2,3,"285556")
            b(x+2,x-4,2,2,"dfa466")
            b(x,x-5,2,1,"a3d9c4")
        b(7,7,4,3,"215354")
        b(6,8,3,3,"d58d4d")
        b(6,8,2,1,"ffe5a1")
    elif n==2:
        b(10,0,5,16,"692f29")
        b(9,1,4,14,"214852")
        b(10,2,2,11,"59958c")
        b(13,1,1,13,"e8a761")
        b(6,6,4,4,"8c5438")
        b(6,6,3,1,"ffdd9a")
    else:
        c.a[48:, :24] = c.a[16:32, :24][::-1].copy()
    # 触手藏在物件下，弹开后缩回。亮面用主角皮肤的陶红。
    pts = [(46,13),(39,13),(34,12),(31,10-n),(30-n,8-n),(31-n,6-n)]
    for j in range(len(pts)-1):
        x0,y0=pts[j]
        x1,y1=pts[j+1]
        for k in range(8):
            x=round(x0+(x1-x0)*k/8)
            v=round(y0+(y1-y0)*k/8)
            d=3 if j<2 else 2 if j<4 else 1
            b(x,v-d,1,d+2,"702938")
            b(x,v-d,1,d,"b64f37")
            b(x,v-d,1,1,"e28653")
    for x,v in [(34,13),(31,12-n),(29-n,9-n)]: b(x,v,2,1,"ffc17d")
assert set(np.unique(c.a[...,3])) == {0,255}
c.save(dst)
