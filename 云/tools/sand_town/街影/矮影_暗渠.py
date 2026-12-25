"""暗渠上头沙地的两处矮影子重画：红石头、绳盘和井边的泥筐。算法用 影.py 的 矮影()。
只换 逆光/暗渠/sand_qu_s1、s2 的 影.png 里那两小块，别处一格不动。渠铺.py 重出过整套，要先把新的影图擦掉这几块存成渠底。python3 -B 矮影_暗渠.py [出到哪]"""
import sys,json; import numpy as np; from pathlib import Path; from PIL import Image; from 影 import 矮影,噪,土坡
A=Path(__file__).resolve().parents[3]/'art/sand_town/逆光/暗渠'; 出=Path(sys.argv[1]) if len(sys.argv)>1 else None
def 换(块,件,斜):
    """从 街影/渠底_s?.png（擦掉了这几块旧影子的底）上画，重跑几次都一样。件：[(轮廓, 左)]"""
    f=A/块/'影.png'; a=np.array(Image.open(A.parents[1]/f'街影/渠底_{块[-2:]}.png').convert('RGBA')); g=np.array(Image.open(A/块/'main.png').convert('RGBA'))
    全=np.full(a.shape[:2],9.)
    for i,(m,左) in enumerate(件):
        s,离,边=矮影(m,斜,步=1.6,最短=24,种=83+i*9); E=len(s)
        for e in range(E):
            for c in np.nonzero(s[e])[0]:
                x=c+左-边; 远=离[e,c]
                旁=min((k for k in range(1,5) if not(s[e,max(c-k,0)] and s[e,min(c+k,s.shape[1]-1)])),default=5)      # 离影子边几格
                if e>2 and 旁<1.5+3.2*远 and 噪(x-e*斜*1.,e*1.,5.,2.2,31)>.16-.30*远: continue                        # 边上咬掉一口一口的，越远咬得越多
                脚=np.nonzero(g[:,x,3])[0][0]; 全[脚+e,x]=min(全[脚+e,x],0 if e<1 else 1.1+3.4*远)
    y,x=np.nonzero(全<9); d=全[y,x]; n=噪(x-y*斜,y*1.,12.,3.,7)*1.9+噪(x-y*斜,y*1.,5.,2.,8)*.9; 级=np.clip(np.round(np.where(d<1,d,d+n)),0,4).astype(int); 土=g[y,x,:3].astype(float)      # 明暗的界线也顺着影子斜，不是一道道横的
    亮=np.array((36,54,68,82,98))[级]+(土.mean(-1)-150)*np.array((.04,.10,.16,.22,.28))[级]; a[y,x,:3]=np.round(np.stack([np.interp(亮,土坡[:,0],土坡[:,i]) for i in (1,2,3)],-1)); a[y,x,3]=255; Image.fromarray(a).save((出/f'{块[-2:]}_影.png') if 出 else f)
def 石头():
    新=A.parents[1]/'单独的石头/sand_qu_s2/cliff.png'; c=np.array(Image.open(新 if 新.exists() else A/'sand_qu_s2/cliff.png').convert('RGBA')).astype(int); q=c[380:414,900:965]; m=(q[...,3]>0)&(q[...,0]<135)&(q[...,2]<60); r=np.nonzero(m.any(1))[0]; k=np.nonzero(m.any(0))[0]; return m[r[0]:r[-1]+1,k[0]:k[-1]+1],900+k[0]
def 件(名,块='sand_qu_s1'):
    q=json.loads((A/块/'位置.json').read_text())['props'][名]; m=np.array(Image.open(A/块/f'props/{名}.png').convert('RGBA'))[...,3]>127; r=np.nonzero(m.any(1))[0]; k=np.nonzero(m.any(0))[0]; return m[r[0]:r[-1]+1,k[0]:k[-1]+1],q[0]+k[0]
if __name__=='__main__':
    m,左=石头(); print('石头',m.shape,左); print('\n'.join(''.join('#' if v else '.' for v in r) for r in m[::2])); 换('sand_qu_s2',[(m,左)],.95); 换('sand_qu_s1',[件('绳盘'),件('井边的泥筐')],.95)
