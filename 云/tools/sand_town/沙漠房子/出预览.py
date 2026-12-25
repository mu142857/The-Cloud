"""python 出预览.py：重出 成品/预览/ 和 成品/后排/。二十八屏，不忙的时候半分钟。"""
import sys,json; from pathlib import Path; import 细_拼 as Z,numpy as np; from multiprocessing import Pool; from PIL import Image,ImageDraw,ImageFont
O=Path(__file__).resolve().parents[3]/'art/sand_town/沙漠房子/成品'
T=[('下街_左',200,None,'缸婆家和面铺'),('屋里_缸婆家',130,'gang','缸婆家屋里'),('下街_面铺',330,None,'面铺'),('屋里_面铺',300,'mian','面铺屋里'),('下街_拉坯铺',700,None,'拉坯铺'),('屋里_拉坯铺',740,'pi','拉坯铺屋里'),
   ('下街_瓦匠家',960,None,'瓦匠家：圆拱顶，瓦当边是他自己烧的'),('屋里_瓦匠家',990,'yan','瓦匠家屋里：掀开一片瓦，光斜着落在墙上'),('下街_通铺',1520,None,'通铺：顶上一人一铺，各搭各的棚'),('屋里_通铺',1530,'pu','通铺屋里：门口照进来贴地的一长条'),('晒场_坯棚',1730,None,'坯棚：没有墙，柱子撑着草席',10),('屋里_坯棚',1700,'peng','坯棚里：席子缝漏的碎光',10),('窑坡_龙窑',2060,None,'龙窑：一节一节砌的，中间有一段破匣钵墙',293),('屋里_龙窑',2130,'yao','窑里：这口凉了，火光从隔壁那口的看火孔透过来',268),
   ('晒场_染布',1110,None,'晒场染布：七匹，长短不一，一匹半干',10),('晒场_白布',1200,None,'走到东头，大白布挡住半个太阳',10),('窑坡_罐架',1790,None,'崖上罐架：凿进去的龛',390),('窑坡_罐架近',1850,None,'从窑口看罐架',367),
   ('上街_漂姐家',330,None,'漂姐家：楼上三眼凉廊，屋顶晾着刚洗的',180),('屋里_漂姐家',340,'piao','漂姐家屋里：太阳全透在一床晾着的大床单上',180),('上街_银行',560,None,'银行：细高的风塔，大木格凸窗',180),('屋里_银行',545,'bank','银行屋里：高高一扇小窗，只有一小方光',180),('上街_粮水铺',750,None,'粮水铺：圆顶盖着水窖，两座小风塔送凉风',180),('屋里_粮水铺',700,'liang','粮水铺屋里：太阳落进水窖，水光晃在墙上',180),('上街_驼叔家',1000,None,'驼叔家和赶鸟人家：矮土屋，罐子垒的鸽子塔',180),('屋里_驼叔家',905,'tuo','驼叔家屋里：草顶没合拢，漏一条歪的天光',180),('上街_赶鸟人家',1130,None,'赶鸟人家',180),('屋里_赶鸟人家',1100,'shu','赶鸟人家屋里：罐口漏下几块圆光斑',180)]
要=sys.argv[1:]                                                                 # 只出几屏：写名字
def 一屏(q):
    n,px,i=q[:3]; a,_=Z.屏(px,i,q[4] if len(q)>4 else 400); a=Z.光_(a) if px==330 and (len(q)<5 or q[4]>300) else Z.D.sat(np.dstack([a,np.full(a.shape[:2],255,np.uint8)]),.93)[...,:3]; im=Image.fromarray(a); im.save(O/f'预览/{n}.png'); im.resize((1920,1080),0).save(O/f'预览/{n}_4倍.png'); return n,Z.台.K.measure(a,'街里')
if __name__=='__main__':
    a=Z.后排(); Image.fromarray(a).save(O/'后排/叠顶.png')
    with Pool(6) as p: [print(*r) for r in p.map(一屏,[q for q in T if not 要 or q[0] in 要])]
    f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',22)
    for 名,L in(('头三栋',T[:6]),('后四栋',T[6:14]),('染布和罐架',T[14:18]),('上街五栋',T[18:])):
        W=Image.new('RGB',(1940,585*((len(L)+1)//2)),(255,240,216)); d=ImageDraw.Draw(W)
        for i,q in enumerate(L): x,y=i%2*980,i//2*585; W.paste(Image.open(O/f'预览/{q[0]}.png').resize((960,540),0),(x,y+36)); d.text((x+8,y+6),q[3],font=f,fill=(120,50,40))
        W.save(O/f'预览/{名}.png')
