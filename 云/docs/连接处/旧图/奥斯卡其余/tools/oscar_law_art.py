"""小奥斯卡 · 法务部。只出本场景叠件，雨城原图、黑衣人和手改清单都保留。"""
from pathlib import Path
import json
import random
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parents[2] / 'AI Oscar'))
from oscarkit.canvas import Canvas, rgba
from oscarkit.light import Light, lit_plane, smooth_noise


def save(c, name):
    dst = ROOT / 'planets/art/oscar/law' / (name+'.png')
    assert dst.relative_to(ROOT).as_posix() not in json.loads((ROOT/'art/手改清单.json').read_text())['files']
    assert set(np.unique(c.a[..., 3])) <= {0, 255}
    dst.parent.mkdir(exist_ok=True, parents=True)
    c.save(dst)


def plane(c, mask, color, x, y, radius):
    lit_plane(mask, rgba(color)[:3], lights=[Light(x, y, radius*.55, radius=radius)],
              noise=smooth_noise(c.h,c.w,41,13,17), noise_amp=.68, step=.032, out=c.a)


def arcade():
    # 旧铜地铁入口，玻璃顶棚、铸铁柱、往下的暖色台阶。标牌由游戏排字。
    c=Canvas(120,154)
    b=c.rect
    plane(c,b(13,42,106,153),'212839',54,60,45)
    for x in [19,98]:
        b(x,45,x+2,151,'101421')
    for i in range(9):
        y=110+5*i
        x=43-i*3
        b(x,y,119-x,y+4,['463537','3c3031','30282d'][i//3])
        b(x,y,119-x,y,['966447','805a46','594342'][i//3])
        b(x+4,y,x+13,y,'b68459' if i<5 else '896448')
    for flip in range(2):
        c.poly([(8,94),(47,110),(47,114),(8,114)],'101924')
        c.line(12,95,46,110,'927052')
        for x in [17,28,39]:
            b(x,99+(x-17)//2,x+1,149-(x-17),'111925')
        plane(c,b(7,36,17,152),'394451',12,60,52)
        b(9,42,10,140,'606571')
        b(13,44,14,138,'1d2633')
        for y in [39,48,136,142,149]:
            b(5,y,19,y+3,'202432')
            b(6,y,17,y,'80634e')
            b(7,y,10,y,'b99664')
        b(4,151,20,153,'121a25')
        c.poly([(17,53),(45,53),(17,87)],'272d3a')
        c.polyline([(18,77),(23,66),(33,59),(44,56)],'5b5860')
        c.ellipse(16,9,4,8,'1c2633')
        c.ellipse(15,8,2,4,'9c7858')
        c.a=c.a[:,::-1].copy()
    b(1,36,118,43,'1c1f29')
    for i in range(5):
        x=i*24
        c.poly([(x,37),(x+8-3*i,14),(x+28-3*i,14),(x+23,37)],'2c3746')
        c.poly([(x+2,35),(x+9-3*i,16),(x+21-3*i,16),(x+10,35)],'404c57')
        c.line(x+1,35,x+8-3*i,14,'7b8990')
    b(4,40,115,41,'7e624a')
    b(10,13,109,14,'967558')
    b(19,45,100,53,'34333a')
    b(30,47,89,50,'d49154')
    b(34,48,85,49,'ffdda1')
    plane(c,b(9,16,110,37),'242e39',43,10,51)
    b(10,16,109,16,'c0935a')
    b(10,36,109,36,'946a4d')
    for x in [12,107]:
        c.ellipse(x,27,1.6,1.6,'c4a27b')
    # 隧道顶沿灯槽收窄。楼梯两侧往下折的扶手，和入口贴着地。
    for i in range(3):
        x=28+i*7
        v=57+i*15
        c.polyline([(x,v+26),(x,v+9),(x+6,v+2),(x+14,v),(105-x,v),
                    (113-x,v+3),(119-x,v+9),(119-x,v+26)],'192130')
        c.line(x,v+10,x+5,v+3,'52606b')
        b(45+i*4,v+1,74-i*4,v+4,['725546','594744','46393a'][i])
        b(48+i*4,v+1,71-i*4,v+2,['e4b579','ad825a','8b6647'][i])
        b(21+i*4,89+i*5,22+i*4,92+i*5,'c07b4b')
    for x in [26,84]:
        c.line(x,54,x,66,'61483a')
        c.ellipse(x,69,4,6,'906040')
        c.ellipse(x,68,3,4,'d79850')
        c.ellipse(x,67,2,3,'ffde98')
    return c


def dispenser():
    c=Canvas(41,72)
    b=c.rect
    plane(c,b(10,34,30,69),'313745',28,26,25)
    b(11,35,12,67,'4a5261')
    b(7,67,34,70,'252532')
    b(5,69,36,71,'151c29')
    plane(c,b(2,6,38,48),'3c4854',26,15,29)
    b(27,7,37,42,'303340')
    b(31,22,38,41,'252937')
    for i in range(4):
        b(32,29+3*i,37,29+3*i,'14192a')
    b(3,3,37,6,'3c434f')
    b(0,6,40,10,'1d2432')
    b(2,5,37,5,'89878a')
    b(6,13,27,23,'1b2533')
    b(7,14,26,22,'619798')
    for x,z in [(10,3),(15,5),(20,4)]:
        b(x,21-z,x+1,20,'c2e4d2')
    b(31,15,34,19,'df8b43')
    b(5,27,29,31,'151827')
    b(5,27,29,27,'929ba3')
    b(2,42,30,45,'191d29')
    b(3,42,28,42,'657280')
    return c


def folio():
    # 油布卷宗本，留下外圈铜钉、内圈手缝线，中间一根压纸条
    c=Canvas(366,214)
    b=c.rect
    shape=[(0,18),(7,10),(14,10),(18,1),(106,1),(114,10),(356,10),(366,20),(366,205),(358,214),(8,214),(0,207)]
    plane(c,c.poly(shape),'593736',103,12,169)
    c.polyline(shape[:7],'b87955')
    plane(c,b(5,16,360,207),'39313b',145,2,124)
    b(176,17,189,207,'261f2b')
    b(189,18,190,205,'705152')
    for y in [18,204]:
        for x in range(11,352,5):
            b(x,y,x+2,y,'95634e')
    for x in [8,356]:
        for y in range(23,199,5):
            b(x,y,x,y+2,'95634e')
        for y in [19,203]:
            c.ellipse(x,y,4,4,'392735')
            c.ellipse(x,y-1,3,3,'b07a4b')
            b(x-1,y-3,x,y-3,'e9bc75')
    return c


def receipt(old):
    r=random.Random(393)
    c=Canvas(143,136)
    b=c.rect
    ink='956944' if old else '538387'
    plane(c,b(0,0,142,135),'dfbf88' if old else 'c4dad5',57,9,101)
    for x in range(0,143,6):
        for i in range(4):
            for y in range(abs(2-i)):
                c.clear(x+i,y)
                c.clear(x+i,135-y)
    for y in [27,67,97]:
        for x in range(6,136,6):
            b(x,y,x+2,y,ink)
    if old:
        # 雨渍、沿着折痕磨白的纸边
        for x,y in [(9,121),(23,127),(128,5),(107,113)]:
            c.ellipse(x,y,5,3,'ccab77')
            c.ellipse(x+2,y,3,3,'d6b780')
        c.line(3,71,142,68,'e9ce9a')
        c.line(8,72,140,69,'bb925f')
    for i in range(47):
        x,y=r.randint(8,125), r.randint(5,125)
        b(x,y,x+r.randint(0,2),y,'d5b482' if old else 'b2cbc7')
    x=8 if old else 24
    for i in range(28):
        w=r.choice([1,1,2,3])
        b(x,121,x+w-1,129,ink)
        x+=w+r.choice([1,1,2])
    # 左右票边同一接收机冲出的三道不等距半孔，贴紧时共用一条缝
    side=143 if old else 0
    for y,rad in [(34,5),(53,4),(108,6)]:
        c.ellipse(side,y,rad+2,rad+2,ink)
        c.ellipse(side,y,rad,rad,(0,0,0,0))
    return c


def case():
    c=Canvas(37,33)
    b=c.rect
    b(5,5,31,27,'945336')
    b(7,3,29,10,'deb273')
    b(9,2,30,6,'f0d59f')
    b(4,7,34,12,'ac6847')
    b(17,0,26,9,'5b3027')
    b(19,2,24,5,'272439')
    b(18,0,25,0,'e4ae6b')
    b(7,0,18,13,'fff1c4')
    b(8,1,17,11,'987a61')
    c.ellipse(13,6,3,4,'3b3441')
    b(9,8,16,11,'3e343b')
    b(10,4,16,4,'1b2129')
    c.put(12,6,'fcd592')
    plane(c,b(2,10,35,30),'763f2c',13,5,16)
    b(3,10,34,11,'dc9359')
    c.poly([(3,12),(35,12),(31,20),(9,20)],'a35736')
    b(7,20,32,21,'69332b')
    b(17,17,21,22,'55302a')
    b(18,17,20,20,'e5a860')
    b(18,17,20,17,'ffda8c')
    for x in [4,31]:
        b(x,27,x+1,29,'bc8256')
        c.put(x,27,'e9ab61')
    return c


if __name__=='__main__':
    for name,item in [('metro',arcade()),('dispenser',dispenser()),('folio',folio()),('old',receipt(True)),
                      ('new',receipt(False)),('file',case())]:
        save(item,name)
