"""把三处堵着的路出成图：python3 -B 堵路_出.py
出到 待审/堵路/<哪处>/：拍/ 每一拍每一层一张；零件/ 拆开的单件；件.json 写每张贴在哪（镇坐标，左上角）、画在哪一层、横档的 y。"""
import json,shutil
from pathlib import Path
from 堵路件 import *
import 堵路_阶 as 阶, 堵路_梯 as 梯, 堵路_土 as 土
家=Path(__file__).resolve().parents[3]/'art/sand_town/沙漠房子/待审/堵路'
def 单(件,角=0.,亮=0.,r=60):
    """一个单件：图，和它的 (0,0)（底边正中）落在图里哪一格"""
    p=纸(-r,-r,r,r); p.贴(件,0,0,角,亮); im,x,y=p.裁(); return im,[-x,-y]
def 写(名,flag,拍,层,零件,多):
    d=家/名; shutil.rmtree(d,ignore_errors=True); (d/'拍').mkdir(parents=True); (d/'零件').mkdir(); J=dict(说明='坐标是镇坐标，左上角；层 = data/locks 里的 layers。零件的“脚”是底边正中在图里的哪一格，按它对位置',flag=flag,拍={},零件={},**多); 面积=0
    for n,f in 拍:
        r=f(); r=r if isinstance(r,tuple) else (r,); J['拍'][n]=[]
        for i,p in enumerate(r):
            im,x,y=p.裁(); 面积+=im.width*im.height; g=f'拍/{n}_{层[i][0]}.png'; im.save(d/g,optimize=True); J['拍'][n].append(dict(图=g,层=层[i][1],at=[x,y],大=list(im.size)))
    零面=0
    for n,(im,a) in 零件.items(): 零面+=im.width*im.height; im.save(d/f'零件/{n}.png',optimize=True); J['零件'][n]=dict(图=f'零件/{n}.png',脚=[int(v) for v in a],大=list(im.size))
    (d/'件.json').write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n'); print(名,len(拍),'拍',面积,'格；零件',len(零件),'件',零面,'格')
def 层图(f,*a):
    p=纸(*f); a[0](p,*a[1:]); im,x,y=p.裁(); return im,(-x,-y)          # 整件的：“脚”取负就是它的左上角
灰们={f'灰_{s}{"亮" if l else ""}_{k}':单(灰(k,s,w,l)) for s,w,l in ((4,26,False),(6,34,True)) for k in range(4)}
if __name__=='__main__':
    Z={}
    for k,sd in (('瓦',2),('瓦',5),('砖',1),('立',7),('矮',4),('小',6)):
        for a in (0,15,30,43,60,90): Z[f'坯_{k}{sd}_歪{a:02d}']=单(阶.类[k](sd),a)
    for i in range(3):
        for a in (0,40,80,130): Z[f'瓦片{i}_转{a:03d}']=单(一片(i+1,i==2),a)
    for i in range(5): Z[f'碎块{i}']=单(碎块(i+1,3+i*.8))
    for a in range(0,360,45): Z[f'楔子_转{a:03d}']=单(阶.楔件,a)
    for a in (0,20,43,65,90): Z[f'挡板_歪{a:02d}']=单(木杆(37,7,11,v=3.3),a)
    写('1_大台阶','goods_stairs',阶.全,[('后','upper'),('前','top'),('地上','top')],Z|灰们,dict(滑板面='x=632+0.731s, y=220-0.682s（s 往上为正），歪 43 度；0 是挡板那儿',短桩=[688,181]))
    T=梯.X; Z={}
    for n in range(7,1,-1):
        for a in (-8,8):
            p=纸(-40,-10,40,60); 梯.捆(p,0,0,n,a,False,.8); im,x,y=p.裁(); Z[f'捆_厚{n}_转{a:+d}']=(im,(-x,-y))
    p=纸(-40,-20,40,60); 梯.捆(p,0,0,7,2.5); im,x,y=p.裁(); Z['捆_扎着']=(im,(-x,-y))
    p=纸(*梯.框); 梯.台口(p); 梯.梯(p); Z['整架梯子']=(lambda q:(q[0],(-q[1],-q[2])))(p.裁())
    p=纸(-20,-5,20,280); 梯.垂绳(p,0,0,255,2.4); im,x,y=p.裁(); Z['垂下来的绳']=(im,(-x,-y))
    写('2_绳梯','rope_ladder',梯.全,[('梯','upper')],Z|灰们,dict(横档y=[round(float(v),1) for v in 梯.档],爬的线x=T,说明2='“脚”是负数的几件是整件，取负就是它左上角的镇坐标'))
    Z={}
    for i in range(3):
        l,w,sd,h,b=土.木[i]
        for a in range(-90,91,15): Z[f'断木{i}_歪{a:+03d}']=单(木杆(l,w,sd,h,b,3.2),a)
    for i in range(6): Z[f'土块{i}']=单(土.碎土(i+3,2.4+i*.7))
    for i,(k,w,h) in enumerate((('砖',9,4.4),('砖',7,3.6),('石',8,4.4),('石',5.5,3.6))): Z[f'{k}头{i}']=单(土.块件(k,w,h,i+2))
    p=纸(*土.框); 土.豁口(p); Z['豁口和草根']=(lambda q:(q[0],(-q[1],-q[2])))(p.裁()); p=纸(-30,-30,30,30); 土.草皮(p,0,0,0,1,17); im,x,y=p.裁(); Z['草皮']=(im,(-x,-y))
    写('3_旧土洞','old_tunnel',土.全,[('洞里','lower'),('断木丙','top'),('断木乙','top'),('坑边','top')],Z|灰们,dict(断木='坑边那张里是吃着土的一根（她站 3312）；乙 = 站 3332 抽的，丙 = 站 3352 抽的，抽错了躺下，图用 零件/断木0、断木2'))
