"""把画好的门收成游戏要的样子，放在 云/art/sand_town/门/成品/：
  doors.png   所有门扇一张大图：一扇一行，一格一格往右排，最后一格是门洞里的暗
  doors.json  每栋房子：box 前墙占哪一块，doors 每扇门的洞、门扇在大图哪儿；body 主角四格多大；mouths 换地方的四对洞口
  前墙/块_房子.png   改过门洞的前墙
python3 -B 装门.py        只出成品
python3 -B 装门.py 装     再拷进 cloud_steam（要先问过主对话），拷完要 --import
"""
import sys,json; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from 门画 import *
import 众门
R=Path(__file__).resolve().parents[4]; ART_=R/'cloud_steam/art/newlook/areas'; OUT=R/'云/art/sand_town/门'; O=OUT/'成品'
洞={'瓦匠家':('sand_huaishu/houses/yan',(43,164,67,203),'木'),'面铺':('sand_huaishu/houses/mian',(152,124,176,161),'帘')}
帘子={'赶集客栈','茶馆','菜铺','药铺','驼叔家','通铺东门'}
敞={'sand_huaishu/houses/pi':[(174,148,231,194)],'sand_huaishu/houses/liang':[(97,187,137,240)],'sand_yaopo/houses/peng':[(56,64,115,122)],'sand_ji_s3/houses/guan':[(26,59,53,118)],
   'sand_qu_s2/houses/gang':[(164,284,206,354)],'sand_qu_s3/houses/xie':[(71,67,93,124)]}
凉沟={'sand_lg_kou/houses/cong':[74,34,102,88],'sand_lg_yao/houses/jie':[55,38,82,92],'sand_lg_yao/houses/lao':[87,38,114,92],'sand_lg_an/houses/quan':[58,31,86,88]}       # 屋外画在崖上，只有洞
路口={'sand_zhenxi/沟里':dict(arch=[2,0,18,53],land=[0,0],wet=True),'sand_qu_x1/下西口':dict(arch=[0,0,18,53],land=[160,0],wet=True),
     'sand_ji_x2/窖水路口':dict(arch=[2,0,13,50],land=[0,0],wet=True),'sand_qu_x1/窖水路口':dict(arch=[-20,0,14,46],land=[0,0],wet=True),
     'sand_zhenxi/车马店口':dict(arch=[23,0,9,40],land=[0,0]),'sand_qu_s1/上西口':dict(arch=[4,0,12,43],land=[0,0]),
     'sand_tukeng/坑壁梯顶':dict(arch=[2,0,19,26],land=[0,0],wet=True),'sand_qu_x3/岔渠口':dict(arch=[-9,0,17,28],land=[-14,0],wet=True)}
