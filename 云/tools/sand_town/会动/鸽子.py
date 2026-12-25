"""空洞里的鸽子：两套（醒着、睡着）× 三档亮，每套 2 格站 + 2 格啄 + 4 格飞，照 touch_things.gd 的 Bird 要的次序。站样照 凉沟/瀑布.py 的 鸽样。
出到 云/art/sand_town/会动/：鸽子.png（6 行 × 8 格，每格 24×20，脚或身子中心在 (12,18) / (11,10)）、鸽子.json（格子和十五只站哪，沟坐标）。python3 -B 鸽子.py"""
import json,sys,re; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; O=R/'云/art/sand_town/会动'; sys.path.insert(0,str(R/'云/tools/sand_town/门'))
src=(R/'云/tools/sand_town/凉沟/瀑布.py').read_text(); 样=eval(src[src.index("鸽样 = ")+5:src.index('def 鸽子')])
切=lambda t: [l.ljust(24,'.') for l in t.strip('\n').split('\n')]
蹲=切(样['蹲']); 睡=切(样['睡'])
蹲2=[('.'*0+l[1:]+'.') if i<4 else l for i,l in enumerate(蹲)]                              # 头往后收一格
啄1=切('''
.....wwww
..wwwwwdwww
.wwwwdwwwwggg
ttwwwwdwwwgggh
.tttwwwwwwbgghhh
......bbbbbb.hehb
.......bbbb...hh
.........f.f
........ff.ff''')
啄2=切('''
.....www
..wwwwwwww
.wwwwdwwwwgg
ttwwwwdwwwggg
.tttwwwwwwbggg
......bbbbbbghh
.......bbbb.hehh
.........f.f.hhb
........ff.ff..b''')
飞=[切(t) for t in ('''
......www...tt
.......wwww..ttt
.......wwwwwttt
........wwwwwtt
........wwwdwwt
.........wwdwwthh
.........wwdwwhhehb
..ttt...wwwwwwggh
.ttttwwwwwwwwwggg
...ttwwwwwbbbbbb
......bbbbbbbb''','''
...............hh
.wwwwwwww.....hhehb
..wwwwwwddwwwwggh
.tttwwwwwwwwwwggg
..tttttwwwwbbbbb
......bbbbbbbb''','''
...............hh
..............hhehb
.ttttwwwwwwwwwggh
..tttwwwwwwwwwggg
.....wwwwwwwwbbb
....wwwwdwwwbbb
....wwwdwww
...wwwwdww
...wwwdww
...wwwww
....ww''','''
.....wwwww
......wwwwwww..hh
.......wwwdwwwhhehb
..ttt..wwwdwwwggh
.ttttwwwwwwwwwggg
...ttwwwwwbbbbbb
......bbbbbbbb''')]
小=[切(t) for t in ('''
.....ww
.....www
......wwd
tt...wwwhh
.ttwwwwwggb
....bbbb''','''
.wwwwww..hh
ttwwwwwwwggb
.tt..bbbb''','''
.........hh
tttwwwwwwggb
.tt.wwwbbb
...wwd
...ww''','''
....www
.....wwwhh
ttwwwwwwggb
.tt..bbb''')]
更小=[切(t) for t in ('''
...w
...ww
twwwwh
..bb''','''
.www.h
twwwwh''','''
twwwwh
..wbb
..w''','''
..ww.h
twwwwh''')]
点儿=[切(t) for t in ('''
.w
www''','''
www
.w''')]
def 远(g,淡):
    """飞远了的：越远越小，颜色越靠近洞口外头那片粉沙色，只留一点明暗。中心在 (12,12)"""
    a=np.zeros((20,24,4),np.uint8); 外=np.array((214,178,154.)); W_=max(len(l.rstrip('.')) for l in g); x0,y0=12-W_//2,12-len(g)//2
    for j,l in enumerate(g):
        for i,ch in enumerate(l):
            if ch!='.': a[y0+j,x0+i]=(*np.round(np.array(lch(*色(.55)[ch]))*(1-淡)+外*淡).astype(int),255)
    return a
身=[8,3,3,4]                                                       # 每一格飞的身子在第几行：对齐，扇翅膀的时候身子不跳
睁=睡; 睡=[l.replace('e','d') for l in 睡]; 睡2=睡[:6]+[睡[5]]+睡[6:]            # 闭着眼；吸一口气，身子鼓高一格
def 色(k):
    return dict(h=(.27+.12*k,.026,70),g=(.33+.15*k,.046,128),w=(.36+.19*k,.028,66),d=(.17+.05*k,.022,60),b=(.42+.22*k,.036,52),t=(.24+.10*k,.024,62),f=(.44+.14*k,.100,34),e=(.90,.070,80),嘴=(.60,.06,70),边=(.56+.30*k,.056,72))
