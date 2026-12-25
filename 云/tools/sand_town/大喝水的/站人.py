"""残骸上站着主角：低处、中间、东头陡坡。主角用 art/sand_town/主角/_design/hero_sim.py，触手自己踩地。python3 -B 站人.py"""
import sys; sys.path.insert(0,'tools/sand_town/大喝水的'); sys.path.insert(0,'art/sand_town/主角/_design')
import 动 as A, 画 as D, json, numpy as np, math
from hero_sim import Hero, CO
from PIL import Image
d=A.动
读=lambda n:np.array(Image.open(d/n)); 末=A.读段('崩')[17]; J=json.load(open(d/'残骸.json'))['上沿']; xs,ys=zip(*J)
线=lambda x: float(np.interp(x,xs,ys)) if xs[0]<=x<=xs[-1] else float(D.踏(x))
def 屏(x,镜,布=True,朝=1):
    o=D.井(镜).copy(); D.放(o,D.石头(),4446-30,-1483-41,镜); D.放(o,末['后'],D.X0,D.Y0,镜); D.放(o,D.水图('停',2),*D.水原点,镜); D.放(o,读('残骸_身.png'),D.X0,D.Y0,镜); D.放(o,读('残骸_泄.png'),*D.泄原点,镜); D.放(o,末['板'],D.X0,D.Y0,镜)
    h=Hero(lambda a,b:b>=线(a),x,线(x)-1,朝); [h.step(1/60) for _ in range(150)]; im=h.paint(1/60); im=im if im is not None else h.im
    D.放(o,np.array(im),h.px-CO[0],h.py-CO[1],镜); D.放(o,读('残骸_前.png'),D.X0,D.Y0,镜); 布 and D.放(o,读('残骸_晾布.png'),D.X0,D.Y0,镜); return o.convert('RGB')
W=Image.new('RGB',(3*484,3*270+8+0),(247,232,212)); 近=Image.new('RGB',(3*604,604),(247,232,212)); 全=Image.new('RGB',(964,3*544),(247,232,212))
for k,(x,镜,b,f) in enumerate(((4546,(4430,-1640),False,1),(4640,(4430,-1640),True,1),(4712,(4500,-1690),True,1))):
    o=屏(x,镜,b,f); 全.paste(D.倍(o,2),(0,k*544)); cx,cy=x-镜[0],round(线(x))-镜[1]; 近.paste(D.倍(o.crop((cx-60,cy-75,cx+60,cy+45)),5),(k*604,0))
全.save(A.动.parent / '静图/7_残骸_三个位置_2倍.png'); 近.save(A.动.parent / '静图/7_残骸_三个位置_近看_5倍.png')
