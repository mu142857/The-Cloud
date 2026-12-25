"""暗渠上头沙地的两处矮影子重画：红石头、绳盘和井边的泥筐。算法用 影.py 的 矮影()。
只换 逆光/暗渠/sand_qu_s1、s2 的 影.png 里那两小块，别处一格不动。渠铺.py 重出过整套以后再跑一次。python3 -B 矮影_暗渠.py [出到哪]"""
import sys,json; import numpy as np; from pathlib import Path; from PIL import Image; from 影 import 矮影,噪
A=Path(__file__).resolve().parents[3]/'art/sand_town/逆光/暗渠'; 出=Path(sys.argv[1]) if len(sys.argv)>1 else None
阶=np.array([(0x2a,0x0c,0x13),(0x3a,0x14,0x17),(0x52,0x20,0x1c),(0x6b,0x32,0x24),(0x86,0x47,0x2e)])      # 和旁边水缸、树的影子一样：贴脚最深，往外透出土色
def 换(块,老,件,斜):
    """老：旧影子那一框 [x0,y0,x1,y1]，框里的深色和它漏出来的浅边都清掉。件：[(轮廓, 左)]"""
    f=A/块/'影.png'; a=np.array(Image.open(f).convert('RGBA')); g=np.array(Image.open(A/块/'main.png').convert('RGBA')); x0,y0,x1,y1=老; a[y0:y1,x0:x1]=0
    全=np.zeros(a.shape[:2]); 
    for i,(m,左) in enumerate(件):
        s,离,边=矮影(m,斜,种=83+i*9)
        for e in range(len(s)):
            for c in np.nonzero(s[e])[0]:
                x=c+左-边; 脚=np.nonzero(g[:,x,3])[0][0]; y=脚+e; 全[y,x]=max(全[y,x],1-.86*离[e,c]) 
    y,x=np.nonzero(全); n=噪(x,y*1.,11.,2.4,7)*.9; 级=np.clip(np.round((1-全[y,x])/.86*4.2+n*(1-全[y,x])*1.6),0,4).astype(int); 土=g[y,x,:3].astype(float); 透=np.array((0,0,.12,.25,.4))[级][:,None]
    a[y,x,:3]=np.round(阶[级]*(1-透)+土*透); a[y,x,3]=255; Image.fromarray(a).save((出/f'{块[-2:]}_影.png') if 出 else f)
def 石头():
    c=np.array(Image.open(A/'sand_qu_s2/cliff.png').convert('RGBA')).astype(int); q=c[380:414,900:965]; m=(q[...,3]>0)&(q[...,0]<135)&(q[...,2]<60); r=np.nonzero(m.any(1))[0]; k=np.nonzero(m.any(0))[0]; return m[r[0]:r[-1]+1,k[0]:k[-1]+1],900+k[0]
def 件(名,块='sand_qu_s1'):
    q=json.loads((A/块/'位置.json').read_text())['props'][名]; m=np.array(Image.open(A/块/f'props/{名}.png').convert('RGBA'))[...,3]>127; r=np.nonzero(m.any(1))[0]; k=np.nonzero(m.any(0))[0]; return m[r[0]:r[-1]+1,k[0]:k[-1]+1],q[0]+k[0]
if __name__=='__main__':
    m,左=石头(); print('石头',m.shape,左); print('\n'.join(''.join('#' if v else '.' for v in r) for r in m[::2])); 换('sand_qu_s2',(913,408,958,424),[(m,左)],.95); 换('sand_qu_s1',(625,437,690,455),[件('绳盘'),件('井边的泥筐')],.95)
