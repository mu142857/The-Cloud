"""量每栋房子的侧边、楼上黑窗、大块平色。python3 -B -W ignore 量屋顶.py [--新]"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy import ndimage as nd
R=Path(__file__).resolve().parents[4]/'cloud_steam/art/newlook/areas'; 待=Path(__file__).resolve().parents[3]/'art/sand_town/沙漠房子/待审'; 新='--新' in sys.argv
def 读(b,h,n):
    p=R/b/'houses'/h/n
    if 新:
        for q in 待.glob(f'屋顶窗口*/areas/{b}/houses/{h}/{n}'): p=q
    return np.array(Image.open(p).convert('RGBA')) if p.exists() else None
if __name__=='__main__':
    for d in sorted(R.glob('*/houses/*')):
        b,h=d.parts[-3],d.parts[-1]; f=读(b,h,'前墙.png'); g=读(b,h,'屋身.png')
        if f is None: continue
        a=f[...,3]>127; 
        if g is not None and g.shape==f.shape: a=a|(g[...,3]>127)
        H,W=a.shape; 出=[]
        for 名,e in (('左',np.where(a.any(1),a.argmax(1),-1)),('右',np.where(a.any(1),W-1-a[:,::-1].argmax(1),-1))):
            best=(0,0,0); s=0
            for y in range(1,H+1):
                if y==H or e[y]!=e[s] or e[y]<0:
                    if e[s]>=0 and y-s>best[0]: best=(y-s,int(e[s]),s)
                    s=y
            出.append(f'{名}直{best[0]}@x{best[1]},y{best[2]}')
        c=f[...,:3].astype(int); 墨=(f[...,3]>127)&(c.max(2)<48); l,n=nd.label(墨); 洞=[]
        for i,s in enumerate(nd.find_objects(l)):
            m=l[s]==i+1; k=m.sum(); hh,ww=m.shape
            if k>=45 and hh>=7 and ww>=5 and s[0].start<H*.62: u,nn=np.unique(c[s][m],axis=0,return_counts=True); 洞.append((int(k),f'{s[1].start},{s[0].start} {ww}×{hh} 同色{nn.max()/k:.0%}'))
        平=[]; key=c@[65536,256,1]; key[f[...,3]<128]=-1
        for v,k in zip(*np.unique(key,return_counts=True)):
            if v<0 or k<200: continue
            ll,_=nd.label(key==v); z=np.bincount(ll.ravel()); z[0]=0
            if z.max()>=200: s=nd.find_objects((ll==z.argmax()).astype(int))[0]; 平.append((int(z.max()),f'{s[1].start},{s[0].start} {s[1].stop-s[1].start}×{s[0].stop-s[0].start}'))
        print(b,h,(W,H),*出,'| 黑窗',*[x for x in sorted(洞,reverse=True)[:4]],'| 平',*[x for x in sorted(平,reverse=True)[:2]])
