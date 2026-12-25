"""后排帐篷断开三处（宽窄不同，露天、露后头那排楼的墙脚），别处一格不动。
python3 -B 帐篷断口.py     读 待审/集市/后摊_*.png，写 待审/风塔帐篷/后摊_*.png，同样大小、同样位置。画法照 帐篷排.py：拦在空处的整顶拿掉，边上那顶完整收住"""
import sys,json; from pathlib import Path; import numpy as np; from PIL import Image
A=Path(__file__).resolve().parents[3]/'art/sand_town/沙漠房子/待审'; O=A/'风塔帐篷'; O.mkdir(exist_ok=True); sys.argv=['x']
import 集市_街 as 街_, 集市_东, 帐篷排 as P
空处=[(6575,6680),(7530,7680),(9290,9400)]; 件=街_.件; 全=list(P.名单)                                   # 镇坐标；集市.json 的 x = 镇 x + 1960
def 画(n): 街_.太阳(*件[n]['日']); h=件[n]['g'](); a=街_.图(h,件[n]['air'],件[n]['rim']); a=a.copy(); a[np.arange(a.shape[0])[:,None]+h.y0>街_.街(np.arange(a.shape[1])+h.x0)[None]+24]=0; return 街_.裁(a,h.x0,h.y0)
def 排开(全):
    """大半落在空处里的整顶拿掉；只擦着边的往外挪，再窄一点，刚好收在空处外头"""
    出=[]
    for t in 全:
        n,样,c,yp,hw,歪=t; 掉=False
        for a,b in 空处:
            a+=1960; b+=1960; 伸=min(c+hw,b)-max(c-hw,a)
            if 伸<=0: continue
            if a<=c<=b or 伸>hw*.95: 掉=True; break
            if c<a: 右=a-2; 左=c-hw; hw=max((右-左)/2,hw*.72); c=右-hw
            else: 左=b+2; 右=c+hw; hw=max((右-左)/2,hw*.72); c=左+hw
        if not 掉: 出.append((n,样,c,yp,hw,歪))
    return 出
if __name__=='__main__':
    新=排开(全); 有={t[0] for t in 新}; print('拿掉',[(t[1],round(t[2]-1960)) for t in 全 if t[0] not in 有],'挪过',[(t[1],round(t[2]-1960),round(q[2]-1960)) for t in 新 for q in 全 if q[0]==t[0] and q!=t])
    E=sorted((t[2]-t[4]-1960,t[2]+t[4]-1960) for t in 新); 右=0
    for a,b in E:
        if a-右>8 and 右: print('  露天',round(右),'～',round(a),'宽',round(a-右))
        右=max(右,b)
    for n in ('后摊_糖铺','后摊_台阶口','后摊_罐子铺','后摊_粮行'):
        现=np.array(Image.open(A/f'集市/{n}.png').convert('RGBA')); P.名单[:]=新; P.空[:]=[(a+1960,b+1960) for a,b in 空处]; im,x,y=画(n); im=np.asarray(im); Y0,X0=[int(v) for v in json.loads((A/'集市/件.json').read_text())[n]['at'][::-1]]
        o=np.zeros_like(现); dy,dx=y-Y0,x-X0; assert dy>=0 and dx>=0 and dy+im.shape[0]<=o.shape[0] and dx+im.shape[1]<=o.shape[1],(n,dy,dx); o[dy:dy+im.shape[0],dx:dx+im.shape[1]]=im; o[o[...,3]==0]=0
        差=np.abs(o.astype(int)-现.astype(int)).max(-1); 小=差<=12; 小|=(o[...,3]==0)&(现[...,3]==0); o[小]=现[小]                # 只是颜色取档差一点点的，照旧图
        d=np.nonzero((o!=现).any(-1).any(0))[0]; Image.fromarray(o).save(O/f'{n}.png'); print(n,o.shape,'改到的 x',int(X0-1960+d.min()),'～',int(X0-1960+d.max()))