def lch(L,C,h):
    a,b=C*np.cos(np.radians(h)),C*np.sin(np.radians(h)); l,m,s=(L+.3963377774*a+.2158037573*b)**3,(L-.1055613458*a-.0638541728*b)**3,(L-.0894841775*a-1.2914855480*b)**3
    v=np.array([4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.7076147010*s]); v=np.clip(v,0,1); return tuple(int(round(x)) for x in 255*np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055))
def 画(g,k,脚=None,身=None):
    a=np.zeros((20,24,4),np.uint8); c={n:lch(*(v if n!='t' or 身 is None else (v[0]+.07,*v[1:]))) for n,v in 色(k).items()}; y0=18-len(g) if 身 is None else 10-身; x0=4 if 身 is None else 2; H=len(g)
    for j,l in enumerate(g):
        for i,ch in enumerate(l):
            if ch!='.' and 0<=y0+j<20 and x0+i<24:
                嘴=ch=='b' and (i+1>=len(l.rstrip('.'))-1) and 'h' in l[max(0,i-4):i]; a[y0+j,x0+i]=(*(c['嘴'] if 嘴 else c[ch]),255)
    m=a[...,3]>0; 右=m&~np.roll(np.pad(m,((0,0),(0,1)))[:,1:],0,0)
    上=m&~np.vstack([np.zeros((1,24),bool),m[:-1]])
    边=上&(np.arange(24)[None]>(11 if 身 is None else 7)) if 身 is not None or g in(啄1,啄2) else 右&(np.arange(20)[:,None]<14)
    嘴_=(a[...,:3]==c['嘴']).all(-1); a[边&~嘴_&~(a[...,:3]==c['f']).all(-1)&~((a[...,:3]==c['h']).all(-1)&(np.arange(20)[:,None]>8 if 身 is not None else np.zeros((20,1),bool)))]=(*c['边'],255); return a
站=[(1290,2776,1,'睡'),(1352,2752,1,'蹲'),(1366,2752,-1,'睡'),(1426,2772,1,'蹲'),(1441,2772,1,'睡'),(1454,2772,1,'蹲'),(1500,2744,1,'蹲'),(1524,2744,1,'蹲'),(1560,2782,-1,'蹲'),(1578,2782,1,'蹲'),(1436,2734,1,'蹲'),(1404,2828,1,'蹲'),(1424,2828,-1,'蹲'),(1530,2829,1,'蹲'),(1384,2816,-1,'睡')]
if __name__=='__main__':
    K=(.25,.55,.85); 行=[]
    for 名,头 in (('醒',[蹲,蹲2,啄1,啄2]),('睡',[睡,睡2,睁,睁])):
        for k in K: 行.append(np.concatenate([画(g,k) for g in 头]+[画(g,k,身=s) for g,s in zip(飞,身)]+[远(g,.22) for g in 小]+[远(g,.42) for g in 更小]+[远(g,.60) for g in 点儿],1))
    Image.fromarray(np.concatenate(行,0)).save(O/'鸽子.png',optimize=True); pics={}; 件=[]
    for r in range(6): pics[f"鸽_{'醒睡'[r//3]}{r%3}"]=dict(cells=[[c*24,r*20,24,20,12,18 if c<4 else 12] for c in range(18)],tight=14,idle=2,peck=2,fly=4,out=dict(to=[1690,2724,50,22],lift=34,secs=2.6,at=[[0,4,4],[.34,8,4],[.62,12,4],[.86,16,2]]))
    for x,y,s,t in 站: k=np.clip((x-1240)/330,0,1); 件.append(dict(kind='鸟',pic=f"鸽_{'睡' if t=='睡' else '醒'}{int(np.argmin([abs(k-q) for q in K]))}",x=x,y=y)|({'flip':True} if s<0 else {}))
    (O/'鸽子.json').write_text(json.dumps(dict(_说明='pics、things 和 data/maps/touch_*.json 里的写法一样。x、y 是沟坐标，放进 sand_lg_di 要减 (1000, 2080)',pic='鸽子.png',pics=pics,things=件),ensure_ascii=False,indent=1)+'\n')
