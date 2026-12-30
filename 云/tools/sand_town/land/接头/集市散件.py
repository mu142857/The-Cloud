"""集市上零碎的接头（12-30 连接处）：每次从 云/docs/连接处/旧图/集市暗渠凉沟/ 的原样改起，跑几遍都一样。画法和 集市木梯.py 一样，只动接头那几格。
坐标都是游戏里的（槐树下），括号里写的是这张图放在哪。
  python3 -B 集市散件.py"""
import sys,shutil; sys.dont_write_bytecode=True
from pathlib import Path; import numpy as np; from PIL import Image
CLOUD=Path(__file__).resolve().parents[4]; 图=CLOUD/'planets/art'; 旧=CLOUD/'docs/连接处/旧图/集市暗渠凉沟'; 集=图/'jing/新/集'
色=lambda h: (int(h[:2],16),int(h[2:4],16),int(h[4:],16),255)
def 开(f):
    o=旧/(f.stem+'.png' if f.parent==集 else '_'.join(f.relative_to(图).parts[-3:]))
    if not o.exists(): 旧.mkdir(parents=True,exist_ok=True); shutil.copy2(f,o)
    return np.array(Image.open(o).convert('RGBA'))
def 存(f,a):
    if (a!=np.array(Image.open(f).convert('RGBA'))).any(): Image.fromarray(a).save(f,optimize=True); print(f.relative_to(图))
链=('704434','5a362a','5a362a')                                                  # 一节亮、两节稍暗；原来暗的两节和墙一个颜色，看着是点线
def 牌坊():
    """上梁左头斜着伸出一根细棍，另一头什么也没搭着：拿掉。大秤/画.py 里本来也把它擦掉了，两边对上"""
    f=集/'牌坊.png'; a=开(f); a[8:32,:20]=0; a[8:12,20:25]=0; 存(f,a)
def 板车():
    """车板底下吊着三根短木橛，两根够不着东西：改成贴着板底的横档头，和木台的一样高；中间那根接着车轴，留着"""
    f=集/'板车.png'; a=开(f)
    for x in (10,58): a[8:13,x:x+4]=0
    存(f,a)
def 大篷杆():
    """杆子在绑绳底下断了一截，露着天：照上下两段接起来"""
    f=集/'大篷.png'; a=开(f)
    for y in range(13,20):
        a[y,3]=色("724e40")
    for y in range(24,148): a[y,3:]=0; a[y,:3]=色("724e40")                       # 下面一整根错了三次格，照脚那一段拉直
    存(f,a)
def 菜铺篷角():
    """头顶那块布的西角原来绑在风塔上，塔后来改矮了，布角悬在半空：塔顶立一根短杆接住，绑法和东边那根一样"""
    f=集/'后楼_客栈.png'; a=开(f); 杆=((17,'a47e65'),(18,'956f5a'),(19,'8e6955'))
    for x,c in 杆: a[0:30,x]=色(c)
    for y in range(1,6):                                                         # 绑绳：一道亮一道暗，勒着布角
        for x in range(16,22): a[y,x]=色(('bf9370','a2775d')[y%2] if x<21 else ('b58969','986f59')[y%2])
    for x,c in ((16,'a47e65'),(20,'8e6955')): a[27:30,x]=色(c)                    # 杆脚两边各夹一块木楔
    存(f,a)
def 灯():
    """屋里吊灯的链子，整张表一起改（镇上的灯也是这张）；够不着顶的，屋里那张图上接上去"""
    f=图/'newlook/lamps/灯身.png'; a=开(f); m=(a[...,:3]==色('3e201b')[:3]).all(-1)&(a[...,3]>0); c=np.zeros(m.shape,bool); c[:,11::23]=True; m&=c; 上=np.zeros(m.shape,bool)
    for i in range(11,a.shape[1],23):
        if not (a[0,i,3] and tuple(a[0,i,:3])==色('704434')[:3]): continue        # 只有从头挂下来的链子
        for y in range(a.shape[0]):
            if not a[y,i,3]: break
            上[y,i]=True
    a[m&上]=色(链[1]); 存(f,a)
    for f,x,y0,y1 in 顶: 
        a=开(图/f); 
        for y in range(y0,y1): a[y,x]=色(链[(y-y1)%3])
        存(图/f,a)
房='newlook/areas/'
顶=[(房+'sand_ji_s3/houses/guan/室内.png',106,20,28),(房+'sand_ji_x2/houses/xin/室内.png',104,45,48),(房+'sand_ji_x3/houses/bie/室内.png',90,36,37),(房+'sand_ji_s4/houses/liang2/室内.png',74,93,95)]
if __name__=='__main__': 牌坊(); 板车(); 大篷杆(); 菜铺篷角(); 灯()
