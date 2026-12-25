"""全镇的房子剪成黑影排在一起：上面一排甲，下面一排乙。已经画好的四栋用 房.py 里的，别的先只有体块。
每栋房间框、门口都照 walk.json；体块一定盖住房间。龙窑不是房子，用旧图的轮廓。"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import json; from 房 import *; from PIL import ImageFont
ST=ROOT/'art/sand_town'
def N(x0,y0,x1,y1,foot,seed): return 屋(x0,y0,x1,y1,foot,(x0+x1)/2,seed)
def 粮(J):                                                     # 粮水铺：圆顶水窖夹在两个斜口风斗中间，边上两只大粮囤
    h=N(640,-60,870,184,180,51); h.墙(656,846,96 if J else 88,180,'黄',bat=(5,5),horn=(0,0))
    if J: h.拱顶(724,96,34,30,'黄'); h.风塔(680,98,16,34,.30,1,'黄',scoop=-1,bat=1); h.风塔(768,98,16,44,.30,1,'黄',scoop=-1,bat=1); [h.缸(x,100,w,z,'米',neck=.34) for x,w,z in((798,26,42),(826,24,34))]
    else: h.墙(662,742,18,96,'黄',bat=(2,2),horn=(4,4)); h.凸窗(680,724,40,74); h.拱顶(782,90,24,22,'黄'); [h.缸(x,92,w,z,'米',neck=.34) for x,w,z in((822,24,40),)]
    h.门(750,180,24,40,True); return h
def 驼(J):                                                     # 驼叔家：最穷的一家，矮，歪着一排陶管，旁边一个草席牲口棚
    h=N(850,30,1040,184,180,53); h.墙(896,1002,106,180,'红',bat=(5,4),horn=(0,3),top=[(896,104),(930,108),(960,103),(1002,108)],wob=2.4)
    if J: [h.陶管(x,107,z,5) for x,z in((912,10),(920,17),(928,8),(937,13))]; h.缸(984,107,11,13)
    else: h.墙(900,940,78,110,'红',bat=(2,2),horn=(0,3)); h.罐墙头(944,998,107,9,9,seed=1)
    for x in(872,896): h.杆([(x,180),(x,136)],w=2)
    h.棚([(862,132),(902,126),(904,133),(864,142)]); h.门(930,180,20,36,True); return h
def 鸟(J):                                                     # 赶鸟人家：鸽子塔。圆身子，墙头一圈罐子，插满给鸽子落脚的树枝
    h=N(1040,-70,1250,184,180,55); h.墙(1072,1222,98 if J else 92,180,'粉',bat=(5,5),horn=(4,0))
    def 塔(c,b,w,t):
        h.墙(c-w/2,c+w/2,t,b,'米',bat=(w*.20,w*.20),horn=(0,0),wob=.8); h.罐墙头(c-w*.29,c+w*.31,t,7,9,seed=int(c))
        for i,y in enumerate(range(int(t+10),int(b-12),11)): u=(b-y)/(b-t); r=w/2-w*.20*u; h.杆([(c-r-5+(i%2)*2,y),(c-r+1,y)]); h.杆([(c+r-1,y+3),(c+r+5-(i%2)*2,y+3)])
    if J: 塔(1112,100,46,8); 塔(1160,100,40,34); h.陶管(1200,98,12,5)
    else: 塔(1104,94,40,-24); h.墙(1146,1212,46,94,'粉',bat=(2,2),horn=(4,4)); h.凸窗(1158,1196,60,86)
    h.门(1110,180,20,36,True); return h
def 坯(J):                                                     # 坯棚：没有墙，几根柱子撑着草席，底下一层层晾坯架
    h=N(1620,-100,1790,14,10,57)
    for x in(1648,1684,1724,1764): h.杆([(x,10),(x,-58)],w=3)
    h.棚([(1636,-62),(1700,-72 if J else -66),(1776,-60),(1780,-52),(1740,-55),(1700,-60),(1660,-53),(1632,-52)],'席')
    for y in(-34,-12): h.杆([(1648,y),(1764,y)],w=2); [h.缸(x,y,9,10) for x in range(1656,1762,13)]
    if J: [h.陶管(x,10,z,6) for x,z in((1770,84),(1778,74),(1786,62))]
    else: h.墙(1756,1784,-80,10,'粉',bat=(2,2),horn=(3,3))
    return h
def 坯铺(J):                                                   # 拉坯铺：最大的作坊，长长的平顶上摆满晾着的坯，中间四根粗陶管
    h=N(590,150,880,404,400,59); h.墙(610,872,270,400,'米',bat=(5,5),horn=(10,10),wob=1.); h.铺瓦(618 if J else 697,864,263)
    if J: [h.陶管(x,263,z,7) for x,z in((722,40),(733,56),(744,34),(755,48))]; [h.缸(x,266,w,z) for x,w,z in((628,12,14),(642,10,11),(655,13,17),(670,10,10),(684,12,14))]; [h.杆([(x,263),(x,232)],w=2) for x in(790,850)]; h.棚([(782,229),(858,225),(860,233),(784,238)])
    else: h.墙(614,694,196,276,'米',bat=(3,3),horn=(4,4)); h.凸窗(632,676,216,248); h.罐墙头(698,868,263,12,14,seed=3)
    for x in(599,611): h.杆([(x,266),(x+14,274)],w=2)                     # 左边挑出去的晾坯板：从粗枝跳过来踩这儿
    h.跳板(594,263,622,263); [h.缸(x,262,8,8,'米') for x in(603,)]; h.跳板(860,263,886,276); h.门(784,400,28,42,True); return h
def 瓦(J):                                                     # 瓦匠家：全镇少有的圆拱顶，自己烧的瓦贴的
    h=N(886,170,1056,404,400,61); h.墙(904,1040,278,400,'红',bat=(4,4),horn=(0,0)); h.拱顶(972,280,60,40,'红')
    if J: h.陶管(1026,280,30,6); h.陶管(1034,280,22,6)
    else: h.墙(1004,1038,214,282,'红',bat=(2,2),horn=(3,3))
    h.门(942,400,22,38,True); return h
def 车(J):                                                     # 车马店：长院墙，中间一座高门楼，院里一棵树探出头
    h=N(-930,170,-650,410,407,63); h.墙(-912,-670,272,407,'黄',bat=(6,6),horn=(6,6)); h.墙(-890,-830,236 if J else 204,407,'黄',bat=(3,3),horn=(6,6)); h.洞(h.拱(-860,407,34,58,rd=.45))
    if J: h.风塔(-700,276,26,220,.44,3,'黄',bat=2); h.杆([(-790,276),(-788,238)],w=3); [h.叶(x,y,rx,ry,seed=i) for i,(x,y,rx,ry) in enumerate(((-788,230,24,13),(-804,238,14,9),(-768,239,15,9)))]
    else: h.墙(-742,-676,228,276,'黄',bat=(2,2),horn=(4,4)); h.凸窗(-880,-842,232,262); h.罐墙头(-826,-746,272,11,12,seed=2)
    return h
def 铺(J):                                                     # 通铺：顶上睡一排人，一个铺一顶小席棚
    h=N(1400,230,1650,404,399,65); h.墙(1412,1632,304,399,'粉',bat=(5,5),horn=(3,3),wob=1.8)
    if J:
        for i,x in enumerate((1430,1476,1522,1568)): h.杆([(x,304),(x,282)],w=1); h.杆([(x+32,304),(x+32,280)],w=1); h.棚([(x-4,280+i%2*2),(x+36,277),(x+37,282),(x-3,286+i%2)]); h.put(h.box(x+3,297,x+29,299),'木',.4); h.杆([(x+4,299),(x+4,304)]); h.杆([(x+28,299),(x+28,304)])
        h.陶管(1618,306,16,6)
    else: [h.拱顶(x,306,21,19,'粉') for x in(1446,1492,1538)]; h.墙(1566,1624,264,308,'粉',bat=(2,2),horn=(4,4))
    h.门(1458,399,20,36,True); h.门(1596,399,20,36,True); return h
def 窑():
    im=None
    for n in('屋身','室内','前墙','前景'):
        p=ST/'yao'/f'{n}.png'
        if p.exists(): t=Image.open(p).convert('RGBA'); im=t if im is None else Image.alpha_composite(im,t)
    return np.array(im)[...,3]>127
def crop(h):
    m=h.M.copy(); m[int(h.foot-h.y0):]=False; ys,xs=np.nonzero(m); return m[ys.min():int(h.foot-h.y0),xs.min():xs.max()+1]
ALL=lambda J: [('漂姐家',(漂_甲 if J else 漂_乙)()),('银行',(行_甲 if J else 行_乙)()),('粮水铺',粮(J)),('驼叔家',驼(J)),('赶鸟人家',鸟(J)),('坯棚',坯(J)),('车马店',车(J)),('缸婆家',(缸_甲 if J else 缸_乙)()),('面铺',(面_甲 if J else 面_乙)()),('拉坯铺',坯铺(J)),('瓦匠家',瓦(J)),('通铺',铺(J))]
def old():
    R=[]
    for n,i in(('漂姐家','piao'),('银行','bank'),('粮水铺','liang'),('驼叔家','tuo'),('赶鸟人家','shu'),('坯棚','peng'),('车马店','che'),('缸婆家','gang'),('面铺','mian'),('拉坯铺','pi'),('瓦匠家','yan'),('通铺','pu')):
        m=None
        for q in('屋身','室内','前墙','前景'):
            p=ST/i/f'{q}.png'
            if p.exists(): a=np.array(Image.open(p).convert('RGBA'))[...,3]>127; m=a if m is None else m|a
        ys,xs=np.nonzero(m); R.append((n,m[ys.min():ys.max()+1,xs.min():xs.max()+1]))
    return R
if __name__=='__main__':
    ft=lambda s: ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',s); rows=[('旧的（斜瓦顶）',old())]+[(t,[(n,crop(h)) for n,h in ALL(J)]) for t,J in(('甲　土墙平顶和风塔',True),('乙　高楼、白灰边和木格窗',False))]
    K=窑(); G=10; w=max(sum(m.shape[1]+G for _,m in r) for _,r in rows)+20; H_=250; W=np.zeros((H_*len(rows),w,3),np.uint8); lab=[]
    for j,(t,r) in enumerate(rows):
        y=H_*j; g=np.linspace(0,1,H_)[:,None,None]; W[y:y+H_]=np.round(np.array([246,214,176])*(1-g)+np.array([255,236,206])*g); b=y+H_-22; x=14; W[b:b+2]=(58,24,28)
        for n,m in r: hh,ww=m.shape; hh=min(hh,H_-26); q=W[b-hh:b,x:x+ww]; q[m[-hh:]]=(58,24,28); lab.append((n,x+ww/2,b)); x+=ww+G
        lab.append((t,None,y))
    im=Image.fromarray(W).resize((w,H_*len(rows)),0); im=im.resize((w*2,H_*len(rows)*2),0) if '--大' in sys.argv else im; k=2 if '--大' in sys.argv else 1; d=ImageDraw.Draw(im)
    for n,x,y in lab: d.text((x*k,(y+4)*k),n,font=ft(13*k),fill=(110,52,40),anchor='ma') if x else d.text((14*k,(y+6)*k),n,font=ft(15*k),fill=(140,60,44))
    im.save(sys.argv[1])