def 读(p): return np.array(Image.open(p).convert('RGBA'))
def 框(a): ys,xs=np.nonzero(a[...,3]>0); return [int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
def 收():
    (O/'前墙').mkdir(parents=True,exist_ok=True); 房={}; 格=[]; 墙={}
    活={**{n:(p,h,k) for n,(p,h,k) in 洞.items()},**{n:(p,None,'帘' if n in 帘子 else '木') for n,(p,_) in 众门.门.items()}}
    for n,(p,h,k) in 活.items():
        D=OUT/n; 旧=读(原墙(p) if 原墙(p).exists() else ART_/p/'前墙.png'); 新=读(D/'前墙.png'); 影=读(D/'洞影.png'); F=[读(q) for q in sorted(D.glob('门_*.png'))]
        if h is None: h=框(影)
        w=墙.setdefault(p,旧.copy()); ch=(新!=旧).any(-1); w[ch]=新[ch]                    # 通铺一面墙两扇门，各改各的
        并=框(np.maximum.reduce(F+[影])); x0,y0,x1,y1=并; 格.append((p,list(map(int,h)),k,并,[f[y0:y1,x0:x1] for f in F],影[y0:y1,x0:x1]))
    宽=max((g[3][2]-g[3][0])*(len(g[4])+1) for g in 格); 高=sum(g[3][3]-g[3][1]+1 for g in 格); W=np.zeros((高,宽,4),np.uint8); y=0
    for p,h,k,(x0,y0,x1,y1),F,影 in 格:
        w,hh=x1-x0,y1-y0
        for i,f in enumerate(F+[影]): W[y:y+hh,i*w:i*w+w]=f
        房.setdefault(p,[]).append(dict(hole=h,kind=k,cell=[0,y,w,hh],at=[x0,y0],n=len(F),shade=[len(F)*w,y,w,hh],shade_at=[x0,y0])); y+=hh+1
    窑=OUT/'凉了的窑/前墙.png'; p='sand_yaopo/houses/yao'
    if 窑.exists():                                       # 窑两头：洞里那几层砖和暗挪到「暗」那一格，前墙上抠空，她才走得进去
        from 窑口 import 洞 as 找洞
        旧=读(原墙(p) if 原墙(p).exists() else ART_/p/'前墙.png'); 新=读(窑); w=旧.copy(); 块=[]
        for x,yy in ((24,275),(621,55)):
            m=找洞(旧,x,yy); s=np.zeros_like(新); s[m]=新[m]; w[m]=0; 块.append((框(s),s))
        add=np.zeros((sum(b[3]-b[1]+1 for b,_ in 块),宽,4),np.uint8); yy=0
        for b,s in 块: q=s[b[1]:b[3],b[0]:b[2]]; add[yy:yy+q.shape[0],:q.shape[1]]=q; 房.setdefault(p,[]).append(dict(hole=b,shade=[0,y+yy,q.shape[1],q.shape[0]],shade_at=b[:2])); yy+=q.shape[0]+1
        W=np.concatenate([W,add]); 墙[p]=w
    for p,hs in 敞.items(): 房[p]=[dict(hole=list(h)) for h in hs]
    J={'_comment':'门。云/tools/sand_town/门/装门.py 出的，别手改。scripts/door.gd、mouth.gd 读','body':[[60,46,0.5],[52,40,0.5],[42,33,0.5],[38,29,0.5]],'houses':{},'mouths':路口}
    for p,ds in 房.items(): b=框(读(原墙(p) if 原墙(p).exists() else ART_/p/'前墙.png')); J['houses'][p.replace('/houses/','/')]=dict(box=b,doors=sorted(ds,key=lambda d:d['hole'][0]))
    for p,口 in 凉沟.items(): J['houses'][p.replace('/houses/','/')]=dict(box=框(读(原墙(p) if 原墙(p).exists() else ART_/p/'前墙.png')),doors=[dict(hole=口)])
    Image.fromarray(W).save(O/'doors.png'); (O/'doors.json').write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n')
    P=json.loads((OUT/'路口/位置.json').read_text()); 地={}                              # 洞口那几小块：车马店的贴在前墙上，别的贴在那一块的 main.png 上
    for n,q in P.items():
        铃_=ART_.parent/'踩上去会动/屋里/件.json'; 抠了=铃_.exists() and f'门口的铃_{n}' in 铃_.read_text()      # sand-touch 把门口那串铃抠走了，就贴只有绳子的
        im=读(OUT/f"路口/{n}{'_没铃' if 抠了 else ''}.png"); x,yy=q['at']; p=q['图']
        if '/houses/' in p: w=墙[p.rsplit('/',1)[0]]; m=im[...,3]>0; w[yy:yy+im.shape[0],x:x+im.shape[1]][m]=im[m]
        else: 地.setdefault(p,[]).append((im,x,yy))
    地.setdefault('sand_zhenxi/cliff.png',[]).append((读(OUT/'沟里洞口/洞里.png'),1634,498))
    P=json.loads((OUT/'井口/位置.json').read_text())                                        # 井口窖口和老窑井身：名字.png 贴 main / cliff，名字_前.png 贴 lower；菜窖口下半截在 sand_ji_x5
    for n,q in P.items():
        x,yy=q['at']; H=712 if n=='菜窖口' else 9999
        梯=读(ART_/q['图'].replace('main','lower').replace('cliff','lower'))[min(yy+44,700 if H==712 else 9999),x+22:x+39,3].any()      # sand-touch 把梯子抠走以后 lower 里就没有了：改贴没有梯子的后壁，lower 不碰
        后=OUT/f'井口/{n}_后壁.png'
        if n=='老窑': 梯=not (ART_.parent/'踩上去会动/陶瓦镇/件.json').exists()      # 老窑的梯子画在 cliff 里，看不出抠没抠：陶瓦镇那套会动的装了才贴没有梯子的
        for f,g in ((n if 梯 or not 后.exists() else n+'_后壁',q['图']),(n+'_前',q['图'].replace('main','lower'))):
            if not (OUT/f'井口/{f}.png').exists() or f.endswith('_前') and not 梯: continue
            im=读(OUT/f'井口/{f}.png'); 地.setdefault(g,[]).append((im[:H-yy],x,yy))
            if yy+im.shape[0]>H: 地.setdefault(g.replace('_s5','_x5'),[]).append((im[H-yy:],x,0))
    for p,w in 墙.items(): Image.fromarray(w).save(O/'前墙'/(p.replace('/houses/','_')+'.png'))
    print('门扇',len(格),'大图',W.shape[1::-1],'前墙',len(墙),'房子',len(J['houses'])); return J,墙,地
def 装(墙,地):
    import shutil
    shutil.copy(O/'doors.png',ART_.parent/'doors.png'); shutil.copy(O/'doors.json',R/'cloud_steam/data/doors.json')
    for p in 墙: shutil.copy(O/'前墙'/(p.replace('/houses/','_')+'.png'),ART_/p/'前墙.png')
    for p,L in 地.items():
        w=读(ART_/p)
        for im,x,y in L: m=im[...,3]>0; w[y:y+im.shape[0],x:x+im.shape[1]][m]=im[m]
        Image.fromarray(w).save(ART_/p)
def 板车():
    """镇外那辆板车的车辕收起来，让开菜窖口；换过的就不再换"""
    import shutil; from 井口画 import 收车辕
    shutil.copy(OUT/'井口/板车.png',R/'cloud_steam/art/jing/新/集/板车.png')
    p=R/'云/art/sand_town/踩上去会动/集市/抠好的/板车.png'
    if p.exists(): print('sand-touch 抠过的那张板车也要换：用 井口画.收车辕()，见 井口/板车_抠好的.png')
if __name__=='__main__':
    J,墙,地=收()
    if '装' in sys.argv[1:]: 装(墙,地); 板车(); print('拷进去了，记得 --import')
