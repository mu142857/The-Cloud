"""把细画的房子放进整屏里看。python 细_拼.py 出图.png 章鱼x [屋里的id] ；另存 _4倍。旧房子只在内存里换掉。"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from 下街 import *; import 出细,json
HU=Path(__file__).resolve().parents[4]/'cloud_steam/art/areas/sand_huaishu'
from 厚 import 厚
from 光 import rgb2lab,lab2rgb
def 叠(*ls):
    im=Image.fromarray(ls[0]); [im.alpha_composite(Image.fromarray(l)) for l in ls[1:] if l is not None]; return np.array(im)
def 后排(at=(185,45)):
    """崖上那一排，隔着一层灰，比前屋淡一档：暗的提得多，亮的几乎不动。sand-key 要的。"""
    a=at_(房.崖_('甲'),*at).copy() if not isinstance(at_(房.崖_('甲'),*at),Image.Image) else np.array(at_(房.崖_('甲'),*at)); m=a[...,3]>0; L=rgb2lab(a[...,:3][m]); T=rgb2lab(np.array([[176,120,96]],np.uint8)); w=(.20*np.clip((.75-L[:,0])/.5,0,1)+.04)[:,None]; L=L*(1-w)+T*w; a[...,:3][m]=lab2rgb(L); return a
def 屋内件(p):
    """屋里的真物件还是旧图，预览里只整张压暗；进游戏以后由太阳光那边照。"""
    a=np.array(Image.open(p).convert('RGBA')).astype(float); a[...,:3]*=(.60,.50,.45); return Image.fromarray(a.astype(np.uint8))
def 屏(px,屋里=None,py=400,deep=14):
    H={}; 换={**OFF,'拉坯铺_墙':None,'通铺_墙':None,'拉坯铺_沉_pi':None,'叠顶.png':后排()}
    for i,f in 出细.全().items():
        o,d=f(); a=叠(o['屋身'],o['室内'],o.get('漏光')) if i==屋里 else 叠(o['屋身'],o['室内'],o.get('漏光'),o['前墙'],o.get('前景'))
        if i==屋里:
            im=Image.fromarray(a)
            for B_,dx,dy in((HU,0,0),(HU.parent/'sand_yaopo',1440,-270)):
                for p in json.load(open(B_/'walk.json'))['props']:
                    if p.get('house')==i: im.alpha_composite(屋内件(B_/f"props/{p['id']}.png"),(p['at'][0]+dx-d['at'][0],p['at'][1]+dy-d['at'][1]))
            a=np.array(im)
        H[i]=(a,*d['at'])
    for b in 台.P.B.values():                                                 # 屋顶上的两件跟着新屋顶抬高 9 格
        for p in b['w'].get('props',[]):
            if p['id'] in('屋顶晾坯架','屋顶湿罐') and not p.get('_抬'): p['_抬']=1; p['at']=[p['at'][0],p['at'][1]-9]
    if 屋里:
        for b in 台.P.B.values():
            for p in b['w'].get('props',[]):
                if p.get('fades')==屋里: 换[f"/props/{p['id']}"]=None
    B=(ST:=Path(__file__).resolve().parents[3]/'art/sand_town')/'沙漠房子/成品'                                                          # 晒场染布和崖上罐架：画好的在内存里换上
    if (B/'晒场染布/件.json').exists():
        o_=np.array(台.thing(ST/'标杆_镇里/_层/晒场_后.png')) ; im=Image.fromarray(o_); J=json.load(open(B/'晒场染布/件.json')); [im.alpha_composite(Image.open(B/f'晒场染布/{n}.png'),(q['x']-1000,q['y']+120)) for n,q in J.items()]; 换['晒场_后.png']=np.array(im); 换.update({f'件/染布{i}':None for i in range(1,7)})
    if (B/'崖上罐架/龙窑_后.png').exists(): 换['龙窑_后.png']=np.array(Image.open(B/'崖上罐架/龙窑_后.png'))
    if (B/'窑棚顶/窑棚顶.png').exists():                                              # 通铺右边窑棚：旧瓦顶在 sand_yaopo/lower.png 里，内存里抹掉，盖上席棚顶
        o_=np.array(Image.open(ST/'陶瓦镇/sand_yaopo/lower.png').convert('RGBA')); o_[568:611,176:376]=0; im=Image.fromarray(o_); im.alpha_composite(Image.open(B/'窑棚顶/窑棚顶.png').convert('RGBA'),(1612-1440,284+270)); 换['sand_yaopo/lower.png']=np.array(im)
    换.update({'粮仓_影':None,'鸽子房_影':None,'粮仓_墙_':None,'鸽子房_墙_':None})                                   # 上街：旧房子墙上的东西剪掉，地上的留着
    for n in('粮仓_墙','鸽子房_墙'):
        o_=np.array(台.thing(ST/f'标杆_镇里/_层/{n}.png')); m=np.array(Image.open(B/f'上街的墙/{n}.png'))[...,3]>0; o_[~m]=0; 换[f'{n}.png']=o_
    a,q=台.show(px,py,{**换,'鸽子_屋脊':None},H,deep)
    if py<300: [stick(a,台._pic(台.P.TN/'件'/f'{b}.png'),x-px+200,y-py+203) for b,x,y in(('鸽子_屋脊一',267,6),('鸽子_屋脊二',593,36)) if 0<x-px+200<450]
    return a,q
if __name__=='__main__':
    a,_=屏(int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 and sys.argv[3]!='-' else None,int(sys.argv[4]) if len(sys.argv)>4 else 400); a=光_(a) if int(sys.argv[2])==330 and (len(sys.argv)<5 or int(sys.argv[4])>300) else D.sat(np.dstack([a,np.full(a.shape[:2],255,np.uint8)]),.93)[...,:3]
    print(sys.argv[1][-12:],台.K.measure(a,'街里')); Image.fromarray(a).save(sys.argv[1]); Image.fromarray(a).resize((1440,810),0).save(sys.argv[1][:-4]+'_3倍.png')
